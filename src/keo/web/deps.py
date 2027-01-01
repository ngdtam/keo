"""Pieces every route uses: the services and the token checks."""

from __future__ import annotations

import threading
import time
import urllib.parse
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from fastapi import HTTPException

from keo.catalog import Catalog
from keo.config import DownloadConfig
from keo.cookies import CookieGate
from keo.deezer import Deezer, synthetic_dz_id
from keo.history import HistoryProgress
from keo.jobs import Worker
from keo.library import Library
from keo.match import (
    artist_matches_song,
    clean_title,
    fold_diacritics,
    normalize,
    title_variants,
    titles_subsequence_match,
)
from keo.records import SongRow
from keo.system import run_health_checks_structured
from keo.web.auth import (
    LoginRequired,
    get_services,
    is_authorized,
    require_api,
    require_page,
)

def _sidebar_status(request: Request) -> dict[str, Any]:
    services = getattr(getattr(request.app, "state", None), "services", None)
    if services is None:
        return {
            "nav_review_count": 0,
            "nav_active_jobs_count": 0,
            "nav_settings_warn": False,
            "nav_health_count": 0,
            "nav_health_level": "ok",
            "username": "",
        }
    review_count = services.library.count_review()
    active_jobs_count = services.library.count_active_jobs()
    backoff = services.worker.backoff_status()
    warn = bool(backoff.get("active")) or services.ytm_auth is None
    issues = run_health_checks_structured(services)
    health_level = (
        "error" if any(i["level"] == "error" for i in issues)
        else "warn" if issues
        else "ok"
    )
    auth_user = services.library.get_auth_user()
    return {
        "nav_review_count": review_count,
        "nav_active_jobs_count": active_jobs_count,
        "nav_settings_warn": warn,
        "nav_health_count": len(issues),
        "nav_health_level": health_level,
        "username": auth_user.username if auth_user else "admin",
    }


def _start_thread(fn: Callable[[], object]) -> None:
    threading.Thread(target=fn, daemon=True).start()


@dataclass
class ManagerServices:
    token: str
    catalog: Catalog
    library: Library
    worker: Worker
    spotdl: DownloadConfig | Any
    cookies: CookieGate
    run_later: Callable[[Callable[[], object]], None] = _start_thread
    config_path: Path | None = None
    ytm_auth: Path | None = None
    ytm_client_id: str = ""
    ytm_client_secret: str = ""
    timezone: str = "Asia/Ho_Chi_Minh"
    data_dir: Path | None = None
    music_dir: Path | None = None
    cover_cache_dir: Path | None = None
    mode: str = "all"
    recycle_days: int = 7
    notify_url: str = ""
    media_refresh_url: str = ""
    playlist_sync_limit: int = 200
    disable_query_apikey: bool = False
    charts_country: str = "VN"
    history_progress: HistoryProgress = field(default_factory=HistoryProgress)
    deezer: Deezer = field(default_factory=Deezer)
    started_at: float = field(default_factory=time.time)
    running_tasks: set[str] = field(default_factory=set)
    tasks_lock: threading.Lock = field(default_factory=threading.Lock)
    app_update: tuple[str, str | None, bool, str | None] | None = None
    player_store: Any = None
    auth_check: Callable[..., bool] = field(default=is_authorized, repr=False)


Services = ManagerServices


def require_download(services: ManagerServices) -> None:
    reason = services.cookies.allow(services.spotdl.settings)
    if reason is not None:
        raise HTTPException(status_code=409, detail=reason)


def song_json(song: SongRow) -> dict[str, Any]:
    data = asdict(song)
    data["artists"] = list(song.artists)
    return data


def _item_matches_song_artist(artist: str, album: str, title: str, song: Any) -> bool:
    return artist_matches_song(artist, album, title, song.artist, song.album_artist or "", song.title)


def annotate_songs(services: Services, songs: list[dict[str, Any]]) -> None:
    if not songs:
        return
    all_songs = services.library.list_songs()
    library_videos = {s.video_id for s in all_songs if s.video_id}
    owned_videos = {s.video_id for s in all_songs if s.audio_path and s.video_id}
    by_title: dict[str, list[Any]] = {}
    for s in all_songs:
        keys = title_variants(s.title, s.artist)
        if s.title_key:
            folded = fold_diacritics(s.title_key)
            if folded:
                keys.add(folded)
        for key in keys:
            by_title.setdefault(key, []).append(s)
    active_vids = services.library.active_job_video_ids()
    for item in songs:
        artist = item.get("artist") or ", ".join(item.get("artists") or [])
        title = item.get("title") or ""
        album = item.get("album") or ""
        rec_id = item.get("recording_id") or ""
        vid = item.get("video_id") or (synthetic_dz_id(artist, title, rec_id) if rec_id else "")
        in_library = bool(vid) and vid in library_videos
        owned = bool(vid) and vid in owned_videos
        if not owned:
            seen_ids: set[int] = set()
            for tv in title_variants(title, artist):
                for s in by_title.get(tv, ()):
                    if s.id in seen_ids:
                        continue
                    seen_ids.add(s.id)
                    if _item_matches_song_artist(artist, album, title, s):
                        in_library = True
                        if s.audio_path:
                            owned = True
                            break
                if owned:
                    break
            if not owned and len(fold_diacritics(normalize(clean_title(title, artist))).split()) >= 4:
                for s in all_songs:
                    if s.id in seen_ids:
                        continue
                    if _item_matches_song_artist(artist, album, title, s) and titles_subsequence_match(
                        title, s.title
                    ):
                        in_library = True
                        if s.audio_path:
                            owned = True
                            break
        item["in_library"] = in_library
        item["owned"] = owned
        item["active"] = bool(vid) and vid in active_vids
