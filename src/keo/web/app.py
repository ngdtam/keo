"""The FastAPI app: SPA hosting and JSON API behind one token."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware

from keo.catalog import CatalogError
from keo.player.routes_auth import router as player_auth_router
from keo.player.routes_catalog import router as player_catalog_router
from keo.player.routes_media import player_media_router, router as media_router
from keo.player.routes_state import router as player_state_router
from keo.web.auth import ensure_services_auth_user, is_authorized
from keo.web.deps import LoginRequired, Services
from keo.web.routes_api import router as api_router
from keo.web.routes_library import router as library_router
from keo.web.routes_player_admin import router as player_admin_router
from keo.web.routes_queue import router as queue_router
from keo.web.routes_search import router as search_router
from keo.web.routes_browse import router as browse_router
from keo.web.routes_settings import router as settings_router

UI_DIST_DIR = Path(__file__).parent / "ui_dist"
ROOT_ICON_FILES = (
    "favicon.svg",
    "favicon.ico",
    "favicon-32x32.png",
    "apple-touch-icon.png",
    "safari-pinned-tab.svg",
    "icon-192.png",
    "icon-512.png",
    "manifest.webmanifest",
    "sw.js",
)
SPA_ROUTES = (
    "/",
    "/setup",
    "/login",
    "/library",
    "/library/duplicates",
    "/library/organize/preview",
    "/library/trash",
    "/library/{kind}/{ident}",
    "/search",
    "/charts",
    "/moods",
    "/moods/{params}",
    "/playlists/{playlist_id}",
    "/songs/{video_id}/radio",
    "/review",
    "/review/{video_id}/pick",
    "/activity",
    "/player",
    "/player/{subpath:path}",
    "/settings",
    "/settings/general",
    "/settings/connections",
    "/settings/system",
    "/settings/security",
    "/system",
    "/system/status",
    "/system/tasks",
    "/system/backups",
    "/system/events",
    "/system/logs",
)


OPENAPI_TAGS = [
    {"name": "System", "description": "Health checks and system status."},
    {"name": "Auth", "description": "Session sign-in, credentials, and API key management."},
    {"name": "Library", "description": "Downloaded tracks, organization, and trash."},
    {"name": "Search", "description": "YouTube Music song search and suggestions."},
    {"name": "Browse", "description": "Charts, moods, playlists, and song radio."},
    {"name": "Queue", "description": "Downloads, jobs, review queue, and history."},
    {"name": "Review & Discovery", "description": "Watched playlists and followed artists."},
    {"name": "Settings", "description": "Configuration and health diagnostics."},
    {"name": "Settings & Tasks", "description": "Manual execution of scheduled maintenance tasks."},
]


def create_app(
    services: Services,
    lifespan: Any = None,
    serve_ui: bool | None = None,
) -> FastAPI:
    ensure_services_auth_user(
        services,
        reset_password=os.environ.get("KEO_RESET_PASSWORD") == "1",
    )

    app = FastAPI(
        title="Kéo",
        description="Self-hosted YouTube Music downloader, library manager, and external REST API.",
        openapi_tags=OPENAPI_TAGS,
        lifespan=lifespan,
    )
    app.state.services = services
    trusted_proxies = [
        host.strip()
        for host in os.environ.get("KEO_TRUSTED_PROXIES", "127.0.0.1").split(",")
        if host.strip()
    ]
    if trusted_proxies:
        app.add_middleware(ProxyHeadersMiddleware, trusted_hosts=trusted_proxies)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/ping", tags=["System"])
    def ping():
        return {"status": "ok"}

    if serve_ui is None:
        serve_ui = (
            os.environ.get("KEO_SERVE_UI", "1") == "1"
            and not os.environ.get("PYTEST_CURRENT_TEST")
        )
    index_html = UI_DIST_DIR / "index.html"
    assets_dir = UI_DIST_DIR / "assets"
    if serve_ui and index_html.is_file():
        if assets_dir.is_dir():
            app.mount("/assets", StaticFiles(directory=assets_dir), name="ui-assets")

        def _make_icon_route(path: Path, name: str):
            async def _serve_icon():
                if name == "sw.js":
                    return FileResponse(
                        path,
                        media_type="application/javascript",
                        headers={"Cache-Control": "no-cache", "Service-Worker-Allowed": "/"},
                    )
                if name == "manifest.webmanifest":
                    return FileResponse(path, media_type="application/manifest+json")
                return FileResponse(path)

            return _serve_icon

        for icon_name in ROOT_ICON_FILES:
            icon_path = UI_DIST_DIR / icon_name
            if icon_path.is_file():
                app.get(f"/{icon_name}", include_in_schema=False)(_make_icon_route(icon_path, icon_name))

        async def spa_index(request: Request):
            if request.url.path == "/player" or request.url.path.startswith("/player/"):
                return FileResponse(index_html, headers={"Cache-Control": "no-cache"})
            needs_setup = services.library.needs_setup()
            if needs_setup and request.url.path != "/setup":
                return RedirectResponse("/setup", status_code=303)
            if not needs_setup and request.url.path == "/setup":
                return RedirectResponse(
                    "/" if is_authorized(request, services) else "/login",
                    status_code=303,
                )
            if (
                not needs_setup
                and request.url.path != "/login"
                and not is_authorized(request, services)
            ):
                return RedirectResponse("/login", status_code=303)
            return FileResponse(index_html, headers={"Cache-Control": "no-cache"})

        for path in SPA_ROUTES:
            app.get(path, include_in_schema=False)(spa_index)

    routers = [
        media_router,
        player_admin_router,
        api_router,
        search_router,
        browse_router,
        queue_router,
        library_router,
        settings_router,
    ]
    if getattr(services, "mode", "all") == "all":
        routers.extend((player_media_router, player_auth_router, player_catalog_router, player_state_router))
    for router in routers:
        app.include_router(router)

    @app.exception_handler(LoginRequired)
    async def login_required(request: Request, exc: LoginRequired):
        return RedirectResponse("/login", status_code=303)

    @app.exception_handler(CatalogError)
    async def catalog_failed(request: Request, exc: CatalogError):
        return JSONResponse({"detail": str(exc)[:300]}, status_code=502)

    return app
