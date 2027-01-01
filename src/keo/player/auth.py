"""Listener authentication helpers for Kéo Player (isolated from manager auth)."""

from __future__ import annotations

from typing import Any

from fastapi import HTTPException, Request, Security
from fastapi.security import HTTPAuthorizationCredentials

from keo.core.auth import (
    LoginRequired,
    PLAYER_COOKIE_NAME,
    api_key_header,
    api_key_query,
    bearer_auth,
    check_csrf_origin,
    get_services,
    require_api,
    require_page,
)
from keo.player.store import PlayerStore, PlayerUser


def get_player_store(services: Any) -> PlayerStore:
    store = getattr(services, "player_store", None)
    if store is None:
        raise HTTPException(status_code=503, detail="Player store is not configured")
    return store


def get_catalog_reader(services: Any) -> Any:
    """Return the read-only CatalogReader in player mode, or Library in all mode."""
    library = getattr(services, "library", None)
    if library is not None:
        return library
    reader = getattr(services, "catalog_reader", None)
    if reader is None:
        raise HTTPException(status_code=503, detail="Catalog reader is not configured")
    return reader


def current_listener(request: Request) -> PlayerUser | None:
    services = get_services(request)
    store = getattr(services, "player_store", None)
    if store is None:
        return None
    raw_token = request.cookies.get(PLAYER_COOKIE_NAME, "")
    if not raw_token:
        return None
    return store.verify_session(raw_token)


def require_listener(request: Request) -> PlayerUser:
    user = current_listener(request)
    if user is None:
        raise HTTPException(status_code=401, detail="Listener login required")
    check_csrf_origin(request)
    return user


def require_media_access(
    request: Request,
    x_api_key: str | None = Security(api_key_header),
    query_api_key: str | None = Security(api_key_query),
    bearer: HTTPAuthorizationCredentials | None = Security(bearer_auth),
) -> None:
    """Allow streaming/covers for either an active listener session or manager auth."""
    if current_listener(request) is not None:
        return
    require_api(request, x_api_key=x_api_key, query_api_key=query_api_key, bearer=bearer)


def require_media_page(request: Request) -> None:
    """Allow page-level cover routes for either an active listener session or manager page auth."""
    if current_listener(request) is not None:
        return
    try:
        require_page(request)
    except LoginRequired:
        raise
