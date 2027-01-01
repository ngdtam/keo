"""Start Kéo: read settings, select mode (all/manager/player), and serve the app.

Run with: uvicorn --factory keo.main:build_app
"""

from __future__ import annotations

import logging
import os
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI

from keo.config import ConfigError, Settings, load_settings

log = logging.getLogger(__name__)


def open_ytmusic(*args, **kwargs):
    """Late-imported wrapper so player mode never loads ytmusicapi/catalog."""
    from keo.catalog import open_ytmusic as _open_ytmusic

    return _open_ytmusic(*args, **kwargs)


def _build_player_app(settings: Settings) -> FastAPI:
    from keo.core.catalog_reader import CatalogReader
    from keo.player.app import create_player_app
    from keo.player.services import PlayerServices
    from keo.player.store import PlayerStore

    db_path = settings.data_dir / "keo.db"
    if not db_path.is_file():
        sys.exit(f"Kéo cannot start: catalog database not found at {db_path}")
    reader = CatalogReader(db_path)
    player_store = PlayerStore(settings.player_db_path or settings.data_dir / "player.db")
    services = PlayerServices(
        token=settings.token,
        catalog_reader=reader,
        music_dir=settings.music_dir,
        cover_cache_dir=settings.player_cache_dir,
        disable_query_apikey=settings.disable_query_apikey,
        mode="player",
        player_store=player_store,
    )
    log.info("Starting Kéo in player mode (read-only catalog)")
    return create_player_app(services)


def _build_manager_app(settings: Settings) -> FastAPI:
    from keo.catalog import Catalog
    from keo.config import DownloadConfig
    from keo.cookies import CookieGate
    from keo.deezer import Deezer
    from keo.history import Scheduler
    from keo.jobs import Worker
    from keo.library import Library
    from keo.notify import send_notification, trigger_media_refresh
    from keo.player.store import PlayerStore
    from keo.system import setup_file_logging
    from keo.web import ManagerServices, create_app

    settings.data_dir.mkdir(parents=True, exist_ok=True)
    setup_file_logging(settings.data_dir)
    library = Library(settings.data_dir / "keo.db", music_dir=settings.music_dir)
    library.requeue_running()
    player_store = PlayerStore(settings.player_db_path or settings.data_dir / "player.db")
    spotdl = DownloadConfig(settings.spotdl)
    cookies = CookieGate()
    services_ref: list[ManagerServices] = []

    def _on_success(_job) -> None:
        if services_ref and services_ref[0].media_refresh_url:
            trigger_media_refresh(services_ref[0].media_refresh_url)

    def _on_failure(job, error: str) -> None:
        if services_ref and services_ref[0].notify_url:
            send_notification(
                services_ref[0].notify_url,
                "Kéo: download failed",
                f"{job.artist} - {job.title}: {error[:200]}",
            )

    ytm = None
    if settings.ytm_auth is not None:
        try:
            ytm = open_ytmusic(settings.ytm_auth, settings.ytm_client_id, settings.ytm_client_secret)
        except Exception as exc:
            sys.exit(f"Kéo cannot start: KEO_YTM_AUTH could not be loaded: {exc}")
    catalog = Catalog(ytm)
    deezer = Deezer()
    worker = Worker(
        library, spotdl, settings.music_dir, cookies=cookies,
        catalog=catalog,
        deezer=deezer,
        max_fallback_duration=settings.max_fallback_duration,
        on_success=_on_success, on_failure=_on_failure,
    )
    services = ManagerServices(
        token=settings.token,
        catalog=catalog,
        library=library,
        worker=worker,
        spotdl=spotdl,
        cookies=cookies,
        deezer=deezer,
        config_path=settings.config_path,
        ytm_auth=settings.ytm_auth,
        ytm_client_id=settings.ytm_client_id,
        ytm_client_secret=settings.ytm_client_secret,
        timezone=settings.history_timezone,
        data_dir=settings.data_dir,
        music_dir=settings.music_dir,
        mode=settings.mode,
        recycle_days=settings.recycle_days,
        notify_url=settings.notify_url,
        media_refresh_url=settings.media_refresh_url,
        playlist_sync_limit=settings.playlist_sync_limit,
        disable_query_apikey=settings.disable_query_apikey,
        charts_country=settings.charts_country,
        player_store=player_store,
    )
    services_ref.append(services)

    scheduler = Scheduler(
        catalog=services.catalog,
        library=library,
        worker=worker,
        spotdl=spotdl,
        cookies=cookies,
        timezone=settings.history_timezone,
        hour=settings.history_hour,
        progress=services.history_progress,
        music_dir=settings.music_dir,
        recycle_days=lambda: services.recycle_days,
        data_dir=settings.data_dir,
        config_path=settings.config_path,
        playlist_sync_limit=settings.playlist_sync_limit,
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        worker.start()
        scheduler.start()
        yield
        scheduler.stop()
        worker.stop()
        player_store.close()

    log.info("Starting Kéo in %s mode", settings.mode)
    return create_app(services, lifespan=lifespan)


def build_app() -> FastAPI:
    logging.basicConfig(level=logging.INFO)
    try:
        settings = load_settings(os.environ)
    except ConfigError as exc:
        sys.exit(f"Kéo cannot start: {exc}")
    if settings.mode == "player":
        return _build_player_app(settings)
    return _build_manager_app(settings)
