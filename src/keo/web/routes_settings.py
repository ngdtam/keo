"""Settings page: auth-file check and one spotDL button at a time."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse

from keo.config import (
    ALBUM_TYPES,
    AUDIO_PROVIDERS,
    BITRATES,
    BUTTONS,
    CHARTS_COUNTRIES,
    FORMATS,
    LYRICS_PROVIDERS,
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
    save_recycle_days,
)
from keo.history import run_pull
from keo.recycle import cleanup_recycle
from keo.scan import scan
from keo.system import (
    backup_data,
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
    ("Audio", "audio", AUDIO_PROVIDERS),
    ("Lyrics", "lyrics", LYRICS_PROVIDERS),
    ("Album type", "album_type", ALBUM_TYPES),
    ("Filename restrict", "restrict", RESTRICT),
)
_FLAG_TITLES = (
    ("Sponsor block", "sponsor_block"),
    ("Synced LRC file", "generate_lrc"),
    ("Skip album art", "skip_album_art"),
    ("Only verified results", "only_verified_results"),
    ("Don't filter results", "dont_filter_results"),
    ("Skip explicit", "skip_explicit"),
    ("Preload", "preload"),
)
_EMPTY_LABELS = {"album_type": "any", "restrict": "default"}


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
        disabled = (is_premium(name, value) and not ready) or (
            isinstance(current, tuple) and selected and len(current) == 1
        )
        if name == "generate_lrc" and value == "true" and "synced" not in settings.lyrics:
            disabled = True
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
    valid_keys = set(BUTTONS) | {"recycle_days", "charts_country"}
    if name not in valid_keys:
        raise HTTPException(status_code=400, detail="Choose one valid setting.")
    try:
        if name == "recycle_days":
            services.recycle_days = save_recycle_days(services.config_path, value)
        elif name == "charts_country":
            services.charts_country = save_charts_country(services.config_path, value)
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


def _run_scheduled_task(services, name: str) -> None:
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
        if pull_id is not None:
            services.library.record_task_run("history_pull", 24)
    elif name == "library_scan":
        if services.music_dir is not None:
            scan(services.music_dir, services.library)
        services.library.record_task_run("library_scan", 24)
    elif name == "recycle_sweep":
        if services.music_dir is not None:
            cleanup_recycle(services.music_dir, services.recycle_days, library=services.library)
        services.library.record_task_run("recycle_sweep", 24)
    elif name == "housekeeping":
        services.library.housekeep()
        if services.data_dir is not None:
            services.library.gc_covers(services.data_dir / "covers")
        services.library.record_task_run("housekeeping", 24)
    elif name == "backup":
        if services.data_dir is not None:
            backup_data(services.data_dir, services.config_path)
        services.library.record_task_run("backup", 168)
    elif name == "search_reindex":
        services.library.rebuild_search_index()
        services.library.record_task_run("search_reindex", 168)
    else:
        raise HTTPException(status_code=404, detail="Unknown task")
