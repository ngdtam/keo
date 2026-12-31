"""JSON API endpoints for the SPA views."""

from __future__ import annotations

import asyncio
from collections import OrderedDict
from dataclasses import asdict, is_dataclass
from datetime import date, datetime
import io
import json
import logging
import os
from pathlib import Path
import tempfile
import time
from typing import Any
import zipfile

from fastapi import APIRouter, Depends, HTTPException, Request, Response, UploadFile
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field
import ytmusicapi
from ytmusicapi.exceptions import YTMusicError

from keo.catalog import CatalogError, browser_json_from_cookies_txt, open_ytmusic
from keo.history import sync_followed_artists, sync_watched_playlists
from keo.library import SetupAlreadyCompleteError
from keo.match import edition_flags
from keo.notify import trigger_media_refresh
from keo.recycle import list_recycle
from keo.scan import refresh_song_cache
from keo.system import (
    _pkg_version,
    about_info,
    backup_zip,
    check_app_update,
    clear_log_files,
    delete_backup,
    disk_space_info,
    last_backup_date,
    list_backups,
    list_log_files,
    resolve_backup_entry,
    resolve_log_file,
    run_health_checks,
    run_health_checks_structured,
)
from keo.youtube_dl import fetch_lrclib_lyrics, read_audio_duration, read_lyrics, save_lyrics
from keo.web.auth import (
    COOKIE_MAX_AGE,
    COOKIE_NAME,
    ensure_services_auth_user,
)
from keo.web.deps import _sidebar_status, get_services, require_api, song_json
from keo.web.routes_library import (
    _bulk_library_items,
    _collect_rows,
    _delete_song_item,
    _delete_trash_item,
    _empty_trash,
    _find_duplicates,
    _format_bytes,
    _library_page_data,
    _link_song_item,
    _organize_library,
    _plan_organize,
    _redownload_missing,
    _rescan_library,
    _resolve_song_audio_path,
    _restore_trash_item,
    _song_cover_response,
    _song_stream_response,
    _song_view,
    _upgrade_all,
)
from keo.web.routes_queue import (
    _activity_events,
    _dismiss_review_item,
    _follow_artist,
    _pick_review_candidate,
    _review_candidates,
    _submit_review_download,
    _watch_playlist,
)
from keo.web.routes_settings import (
    COOKIE_LIMIT,
    _apply_setting,
    _check_cookie,
    _check_updates,
    _context,
    _run_backup,
    _run_scheduled_task,
    _save_cookie_bytes,
    _save_integrations_setting,
    format_tasks_payload,
    start_task_async,
)

router = APIRouter()
API = {"dependencies": [Depends(require_api)]}
_YTM_AUTH_MAX_BYTES = 1_048_576
_LOGIN_WINDOW_SECONDS = 60.0
_LOGIN_MAX_FAILURES = 10
_LOGIN_MAX_IP_FAILURES = 30
_LOGIN_MAX_KEYS = 2048


def _login_failures(request: Request) -> OrderedDict[tuple[str, str], list[float]]:
    store = getattr(request.app.state, "login_failures", None)
    if store is None:
        store = OrderedDict()
        request.app.state.login_failures = store
    return store


def _recent_failures(
    store: OrderedDict[tuple[str, str], list[float]],
    key: tuple[str, str],
    now: float,
) -> list[float]:
    return [ts for ts in store.get(key, ()) if now - ts < _LOGIN_WINDOW_SECONDS]


def _record_failure(
    store: OrderedDict[tuple[str, str], list[float]],
    key: tuple[str, str],
    timestamps: list[float],
    now: float,
) -> None:
    timestamps.append(now)
    store[key] = timestamps
    store.move_to_end(key)
    while len(store) > _LOGIN_MAX_KEYS:
        store.popitem(last=False)


def _trusted_proxies() -> set[str]:
    raw = os.environ.get("KEO_TRUSTED_PROXIES", "127.0.0.1,::1")
    return {item.strip() for item in raw.split(",") if item.strip()}


def _is_https(request: Request) -> bool:
    if request.url.scheme == "https":
        return True
    trusted = _trusted_proxies()
    client_host = request.client.host if request.client else ""
    if client_host == "testclient" or "*" in trusted or client_host in trusted:
        proto = request.headers.get("x-forwarded-proto", "").split(",", 1)[0].strip().lower()
        return proto == "https"
    return False


class LoginRequest(BaseModel):
    username: str = "admin"
    password: str = ""
    token: str = ""
    remember: bool = True


class CredentialsRequest(BaseModel):
    username: str
    password: str
    password_confirmation: str


class UpdateCredentialsRequest(CredentialsRequest):
    current_password: str = ""


class SetupRequest(CredentialsRequest):
    remember: bool = True


class BulkLibraryRequest(BaseModel):
    action: str
    items: list[str] = Field(default_factory=list)


class TrashItemRequest(BaseModel):
    name: str


class WatchPlaylistRequest(BaseModel):
    playlist_id: str
    auto_queue: bool = False


class FollowArtistRequest(BaseModel):
    artist: str
    auto_queue: bool = False


class LinkSongRequest(BaseModel):
    video_id: str
    artist: str
    title: str


class ReviewPickRequest(BaseModel):
    chosen_video_id: str
    artist: str
    title: str


class BulkReviewDownloadRequest(BaseModel):
    video_ids: list[str] = Field(default_factory=list)
    youtube_only: bool = False


class BulkReviewDismissRequest(BaseModel):
    video_ids: list[str] = Field(default_factory=list)
    permanent: bool = False


class LyricsUpdateRequest(BaseModel):
    text: str = ""


def _json_safe(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if is_dataclass(value) and not isinstance(value, type):
        return _json_safe(asdict(value))
    if isinstance(value, dict):
        return {k: _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    return value


def _set_session_cookie(
    response: Response, request: Request, services, *, remember: bool = True
) -> None:
    ttl = COOKIE_MAX_AGE if remember else 86400
    raw_token = services.library.create_session(ttl)
    response.set_cookie(
        COOKIE_NAME,
        raw_token,
        max_age=COOKIE_MAX_AGE if remember else None,
        httponly=True,
        samesite="lax",
        secure=_is_https(request),
    )


def _validate_credentials(body: CredentialsRequest) -> tuple[str, str]:
    username = body.username.strip()
    if not username:
        raise HTTPException(status_code=400, detail="Username is required")
    if not body.password.strip():
        raise HTTPException(status_code=400, detail="Password is required")
    if body.password != body.password_confirmation:
        raise HTTPException(status_code=400, detail="Passwords do not match")
    return username, body.password


@router.get("/api/auth/status", tags=["Auth"])
def api_auth_status(request: Request):
    services = get_services(request)
    return {
        "needs_setup": services.library.needs_setup(),
        "ytm_configured": services.catalog.is_configured(),
    }


@router.post("/api/auth/setup", tags=["Auth"])
def api_setup(request: Request, body: SetupRequest, response: Response):
    services = get_services(request)
    if not services.library.needs_setup():
        raise HTTPException(status_code=409, detail="Setup is already complete")
    username, password = _validate_credentials(body)
    try:
        user = services.library.create_initial_user(username, password)
    except SetupAlreadyCompleteError as exc:
        raise HTTPException(status_code=409, detail="Setup is already complete") from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    _set_session_cookie(response, request, services, remember=body.remember)
    return {"ok": True, "username": user.username, "api_key": user.api_key}


@router.post("/api/auth/login", tags=["Auth"])
def api_login(request: Request, body: LoginRequest, response: Response):
    services = get_services(request)
    ensure_services_auth_user(services)
    client_ip = request.client.host if request.client else "unknown"
    fail_key = (client_ip, body.username.strip().lower())
    ip_key = (client_ip, "\x00ip")
    failures = _login_failures(request)
    now = time.monotonic()
    recent_user = _recent_failures(failures, fail_key, now)
    recent_ip = _recent_failures(failures, ip_key, now)
    if len(recent_user) >= _LOGIN_MAX_FAILURES or len(recent_ip) >= _LOGIN_MAX_IP_FAILURES:
        if recent_user:
            failures[fail_key] = recent_user
            failures.move_to_end(fail_key)
        if recent_ip:
            failures[ip_key] = recent_ip
            failures.move_to_end(ip_key)
        services.library.record_event(
            "Login",
            "rate_limited",
            f"{client_ip} ({body.username})",
            level="warn",
            component="auth",
        )
        raise HTTPException(
            status_code=429,
            detail="Too many failed login attempts. Try again in a minute.",
        )

    secret = body.password or body.token
    matched = services.library.verify_user(body.username, secret)
    if matched is None:
        _record_failure(failures, fail_key, recent_user, now)
        _record_failure(failures, ip_key, recent_ip, now)
        detail = (
            "Invalid token"
            if (body.token and not body.password)
            else "Invalid username or password"
        )
        raise HTTPException(status_code=401, detail=detail)
    failures.pop(fail_key, None)
    _set_session_cookie(response, request, services, remember=body.remember)
    return {"ok": True, "username": matched.username}


@router.post("/api/auth/logout", tags=["Auth"])
def api_logout(request: Request, response: Response):
    services = get_services(request)
    services.library.delete_session(request.cookies.get(COOKIE_NAME, ""))
    response.delete_cookie(COOKIE_NAME)
    return {"ok": True}


@router.post("/api/auth/credentials", **API, tags=["Auth"])
def api_update_credentials(request: Request, body: UpdateCredentialsRequest, response: Response):
    services = get_services(request)
    existing = services.library.get_auth_user()
    if existing is not None and existing.password_hash:
        if not body.current_password or services.library.verify_user(existing.username, body.current_password) is None:
            raise HTTPException(status_code=403, detail="Current password is incorrect")
    username, password = _validate_credentials(body)
    updated = services.library.update_credentials(username, password)
    _set_session_cookie(response, request, services, remember=True)
    return {"ok": True, "username": updated.username}


@router.post("/api/auth/api-key/reset", **API, tags=["Auth"])
def api_reset_api_key(request: Request):
    services = get_services(request)
    new_key = services.library.reset_api_key()
    services.library.record_event("API key", "reset")
    return {"api_key": new_key}


@router.get("/api/system/status", **API, tags=["System"])
def api_system_status(request: Request):
    services = get_services(request)
    checks = run_health_checks(services)
    return {
        "app": "Kéo",
        "version": _pkg_version("keo"),
        "library_count": len(_collect_rows(services)),
        "active_jobs": services.library.count_active_jobs(),
        "review_count": len(services.library.list_review()),
        "health": "warn" if any(lvl != "ok" for lvl, _ in checks) else "ok",
    }


def _dashboard_stats(services) -> dict:
    jobs = services.library.list_jobs()
    seen: set[str] = set()
    attention = []
    for job in jobs:
        if job.status not in {"queued", "running", "failed"}:
            continue
        href = (
            f"/library/video/{job.video_id}" if job.video_id
            else f"/library/spotify/{job.spotify_id}"
        )
        if href in seen:
            continue
        seen.add(href)
        attention.append({"href": href, "artist": job.artist, "title": job.title})
    all_rows = _collect_rows(services)
    library_size = _format_bytes(sum(r.size for r in all_rows if r.size))
    missing_count = sum(1 for r in all_rows if not r.path and r.label not in {"queued", "running"})
    return {
        "review_count": len(services.library.list_review()),
        "library_count": len(all_rows),
        "library_size": library_size,
        "missing_count": missing_count,
        "active_count": sum(job.status in {"queued", "running"} for job in jobs),
        "failed_count": sum(job.status == "failed" for job in jobs),
        "attention": attention,
        "charts": {
            "downloads_daily": services.library.daily_download_stats(days=30),
            "formats": [
                {
                    **item,
                    "size_human": _format_bytes(int(item["bytes"])),
                }
                for item in services.library.format_breakdown()
            ],
        },
    }


@router.get("/api/nav-counts", **API, tags=["System"])
def api_nav_counts(request: Request):
    return _sidebar_status(request)


def _sse_snapshot(request: Request) -> dict[str, Any]:
    services = get_services(request)
    latest = services.library.list_jobs(limit=1)
    latest_sig = f"{latest[0].id}:{latest[0].status}:{latest[0].updated_at}" if latest else ""
    return {
        **_sidebar_status(request),
        "latest_job_sig": latest_sig,
    }


@router.get("/api/events", **API, tags=["System"])
async def api_events(request: Request, once: bool = False):
    async def event_stream():
        last_payload = ""
        idle_ticks = 0
        while True:
            if await request.is_disconnected():
                break
            snap = _sse_snapshot(request)
            payload = json.dumps(snap, separators=(",", ":"))
            if payload != last_payload:
                last_payload = payload
                idle_ticks = 0
                yield f"event: state\ndata: {payload}\n\n"
            else:
                idle_ticks += 1
                if idle_ticks >= 10:
                    idle_ticks = 0
                    yield ": keepalive\n\n"
            if once:
                break
            await asyncio.sleep(2.0)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/api/dashboard", **API, tags=["System"])
def api_dashboard(request: Request):
    services = get_services(request)
    stats = _dashboard_stats(services)
    ctx = _context(request)
    sidebar = _sidebar_status(request)
    return {
        **stats,
        "version": _pkg_version("keo"),
        "auth_error": ctx["auth_error"],
        "gaps": list(ctx["gaps"]),
        "warnings": ctx["warnings"],
        "nav_review_count": sidebar["nav_review_count"],
        "nav_active_jobs_count": sidebar["nav_active_jobs_count"],
        "nav_settings_warn": sidebar["nav_settings_warn"],
    }


@router.get("/api/library", **API, tags=["Library"])
def api_library(
    request: Request,
    filter: str = "all",
    q: str = "",
    sort: str = "artist",
    order: str = "",
    artist: str = "",
    view: str = "all",
    limit: int = 0,
    offset: int = 0,
):
    data = _library_page_data(
        get_services(request),
        filter=filter,
        q=q,
        sort=sort,
        order=order,
        artist=artist,
        view=view,
        limit=limit,
        offset=offset,
    )
    data["rows"] = [vars(r) for r in data["rows"]]
    data["non_album_rows"] = [vars(r) for r in data["non_album_rows"]]
    data["albums"] = [
        {**a, "tracks": [vars(t) for t in a["tracks"]]}
        for a in data["albums"]
    ]
    return data


@router.get("/api/library/organize/preview", **API, tags=["Library"])
def api_library_organize_preview(request: Request):
    services = get_services(request)
    return {
        "template": services.spotdl.settings.output_template,
        "moves": _plan_organize(services),
    }


@router.post("/api/library/rescan", **API, tags=["Library"])
def api_library_rescan(request: Request):
    total_count = _rescan_library(get_services(request))
    return {"ok": True, "total_count": total_count}


@router.post("/api/library/organize", **API, tags=["Library"])
def api_library_organize(request: Request):
    moved = _organize_library(get_services(request))
    return {"ok": True, "moved": moved}


@router.post("/api/library/redownload-missing", **API, tags=["Library"])
def api_library_redownload_missing(request: Request):
    queued_count = _redownload_missing(get_services(request))
    return {"ok": True, "queued": queued_count}


@router.post("/api/library/upgrade-all", **API, tags=["Library"])
def api_library_upgrade_all(request: Request):
    queued_count = _upgrade_all(get_services(request))
    return {"ok": True, "queued": queued_count}


@router.post("/api/library/song/{ident}/link", **API, tags=["Library"])
def api_library_link_song(request: Request, ident: str, body: LinkSongRequest):
    linked = _link_song_item(
        get_services(request), ident, body.video_id, body.artist, body.title
    )
    return {"ok": True, "video_id": linked.video_id}


@router.post("/api/library/bulk", **API, tags=["Library"])
def api_library_bulk(request: Request, body: BulkLibraryRequest):
    _bulk_library_items(get_services(request), body.action, body.items)
    return {"ok": True, "action": body.action}


@router.get("/api/library/trash", **API, tags=["Library"])
def api_library_trash(request: Request):
    services = get_services(request)
    items = list_recycle(services.music_dir) if services.music_dir is not None else []
    return {
        "recycle_days": services.recycle_days,
        "items": [
            {
                "name": i.name,
                "size": i.size,
                "size_label": _format_bytes(i.size),
                "deleted_at": i.deleted_at,
            }
            for i in items
        ],
    }


@router.post("/api/library/trash/restore", **API, tags=["Library"])
def api_library_trash_restore(request: Request, body: TrashItemRequest):
    _restore_trash_item(get_services(request), body.name)
    return {"ok": True}


@router.delete("/api/library/trash", **API, tags=["Library"])
def api_library_trash_empty(request: Request):
    _empty_trash(get_services(request))
    return {"ok": True}


@router.delete("/api/library/trash/{name:path}", **API, tags=["Library"])
def api_library_trash_delete(request: Request, name: str):
    _delete_trash_item(get_services(request), name)
    return {"ok": True}


@router.get("/api/library/{kind}/{ident}/cover", **API, tags=["Library"])
def api_library_cover(request: Request, kind: str, ident: str):
    return _song_cover_response(get_services(request), kind, ident, request=request)


@router.get("/api/library/duplicates", **API, tags=["Library"])
def api_library_duplicates(request: Request):
    groups = _find_duplicates(get_services(request))
    return {
        "groups": groups,
        "group_count": len(groups),
        "extra_count": sum(g["count"] - 1 for g in groups),
    }


@router.get("/api/library/{kind}/{ident}/stream", **API, tags=["Library"])
def api_library_stream(request: Request, kind: str, ident: str):
    return _song_stream_response(get_services(request), kind, ident)


@router.get("/api/library/{kind}/{ident}", **API, tags=["Library"])
def api_library_detail(request: Request, kind: str, ident: str, q: str = ""):
    services = get_services(request)
    row, job_lines = _song_view(services, kind, ident)
    candidates = []
    if q.strip():
        try:
            candidates = [song_json(c) for c in services.catalog.search(q.strip())[:5]]
        except CatalogError:
            candidates = []
    lyrics_text = ""
    lyrics_source = ""
    if row.path:
        audio_path = Path(row.path)
        if audio_path.is_file():
            lyrics_text, lyrics_source = read_lyrics(audio_path)
    return {
        "song": vars(row),
        "jobs": [vars(j) for j in job_lines],
        "candidates": candidates,
        "lyrics": lyrics_text,
        "lyrics_source": lyrics_source,
    }


@router.post("/api/library/{kind}/{ident}/lyrics", **API, tags=["Library"])
def api_library_save_lyrics(
    request: Request, kind: str, ident: str, body: LyricsUpdateRequest
):
    services = get_services(request)
    _song, path = _resolve_song_audio_path(services, kind, ident)
    if path is None:
        raise HTTPException(status_code=400, detail="Audio file is not on disk")
    saved_text, source = save_lyrics(path, body.text)
    refresh_song_cache(services.library, kind, ident, path)
    if services.media_refresh_url:
        services.run_later(lambda: trigger_media_refresh(services.media_refresh_url))
    return {"ok": True, "lyrics": saved_text, "lyrics_source": source}


@router.post("/api/library/{kind}/{ident}/lyrics/fetch", **API, tags=["Library"])
def api_library_fetch_lyrics(request: Request, kind: str, ident: str):
    services = get_services(request)
    song, path = _resolve_song_audio_path(services, kind, ident)
    if path is None:
        raise HTTPException(status_code=400, detail="Audio file is not on disk")
    if song is not None:
        artist, title, album = song.artist, song.title, song.album or ""
    else:
        row, _ = _song_view(services, kind, ident)
        artist, title, album = row.artist, row.title, getattr(row, "album", "") or ""
    synced, plain = fetch_lrclib_lyrics(
        artist,
        title,
        album=album,
        duration=read_audio_duration(path),
    )
    if not synced and not plain:
        return {"found": False, "lyrics": "", "lyrics_source": ""}
    saved_text, source = save_lyrics(path, synced or plain or "", plain_override=plain)
    refresh_song_cache(services.library, kind, ident, path)
    if services.media_refresh_url:
        services.run_later(lambda: trigger_media_refresh(services.media_refresh_url))
    return {"found": True, "lyrics": saved_text, "lyrics_source": source}


@router.delete("/api/library/{kind}/{ident}", **API, tags=["Library"])
def api_library_delete(request: Request, kind: str, ident: str, scope: str = "file"):
    if scope not in ("", "file", "library"):
        raise HTTPException(status_code=400, detail="Invalid scope")
    _delete_song_item(get_services(request), kind, ident, scope=scope)
    return {"ok": True, "deleted": ident, "scope": scope or "file"}


@router.get("/api/review/full", **API, tags=["Queue"])
def api_review_full(request: Request):
    services = get_services(request)
    lib = services.library
    last_pull = lib.last_pull()
    active_jobs = {
        j.video_id: j.status
        for j in lib.list_jobs()
        if j.status in ("queued", "running")
    }
    return {
        "review": [asdict(r) for r in lib.list_review()],
        "watched_playlists": [asdict(p) for p in lib.list_watched_playlists()],
        "followed_artists": [asdict(a) for a in lib.list_followed_artists()],
        "history_progress": services.history_progress.snapshot(),
        "active_jobs": active_jobs,
        "last_pull": asdict(last_pull) if last_pull else None,
    }


@router.get("/api/review/{video_id}/candidates", **API, tags=["Queue"])
def api_review_candidates(request: Request, video_id: str, q: str = ""):
    row, query, candidates, error = _review_candidates(get_services(request), video_id, q=q)
    return {
        "item": asdict(row),
        "query": query,
        "candidates": [
            {**song_json(c), "edition_flags": list(edition_flags(c.title))}
            for c in candidates
        ],
        "error": error,
    }


@router.post("/api/review/{video_id}/pick", **API, tags=["Queue"])
def api_review_pick(request: Request, video_id: str, body: ReviewPickRequest):
    return _pick_review_candidate(
        get_services(request), video_id, body.chosen_video_id, body.artist, body.title
    )


@router.get("/api/review/dismissed", **API, tags=["Review & Discovery"])
def api_review_dismissed(request: Request):
    return [asdict(item) for item in get_services(request).library.list_dismissed()]


@router.delete("/api/review/dismissed/{video_id}", **API, tags=["Review & Discovery"])
def api_review_undismiss(request: Request, video_id: str):
    get_services(request).library.undismiss(video_id)
    return {"ok": True}


@router.post("/api/review/bulk-download", **API, tags=["Queue"])
def api_review_bulk_download(request: Request, body: BulkReviewDownloadRequest):
    from keo.web.deps import require_download

    services = get_services(request)
    require_download(services)
    queued_count = 0
    skipped_count = 0
    for vid in body.video_ids:
        row = services.library.get_review(vid)
        if row is None:
            skipped_count += 1
            continue
        job = _submit_review_download(services, row, youtube_only=body.youtube_only)
        if job is not None:
            queued_count += 1
        else:
            skipped_count += 1
    return {"ok": True, "queued": queued_count, "skipped": skipped_count}


@router.post("/api/review/bulk-dismiss", **API, tags=["Queue"])
def api_review_bulk_dismiss(request: Request, body: BulkReviewDismissRequest):
    services = get_services(request)
    count = 0
    for vid in body.video_ids:
        if services.library.get_review(vid) is None:
            continue
        _dismiss_review_item(services, vid, permanent=body.permanent)
        count += 1
    return {"ok": True, "dismissed": count}


@router.get("/api/activity", **API, tags=["Queue"])
def api_activity(request: Request):
    services = get_services(request)
    return {
        "jobs": [asdict(job) for job in services.library.list_jobs()],
        "history": _activity_events(services),
        "paused": services.worker.is_paused(),
        "backoff": services.worker.backoff_status(),
    }


@router.post("/api/review/playlists", **API, tags=["Review & Discovery"])
def api_review_watch_playlist(request: Request, body: WatchPlaylistRequest):
    pid, title = _watch_playlist(
        get_services(request), body.playlist_id, auto_queue=body.auto_queue
    )
    return {"ok": True, "playlist_id": pid, "title": title}


@router.post("/api/review/playlists/sync", **API, tags=["Review & Discovery"])
def api_review_sync_playlists(request: Request):
    services = get_services(request)
    added = sync_watched_playlists(
        catalog=services.catalog,
        library=services.library,
        worker=services.worker,
        limit=services.playlist_sync_limit,
    )
    return {"ok": True, "added": added}


@router.delete("/api/review/playlists/{playlist_id}", **API, tags=["Review & Discovery"])
def api_review_unwatch_playlist(request: Request, playlist_id: str):
    get_services(request).library.unwatch_playlist(playlist_id)
    return {"ok": True}


@router.post("/api/review/artists", **API, tags=["Review & Discovery"])
def api_review_follow_artist(request: Request, body: FollowArtistRequest):
    cid, name, warning = _follow_artist(
        get_services(request), body.artist, auto_queue=body.auto_queue
    )
    return {"ok": True, "channel_id": cid, "name": name, "warning": warning}


@router.post("/api/review/artists/sync", **API, tags=["Review & Discovery"])
def api_review_sync_artists(request: Request):
    services = get_services(request)
    added = sync_followed_artists(
        catalog=services.catalog, library=services.library, worker=services.worker
    )
    return {"ok": True, "added": added}


@router.delete("/api/review/artists/{channel_id}", **API, tags=["Review & Discovery"])
def api_review_unfollow_artist(request: Request, channel_id: str):
    get_services(request).library.unfollow_artist(channel_id)
    return {"ok": True}


@router.get("/api/settings", **API, tags=["Settings"])
def api_settings(request: Request):
    services = get_services(request)
    user = ensure_services_auth_user(services)
    ctx = _json_safe(_context(request))
    ctx["recycle_days"] = services.recycle_days
    ctx["config_writable"] = services.config_path is not None
    ctx["username"] = user.username
    ctx["api_key"] = user.api_key
    return ctx


async def _parse_ytm_auth_json(request: Request, services) -> str:
    content_type = request.headers.get("content-type", "").lower()
    headers_raw = ""
    auth_file: Any = None
    cookie_file: Any = None
    use_saved_cookie = False
    authuser = "0"

    if "application/json" in content_type:
        try:
            payload = await request.json()
        except Exception as exc:
            raise HTTPException(status_code=400, detail="Invalid JSON body") from exc
        if not isinstance(payload, dict):
            raise HTTPException(status_code=400, detail="JSON body must be an object")
        raw_val = payload.get("headers_raw")
        if raw_val is not None and not isinstance(raw_val, str):
            raise HTTPException(status_code=400, detail="headers_raw must be a string")
        headers_raw = raw_val or ""
        use_saved_cookie = bool(payload.get("use_saved_cookie"))
        if payload.get("authuser") is not None:
            authuser = str(payload.get("authuser"))
    elif "multipart/form-data" in content_type or "application/x-www-form-urlencoded" in content_type:
        form = await request.form()
        raw_val = form.get("headers_raw")
        headers_raw = raw_val if isinstance(raw_val, str) else ""
        file_val = form.get("auth_file")
        auth_file = file_val if hasattr(file_val, "read") else None
        cookie_val = form.get("cookie_file")
        cookie_file = cookie_val if hasattr(cookie_val, "read") else None
        saved_val = form.get("use_saved_cookie")
        use_saved_cookie = isinstance(saved_val, str) and saved_val.strip().lower() in ("true", "1", "yes")
        authuser_val = form.get("authuser")
        if isinstance(authuser_val, str) and authuser_val.strip():
            authuser = authuser_val
    else:
        raise HTTPException(status_code=400, detail="Provide headers_raw, auth_file, or cookie_file")

    if headers_raw.strip():
        try:
            return ytmusicapi.setup(headers_raw=headers_raw)
        except (YTMusicError, ValueError) as exc:
            raise HTTPException(status_code=400, detail=f"Invalid YouTube Music headers: {exc}") from exc

    if cookie_file is not None:
        raw = await cookie_file.read(COOKIE_LIMIT + 1)
        if len(raw) > COOKIE_LIMIT:
            raise HTTPException(status_code=400, detail="Cookie file is too large")
        if not raw.strip():
            raise HTTPException(status_code=400, detail="Cookie file is empty")
        try:
            return browser_json_from_cookies_txt(raw.decode("utf-8"), authuser=authuser)
        except (UnicodeDecodeError, ValueError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    if use_saved_cookie:
        saved_path: Path | None = None
        if services.spotdl.settings.cookie_file:
            candidate = Path(services.spotdl.settings.cookie_file)
            if candidate.is_file():
                saved_path = candidate
        if saved_path is None and services.data_dir is not None:
            candidate = services.data_dir / "cookies.txt"
            if candidate.is_file():
                saved_path = candidate
        if saved_path is None:
            raise HTTPException(status_code=400, detail="No saved cookies.txt file found.")
        try:
            return browser_json_from_cookies_txt(saved_path.read_text(encoding="utf-8"), authuser=authuser)
        except (OSError, UnicodeDecodeError, ValueError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    if auth_file is not None:
        raw = await auth_file.read(_YTM_AUTH_MAX_BYTES + 1)
        if len(raw) > _YTM_AUTH_MAX_BYTES:
            raise HTTPException(status_code=400, detail="Auth file is too large")
        if not raw.strip():
            raise HTTPException(status_code=400, detail="Auth file is empty")
        try:
            parsed = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise HTTPException(status_code=400, detail=f"Invalid JSON auth file: {exc}") from exc
        if not isinstance(parsed, dict) or not parsed:
            raise HTTPException(status_code=400, detail="Auth file must be a non-empty JSON object")
        return json.dumps(parsed, indent=2)

    raise HTTPException(status_code=400, detail="Provide headers_raw, auth_file, or cookie_file")


def _apply_ytm_auth_json(services, auth_json: str) -> None:
    if services.data_dir is None:
        raise HTTPException(status_code=400, detail="Kéo has no data directory.")
    parsed = json.loads(auth_json)
    if "refresh_token" in parsed and not (services.ytm_client_id and services.ytm_client_secret):
        raise HTTPException(
            status_code=400,
            detail="OAuth auth requires KEO_YTM_CLIENT_ID and KEO_YTM_CLIENT_SECRET.",
        )
    dest = services.data_dir / "browser.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            dir=dest.parent,
            prefix=".browser-",
            suffix=".tmp",
            delete=False,
        ) as tmp_file:
            tmp_file.write(auth_json)
            tmp_path = Path(tmp_file.name)
        ytm = open_ytmusic(tmp_path, services.ytm_client_id, services.ytm_client_secret)
        os.replace(tmp_path, dest)
        tmp_path = None
        if "refresh_token" in parsed:
            ytm = open_ytmusic(dest, services.ytm_client_id, services.ytm_client_secret)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Invalid YouTube Music auth: {exc}") from exc
    finally:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)
    services.catalog.use(ytm)
    services.ytm_auth = dest


@router.post("/api/settings/ytm", **API, tags=["Settings"])
async def api_settings_ytm(request: Request):
    services = get_services(request)
    if services.data_dir is None:
        raise HTTPException(status_code=400, detail="Kéo has no data directory.")
    auth_json = await _parse_ytm_auth_json(request, services)
    _apply_ytm_auth_json(services, auth_json)
    return {"ok": True, "ytm_configured": True}


@router.post("/api/settings/tasks/{name}/run", **API, tags=["Settings & Tasks"])
def api_run_task(request: Request, name: str):
    _run_scheduled_task(get_services(request), name)
    return {"ok": True, "task": name}


class SettingChoiceRequest(BaseModel):
    name: str
    value: str


class IntegrationsRequest(BaseModel):
    notify_url: str = ""
    media_refresh_url: str = ""


@router.post("/api/settings", **API, tags=["Settings"])
def api_save_setting(request: Request, body: SettingChoiceRequest):
    services = get_services(request)
    _apply_setting(services, body.name, body.value)
    return {"ok": True, "name": body.name, "value": body.value}


@router.post("/api/settings/cookie", **API, tags=["Settings"])
async def api_upload_cookie(request: Request, cookie: UploadFile):
    services = get_services(request)
    raw = await cookie.read(COOKIE_LIMIT + 1)
    path = _save_cookie_bytes(services, raw)
    ytm_connected = False
    try:
        auth_json = browser_json_from_cookies_txt(raw.decode("utf-8"))
        _apply_ytm_auth_json(services, auth_json)
        ytm_connected = True
    except Exception:
        pass
    return {"ok": True, "cookie_file": path, "ytm_connected": ytm_connected}


@router.post("/api/settings/cookie/check", **API, tags=["Settings"])
def api_check_cookie(request: Request):
    services = get_services(request)
    return {"ok": True, "cookie_line": _check_cookie(services)}


@router.post("/api/settings/integrations", **API, tags=["Settings"])
def api_save_integrations(request: Request, body: IntegrationsRequest):
    services = get_services(request)
    notify, refresh = _save_integrations_setting(services, body.notify_url, body.media_refresh_url)
    return {"ok": True, "notify_url": notify, "media_refresh_url": refresh}


@router.post("/api/settings/backup", **API, tags=["Settings"])
def api_run_backup(request: Request):
    services = get_services(request)
    return {"ok": True, "last_backup": _run_backup(services)}


@router.post("/api/settings/check-updates", **API, tags=["Settings"])
def api_check_updates(request: Request):
    services = get_services(request)
    updates = _check_updates(services)
    return {
        "ok": True,
        "updates": [
            {
                "package": pkg,
                "installed": cur,
                "latest": latest,
                "update_available": outdated,
            }
            for pkg, (cur, latest, outdated) in updates.items()
        ],
    }


@router.get("/api/system/diagnostics", **API, tags=["System"])
def api_system_diagnostics(request: Request):
    services = get_services(request)
    return {
        "health_issues": run_health_checks_structured(services),
        "health_checks": run_health_checks(services),
        "disk_space": disk_space_info(services),
        "about": about_info(services),
    }


@router.post("/api/system/check-updates", **API, tags=["System"])
def api_system_check_updates(request: Request):
    services = get_services(request)
    updates = _check_updates(services)
    app_update = check_app_update()
    services.app_update = app_update
    installed, latest, outdated, release_url = app_update
    return {
        "ok": True,
        "app_update": {
            "installed": installed,
            "latest": latest,
            "update_available": outdated,
            "release_url": release_url,
        },
        "updates": [
            {
                "package": pkg,
                "installed": cur,
                "latest": lat,
                "update_available": out,
            }
            for pkg, (cur, lat, out) in updates.items()
        ],
        "about": about_info(services),
    }


@router.get("/api/system/tasks", **API, tags=["System"])
def api_system_tasks(request: Request):
    return {"tasks": format_tasks_payload(get_services(request))}


@router.post("/api/system/tasks/{name}/run", **API, tags=["System"])
def api_system_run_task(request: Request, name: str):
    already_running = start_task_async(get_services(request), name)
    return {"ok": True, "task": name, "running": True, "already_running": already_running}


@router.get("/api/system/backups", **API, tags=["System"])
def api_system_backups(request: Request):
    services = get_services(request)
    if services.data_dir is None:
        return {"backups": [], "last_backup": None}
    last = last_backup_date(services.data_dir)
    return {
        "backups": list_backups(services.data_dir),
        "last_backup": last.isoformat() if last else None,
    }


@router.post("/api/system/backups", **API, tags=["System"])
def api_system_create_backup(request: Request):
    services = get_services(request)
    if services.data_dir is None:
        raise HTTPException(status_code=400, detail="Kéo has no data directory.")
    started = time.monotonic()
    dest = backup_zip(services.data_dir, services.config_path, trigger="manual")
    duration_ms = int((time.monotonic() - started) * 1000)
    services.library.record_task_run(
        "backup", 168, duration_ms=duration_ms, summary=f"Saved {dest.name}"
    )
    last = last_backup_date(services.data_dir)
    return {
        "ok": True,
        "backup": dest.name,
        "backups": list_backups(services.data_dir),
        "last_backup": last.isoformat() if last else None,
    }


@router.get("/api/system/backups/{name}/download", **API, tags=["System"])
def api_system_download_backup(request: Request, name: str):
    services = get_services(request)
    if services.data_dir is None:
        raise HTTPException(status_code=404, detail="Backup not found")
    try:
        target = resolve_backup_entry(services.data_dir, name)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    if target.is_file():
        return FileResponse(target, media_type="application/zip", filename=target.name)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for child in target.rglob("*"):
            if child.is_file():
                zf.write(child, arcname=str(child.relative_to(target)))
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="keo_backup_{target.name}.zip"'},
    )


@router.delete("/api/system/backups/{name}", **API, tags=["System"])
def api_system_delete_backup(request: Request, name: str):
    services = get_services(request)
    if services.data_dir is None:
        raise HTTPException(status_code=404, detail="Backup not found")
    try:
        delete_backup(services.data_dir, name)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"ok": True}


@router.get("/api/system/events", **API, tags=["System"])
def api_system_events(
    request: Request,
    level: str = "all",
    component: str = "all",
    page: int = 1,
    page_size: int = 50,
):
    services = get_services(request)
    safe_page = max(1, page)
    safe_size = max(10, min(200, page_size))
    offset = (safe_page - 1) * safe_size
    rows, total = services.library.query_events(
        level=level.strip().lower() or "all",
        component=component.strip().lower() or "all",
        limit=safe_size,
        offset=offset,
    )
    return {
        "items": [
            {
                "id": row.id,
                "time": row.created_at,
                "song": row.song,
                "kind": row.kind,
                "detail": row.detail,
                "level": row.level,
                "component": row.component,
            }
            for row in rows
        ],
        "total": total,
        "page": safe_page,
        "page_size": safe_size,
    }


@router.delete("/api/system/events", **API, tags=["System"])
def api_system_clear_events(request: Request):
    cleared = get_services(request).library.clear_events()
    return {"ok": True, "cleared": cleared}


@router.get("/api/system/logs", **API, tags=["System"])
def api_system_logs(request: Request):
    services = get_services(request)
    log_dir = str(services.data_dir / "logs") if services.data_dir is not None else ""
    files = list_log_files(services.data_dir) if services.data_dir is not None else []
    return {
        "log_dir": log_dir,
        "level": logging.getLevelName(logging.getLogger().getEffectiveLevel()),
        "files": files,
    }


@router.get("/api/system/logs/{name}/download", **API, tags=["System"])
def api_system_download_log(request: Request, name: str):
    services = get_services(request)
    if services.data_dir is None:
        raise HTTPException(status_code=404, detail="Log file not found")
    try:
        target = resolve_log_file(services.data_dir, name)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return FileResponse(target, media_type="text/plain", filename=target.name)


@router.delete("/api/system/logs", **API, tags=["System"])
def api_system_clear_logs(request: Request):
    services = get_services(request)
    if services.data_dir is None:
        return {"ok": True, "cleared": 0}
    cleared = clear_log_files(services.data_dir)
    return {"ok": True, "cleared": cleared}
