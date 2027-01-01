"""Listener authentication endpoints for Kéo Player."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel

from keo.core.auth import (
    COOKIE_MAX_AGE,
    LoginRateLimiter,
    PLAYER_COOKIE_NAME,
    check_csrf_origin,
    get_services,
    is_https,
)
from keo.player.auth import get_player_store, require_listener
from keo.player.store import PlayerUser

router = APIRouter(prefix="/api/player/auth", tags=["Player Auth"])


class PlayerLoginRequest(BaseModel):
    username: str
    password: str
    remember: bool = True


class PlayerPasswordRequest(BaseModel):
    current_password: str
    new_password: str
    new_password_confirmation: str


def _limiter(request: Request) -> LoginRateLimiter:
    limiter = getattr(request.app.state, "player_login_failures", None)
    if limiter is None:
        limiter = LoginRateLimiter()
        request.app.state.player_login_failures = limiter
    return limiter


def _set_player_cookie(
    response: Response,
    request: Request,
    store,
    user_id: int,
    *,
    remember: bool = True,
) -> None:
    ttl = COOKIE_MAX_AGE if remember else 86400
    raw_token = store.create_session(user_id, ttl)
    response.set_cookie(
        PLAYER_COOKIE_NAME,
        raw_token,
        max_age=COOKIE_MAX_AGE if remember else None,
        httponly=True,
        samesite="lax",
        secure=is_https(request),
    )


@router.post("/login")
def player_login(request: Request, body: PlayerLoginRequest, response: Response):
    services = get_services(request)
    store = get_player_store(services)
    client_ip = request.client.host if request.client else "unknown"
    limiter = _limiter(request)
    if limiter.is_limited(client_ip, body.username):
        raise HTTPException(
            status_code=429,
            detail="Too many failed login attempts. Try again in a minute.",
        )
    user = store.verify_user(body.username, body.password)
    if user is None:
        limiter.record_failure(client_ip, body.username)
        raise HTTPException(status_code=401, detail="Invalid username or password")
    limiter.clear_user(client_ip, body.username)
    _set_player_cookie(response, request, store, user.id, remember=body.remember)
    return {"ok": True, "user": user.public_dict()}


@router.post("/logout")
def player_logout(request: Request, response: Response):
    services = get_services(request)
    store = get_player_store(services)
    raw_token = request.cookies.get(PLAYER_COOKIE_NAME, "")
    if raw_token:
        check_csrf_origin(request)
        store.delete_session(raw_token)
    response.delete_cookie(PLAYER_COOKIE_NAME)
    return {"ok": True}


@router.get("/me")
def player_me(user: PlayerUser = Depends(require_listener)):
    return {"user": user.public_dict()}


@router.post("/password")
def player_change_password(
    request: Request,
    body: PlayerPasswordRequest,
    response: Response,
    user: PlayerUser = Depends(require_listener),
):
    services = get_services(request)
    store = get_player_store(services)
    if store.verify_user(user.username, body.current_password) is None:
        raise HTTPException(status_code=403, detail="Current password is incorrect")
    if not body.new_password or not body.new_password.strip():
        raise HTTPException(status_code=400, detail="Password is required")
    if body.new_password != body.new_password_confirmation:
        raise HTTPException(status_code=400, detail="Passwords do not match")
    try:
        updated = store.reset_password(user.id, body.new_password)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if updated is None:
        raise HTTPException(status_code=404, detail="Listener not found")
    _set_player_cookie(response, request, store, updated.id, remember=True)
    return {"ok": True, "user": updated.public_dict()}
