"""Start Kéo: read settings, open the library, and serve the app.

Run with: uvicorn --factory keo.main:build_app
"""

from __future__ import annotations

import logging
import os
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI

from keo.catalog import Catalog, open_ytmusic
from keo.config import ConfigError, DownloadConfig, load_settings
from keo.cookies import CookieGate
from keo.deezer import Deezer
from keo.history import Scheduler
from keo.jobs import Worker
from keo.library import Library
from keo.notify import send_notification, trigger_media_refresh
from keo.system import setup_file_logging
from keo.web import Services, create_app


def build_app() -> FastAPI:
    logging.basicConfig(level=logging.INFO)
    try:
        settings = load_settings(os.environ)
    except ConfigError as exc:
        sys.exit(f"Kéo cannot start: {exc}")
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    setup_file_logging(settings.data_dir)
    library = Library(settings.data_dir / "keo.db")
    library.requeue_running()
    spotdl = DownloadConfig(settings.spotdl)
    cookies = CookieGate()
    services_ref: list[Services] = []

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
    services = Services(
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
        recycle_days=settings.recycle_days,
        notify_url=settings.notify_url,
        media_refresh_url=settings.media_refresh_url,
        playlist_sync_limit=settings.playlist_sync_limit,
        disable_query_apikey=settings.disable_query_apikey,
        charts_country=settings.charts_country,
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

    return create_app(services, lifespan=lifespan)
