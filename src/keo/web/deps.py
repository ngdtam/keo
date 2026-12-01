"""Pieces every route uses: the services and the token checks."""

from __future__ import annotations

import threading
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from fastapi import HTTPException, Request, Security
from fastapi.security import HTTPAuthorizationCredentials

from keo.catalog import Catalog
from keo.cookies import CookieGate
from keo.deezer import Deezer
from keo.history import HistoryProgress
from keo.jobs import Worker
from keo.library import Library
from keo.musicbrainz import MusicBrainz
from keo.records import SongRow
from keo.spotdl_cmd import Spotdl
from keo.web.auth import api_key_header, api_key_query, bearer_auth, is_authorized

def _sidebar_status(request: Request) -> dict[str, Any]:
    services = getattr(getattr(request.app, "state", None), "services", None)
    if services is None:
        return {"nav_review_count": 0, "nav_active_jobs_count": 0, "nav_settings_warn": False}
    review_count = len(services.library.list_review())
    active_jobs_count = services.library.count_active_jobs()
    backoff = services.worker.backoff_status()
    warn = bool(backoff.get("active")) or services.ytm_auth is None
    return {
        "nav_review_count": review_count,
        "nav_active_jobs_count": active_jobs_count,
        "nav_settings_warn": warn,
    }


def _start_thread(fn: Callable[[], object]) -> None:
    threading.Thread(target=fn, daemon=True).start()


@dataclass
class Services:
    token: str
    catalog: Catalog
    library: Library
    worker: Worker
    spotdl: Spotdl
    cookies: CookieGate
    run_later: Callable[[Callable[[], object]], None] = _start_thread
    config_path: Path | None = None
    ytm_auth: Path | None = None
    ytm_client_id: str = ""
    ytm_client_secret: str = ""
    timezone: str = "Asia/Ho_Chi_Minh"
    data_dir: Path | None = None
    music_dir: Path | None = None
    recycle_days: int = 7
    notify_url: str = ""
    media_refresh_url: str = ""
    history_progress: HistoryProgress = field(default_factory=HistoryProgress)
    musicbrainz: MusicBrainz = field(default_factory=MusicBrainz)
    deezer: Deezer = field(default_factory=Deezer)


class LoginRequired(Exception):
    """A page was opened without a valid session."""


def get_services(request: Request) -> Services:
    return request.app.state.services


def require_api(
    request: Request,
    x_api_key: str | None = Security(api_key_header),
    query_api_key: str | None = Security(api_key_query),
    bearer: HTTPAuthorizationCredentials | None = Security(bearer_auth),
) -> None:
    provided = x_api_key or query_api_key or (bearer.credentials if bearer else None)
    if not is_authorized(request, get_services(request), provided_key=provided):
        raise HTTPException(status_code=401, detail="Missing or wrong token")


def require_page(request: Request) -> None:
    if not is_authorized(request, get_services(request)):
        raise LoginRequired()


def require_download(services: Services) -> None:
    reason = services.cookies.allow(services.spotdl.settings)
    if reason is not None:
        raise HTTPException(status_code=409, detail=reason)


def song_json(song: SongRow) -> dict[str, Any]:
    data = asdict(song)
    data["artists"] = list(song.artists)
    return data
