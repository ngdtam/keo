"""Read-only catalog API for Kéo Player (alive + on_disk tracks only)."""

from __future__ import annotations

import random
import re
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from keo.core.auth import get_services
from keo.core.catalog_grouping import (
    artist_id_for_key,
    group_albums,
    group_artists,
)
from keo.core.catalog_reader import Song, resolve_audio_path
from keo.core.media_read import is_synced_lrc, read_lyrics, song_duration_seconds
from keo.match import fold_diacritics
from keo.player.auth import get_catalog_reader, get_player_store, require_listener
from keo.player.store import PlayerUser

router = APIRouter(
    prefix="/api/player",
    tags=["Player Catalog"],
    dependencies=[Depends(require_listener)],
)


def is_playable_song(song: Song | None, music_dir: Path | None) -> bool:
    if song is None or song.deleted_at is not None:
        return False
    if not song.track_uuid or song.file_state != "on_disk":
        return False
    if not (song.audio_rel_path or song.audio_path):
        return False
    if music_dir is not None:
        resolved = resolve_audio_path(
            music_dir, song.audio_rel_path, song.audio_path, verify_disk=False
        )
        return resolved is not None
    return True


def playable_songs(reader: Any, music_dir: Path | None) -> list[Song]:
    return [s for s in reader.list_songs() if is_playable_song(s, music_dir)]


def _cover_url_for_song(song: Song) -> str:
    if song.has_cover is False:
        return song.cover_url or ""
    return f"/api/player/tracks/{song.track_uuid}/cover"


def _song_row_adapter(song: Song) -> SimpleNamespace:
    return SimpleNamespace(
        kind="uuid",
        ident=song.track_uuid,
        track_uuid=song.track_uuid,
        id=song.id,
        artist=song.artist,
        title=song.title,
        album=song.album or "",
        album_artist=song.album_artist or "",
        deezer_album_id=song.deezer_album_id or "",
        cover_url=song.cover_url or "",
        cover=_cover_url_for_song(song),
        album_type=song.album_type or "",
        track_number=song.track_number,
        disc_number=song.disc_number,
        year=song.year or "",
        genre=song.genre or "",
        size=song.audio_size or 0,
        color="green",
    )


def build_catalog_index(
    reader: Any,
    music_dir: Path | None,
) -> tuple[
    list[Song],
    dict[str, Song],
    list[dict[str, Any]],
    list[dict[str, Any]],
    dict[str, str],
    dict[str, str],
]:
    songs = playable_songs(reader, music_dir)
    by_uuid = {s.track_uuid: s for s in songs}
    rows = [_song_row_adapter(s) for s in songs]
    albums, _ = group_albums(rows)
    artist_covers = reader.get_artist_covers()
    artists, row_to_artist = group_artists(rows, albums, artist_covers=artist_covers)

    album_id_by_uuid: dict[str, str] = {}
    for album in albums:
        aid = str(album["album_id"])
        for row in album["tracks"]:
            album_id_by_uuid[str(row.track_uuid)] = aid

    artist_id_by_uuid: dict[str, str] = {}
    for row in rows:
        key = row_to_artist.get(("uuid", row.track_uuid), "")
        if key:
            artist_id_by_uuid[row.track_uuid] = artist_id_for_key(key)

    return songs, by_uuid, albums, artists, album_id_by_uuid, artist_id_by_uuid


def serialize_track(
    song: Song,
    *,
    starred_uuids: set[str],
    album_id_by_uuid: dict[str, str],
    artist_id_by_uuid: dict[str, str],
    audio_path: Path | None = None,
) -> dict[str, Any]:
    return {
        "track_uuid": song.track_uuid,
        "title": song.title,
        "artist": song.artist,
        "album": song.album or "",
        "album_artist": song.album_artist or "",
        "album_id": album_id_by_uuid.get(song.track_uuid, ""),
        "artist_id": artist_id_by_uuid.get(song.track_uuid, ""),
        "track_number": song.track_number,
        "disc_number": song.disc_number,
        "year": song.year or "",
        "genre": song.genre or "",
        "duration": song_duration_seconds(song.audio_details, audio_path),
        "cover_url": _cover_url_for_song(song),
        "stream_url": f"/api/player/tracks/{song.track_uuid}/stream",
        "starred": song.track_uuid in starred_uuids,
    }


def serialize_album(album: dict[str, Any], *, artist_id: str = "") -> dict[str, Any]:
    return {
        "album_id": album["album_id"],
        "album": album["album"],
        "artist": album["artist"],
        "artist_id": artist_id,
        "album_type": album["album_type"],
        "year": album["year"],
        "genre": album["genre"],
        "cover_url": album["cover"],
        "track_count": album["track_count"],
    }


def serialize_artist(artist: dict[str, Any]) -> dict[str, Any]:
    return {
        "artist_id": artist["artist_id"],
        "artist": artist["artist"],
        "cover_url": artist["cover"],
        "album_count": artist["album_count"],
        "track_count": artist["track_count"],
    }


def resolve_playable_by_uuid(
    reader: Any,
    music_dir: Path | None,
    track_uuid: str,
) -> tuple[str, Song]:
    canonical = reader.resolve_track_uuid(track_uuid)
    if not canonical:
        raise HTTPException(status_code=404, detail="Track not found")
    song = reader.get_song_by_uuid(canonical)
    if not is_playable_song(song, music_dir):
        raise HTTPException(status_code=404, detail="Track not available")
    return canonical, song  # type: ignore[return-value]


@router.get("/home")
def player_home(
    request: Request,
    user: PlayerUser = Depends(require_listener),
):
    services = get_services(request)
    reader = get_catalog_reader(services)
    store = get_player_store(services)
    songs, by_uuid, albums, artists, album_ids, artist_ids = build_catalog_index(
        reader, services.music_dir
    )
    starred = store.starred_uuids(user.id)
    artist_id_by_name = {a["key"]: a["artist_id"] for a in artists}

    recently_added = [
        serialize_track(
            s,
            starred_uuids=starred,
            album_id_by_uuid=album_ids,
            artist_id_by_uuid=artist_ids,
        )
        for s in songs[:20]
    ]

    album_pool = list(albums)
    random.shuffle(album_pool)
    random_albums = [
        serialize_album(
            a,
            artist_id=artist_id_by_name.get(a["artist"].strip().casefold(), "")
            or artist_id_for_key(a["artist"].strip().casefold()),
        )
        for a in album_pool[:12]
    ]

    recent_tracks: list[dict[str, Any]] = []
    seen: set[str] = set()
    for raw_uuid in store.recently_played_uuids(user.id, limit=20):
        canonical = reader.resolve_track_uuid(raw_uuid)
        if not canonical or canonical in seen:
            continue
        song = by_uuid.get(canonical)
        if song is None:
            continue
        seen.add(canonical)
        recent_tracks.append(
            serialize_track(
                song,
                starred_uuids=starred,
                album_id_by_uuid=album_ids,
                artist_id_by_uuid=artist_ids,
            )
        )
        if len(recent_tracks) >= 20:
            break

    return {
        "recently_added": recently_added,
        "random_albums": random_albums,
        "recently_played": recent_tracks,
    }


@router.get("/albums")
def player_albums(
    request: Request,
    sort: str = Query(default="album"),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
):
    services = get_services(request)
    reader = get_catalog_reader(services)
    _, _, albums, artists, _, artist_ids = build_catalog_index(reader, services.music_dir)
    if sort == "artist":
        albums = sorted(albums, key=lambda a: ((a["artist"] or "").casefold(), (a["album"] or "").casefold()))
    elif sort == "year":
        albums = sorted(albums, key=lambda a: (str(a["year"] or ""), (a["album"] or "").casefold()), reverse=True)
    else:
        albums = sorted(albums, key=lambda a: ((a["album"] or "").casefold(), (a["artist"] or "").casefold()))
    total = len(albums)
    sliced = albums[offset : offset + limit]
    items = []
    for a in sliced:
        first_uuid = a["tracks"][0].track_uuid if a["tracks"] else ""
        items.append(serialize_album(a, artist_id=artist_ids.get(first_uuid, "")))
    return {"albums": items, "total": total, "limit": limit, "offset": offset}


@router.get("/albums/{album_id}")
def player_album_detail(
    request: Request,
    album_id: str,
    user: PlayerUser = Depends(require_listener),
):
    services = get_services(request)
    reader = get_catalog_reader(services)
    store = get_player_store(services)
    _, by_uuid, albums, _, album_ids, artist_ids = build_catalog_index(reader, services.music_dir)
    target = next((a for a in albums if a["album_id"] == album_id), None)
    if target is None:
        raise HTTPException(status_code=404, detail="Album not found")
    starred = store.starred_uuids(user.id)
    tracks = [
        serialize_track(
            by_uuid[r.track_uuid],
            starred_uuids=starred,
            album_id_by_uuid=album_ids,
            artist_id_by_uuid=artist_ids,
        )
        for r in target["tracks"]
        if r.track_uuid in by_uuid
    ]
    first_uuid = target["tracks"][0].track_uuid if target["tracks"] else ""
    return {
        "album": serialize_album(target, artist_id=artist_ids.get(first_uuid, "")),
        "tracks": tracks,
    }


@router.get("/artists")
def player_artists(
    request: Request,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
):
    services = get_services(request)
    reader = get_catalog_reader(services)
    _, _, _, artists, _, _ = build_catalog_index(reader, services.music_dir)
    ordered = sorted(artists, key=lambda a: (a["artist"] or "").casefold())
    total = len(ordered)
    return {
        "artists": [serialize_artist(a) for a in ordered[offset : offset + limit]],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get("/artists/{artist_id}")
def player_artist_detail(
    request: Request,
    artist_id: str,
    user: PlayerUser = Depends(require_listener),
):
    services = get_services(request)
    reader = get_catalog_reader(services)
    store = get_player_store(services)
    songs, _, albums, artists, album_ids, artist_ids = build_catalog_index(reader, services.music_dir)
    target = next((a for a in artists if a["artist_id"] == artist_id), None)
    if target is None:
        raise HTTPException(status_code=404, detail="Artist not found")
    starred = store.starred_uuids(user.id)
    artist_tracks = [
        serialize_track(
            s,
            starred_uuids=starred,
            album_id_by_uuid=album_ids,
            artist_id_by_uuid=artist_ids,
        )
        for s in songs
        if artist_ids.get(s.track_uuid) == artist_id
    ]
    artist_track_uuids = {t["track_uuid"] for t in artist_tracks}
    artist_albums = [
        serialize_album(a, artist_id=artist_id)
        for a in albums
        if any(r.track_uuid in artist_track_uuids for r in a["tracks"])
    ]
    return {
        "artist": serialize_artist(target),
        "albums": artist_albums,
        "tracks": artist_tracks,
    }


@router.get("/tracks")
def player_tracks(
    request: Request,
    sort: str = Query(default="recent"),
    order: str = Query(default=""),
    q: str = Query(default=""),
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    user: PlayerUser = Depends(require_listener),
):
    services = get_services(request)
    reader = get_catalog_reader(services)
    store = get_player_store(services)
    songs, _, _, _, album_ids, artist_ids = build_catalog_index(reader, services.music_dir)
    raw_q = q.strip()
    if raw_q:
        query_folded = fold_diacritics(raw_q)
        tokens = [t for t in re.findall(r"\w+", query_folded) if t]

        def _tok_match(tok: str, h: str) -> bool:
            return bool(re.search(rf"\b{re.escape(tok)}\b", h)) if len(tok) == 1 else tok in h

        songs = [
            s for s in songs
            if query_folded in (h := fold_diacritics(f"{s.artist} {s.title} {s.album or ''}"))
            or (bool(tokens) and all(_tok_match(tok, h) for tok in tokens))
        ]
    order_norm = order.strip().lower()
    if sort == "title":
        songs = sorted(
            songs,
            key=lambda s: ((s.title or "").casefold(), (s.artist or "").casefold()),
            reverse=(order_norm == "desc"),
        )
    elif sort == "artist":
        songs = sorted(
            songs,
            key=lambda s: ((s.artist or "").casefold(), (s.title or "").casefold()),
            reverse=(order_norm == "desc"),
        )
    elif order_norm == "asc":
        songs = list(reversed(songs))
    starred = store.starred_uuids(user.id)
    total = len(songs)
    return {
        "tracks": [
            serialize_track(
                s,
                starred_uuids=starred,
                album_id_by_uuid=album_ids,
                artist_id_by_uuid=artist_ids,
            )
            for s in songs[offset : offset + limit]
        ],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get("/search")
def player_search(
    request: Request,
    q: str = Query(default=""),
    limit: int = Query(default=50, ge=1, le=200),
    user: PlayerUser = Depends(require_listener),
):
    raw_q = q.strip()
    if not raw_q:
        return {"query": "", "tracks": [], "albums": [], "artists": []}
    services = get_services(request)
    reader = get_catalog_reader(services)
    store = get_player_store(services)
    songs, _, albums, artists, album_ids, artist_ids = build_catalog_index(reader, services.music_dir)
    query_folded = fold_diacritics(raw_q)
    tokens = [t for t in re.findall(r"\w+", query_folded) if t]
    fts_ids = reader.search_song_ids(raw_q)

    matched_songs: list[Song] = []
    for s in songs:
        fts_hit = fts_ids is not None and s.id in fts_ids
        haystack = fold_diacritics(f"{s.artist} {s.title} {s.album or ''}")
        sub_hit = query_folded in haystack or (bool(tokens) and all(tok in haystack for tok in tokens))
        if fts_hit or sub_hit:
            matched_songs.append(s)

    starred = store.starred_uuids(user.id)
    matched_tracks = [
        serialize_track(
            s,
            starred_uuids=starred,
            album_id_by_uuid=album_ids,
            artist_id_by_uuid=artist_ids,
        )
        for s in matched_songs[:limit]
    ]
    matched_albums = [
        serialize_album(a)
        for a in albums
        if query_folded in fold_diacritics(f"{a['album']} {a['artist']}")
    ][:limit]
    matched_artists = [
        serialize_artist(a)
        for a in artists
        if query_folded in fold_diacritics(a["artist"])
    ][:limit]
    return {
        "query": raw_q,
        "tracks": matched_tracks,
        "albums": matched_albums,
        "artists": matched_artists,
    }


@router.get("/tracks/{track_uuid}")
def player_track_detail(
    request: Request,
    track_uuid: str,
    user: PlayerUser = Depends(require_listener),
):
    services = get_services(request)
    reader = get_catalog_reader(services)
    store = get_player_store(services)
    canonical, song = resolve_playable_by_uuid(reader, services.music_dir, track_uuid)
    _, _, _, _, album_ids, artist_ids = build_catalog_index(reader, services.music_dir)
    audio_path = (
        resolve_audio_path(services.music_dir, song.audio_rel_path, song.audio_path)
        if services.music_dir is not None
        else None
    )
    starred = store.starred_uuids(user.id)
    payload = serialize_track(
        song,
        starred_uuids=starred,
        album_id_by_uuid=album_ids,
        artist_id_by_uuid=artist_ids,
        audio_path=audio_path,
    )
    if canonical != track_uuid:
        payload["requested_track_uuid"] = track_uuid
    return {"track": payload}


@router.get("/tracks/{track_uuid}/lyrics")
def player_track_lyrics(
    request: Request,
    track_uuid: str,
):
    services = get_services(request)
    reader = get_catalog_reader(services)
    canonical, song = resolve_playable_by_uuid(reader, services.music_dir, track_uuid)
    if services.music_dir is None:
        return {"track_uuid": canonical, "lyrics": "", "synced": False, "source": ""}
    path = resolve_audio_path(services.music_dir, song.audio_rel_path, song.audio_path)
    if path is None:
        raise HTTPException(status_code=404, detail="Audio file not found")
    text, source = read_lyrics(path)
    return {
        "track_uuid": canonical,
        "lyrics": text,
        "synced": is_synced_lrc(text) if text else False,
        "source": source,
    }
