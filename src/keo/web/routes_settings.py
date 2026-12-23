"""Settings page: auth-file check and one download setting button at a time."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import time
from typing import Annotated, Any
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse

from keo.config import (
    BITRATES,
    BUTTONS,
    CHARTS_COUNTRIES,
    DEFAULT_OUTPUT_TEMPLATE,
    FORMATS,
    RECYCLE_DAYS,
    RESTRICT,
    ConfigError,
    SpotdlSettings,
    atomic_write_bytes,
    auth_gaps,
    cookie_ready,
    is_premium,
    save_charts_country,
    save_choice,
    save_cookie_file,
    save_integrations,
    save_output_template,
    save_recycle_days,
)
from keo.history import run_pull
from keo.recycle import cleanup_recycle
from keo.replaygain import backfill_replaygain
from keo.scan import scan
from keo.system import (
    backup_data,
    backup_zip,
    check_package_updates,
    last_backup_date,
    run_health_checks,
)
from keo.web.deps import get_services, require_page

router = APIRouter(tags=["Settings"])
PAGE = {"dependencies": [Depends(require_page)]}
COOKIE_LIMIT = 1048576


def _settings_error(detail: str) -> JSONResponse:
    return JSONResponse({"detail": detail}, status_code=400)

_CHOICES = (
    ("Format", "format", FORMATS),
    ("Bitrate", "bitrate", BITRATES),
    ("Filename restrict", "restrict", RESTRICT),
)
_FLAG_TITLES = (
    ("Sponsor block", "sponsor_block"),
    ("Synced LRC file", "generate_lrc"),
    ("Skip album art", "skip_album_art"),
    ("ReplayGain loudness", "replay_gain"),
)
_EMPTY_LABELS = {"restrict": "default"}


def _label(name: str, value: str) -> str:
    if value == "":
        return _EMPTY_LABELS.get(name, value)
    if value == "true":
        return "On"
    if value == "false":
        return "Off"
    return value


def _group(settings: SpotdlSettings, ready: bool, title: str, name: str, choices: tuple[str, ...]):
    current = getattr(settings, name)
    buttons = []
    for value in choices:
        selected = value in current if isinstance(current, tuple) else (
            (current and value == "true") or (not current and value == "false")
            if isinstance(current, bool)
            else current == value
        )
        disabled = is_premium(name, value) and not ready
        buttons.append(
            {
                "name": name,
                "value": value,
                "label": _label(name, value),
                "selected": selected,
                "disabled": disabled,
                "premium": is_premium(name, value),
            }
        )
    return {"title": title, "choices": buttons}


def _context(request: Request, error: str | None = None) -> dict:
    services = get_services(request)
    settings = services.spotdl.settings
    ready = cookie_ready(settings)
    auth_error = ""
    gaps: tuple[str, ...] = ()
    if services.ytm_auth is None:
        auth_error = "YouTube Music is not configured yet"
    else:
        try:
            gaps = auth_gaps(services.ytm_auth, services.ytm_client_id, services.ytm_client_secret)
        except ConfigError as exc:
            auth_error = str(exc)
    warnings = []
    if not ready and is_premium("format", settings.format):
        warnings.append(f"format is {settings.format}, which needs a cookie file")
    if not ready and is_premium("bitrate", settings.bitrate):
        warnings.append(f"bitrate is {settings.bitrate}, which needs a cookie file")
    groups = [_group(settings, ready, *choice) for choice in _CHOICES]
    groups += [_group(settings, ready, title, name, ("true", "false")) for title, name in _FLAG_TITLES]
    groups.append(
        {
            "title": "Trash retention (days)",
            "choices": [
                {
                    "name": "recycle_days",
                    "value": value,
                    "label": "Never" if value == "0" else value,
                    "selected": str(services.recycle_days) == value,
                    "disabled": False,
                    "premium": False,
                }
                for value in RECYCLE_DAYS
            ],
        }
    )
    charts_choices = CHARTS_COUNTRIES if services.charts_country in CHARTS_COUNTRIES else (*CHARTS_COUNTRIES, services.charts_country)
    groups.append(
        {
            "title": "Charts country",
            "choices": [
                {
                    "name": "charts_country",
                    "value": value,
                    "label": "Global" if value == "ZZ" else value,
                    "selected": services.charts_country == value,
                    "disabled": False,
                    "premium": False,
                }
                for value in charts_choices
            ],
        }
    )
    backoff = services.worker.backoff_status()
    backoff_line = ""
    if backoff["active"]:
        mins = max(1, (backoff["seconds_remaining"] + 59) // 60)
        backoff_line = f"Worker paused for ~{mins}m ({backoff['reason']})"
    return {
        "auth_error": auth_error,
        "gaps": gaps,
        "cookie_line": services.cookies.line(settings),
        "backoff_line": backoff_line,
        "notify_url": services.notify_url,
        "media_refresh_url": services.media_refresh_url,
        "output_template": settings.output_template,
        "default_output_template": DEFAULT_OUTPUT_TEMPLATE,
        "health_checks": run_health_checks(services),
        "last_backup": last_backup_date(services.data_dir) if services.data_dir else None,
        "tasks": services.library.list_tasks(),
        "warnings": warnings,
        "groups": groups,
        "error": error,
    }


def _apply_setting(services, name: str, value: str) -> None:
    if services.config_path is None:
        raise HTTPException(status_code=400, detail="Kéo has no config file.")
    valid_keys = set(BUTTONS) | {"recycle_days", "charts_country", "output_template"}
    if name not in valid_keys:
        raise HTTPException(status_code=400, detail="Choose one valid setting.")
    try:
        if name == "recycle_days":
            services.recycle_days = save_recycle_days(services.config_path, value)
        elif name == "charts_country":
            services.charts_country = save_charts_country(services.config_path, value)
        elif name == "output_template":
            updated = save_output_template(services.config_path, services.spotdl.settings, value)
            services.spotdl.use(updated)
        else:
            updated = save_choice(services.config_path, services.spotdl.settings, name, value)
            services.spotdl.use(updated)
    except ConfigError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except OSError as exc:
        raise HTTPException(status_code=500, detail=f"keo.toml could not be saved: {exc}") from exc


def _save_cookie_bytes(services, raw: bytes) -> str:
    if services.config_path is None:
        raise HTTPException(status_code=400, detail="Kéo has no config file.")
    if services.data_dir is None:
        raise HTTPException(status_code=400, detail="Kéo has no data directory.")
    if len(raw) > COOKIE_LIMIT:
        raise HTTPException(status_code=400, detail="The file is too large.")
    if not raw.strip():
        raise HTTPException(status_code=400, detail="The file is empty.")
    path = services.data_dir / "cookies.txt"
    try:
        atomic_write_bytes(path, raw, mode=0o600)
        updated = save_cookie_file(services.config_path, services.spotdl.settings, path)
    except OSError as exc:
        raise HTTPException(status_code=500, detail=f"The cookie file could not be saved: {exc}") from exc
    services.spotdl.use(updated)
    services.cookies.check(str(path))
    return str(path)


def _check_cookie(services) -> str:
    settings = services.spotdl.settings
    if cookie_ready(settings):
        services.cookies.check(settings.cookie_file)
    return services.cookies.line(settings)


def _save_integrations_setting(services, notify_url: str, media_refresh_url: str) -> tuple[str, str]:
    if services.config_path is None:
        raise HTTPException(status_code=400, detail="Kéo has no config file.")
    try:
        notify, refresh = save_integrations(services.config_path, notify_url, media_refresh_url)
    except ConfigError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    services.notify_url = notify
    services.media_refresh_url = refresh
    return notify, refresh


def _run_backup(services) -> str | None:
    if services.data_dir is not None:
        backup_data(services.data_dir, services.config_path)
        return last_backup_date(services.data_dir)
    return None


def _check_updates(services):
    services.package_updates = check_package_updates()
    return services.package_updates


TASK_META: dict[str, dict[str, str]] = {
    "history_pull": {
        "label": "History Pull",
        "description": "Fetch recent YouTube Music plays and add qualifying tracks to Review.",
    },
    "library_scan": {
        "label": "Library Scan",
        "description": "Walk the music folder and refresh cached metadata in SQLite.",
    },
    "housekeeping": {
        "label": "Housekeeping",
        "description": "Prune old history pulls, events, finished jobs, expired sessions, and orphan covers.",
    },
    "recycle_sweep": {
        "label": "Trash Sweep",
        "description": "Delete recycled audio files older than the retention window.",
    },
    "backup": {
        "label": "Backup",
        "description": "Create a snapshot of keo.db and keo.toml in data/backups/.",
    },
    "search_reindex": {
        "label": "Search Reindex",
        "description": "Rebuild the FTS5 full-text search index over library tracks.",
    },
    "replaygain_backfill": {
        "label": "ReplayGain Backfill",
        "description": "Measure and tag loudness for on-disk tracks missing ReplayGain metadata.",
    },
}


def format_tasks_payload(services) -> list[dict[str, Any]]:
    with services.tasks_lock:
        running = set(services.running_tasks)
    items: list[dict[str, Any]] = []
    for task in services.library.list_tasks():
        meta = TASK_META.get(task.name, {"label": task.name, "description": ""})
        next_run: str | None = None
        if task.last_run:
            try:
                dt = datetime.fromisoformat(task.last_run)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                next_run = (dt + timedelta(hours=task.interval_hours)).isoformat(timespec="seconds")
            except ValueError:
                next_run = None
        items.append(
            {
                "name": task.name,
                "label": meta["label"],
                "description": meta["description"],
                "interval_hours": task.interval_hours,
                "last_run": task.last_run,
                "last_duration_ms": task.last_duration_ms,
                "last_summary": task.last_summary,
                "next_run": next_run,
                "running": task.name in running,
            }
        )
    return items


def _execute_task(services, name: str) -> None:
    started = time.monotonic()
    if name == "history_pull":
        pull_id = run_pull(
            catalog=services.catalog,
            library=services.library,
            worker=services.worker,
            spotdl=services.spotdl,
            cookies=services.cookies,
            now=datetime.now(ZoneInfo(services.timezone)),
            progress=services.history_progress,
        )
        duration_ms = int((time.monotonic() - started) * 1000)
        if pull_id is not None:
            services.library.record_task_run(
                "history_pull", 24, duration_ms=duration_ms, summary="History pull completed"
            )
    elif name == "library_scan":
        summary = "No music folder configured"
        if services.music_dir is not None:
            res = scan(services.music_dir, services.library)
            if isinstance(res, dict):
                summary = f"Scanned {res.get('scanned', 0)} file(s)"
            else:
                summary = "Library scan completed"
        duration_ms = int((time.monotonic() - started) * 1000)
        services.library.record_task_run("library_scan", 24, duration_ms=duration_ms, summary=summary)
    elif name == "recycle_sweep":
        summary = "No music folder configured"
        if services.music_dir is not None:
            removed = cleanup_recycle(services.music_dir, services.recycle_days, library=services.library)
            count = len(removed) if isinstance(removed, (list, tuple, set)) else (removed if isinstance(removed, int) else 0)
            summary = f"Removed {count} expired file(s)"
        duration_ms = int((time.monotonic() - started) * 1000)
        services.library.record_task_run("recycle_sweep", 24, duration_ms=duration_ms, summary=summary)
    elif name == "housekeeping":
        pulls_del, jobs_del = services.library.housekeep()
        covers_del = 0
        if services.data_dir is not None:
            res = services.library.gc_covers(services.data_dir / "covers")
            if isinstance(res, int):
                covers_del = res
        duration_ms = int((time.monotonic() - started) * 1000)
        summary = f"Pruned {pulls_del} pull(s), {jobs_del} job(s), {covers_del} cover(s)"
        services.library.record_task_run("housekeeping", 24, duration_ms=duration_ms, summary=summary)
    elif name == "backup":
        summary = "No data folder configured"
        if services.data_dir is not None:
            dest = backup_zip(services.data_dir, services.config_path, trigger="scheduled")
            summary = f"Saved {dest.name}"
        duration_ms = int((time.monotonic() - started) * 1000)
        services.library.record_task_run("backup", 168, duration_ms=duration_ms, summary=summary)
    elif name == "search_reindex":
        services.library.rebuild_search_index()
        duration_ms = int((time.monotonic() - started) * 1000)
        services.library.record_task_run(
            "search_reindex", 168, duration_ms=duration_ms, summary="Search index rebuilt"
        )
    elif name == "replaygain_backfill":
        summary = "No music folder configured"
        if services.music_dir is not None:
            res = backfill_replaygain(services.music_dir, services.library)
            if isinstance(res, int):
                summary = f"Tagged {res} track(s)"
            else:
                summary = "ReplayGain backfill completed"
        duration_ms = int((time.monotonic() - started) * 1000)
        services.library.record_task_run(
            "replaygain_backfill", 168, duration_ms=duration_ms, summary=summary
        )
    else:
        raise HTTPException(status_code=404, detail="Unknown task")


def start_task_async(services, name: str) -> bool:
    """Start a scheduled task in the background. Returns True if already running."""
    if name not in TASK_META:
        raise HTTPException(status_code=404, detail="Unknown task")
    with services.tasks_lock:
        if name in services.running_tasks:
            return True
        services.running_tasks.add(name)

    def _runner() -> None:
        try:
            _execute_task(services, name)
        except Exception as exc:
            label = TASK_META.get(name, {}).get("label", name)
            services.library.record_event(
                label, "task_failed", str(exc)[:300], level="error", component="scheduler"
            )
        finally:
            with services.tasks_lock:
                services.running_tasks.discard(name)

    services.run_later(_runner)
    return False


def _run_scheduled_task(services, name: str) -> None:
    if name not in TASK_META:
        raise HTTPException(status_code=404, detail="Unknown task")
    if name == "replaygain_backfill":
        start_task_async(services, name)
        return
    _execute_task(services, name)
