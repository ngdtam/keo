"""Manager-only admin endpoints for bootstrapping and managing player listeners."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

from keo.player.auth import get_player_store
from keo.player.store import UsernameExistsError
from keo.web.auth import get_services, require_api

router = APIRouter(
    prefix="/api/admin/listeners",
    tags=["Player Admin"],
    dependencies=[Depends(require_api)],
)


class CreateListenerRequest(BaseModel):
    username: str
    password: str
    display_name: str = ""
    is_admin_listener: bool | None = None


class ResetListenerPasswordRequest(BaseModel):
    password: str


class DisableListenerRequest(BaseModel):
    disabled: bool = True


@router.get("")
def list_listeners(request: Request):
    store = get_player_store(get_services(request))
    users = store.list_users()
    return {"listeners": [u.public_dict() for u in users], "count": len(users)}


@router.post("", status_code=201)
def create_listener(request: Request, body: CreateListenerRequest):
    store = get_player_store(get_services(request))
    is_admin = (
        (store.count_users() == 0)
        if body.is_admin_listener is None
        else bool(body.is_admin_listener)
    )
    try:
        user = store.create_user(
            body.username,
            body.password,
            display_name=body.display_name,
            is_admin_listener=is_admin,
        )
    except UsernameExistsError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"user": user.public_dict()}


@router.post("/{user_id}/reset-password")
def reset_listener_password(request: Request, user_id: int, body: ResetListenerPasswordRequest):
    store = get_player_store(get_services(request))
    try:
        user = store.reset_password(user_id, body.password)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if user is None:
        raise HTTPException(status_code=404, detail="Listener not found")
    return {"ok": True, "user": user.public_dict()}


@router.post("/{user_id}/disable")
def disable_listener(request: Request, user_id: int, body: DisableListenerRequest):
    store = get_player_store(get_services(request))
    user = store.set_disabled(user_id, body.disabled)
    if user is None:
        raise HTTPException(status_code=404, detail="Listener not found")
    return {"ok": True, "user": user.public_dict()}
