"""Standalone FastAPI app for KEO_MODE=player."""

from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware

from keo.core.auth import LoginRequired
from keo.player.routes_auth import router as player_auth_router
from keo.player.routes_catalog import router as player_catalog_router
from keo.player.routes_media import player_media_router, router as media_router
from keo.player.routes_state import router as player_state_router
from keo.player.services import PlayerServices

UI_DIST_DIR = Path(__file__).resolve().parent.parent / "web" / "ui_dist"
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
PLAYER_SPA_ROUTES = ("/player", "/player/{subpath:path}")


def create_player_app(
    services: PlayerServices,
    serve_ui: bool | None = None,
) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        yield
        store = getattr(services, "player_store", None)
        if store is not None:
            store.close()
        reader = getattr(services, "catalog_reader", None)
        if reader is not None:
            reader.close()

    app = FastAPI(
        title="Kéo Player",
        description="Read-only media streaming and player shell.",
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

        @app.get("/", include_in_schema=False)
        async def player_root():
            return RedirectResponse("/player", status_code=303)

        async def player_spa_index():
            return FileResponse(index_html, headers={"Cache-Control": "no-cache"})

        for path in PLAYER_SPA_ROUTES:
            app.get(path, include_in_schema=False)(player_spa_index)

    for router in (
        media_router,
        player_media_router,
        player_auth_router,
        player_catalog_router,
        player_state_router,
    ):
        app.include_router(router)

    @app.exception_handler(LoginRequired)
    async def login_required(request: Request, exc: LoginRequired):
        return RedirectResponse("/player", status_code=303)

    return app
