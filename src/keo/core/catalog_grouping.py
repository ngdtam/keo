"""Shared album/artist grouping helpers and deterministic UUIDv5 IDs."""

from __future__ import annotations

import uuid
from collections import Counter
from datetime import datetime, timedelta, timezone
from typing import Any

from keo.match import normalize

ARTIST_UUID_NAMESPACE = uuid.uuid5(uuid.NAMESPACE_URL, "https://keo.local/ns/artist")
ALBUM_UUID_NAMESPACE = uuid.uuid5(uuid.NAMESPACE_URL, "https://keo.local/ns/album")

ARTIST_COVER_TTL = timedelta(days=30)
ARTIST_COVER_MISS_TTL = timedelta(days=7)

_PLACEHOLDER_ARTIST_COVER_MARKERS = (
    "/images/artist//",
    "/images/artist/d41d8cd98f00b204e9800998ecf8427e/",
    "/images/artist/00000000000000000000000000000000/",
)


def is_placeholder_artist_cover(url: str) -> bool:
    """Return True when url is blank or a known Deezer default silhouette placeholder."""
    raw = (url or "").strip().lower()
    if not raw:
        return True
    return any(marker in raw for marker in _PLACEHOLDER_ARTIST_COVER_MARKERS)


def artist_id_for_key(artist_key: str) -> str:
    """Return a deterministic UUIDv5 for a normalized artist key."""
    return str(uuid.uuid5(ARTIST_UUID_NAMESPACE, (artist_key or "unknown").strip().casefold()))


def album_id_for_key(album_artist_key: str, album_key: str) -> str:
    """Return a deterministic UUIDv5 from ``(album_artist_key, album_key)``."""
    payload = f"{(album_artist_key or '').strip().casefold()}\x00{(album_key or '').strip().casefold()}"
    return str(uuid.uuid5(ALBUM_UUID_NAMESPACE, payload))


def format_bytes(total: int) -> str:
    if total >= 1024 ** 3:
        return f"{total / (1024 ** 3):.2f} GB"
    if total >= 1024 ** 2:
        return f"{total / (1024 ** 2):.1f} MB"
    return f"{total // 1024} KB"


def primary_artist(artist: str) -> str:
    return artist.split(",", 1)[0].strip() if artist else ""


def is_single_release(row: Any) -> bool:
    # Untyped local files lack album_type; spotDL tags singles with album == title.
    album = (row.album or "").strip()
    if album.casefold() == "single":
        return True
    title = (row.title or "").strip()
    if album.casefold() == title.casefold():
        return True
    norm_album = normalize(album)
    return bool(norm_album) and norm_album == normalize(title)


def row_artist_name(row: Any) -> str:
    return (getattr(row, "album_artist", "") or primary_artist(row.artist) or row.artist or "").strip()


def artist_group_key(name: str) -> str:
    return normalize(name) or name.casefold() or "unknown"


def is_artist_cover_fresh(cover_url: str, fetched_at: str, now: datetime) -> bool:
    if not fetched_at:
        return False
    try:
        ts = datetime.fromisoformat(fetched_at)
    except ValueError:
        return False
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    ttl = ARTIST_COVER_TTL if cover_url else ARTIST_COVER_MISS_TTL
    return (now - ts) < ttl


def _row_ref(row: Any) -> tuple[str, str]:
    kind = getattr(row, "kind", None)
    ident = getattr(row, "ident", None)
    if kind is not None and ident is not None:
        return (str(kind), str(ident))
    return ("uuid", str(getattr(row, "track_uuid", "") or getattr(row, "id", "")))


def group_albums(all_rows: list[Any]) -> tuple[list[dict[str, Any]], set[tuple[str, str]]]:
    rg_by_name: dict[tuple[str, str], str] = {}
    for row in all_rows:
        album_name = (row.album or "").strip()
        if album_name and row.deezer_album_id:
            group_artist = getattr(row, "album_artist", "") or primary_artist(row.artist)
            rg_by_name.setdefault(
                (album_name.casefold(), normalize(group_artist)),
                row.deezer_album_id,
            )
            rg_by_name.setdefault(
                (album_name.casefold(), normalize(primary_artist(row.artist))),
                row.deezer_album_id,
            )

    grouped: dict[tuple[str, str], list[Any]] = {}
    for row in all_rows:
        album_name = (row.album or "").strip()
        if not album_name:
            continue
        group_artist = getattr(row, "album_artist", "") or primary_artist(row.artist)
        rg_id = (
            row.deezer_album_id
            or rg_by_name.get((album_name.casefold(), normalize(group_artist)))
            or rg_by_name.get((album_name.casefold(), normalize(primary_artist(row.artist))))
        )
        if rg_id:
            key = ("rg", rg_id)
        else:
            key = (album_name.casefold(), normalize(group_artist))
        grouped.setdefault(key, []).append(row)

    albums: list[dict[str, Any]] = []
    album_row_keys: set[tuple[str, str]] = set()
    for (ident_part, artist_part), group_rows in grouped.items():
        album_type = next(((r.album_type or "").lower() for r in group_rows if r.album_type), "")
        if album_type == "single" and len(group_rows) <= 6:
            continue
        if album_type == "single":
            album_type = "album"
        if album_type not in {"album", "ep"} and (
            (group_rows[0].album or "").strip().casefold() == "single"
            or (len(group_rows) == 1 and is_single_release(group_rows[0]))
        ):
            continue
        ordered_rows = sorted(
            group_rows,
            key=lambda r: (
                r.disc_number if r.disc_number is not None else 9999,
                r.track_number if r.track_number is not None else 9999,
                (r.title or "").casefold(),
            ),
        )
        for r in ordered_rows:
            album_row_keys.add(_row_ref(r))
        first = ordered_rows[0]
        album_counts = Counter(r.album for r in ordered_rows if r.album)
        album_title = album_counts.most_common(1)[0][0] if album_counts else first.album
        album_artist = getattr(first, "album_artist", "") or primary_artist(first.artist) or first.artist
        local_cover = next(
            (getattr(r, "cover", "") for r in ordered_rows if getattr(r, "cover", "").startswith("/")),
            "",
        )
        cover_url = next((r.cover_url for r in ordered_rows if r.cover_url), "")
        cover = local_cover or cover_url or next((getattr(r, "cover", "") for r in ordered_rows if getattr(r, "cover", "")), "")
        mb_rg_id = next((r.deezer_album_id for r in ordered_rows if r.deezer_album_id), "")
        album_year = next((r.year for r in ordered_rows if getattr(r, "year", "")), "")
        album_genre = next((r.genre for r in ordered_rows if getattr(r, "genre", "")), "")
        albums.append(
            {
                "key": f"{ident_part}::{artist_part}",
                "album_id": album_id_for_key(artist_group_key(album_artist), normalize(album_title or "")),
                "album": album_title,
                "artist": album_artist,
                "deezer_album_id": mb_rg_id,
                "album_type": album_type or "album",
                "year": album_year,
                "genre": album_genre,
                "cover": cover,
                "cover_url": cover_url,
                "track_count": len(ordered_rows),
                "owned_count": sum(1 for r in ordered_rows if getattr(r, "color", "green") == "green"),
                "active_count": sum(1 for r in ordered_rows if getattr(r, "color", "") == "yellow"),
                "missing_count": sum(1 for r in ordered_rows if getattr(r, "color", "") in {"red", "blue"}),
                "tracks": ordered_rows,
            }
        )
    return albums, album_row_keys


def group_artists(
    rows: list[Any],
    albums: list[dict[str, Any]],
    artist_covers: dict[str, tuple[str, str]] | None = None,
) -> tuple[list[dict[str, Any]], dict[tuple[str, str], str]]:
    grouped_rows: dict[str, list[Any]] = {}
    row_to_artist: dict[tuple[str, str], str] = {}
    for row in rows:
        name = row_artist_name(row)
        key = artist_group_key(name)
        grouped_rows.setdefault(key, []).append(row)
        row_to_artist[_row_ref(row)] = key

    albums_by_artist: dict[str, list[dict[str, Any]]] = {}
    for album in albums:
        key = artist_group_key((album.get("artist") or "").strip())
        albums_by_artist.setdefault(key, []).append(album)

    now = datetime.now(timezone.utc)
    covers_map = artist_covers or {}
    artists: list[dict[str, Any]] = []
    for key, artist_rows in grouped_rows.items():
        name_counts = Counter(row_artist_name(r) for r in artist_rows if row_artist_name(r))
        display_name = name_counts.most_common(1)[0][0] if name_counts else "Unknown Artist"
        artist_albums = albums_by_artist.get(key, [])
        cached = covers_map.get(key)
        raw_cached_url = (cached[0] or "").strip() if cached else ""
        is_cached_placeholder = bool(raw_cached_url) and is_placeholder_artist_cover(raw_cached_url)
        cached_url = "" if is_cached_placeholder else raw_cached_url
        cover_cached = bool(
            cached and not is_cached_placeholder and is_artist_cover_fresh(cached[0], cached[1], now)
        )
        local_cover = next(
            (a["cover"] for a in artist_albums if a.get("cover", "").startswith("/")),
            "",
        ) or next(
            (getattr(r, "cover", "") for r in artist_rows if getattr(r, "cover", "").startswith("/")),
            "",
        )
        cover_url = next((a["cover_url"] for a in artist_albums if a.get("cover_url")), "") or next(
            (r.cover_url for r in artist_rows if r.cover_url), ""
        )
        cover = (
            cached_url
            or local_cover
            or cover_url
            or next((a["cover"] for a in artist_albums if a.get("cover")), "")
            or next((getattr(r, "cover", "") for r in artist_rows if getattr(r, "cover", "")), "")
        )
        total_size = sum(getattr(r, "size", 0) or 0 for r in artist_rows if getattr(r, "size", 0))
        artists.append(
            {
                "key": key,
                "artist_id": artist_id_for_key(key),
                "artist": display_name,
                "cover": cover,
                "cover_cached": cover_cached,
                "album_count": len(artist_albums),
                "track_count": len(artist_rows),
                "owned_count": sum(1 for r in artist_rows if getattr(r, "color", "green") == "green"),
                "active_count": sum(1 for r in artist_rows if getattr(r, "color", "") == "yellow"),
                "missing_count": sum(1 for r in artist_rows if getattr(r, "color", "") in {"red", "blue"}),
                "size": total_size,
                "size_human": format_bytes(total_size) if total_size else "",
            }
        )
    return artists, row_to_artist
