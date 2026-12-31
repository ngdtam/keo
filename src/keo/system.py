"""System health checks, diagnostics, backups, update checks, and rotating log files."""

from __future__ import annotations

import importlib.metadata
import json
import logging
import os
import platform
import re
import shutil
import sqlite3
import tempfile
import time
import urllib.request
import zipfile
from collections.abc import Callable
from datetime import date, datetime, timezone
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any

from keo.config import ConfigError, auth_gaps

WATCHED_PACKAGES = ("yt-dlp", "ytmusicapi", "pymediainfo")
_BACKUP_ZIP_RE = re.compile(
    r"^keo_backup_(\d{4}-\d{2}-\d{2})_(\d{2}-\d{2}-\d{2})(?:_([a-z0-9-]+))?\.zip$"
)
_LOG_FORMAT = "%(asctime)s %(levelname)s [%(name)s] %(message)s"


def _validate_child_name(name: str) -> str:
    if not name or name in {".", ".."} or "/" in name or "\\" in name or ".." in name:
        raise ValueError("Invalid filename")
    return name


def last_backup_date(data_dir: Path) -> date | None:
    backups_dir = data_dir / "backups"
    if not backups_dir.is_dir():
        return None
    dates: list[date] = []
    for entry in backups_dir.iterdir():
        if entry.is_dir():
            try:
                dates.append(date.fromisoformat(entry.name))
            except ValueError:
                continue
        elif entry.is_file():
            match = _BACKUP_ZIP_RE.match(entry.name)
            if match:
                try:
                    dates.append(date.fromisoformat(match.group(1)))
                except ValueError:
                    continue
    return max(dates) if dates else None


def backup_data(
    data_dir: Path,
    config_path: Path | None = None,
    *,
    keep: int = 4,
    today: date | None = None,
) -> Path:
    """Back up keo.db (via sqlite3 backup API) and keo.toml into data/backups/YYYY-MM-DD."""
    day = today or datetime.now(timezone.utc).date()
    backups_dir = data_dir / "backups"
    dest = backups_dir / day.isoformat()
    dest.mkdir(parents=True, exist_ok=True)

    db_path = data_dir / "keo.db"
    if db_path.is_file():
        src_con = sqlite3.connect(db_path)
        dst_con = sqlite3.connect(dest / "keo.db")
        try:
            src_con.backup(dst_con)
        finally:
            dst_con.close()
            src_con.close()

    if config_path is not None and config_path.is_file():
        shutil.copy2(config_path, dest / config_path.name)

    if keep > 0 and backups_dir.is_dir():
        dated = sorted(
            (p for p in backups_dir.iterdir() if p.is_dir()),
            key=lambda p: p.name,
            reverse=True,
        )
        for old in dated[keep:]:
            shutil.rmtree(old, ignore_errors=True)

    return dest


def _db_table_counts(con: sqlite3.Connection) -> dict[str, int]:
    counts: dict[str, int] = {}
    for table in ("songs", "jobs", "review", "track_external_ids", "track_aliases"):
        exists = con.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
            (table,),
        ).fetchone()
        if exists:
            counts[table] = int(con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])
    return counts


def backup_catalog_db(
    src_db: Path,
    dest_dir: Path,
    *,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Create a timestamped SQLite backup via the online backup API and verify integrity."""
    if not src_db.is_file():
        raise FileNotFoundError(src_db)
    dest_dir.mkdir(parents=True, exist_ok=True)
    stamp = (now or datetime.now(timezone.utc)).strftime("%Y%m%d-%H%M%S")
    src_uri = f"file:{src_db.resolve().as_posix()}?mode=ro"
    src_con = sqlite3.connect(src_uri, uri=True)
    try:
        src_con.execute("PRAGMA query_only = ON")
        user_version = int(src_con.execute("PRAGMA user_version").fetchone()[0])
        src_counts = _db_table_counts(src_con)
        out_path = dest_dir / f"keo-v{user_version}-{stamp}.db"
        counter = 1
        while out_path.exists():
            out_path = dest_dir / f"keo-v{user_version}-{stamp}-{counter}.db"
            counter += 1
        dst_con = sqlite3.connect(out_path)
        try:
            src_con.backup(dst_con)
            integrity = [r[0] for r in dst_con.execute("PRAGMA integrity_check").fetchall()]
            dst_counts = _db_table_counts(dst_con)
        finally:
            dst_con.close()
    finally:
        src_con.close()
    if integrity != ["ok"]:
        raise RuntimeError(f"Backup integrity check failed: {integrity}")
    if src_counts != dst_counts:
        raise RuntimeError(f"Backup row count mismatch: src={src_counts} dst={dst_counts}")
    return {
        "path": out_path,
        "user_version": user_version,
        "integrity": integrity,
        "counts": dst_counts,
    }


def restore_catalog_db(backup_db: Path, target_db: Path) -> dict[str, Any]:
    """Validate a backup DB and restore it into target_db using the SQLite backup API."""
    if not backup_db.is_file():
        raise FileNotFoundError(backup_db)
    src_uri = f"file:{backup_db.resolve().as_posix()}?mode=ro"
    src_con = sqlite3.connect(src_uri, uri=True)
    try:
        integrity = [r[0] for r in src_con.execute("PRAGMA integrity_check").fetchall()]
        if integrity != ["ok"]:
            raise RuntimeError(f"Backup failed integrity check: {integrity}")
        src_version = int(src_con.execute("PRAGMA user_version").fetchone()[0])
        src_counts = _db_table_counts(src_con)
        target_db.parent.mkdir(parents=True, exist_ok=True)
        for sidecar in (Path(f"{target_db}-wal"), Path(f"{target_db}-shm")):
            if sidecar.exists() and not target_db.exists():
                sidecar.unlink(missing_ok=True)
        dst_con = sqlite3.connect(target_db)
        try:
            src_con.backup(dst_con)
            dst_integrity = [r[0] for r in dst_con.execute("PRAGMA integrity_check").fetchall()]
            dst_version = int(dst_con.execute("PRAGMA user_version").fetchone()[0])
            dst_counts = _db_table_counts(dst_con)
        finally:
            dst_con.close()
    finally:
        src_con.close()
    if dst_integrity != ["ok"]:
        raise RuntimeError(f"Restored DB failed integrity check: {dst_integrity}")
    if dst_counts != src_counts or dst_version != src_version:
        raise RuntimeError(
            f"Restored DB mismatch: version {dst_version}!={src_version} counts {dst_counts}!={src_counts}"
        )
    return {
        "path": target_db,
        "user_version": dst_version,
        "integrity": dst_integrity,
        "counts": dst_counts,
    }


def backup_zip(
    data_dir: Path,
    config_path: Path | None = None,
    *,
    keep: int = 10,
    trigger: str = "manual",
    now: datetime | None = None,
) -> Path:
    """Create a timestamped .zip backup containing keo.db and keo.toml."""
    stamp = (now or datetime.now(timezone.utc)).strftime("%Y-%m-%d_%H-%M-%S")
    safe_trigger = re.sub(r"[^a-z0-9-]", "", trigger.lower()) or "manual"
    backups_dir = data_dir / "backups"
    backups_dir.mkdir(parents=True, exist_ok=True)
    dest = backups_dir / f"keo_backup_{stamp}_{safe_trigger}.zip"

    # Avoid overwriting if two manual backups happen in the same second.
    suffix = 1
    while dest.exists():
        dest = backups_dir / f"keo_backup_{stamp}_{safe_trigger}-{suffix}.zip"
        suffix += 1

    tmp_db: Path | None = None
    try:
        db_path = data_dir / "keo.db"
        if db_path.is_file():
            fd, tmp_name = tempfile.mkstemp(prefix=".keo-backup-", suffix=".db", dir=backups_dir)
            os.close(fd)
            tmp_db = Path(tmp_name)
            src_con = sqlite3.connect(db_path)
            dst_con = sqlite3.connect(tmp_db)
            try:
                src_con.backup(dst_con)
            finally:
                dst_con.close()
                src_con.close()

        with zipfile.ZipFile(dest, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
            if tmp_db is not None and tmp_db.is_file():
                zf.write(tmp_db, arcname="keo.db")
            if config_path is not None and config_path.is_file():
                zf.write(config_path, arcname=config_path.name)
    finally:
        if tmp_db is not None:
            tmp_db.unlink(missing_ok=True)

    if keep > 0:
        zips = sorted(
            (p for p in backups_dir.iterdir() if p.is_file() and _BACKUP_ZIP_RE.match(p.name)),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        for old in zips[keep:]:
            old.unlink(missing_ok=True)

    return dest


def list_backups(data_dir: Path) -> list[dict[str, Any]]:
    backups_dir = data_dir / "backups"
    if not backups_dir.is_dir():
        return []
    items: list[dict[str, Any]] = []
    for entry in backups_dir.iterdir():
        if entry.is_file() and entry.suffix.lower() == ".zip":
            match = _BACKUP_ZIP_RE.match(entry.name)
            stat = entry.stat()
            if match:
                day_str, time_str, trig = match.group(1), match.group(2), match.group(3)
                created_at = f"{day_str}T{time_str.replace('-', ':')}+00:00"
                trigger = trig or "manual"
            else:
                created_at = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat(timespec="seconds")
                trigger = "manual"
            items.append(
                {
                    "name": entry.name,
                    "kind": "zip",
                    "created_at": created_at,
                    "size": stat.st_size,
                    "trigger": trigger,
                }
            )
        elif entry.is_dir():
            try:
                date.fromisoformat(entry.name)
            except ValueError:
                continue
            size = sum(p.stat().st_size for p in entry.rglob("*") if p.is_file())
            items.append(
                {
                    "name": entry.name,
                    "kind": "folder",
                    "created_at": f"{entry.name}T00:00:00+00:00",
                    "size": size,
                    "trigger": "scheduled",
                }
            )
    items.sort(key=lambda item: (item["created_at"], item["name"]), reverse=True)
    return items


def resolve_backup_entry(data_dir: Path, name: str) -> Path:
    safe_name = _validate_child_name(name)
    root = (data_dir / "backups").resolve()
    target = (root / safe_name).resolve()
    if target.parent != root or not target.exists():
        raise FileNotFoundError(f"Backup not found: {name}")
    return target


def delete_backup(data_dir: Path, name: str) -> bool:
    target = resolve_backup_entry(data_dir, name)
    if target.is_dir():
        shutil.rmtree(target)
    else:
        target.unlink()
    return True


def setup_file_logging(data_dir: Path, level: int = logging.INFO) -> Path:
    logs_dir = data_dir / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    log_path = logs_dir / "keo.log"
    root_logger = logging.getLogger()
    resolved = str(log_path.resolve())
    for handler in root_logger.handlers:
        if isinstance(handler, RotatingFileHandler) and str(Path(handler.baseFilename).resolve()) == resolved:
            return log_path
    handler = RotatingFileHandler(
        log_path,
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    handler.setLevel(level)
    handler.setFormatter(logging.Formatter(_LOG_FORMAT))
    root_logger.addHandler(handler)
    return log_path


def list_log_files(data_dir: Path) -> list[dict[str, Any]]:
    logs_dir = data_dir / "logs"
    if not logs_dir.is_dir():
        return []
    files: list[dict[str, Any]] = []
    for entry in logs_dir.iterdir():
        if not entry.is_file() or not entry.name.startswith("keo.log"):
            continue
        stat = entry.stat()
        files.append(
            {
                "name": entry.name,
                "size": stat.st_size,
                "modified_at": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat(timespec="seconds"),
            }
        )
    files.sort(key=lambda item: (item["name"] != "keo.log", item["name"]))
    return files


def resolve_log_file(data_dir: Path, name: str) -> Path:
    safe_name = _validate_child_name(name)
    if not safe_name.startswith("keo.log"):
        raise FileNotFoundError(f"Log file not found: {name}")
    root = (data_dir / "logs").resolve()
    target = (root / safe_name).resolve()
    if target.parent != root or not target.is_file():
        raise FileNotFoundError(f"Log file not found: {name}")
    return target


def clear_log_files(data_dir: Path) -> int:
    logs_dir = data_dir / "logs"
    if not logs_dir.is_dir():
        return 0
    cleared = 0
    for entry in logs_dir.iterdir():
        if not entry.is_file() or not entry.name.startswith("keo.log"):
            continue
        if entry.name == "keo.log":
            # Truncate in-place so the open RotatingFileHandler stays valid on Windows.
            with entry.open("w", encoding="utf-8"):
                pass
            cleared += 1
        else:
            entry.unlink(missing_ok=True)
            cleared += 1
    return cleared


def _pkg_version(name: str) -> str:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return "not installed"


def _latest_pypi_version(name: str, timeout: float = 3.0) -> str | None:
    url = f"https://pypi.org/pypi/{name}/json"
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "keo"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        version = data.get("info", {}).get("version")
        return str(version) if version else None
    except Exception:
        return None


def _latest_github_release(repo: str, timeout: float = 3.0) -> tuple[str | None, str | None]:
    url = f"https://api.github.com/repos/{repo}/releases/latest"
    req = urllib.request.Request(
        url,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "keo"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        tag = str(data.get("tag_name") or "").strip().lstrip("vV")
        html_url = str(data.get("html_url") or "").strip() or None
        return (tag or None), html_url
    except Exception:
        return None, None


def check_app_update(
    *,
    repo: str | None = None,
    version_getter: Callable[[str], str] = _pkg_version,
    release_getter: Callable[[str], tuple[str | None, str | None]] = _latest_github_release,
) -> tuple[str, str | None, bool, str | None]:
    """Return (installed, latest, update_available, release_url) for Kéo."""
    installed = version_getter("keo")
    target_repo = (repo if repo is not None else os.environ.get("KEO_GITHUB_REPO", "")).strip()
    if not target_repo:
        return installed, None, False, None
    latest, release_url = release_getter(target_repo)
    outdated = bool(latest and installed != "not installed" and latest != installed)
    return installed, latest, outdated, release_url


def check_package_updates(
    packages: tuple[str, ...] = WATCHED_PACKAGES,
    *,
    version_getter: Callable[[str], str] = _pkg_version,
    latest_getter: Callable[[str], str | None] = _latest_pypi_version,
) -> dict[str, tuple[str, str | None, bool]]:
    """Return {package: (installed, latest, update_available)} for watched packages."""
    results: dict[str, tuple[str, str | None, bool]] = {}
    for pkg in packages:
        installed = version_getter(pkg)
        latest = latest_getter(pkg)
        outdated = bool(
            latest
            and installed != "not installed"
            and latest != installed
        )
        results[pkg] = (installed, latest, outdated)
    return results


def run_health_checks_structured(services) -> list[dict[str, Any]]:
    """Return actionable health issues (warnings/errors only) as structured dicts."""
    issues: list[dict[str, Any]] = []

    if services.ytm_auth is None:
        issues.append(
            {
                "level": "warn",
                "key": "ytm_auth",
                "message": "YTM auth: not configured",
                "action_label": "Connections",
                "action_to": "/settings/connections",
                "check_action": None,
            }
        )
    else:
        try:
            gaps = auth_gaps(services.ytm_auth, services.ytm_client_id, services.ytm_client_secret)
            if gaps:
                issues.append(
                    {
                        "level": "warn",
                        "key": "ytm_auth",
                        "message": f"YTM auth missing: {', '.join(gaps)}",
                        "action_label": "Connections",
                        "action_to": "/settings/connections",
                        "check_action": None,
                    }
                )
        except ConfigError as exc:
            issues.append(
                {
                    "level": "error",
                    "key": "ytm_auth",
                    "message": f"YTM auth error: {exc}",
                    "action_label": "Connections",
                    "action_to": "/settings/connections",
                    "check_action": None,
                }
            )

    spotdl_settings = getattr(getattr(services, "spotdl", None), "settings", None)
    if spotdl_settings is not None:
        cookie_msg = services.cookies.line(spotdl_settings)
        if "expired" in cookie_msg.lower() or "failed" in cookie_msg.lower():
            issues.append(
                {
                    "level": "warn",
                    "key": "cookie",
                    "message": f"Cookie: {cookie_msg}",
                    "action_label": "Connections",
                    "action_to": "/settings/connections",
                    "check_action": "cookie",
                }
            )

    if getattr(services, "library", None) is not None and getattr(services, "token", None):
        user = services.library.ensure_auth_user(
            services.token,
            default_username=os.environ.get("KEO_USERNAME", "admin"),
            default_api_key=os.environ.get("KEO_API_KEY", ""),
        )
        if len(user.api_key) < 20:
            issues.append(
                {
                    "level": "warn",
                    "key": "api_key",
                    "message": "API key: shorter than 20 characters",
                    "action_label": "Security",
                    "action_to": "/settings/security",
                    "check_action": None,
                }
            )

    if services.music_dir is None:
        issues.append(
            {
                "level": "warn",
                "key": "music_dir",
                "message": "Music folder: not configured",
                "action_label": "General",
                "action_to": "/settings/general",
                "check_action": None,
            }
        )
    elif not services.music_dir.is_dir():
        issues.append(
            {
                "level": "error",
                "key": "music_dir",
                "message": f"Music folder missing: {services.music_dir}",
                "action_label": "General",
                "action_to": "/settings/general",
                "check_action": None,
            }
        )
    else:
        writable = os.access(services.music_dir, os.W_OK)
        free_gb = shutil.disk_usage(services.music_dir).free / (1024 ** 3)
        if not writable or free_gb < 0.5:
            issues.append(
                {
                    "level": "warn",
                    "key": "music_dir",
                    "message": f"Music folder: {'writable' if writable else 'read-only'}, {free_gb:.1f} GB free",
                    "action_label": "General",
                    "action_to": "/settings/general",
                    "check_action": None,
                }
            )

    if not shutil.which("ffmpeg"):
        issues.append(
            {
                "level": "warn",
                "key": "ffmpeg",
                "message": "ffmpeg: missing",
                "action_label": "",
                "action_to": "",
                "check_action": None,
            }
        )

    pull = services.library.last_pull()
    if pull is not None and pull.status != "ok":
        issues.append(
            {
                "level": "warn",
                "key": "history_pull",
                "message": f"Last history pull failed: {pull.error or pull.started_at}",
                "action_label": "Review",
                "action_to": "/review",
                "check_action": None,
            }
        )

    backoff = services.worker.backoff_status()
    if backoff["active"]:
        mins = max(1, (backoff["seconds_remaining"] + 59) // 60)
        issues.append(
            {
                "level": "warn",
                "key": "worker_backoff",
                "message": f"Worker backoff: paused ~{mins}m ({backoff['reason']})",
                "action_label": "Activity",
                "action_to": "/activity",
                "check_action": None,
            }
        )

    return issues


def disk_space_info(services) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for label, path in (
        ("Music folder", getattr(services, "music_dir", None)),
        ("Data folder", getattr(services, "data_dir", None)),
    ):
        if path is None or not Path(path).is_dir():
            continue
        resolved = str(Path(path).resolve())
        if resolved in seen:
            continue
        seen.add(resolved)
        usage = shutil.disk_usage(path)
        used = max(0, usage.total - usage.free)
        percent = round((used / usage.total) * 100, 1) if usage.total > 0 else 0.0
        rows.append(
            {
                "label": label,
                "path": str(path),
                "free_bytes": usage.free,
                "total_bytes": usage.total,
                "used_bytes": used,
                "percent_used": percent,
                "writable": os.access(path, os.W_OK),
            }
        )
    return rows


def about_info(services) -> dict[str, Any]:
    updates = getattr(services, "package_updates", None) or {}
    packages: list[dict[str, Any]] = []
    for pkg, label in (
        ("yt-dlp", "yt-dlp"),
        ("ytmusicapi", "ytmusicapi"),
        ("pymediainfo", "mediainfo (pymediainfo)"),
    ):
        installed = _pkg_version(pkg)
        entry = updates.get(pkg)
        if entry is not None:
            _, latest, outdated = entry
        else:
            latest, outdated = None, False
        packages.append(
            {
                "name": pkg,
                "label": label,
                "installed": installed,
                "latest": latest,
                "update_available": bool(outdated),
            }
        )

    app_update_raw = getattr(services, "app_update", None)
    app_update = None
    if app_update_raw is not None:
        installed, latest, outdated, release_url = app_update_raw
        app_update = {
            "installed": installed,
            "latest": latest,
            "update_available": bool(outdated),
            "release_url": release_url,
        }

    started_at = getattr(services, "started_at", None)
    uptime_seconds = max(0, int(time.time() - started_at)) if started_at else 0
    library = getattr(services, "library", None)
    schema_ver = library.schema_version() if library is not None and hasattr(library, "schema_version") else 0

    return {
        "app": "Kéo",
        "version": _pkg_version("keo"),
        "app_update": app_update,
        "python_version": platform.python_version(),
        "sqlite_version": sqlite3.sqlite_version,
        "schema_version": schema_ver,
        "docker": Path("/.dockerenv").exists(),
        "data_dir": str(services.data_dir) if getattr(services, "data_dir", None) else "",
        "music_dir": str(services.music_dir) if getattr(services, "music_dir", None) else "",
        "uptime_seconds": uptime_seconds,
        "ffmpeg_found": bool(shutil.which("ffmpeg")),
        "packages": packages,
    }


def run_health_checks(services) -> list[tuple[str, str]]:
    """Return a list of (level, message) system health checks."""
    checks: list[tuple[str, str]] = []

    if services.ytm_auth is None:
        checks.append(("warn", "YTM auth: not configured"))
    else:
        try:
            gaps = auth_gaps(services.ytm_auth, services.ytm_client_id, services.ytm_client_secret)
            if gaps:
                checks.append(("warn", f"YTM auth missing: {', '.join(gaps)}"))
            else:
                checks.append(("ok", "YTM auth: loaded"))
        except ConfigError as exc:
            checks.append(("error", f"YTM auth error: {exc}"))

    cookie_msg = services.cookies.line(services.spotdl.settings)
    cookie_level = "warn" if "expired" in cookie_msg.lower() or "failed" in cookie_msg.lower() else "ok"
    checks.append((cookie_level, f"Cookie: {cookie_msg}"))

    if getattr(services, "library", None) is not None and getattr(services, "token", None):
        user = services.library.ensure_auth_user(
            services.token,
            default_username=os.environ.get("KEO_USERNAME", "admin"),
            default_api_key=os.environ.get("KEO_API_KEY", ""),
        )
        if len(user.api_key) < 20:
            checks.append(("warn", "API key: shorter than 20 characters"))

    if services.music_dir is None:
        checks.append(("warn", "Music folder: not configured"))
    elif not services.music_dir.is_dir():
        checks.append(("error", f"Music folder missing: {services.music_dir}"))
    else:
        writable = os.access(services.music_dir, os.W_OK)
        free_gb = shutil.disk_usage(services.music_dir).free / (1024 ** 3)
        level = "ok" if writable and free_gb >= 0.5 else "warn"
        checks.append(
            (level, f"Music folder: {'writable' if writable else 'read-only'}, {free_gb:.1f} GB free")
        )

    ffmpeg = shutil.which("ffmpeg")
    checks.append(("ok" if ffmpeg else "warn", f"ffmpeg: {'found' if ffmpeg else 'missing'}"))
    updates = getattr(services, "package_updates", None) or {}
    for pkg, label in (
        ("yt-dlp", "yt-dlp"),
        ("ytmusicapi", "ytmusicapi"),
        ("pymediainfo", "mediainfo (pymediainfo)"),
    ):
        installed = _pkg_version(pkg)
        entry = updates.get(pkg)
        if entry is not None:
            _, latest, outdated = entry
            if outdated and latest:
                checks.append(("warn", f"{label}: {installed} (latest {latest})"))
            elif latest:
                checks.append(("ok", f"{label}: {installed} (up to date)"))
            else:
                checks.append(("warn", f"{label}: {installed} (PyPI check failed)"))
        else:
            level = "warn" if installed == "not installed" else "ok"
            checks.append((level, f"{label}: {installed}"))

    pull = services.library.last_pull()
    if pull is None:
        checks.append(("ok", "Last history pull: none yet"))
    elif pull.status == "ok":
        checks.append(("ok", f"Last history pull: ok ({pull.started_at})"))
    else:
        checks.append(("warn", f"Last history pull failed: {pull.error or pull.started_at}"))

    backoff = services.worker.backoff_status()
    if backoff["active"]:
        mins = max(1, (backoff["seconds_remaining"] + 59) // 60)
        checks.append(("warn", f"Worker backoff: paused ~{mins}m ({backoff['reason']})"))
    else:
        checks.append(("ok", "Worker: ready"))

    return checks
