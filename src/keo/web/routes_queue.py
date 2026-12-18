"""Start downloads, work the review list, and watch jobs."""

from __future__ import annotations

import logging
from dataclasses import asdict
from datetime import datetime, timezone
from typing import Annotated
from urllib.parse import parse_qs, urlparse
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from pydantic import BaseModel, Field

from keo.catalog import CatalogError
from keo.deezer import synthetic_dz_id
from keo.history import run_pull, sync_followed_artists, sync_watched_playlists
from keo.library import Job
from keo.match import clean_title
from keo.web.deps import get_services, require_api, require_download, require_page

log = logging.getLogger(__name__)
router = APIRouter(tags=["Queue"])
PAGE = {"dependencies": [Depends(require_page)]}
API = {"dependencies": [Depends(require_api)]}


class DownloadRequest(BaseModel):
    video_id: str | None = None
    spotify_id: str | None = None
    title: str
    artists: list[str]
    recording_id: str | None = None
    allow_missing: bool = False


class BatchDownloadRequest(BaseModel):
    items: list[DownloadRequest] = Field(default_factory=list, max_length=200)


def format_job_time(updated_at: str, zone: str) -> str:
    instant = datetime.fromisoformat(updated_at)
    if instant.tzinfo is None:
        instant = instant.replace(tzinfo=timezone.utc)
    return instant.astimezone(ZoneInfo(zone)).strftime("%Y-%m-%d, %H:%M")


def _detail(job: Job) -> str:
    if job.format is None:
        return ""
    premium = "Premium" if job.premium else "Standard"
    return f" · {job.format.upper()} · {premium}"


def queued(job: Job | None) -> dict:
    return {"owned": job is None, "job": asdict(job) if job else None}


def _submit_download_item(services, body: DownloadRequest) -> Job | None:
    artist = ", ".join(a for a in body.artists if a)
    video_id = (body.video_id or "").strip() or synthetic_dz_id(artist, body.title, body.recording_id)
    return services.worker.submit(
        video_id,
        artist,
        body.title,
        spotify_id=body.spotify_id or None,
        allow_missing=body.allow_missing,
    )


@router.post("/api/downloads", **API)
def api_download(request: Request, body: DownloadRequest):
    services = get_services(request)
    require_download(services)
    return queued(_submit_download_item(services, body))


@router.post("/api/downloads/batch", **API)
def api_download_batch(request: Request, body: BatchDownloadRequest):
    services = get_services(request)
    require_download(services)
    jobs: list[dict] = []
    owned = 0
    for item in body.items:
        job = _submit_download_item(services, item)
        if job is None:
            owned += 1
        else:
            jobs.append(asdict(job))
    return {"queued": len(jobs), "owned": owned, "jobs": jobs}


def _review_candidates(services, video_id: str, q: str = "") -> tuple:
    row = services.library.get_review(video_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Unknown review song")
    clean = clean_title(row.heard_title, row.heard_artist) or row.heard_title
    query = q.strip() or f"{row.heard_artist} {clean}".strip()
    candidates = []
    error = ""
    if query:
        try:
            candidates = services.catalog.search(query)[:5]
        except CatalogError as exc:
            error = str(exc)
    return row, query, candidates, error


def _pick_review_candidate(
    services,
    video_id: str,
    chosen_video_id: str,
    artist: str,
    title: str,
) -> dict:
    require_download(services)
    chosen = chosen_video_id.strip()
    job = services.worker.submit(
        chosen, artist.strip(), title.strip(), source="review", allow_missing=True
    )
    services.library.dismiss(video_id, permanent=(chosen != video_id))
    return queued(job)


def _submit_review_download(services, row, *, youtube_only: bool = False) -> Job | None:
    """Queue a review row (including bookmarked/missing tracks) or clear it if already on disk."""
    job = services.worker.submit(
        row.video_id,
        row.heard_artist,
        row.heard_title,
        source="youtube" if youtube_only else "review",
        spotify_url=None if youtube_only else row.spotify_url,
        spotify_id=None if youtube_only else row.spotify_id,
        allow_missing=True,
    )
    if job is None:
        services.library.dismiss(row.video_id)
    return job


def _extract_playlist_id(raw: str) -> str:
    value = raw.strip()
    if "://" in value or "list=" in value:
        query = parse_qs(urlparse(value).query)
        if query.get("list"):
            return query["list"][0].strip()
    return value


def _watch_playlist(services, playlist_id: str, auto_queue: bool = False) -> tuple[str, str]:
    pid = _extract_playlist_id(playlist_id)
    if not pid:
        raise HTTPException(status_code=400, detail="Playlist ID is required")
    title = "Liked Music" if pid in {"LM", "liked"} else pid
    try:
        fetched_title, _ = services.catalog.playlist(pid)
        if fetched_title:
            title = fetched_title
    except CatalogError:
        pass
    services.library.watch_playlist(pid, title, auto_queue=auto_queue)
    return pid, title


def _extract_channel_id(raw: str) -> str | None:
    value = raw.strip()
    if "/channel/" in value:
        part = value.split("/channel/", 1)[1].split("/", 1)[0].split("?", 1)[0].strip()
        if part:
            return part
    if value.startswith("UC") and " " not in value and len(value) >= 16:
        return value
    return None


def _follow_artist(services, artist: str, *, auto_queue: bool = False) -> tuple[str, str, str | None]:
    query = artist.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Artist is required")
    cid = _extract_channel_id(query)
    name = query
    warning: str | None = None
    try:
        if cid is None:
            found = services.catalog.find_artist(query)
            if found is None:
                raise HTTPException(status_code=404, detail="Artist not found")
            cid, name = found
        else:
            fetched_name, _ = services.catalog.artist_releases(cid)
            if fetched_name:
                name = fetched_name
    except CatalogError as exc:
        if cid is None:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        warning = "Could not resolve artist name yet; will retry on next sync."
    services.library.follow_artist(cid, name, auto_queue=auto_queue)
    return cid, name, warning


def _dismiss_review_item(services, video_id: str, *, permanent: bool = False) -> None:
    row = services.library.get_review(video_id)
    artist = row.heard_artist if row else ""
    title = row.heard_title if row else ""
    label = f"{artist} - {title}".strip(" -") or video_id
    services.library.dismiss(video_id, permanent=permanent, artist=artist, title=title)
    services.library.record_event(label, "dismissed", "permanent" if permanent else "temporary")


def _activity_events(services) -> list[dict]:
    return [
        {
            "time": format_job_time(ev.created_at, services.timezone),
            "song": ev.song,
            "kind": ev.kind,
            "detail": ev.detail,
        }
        for ev in services.library.list_events()
    ]


@router.get("/api/review", **API)
def api_review(request: Request):
    return [asdict(row) for row in get_services(request).library.list_review()]


@router.post("/api/review/{video_id}/dismiss", **API)
def api_review_dismiss(request: Request, video_id: str, permanent: bool = False):
    _dismiss_review_item(get_services(request), video_id, permanent=permanent)
    return JSONResponse({"status": "dismissed"})


@router.post("/api/history/pull", **API)
def api_history_pull(request: Request):
    log.info("Manual history pull requested via API")
    services = get_services(request)
    if not services.history_progress.try_start_fetching():
        return JSONResponse({"status": "already_running"}, status_code=202)
    now = datetime.now(ZoneInfo(services.timezone))
    services.run_later(
        lambda: run_pull(
            catalog=services.catalog,
            library=services.library,
            worker=services.worker,
            spotdl=services.spotdl,
            cookies=services.cookies,
            now=now,
            progress=services.history_progress,
        )
    )
    return JSONResponse({"status": "checking"}, status_code=202)


@router.get("/api/history/status", **API)
def api_history_status(request: Request):
    return JSONResponse(get_services(request).history_progress.snapshot())


@router.post("/api/review/{video_id}/download", **API)
def api_review_download(request: Request, video_id: str):
    services = get_services(request)
    row = services.library.get_review(video_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Not on the review list")
    require_download(services)
    return queued(_submit_review_download(services, row, youtube_only=False))


@router.post("/api/review/{video_id}/download-youtube", **API)
def api_review_download_youtube(request: Request, video_id: str):
    services = get_services(request)
    row = services.library.get_review(video_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Not on the review list")
    require_download(services)
    return queued(_submit_review_download(services, row, youtube_only=True))



@router.get("/jobs", **PAGE)
def jobs_page(request: Request):
    return RedirectResponse("/library", status_code=303)


@router.get("/api/jobs", **API)
def api_jobs(request: Request):
    return [asdict(job) for job in get_services(request).library.list_jobs()]


@router.post("/api/jobs/{job_id}/retry", **API)
def api_retry(request: Request, job_id: int):
    services = get_services(request)
    if services.library.get_job(job_id) is None:
        raise HTTPException(status_code=404, detail="Unknown job")
    require_download(services)
    job = services.worker.retry(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Unknown job")
    return queued(job)


@router.post("/api/jobs/{job_id}/cancel", **API)
def api_cancel_job(request: Request, job_id: int):
    services = get_services(request)
    if not services.worker.cancel(job_id):
        raise HTTPException(status_code=404, detail="Job not active")
    return {"ok": True, "cancelled": job_id}


@router.post("/api/jobs/clear-failed", **API)
def api_clear_failed_jobs(request: Request):
    cleared = get_services(request).worker.clear_failed()
    return {"ok": True, "cleared": cleared}


@router.post("/api/worker/pause", **API)
def api_pause_worker(request: Request):
    get_services(request).worker.pause()
    return {"ok": True, "paused": True}


@router.post("/api/worker/resume", **API)
def api_resume_worker(request: Request):
    get_services(request).worker.resume()
    return {"ok": True, "paused": False}
