"""Per-user play-state API for Kéo Player (playlists, stars, history)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field

from keo.core.auth import get_services
from keo.player.auth import get_catalog_reader, get_player_store, require_listener
from keo.player.routes_catalog import (
    build_catalog_index,
    resolve_playable_by_uuid,
    serialize_track,
)
from keo.player.store import ClientPlayIdConflictError, PlayerUser

router = APIRouter(
    prefix="/api/player",
    tags=["Player State"],
    dependencies=[Depends(require_listener)],
)


class PlaylistCreateRequest(BaseModel):
    name: str


class PlaylistUpdateRequest(BaseModel):
    name: str


class PlaylistAddItemsRequest(BaseModel):
    track_uuids: list[str] = Field(default_factory=list)
    track_uuid: str = ""


class PlaylistReorderRequest(BaseModel):
    order: list[int] = Field(default_factory=list)


class StarSetRequest(BaseModel):
    starred: bool


class RecordPlayRequest(BaseModel):
    track_uuid: str
    seconds_played: int = 0
    completed: bool = False
    client_play_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=64,
        pattern=r"^[A-Za-z0-9_-]+$",
    )


def _playlist_dict(playlist, *, track_count: int, stored_count: int) -> dict[str, Any]:
    return {
        "id": playlist.id,
        "name": playlist.name,
        "created_at": playlist.created_at,
        "updated_at": playlist.updated_at,
        "track_count": track_count,
        "stored_count": stored_count,
    }


@router.get("/playlists")
def list_playlists(
    request: Request,
    user: PlayerUser = Depends(require_listener),
):
    services = get_services(request)
    reader = get_catalog_reader(services)
    store = get_player_store(services)
    _, by_uuid, _, _, _, _ = build_catalog_index(reader, services.music_dir)
    out = []
    for pl in store.list_playlists(user.id):
        items = store.list_playlist_items(user.id, pl.id) or []
        playable = 0
        for item in items:
            canonical = reader.resolve_track_uuid(item.track_uuid)
            if canonical in by_uuid:
                playable += 1
        out.append(_playlist_dict(pl, track_count=playable, stored_count=len(items)))
    return {"playlists": out}


@router.post("/playlists", status_code=201)
def create_playlist(
    request: Request,
    body: PlaylistCreateRequest,
    user: PlayerUser = Depends(require_listener),
):
    store = get_player_store(get_services(request))
    try:
        pl = store.create_playlist(user.id, body.name)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"playlist": _playlist_dict(pl, track_count=0, stored_count=0)}


@router.get("/playlists/{playlist_id}")
def get_playlist(
    request: Request,
    playlist_id: int,
    user: PlayerUser = Depends(require_listener),
):
    services = get_services(request)
    reader = get_catalog_reader(services)
    store = get_player_store(services)
    pl = store.get_playlist(user.id, playlist_id)
    if pl is None:
        raise HTTPException(status_code=404, detail="Playlist not found")
    items = store.list_playlist_items(user.id, playlist_id) or []
    _, by_uuid, _, _, album_ids, artist_ids = build_catalog_index(reader, services.music_dir)
    starred = store.starred_uuids(user.id)
    tracks = []
    for item in items:
        canonical = reader.resolve_track_uuid(item.track_uuid)
        song = by_uuid.get(canonical)
        if song is None:
            continue
        payload = serialize_track(
            song,
            starred_uuids=starred,
            album_id_by_uuid=album_ids,
            artist_id_by_uuid=artist_ids,
        )
        payload["position"] = item.position
        tracks.append(payload)
    return {
        "playlist": _playlist_dict(pl, track_count=len(tracks), stored_count=len(items)),
        "tracks": tracks,
    }


@router.patch("/playlists/{playlist_id}")
def rename_playlist(
    request: Request,
    playlist_id: int,
    body: PlaylistUpdateRequest,
    user: PlayerUser = Depends(require_listener),
):
    services = get_services(request)
    store = get_player_store(services)
    try:
        pl = store.rename_playlist(user.id, playlist_id, body.name)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if pl is None:
        raise HTTPException(status_code=404, detail="Playlist not found")
    items = store.list_playlist_items(user.id, playlist_id) or []
    reader = get_catalog_reader(services)
    _, by_uuid, _, _, _, _ = build_catalog_index(reader, services.music_dir)
    playable = sum(1 for i in items if reader.resolve_track_uuid(i.track_uuid) in by_uuid)
    return {"playlist": _playlist_dict(pl, track_count=playable, stored_count=len(items))}


@router.delete("/playlists/{playlist_id}")
def delete_playlist(
    request: Request,
    playlist_id: int,
    user: PlayerUser = Depends(require_listener),
):
    store = get_player_store(get_services(request))
    if not store.delete_playlist(user.id, playlist_id):
        raise HTTPException(status_code=404, detail="Playlist not found")
    return {"ok": True}


@router.post("/playlists/{playlist_id}/items", status_code=201)
def add_playlist_items(
    request: Request,
    playlist_id: int,
    body: PlaylistAddItemsRequest,
    user: PlayerUser = Depends(require_listener),
):
    services = get_services(request)
    reader = get_catalog_reader(services)
    store = get_player_store(services)
    if store.get_playlist(user.id, playlist_id) is None:
        raise HTTPException(status_code=404, detail="Playlist not found")
    requested = list(body.track_uuids)
    if body.track_uuid.strip():
        requested.append(body.track_uuid.strip())
    if not requested:
        raise HTTPException(status_code=400, detail="At least one track_uuid is required")
    canonical_uuids: list[str] = []
    for raw in requested:
        canonical, _ = resolve_playable_by_uuid(reader, services.music_dir, raw)
        canonical_uuids.append(canonical)
    added = store.add_playlist_items(user.id, playlist_id, canonical_uuids)
    if added is None:
        raise HTTPException(status_code=404, detail="Playlist not found")
    return {
        "added": [{"position": item.position, "track_uuid": item.track_uuid} for item in added]
    }


@router.delete("/playlists/{playlist_id}/items/{position}")
def remove_playlist_item(
    request: Request,
    playlist_id: int,
    position: int,
    user: PlayerUser = Depends(require_listener),
):
    store = get_player_store(get_services(request))
    result = store.remove_playlist_item(user.id, playlist_id, position)
    if result is None:
        raise HTTPException(status_code=404, detail="Playlist not found")
    if result is False:
        raise HTTPException(status_code=404, detail="Playlist item not found")
    return {"ok": True}


@router.put("/playlists/{playlist_id}/items/reorder")
def reorder_playlist_items(
    request: Request,
    playlist_id: int,
    body: PlaylistReorderRequest,
    user: PlayerUser = Depends(require_listener),
):
    store = get_player_store(get_services(request))
    try:
        items = store.reorder_playlist_items(user.id, playlist_id, body.order)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if items is None:
        raise HTTPException(status_code=404, detail="Playlist not found")
    return {
        "items": [{"position": item.position, "track_uuid": item.track_uuid} for item in items]
    }


@router.get("/stars")
def list_stars(
    request: Request,
    user: PlayerUser = Depends(require_listener),
):
    services = get_services(request)
    reader = get_catalog_reader(services)
    store = get_player_store(services)
    _, by_uuid, _, _, album_ids, artist_ids = build_catalog_index(reader, services.music_dir)
    raw_stars = store.list_stars(user.id)
    starred_set = {reader.resolve_track_uuid(u) for u, _ in raw_stars}
    seen: set[str] = set()
    tracks = []
    for raw_uuid, starred_at in raw_stars:
        canonical = reader.resolve_track_uuid(raw_uuid)
        if not canonical or canonical in seen:
            continue
        song = by_uuid.get(canonical)
        if song is None:
            continue
        seen.add(canonical)
        payload = serialize_track(
            song,
            starred_uuids=starred_set,
            album_id_by_uuid=album_ids,
            artist_id_by_uuid=artist_ids,
        )
        payload["starred"] = True
        payload["starred_at"] = starred_at
        tracks.append(payload)
    return {"tracks": tracks}


@router.post("/stars/{track_uuid}/toggle")
def toggle_star(
    request: Request,
    track_uuid: str,
    user: PlayerUser = Depends(require_listener),
):
    services = get_services(request)
    reader = get_catalog_reader(services)
    store = get_player_store(services)
    canonical = reader.resolve_track_uuid(track_uuid)
    already_starred = canonical in store.starred_uuids(user.id)
    if not already_starred:
        canonical, _ = resolve_playable_by_uuid(reader, services.music_dir, track_uuid)
    starred = store.toggle_star(user.id, canonical)
    return {"track_uuid": canonical, "starred": starred}


@router.put("/stars/{track_uuid}")
def set_star(
    request: Request,
    track_uuid: str,
    body: StarSetRequest,
    user: PlayerUser = Depends(require_listener),
):
    services = get_services(request)
    reader = get_catalog_reader(services)
    store = get_player_store(services)
    if body.starred:
        canonical, _ = resolve_playable_by_uuid(reader, services.music_dir, track_uuid)
    else:
        canonical = reader.resolve_track_uuid(track_uuid)
    starred = store.set_star(user.id, canonical, body.starred)
    return {"track_uuid": canonical, "starred": starred}


@router.post("/history")
def record_play(
    request: Request,
    body: RecordPlayRequest,
    user: PlayerUser = Depends(require_listener),
):
    services = get_services(request)
    reader = get_catalog_reader(services)
    store = get_player_store(services)
    if body.seconds_played < 0 or body.seconds_played > 86400:
        raise HTTPException(status_code=400, detail="seconds_played must be between 0 and 86400")
    if body.seconds_played == 0 and not body.completed:
        raise HTTPException(status_code=400, detail="seconds_played must be positive or completed must be true")
    canonical, _ = resolve_playable_by_uuid(reader, services.music_dir, body.track_uuid)
    try:
        entry, deduplicated = store.record_play(
            user.id,
            canonical,
            seconds_played=body.seconds_played,
            completed=body.completed,
            client_play_id=body.client_play_id,
        )
    except ClientPlayIdConflictError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {
        "entry": {
            "id": entry.id,
            "track_uuid": entry.track_uuid,
            "played_at": entry.played_at,
            "seconds_played": entry.seconds_played,
            "completed": entry.completed,
            "client_play_id": entry.client_play_id,
        },
        "deduplicated": deduplicated,
    }


@router.get("/history")
def get_history(
    request: Request,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    user: PlayerUser = Depends(require_listener),
):
    services = get_services(request)
    reader = get_catalog_reader(services)
    store = get_player_store(services)
    entries, total = store.list_history(user.id, limit=limit, offset=offset)
    _, by_uuid, _, _, album_ids, artist_ids = build_catalog_index(reader, services.music_dir)
    starred = store.starred_uuids(user.id)
    items = []
    for entry in entries:
        canonical = reader.resolve_track_uuid(entry.track_uuid)
        song = by_uuid.get(canonical)
        track = (
            serialize_track(
                song,
                starred_uuids=starred,
                album_id_by_uuid=album_ids,
                artist_id_by_uuid=artist_ids,
            )
            if song is not None
            else None
        )
        items.append(
            {
                "id": entry.id,
                "track_uuid": entry.track_uuid,
                "canonical_track_uuid": canonical,
                "played_at": entry.played_at,
                "seconds_played": entry.seconds_played,
                "completed": entry.completed,
                "client_play_id": entry.client_play_id,
                "available": song is not None,
                "track": track,
            }
        )
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@router.get("/history/recent")
def get_recent_history(
    request: Request,
    limit: int = Query(default=20, ge=1, le=100),
    user: PlayerUser = Depends(require_listener),
):
    services = get_services(request)
    reader = get_catalog_reader(services)
    store = get_player_store(services)
    _, by_uuid, _, _, album_ids, artist_ids = build_catalog_index(reader, services.music_dir)
    starred = store.starred_uuids(user.id)
    tracks = []
    seen: set[str] = set()
    for raw_uuid in store.recently_played_uuids(user.id, limit=limit):
        canonical = reader.resolve_track_uuid(raw_uuid)
        if not canonical or canonical in seen:
            continue
        song = by_uuid.get(canonical)
        if song is None:
            continue
        seen.add(canonical)
        tracks.append(
            serialize_track(
                song,
                starred_uuids=starred,
                album_id_by_uuid=album_ids,
                artist_id_by_uuid=artist_ids,
            )
        )
        if len(tracks) >= limit:
            break
    return {"tracks": tracks}


@router.get("/history/top")
def get_top_tracks(
    request: Request,
    limit: int = Query(default=20, ge=1, le=100),
    user: PlayerUser = Depends(require_listener),
):
    services = get_services(request)
    reader = get_catalog_reader(services)
    store = get_player_store(services)
    _, by_uuid, _, _, album_ids, artist_ids = build_catalog_index(reader, services.music_dir)
    starred = store.starred_uuids(user.id)
    aggregated: dict[str, tuple[int, int]] = {}
    for raw_uuid, plays, total_sec in store.top_tracks(user.id, limit=limit):
        canonical = reader.resolve_track_uuid(raw_uuid)
        if canonical not in by_uuid:
            continue
        prev_plays, prev_sec = aggregated.get(canonical, (0, 0))
        aggregated[canonical] = (prev_plays + plays, prev_sec + total_sec)
    ordered = sorted(aggregated.items(), key=lambda kv: (kv[1][0], kv[1][1]), reverse=True)
    tracks = []
    for canonical, (plays, total_sec) in ordered[:limit]:
        payload = serialize_track(
            by_uuid[canonical],
            starred_uuids=starred,
            album_id_by_uuid=album_ids,
            artist_id_by_uuid=artist_ids,
        )
        payload["play_count"] = plays
        payload["total_seconds"] = total_sec
        tracks.append(payload)
    return {"tracks": tracks}
