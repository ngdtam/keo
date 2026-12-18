"""Library: one row per Spotify track, with its file and its jobs."""

from __future__ import annotations

import hashlib
import re
from collections import Counter
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import FileResponse, RedirectResponse, Response
from pydantic import BaseModel

from keo.audio_info import cover_bytes, load
from keo.catalog import CatalogError
from keo.deezer import DeezerError, synthetic_dz_id
from keo.library import Job, Song, inside_music
from keo.match import Name, albums_match, artists_overlap, clean_title, edition_flags, fold_diacritics, is_close, normalize, title_variants
from keo.recycle import (
    delete_from_recycle,
    empty_recycle,
    list_recycle,
    move_to_recycle,
    restore_from_recycle,
)
from keo.scan import organize_library, plan_organize, refresh_song_cache, scan
from keo.web.deps import annotate_songs, get_services, require_api, require_download, require_page
from keo.web.routes_queue import _detail, format_job_time, queued
from keo.youtube_dl import write_tags

router = APIRouter(tags=["Library"])
PAGE = {"dependencies": [Depends(require_page)]}
API = {"dependencies": [Depends(require_api)]}


def _live(jobs: list[Job]) -> str | None:
    statuses = {job.status for job in jobs}
    if "running" in statuses:
        return "running"
    if "queued" in statuses:
        return "queued"
    return None


def _indicator(
    live: str | None, path: Path | None, *, has_jobs: bool = True, file_state: str | None = None
) -> tuple[str, str]:
    if live:
        return "yellow", live
    if path is not None:
        return "green", "On disk"
    if file_state == "missing" or has_jobs:
        return "red", "Missing"
    return "blue", "Bookmarked"


def _groups(jobs: list[Job]) -> list[tuple[tuple[str, str], list[Job]]]:
    grouped: dict[tuple[str, str], list[Job]] = {}
    order: list[tuple[str, str]] = []
    for job in jobs:
        key = ("spotify", job.spotify_id) if job.spotify_id else ("video", job.video_id)
        if key not in grouped:
            grouped[key] = []
            order.append(key)
        grouped[key].append(job)
    return [(key, grouped[key]) for key in order]


def _song_key(song: Song) -> tuple[str, str]:
    if song.video_id:
        return ("video", song.video_id)
    if song.spotify_id:
        return ("spotify", song.spotify_id)
    return ("song", str(song.id))


def _known_file(
    services,
    ident: str,
    jobs: list[Job],
    song: Song | None = None,
    *,
    verify_disk: bool = True,
    music_root: Path | None = None,
) -> Path | None:
    music = services.music_dir
    raw = song.audio_path if song is not None else services.library.audio_path(ident)
    if not raw or music is None:
        return None
    path = Path(raw)
    if (
        not verify_disk
        and song is not None
        and song.has_cover is not None
        and song.audio_size is not None
    ):
        root = music_root if music_root is not None else music.resolve()
        if path.is_relative_to(root) or path.is_relative_to(music):
            return path
        return None
    if inside_music(music, path) and path.is_file():
        return path
    return None


def _row(
    services,
    key: tuple[str, str],
    jobs: list[Job],
    song: Song | None = None,
    *,
    verify_disk: bool = True,
    music_root: Path | None = None,
) -> SimpleNamespace:
    kind, ident = key
    path = _known_file(services, ident, jobs, song=song, verify_disk=verify_disk, music_root=music_root)
    color, label = _indicator(
        _live(jobs),
        path,
        has_jobs=bool(jobs),
        file_state=song.file_state if song is not None else None,
    )
    href = f"/library/{kind}/{ident}"
    artist = song.artist if song is not None else jobs[0].artist
    title = song.title if song is not None else jobs[0].title

    if song is not None and song.has_cover is not None and path is not None:
        cover = f"/library/{kind}/{ident}/cover" if song.has_cover else ""
        quality = song.audio_card or ""
        details = song.audio_details
        size = song.audio_size if song.audio_size is not None else path.stat().st_size
    else:
        cover = f"/library/{kind}/{ident}/cover" if (path and cover_bytes(path)) else ""
        heard = load(path) if path is not None and path.is_file() else None
        quality = heard.card if heard and heard.card else ""
        details = heard.rows if heard else ()
        size = path.stat().st_size if path else None

    album = song.album or "" if song is not None else ""
    album_artist = (song.album_artist or "") if song is not None else ""
    deezer_album_id = (song.deezer_album_id or "") if song is not None else ""
    cover_url = (song.cover_url or "") if song is not None else ""
    album_type = (song.album_type or "") if song is not None else ""
    track_number = song.track_number if song is not None else None
    disc_number = song.disc_number if song is not None else None
    year = (song.year or "") if song is not None else ""
    genre = (song.genre or "") if song is not None else ""
    if not cover and cover_url:
        cover = cover_url
    spotify_id = (song.spotify_id if song is not None else None) or (jobs[0].spotify_id if jobs else None) or ""
    video_id = (song.video_id if song is not None else None) or (jobs[0].video_id if jobs else None) or ""
    return SimpleNamespace(
        href=href, color=color, label=label, artist=artist, title=title,
        album=album, album_artist=album_artist, deezer_album_id=deezer_album_id,
        cover_url=cover_url, album_type=album_type,
        track_number=track_number, disc_number=disc_number,
        year=year, genre=genre,
        path=str(path) if path else "", size=size,
        size_human=_format_bytes(size) if size is not None else "",
        can_delete=True, ident=ident, cover=cover, kind=kind,
        spotify_id=spotify_id, video_id=video_id,
        song_id=song.id if song is not None else None,
        quality=quality, details=details,
    )


def _job_lines(services, jobs: list[Job]) -> list[SimpleNamespace]:
    return [
        SimpleNamespace(
            id=job.id,
            status=job.status,
            error=job.error,
            source=job.source,
            artist=job.artist,
            time=format_job_time(job.updated_at, services.timezone),
            format=job.format,
            premium=bool(job.premium) if job.format is not None else None,
            line=(
                f"{job.artist} · {job.source} · "
                f"{format_job_time(job.updated_at, services.timezone)}{_detail(job)}"
            ),
        )
        for job in jobs
    ]


def _matching_jobs(services, kind: str, ident: str) -> list[Job]:
    return [
        job for job in services.library.list_jobs(limit=1000)
        if (
            job.spotify_id == ident if kind == "spotify"
            else job.video_id == ident if kind == "video"
            else False
        )
    ]


_COVER_MIME_TO_EXT = {"image/png": "png", "image/webp": "webp", "image/jpeg": "jpg"}
_COVER_EXT_TO_MIME = (("jpg", "image/jpeg"), ("png", "image/png"), ("webp", "image/webp"))


def _cached_cover(services, path: Path, cache_stamp: int) -> tuple[bytes, str] | None:
    data_dir = getattr(services, "data_dir", None)
    if data_dir is not None:
        covers_dir = data_dir / "covers"
        key = hashlib.sha1(f"{path}:{cache_stamp}".encode("utf-8")).hexdigest()
        for ext, mime in _COVER_EXT_TO_MIME:
            cached = covers_dir / f"{key}.{ext}"
            if cached.is_file():
                try:
                    return cached.read_bytes(), mime
                except OSError:
                    break
        found = cover_bytes(path)
        if found is None:
            return None
        data, mime = found
        ext = _COVER_MIME_TO_EXT.get(mime.lower(), "jpg")
        try:
            covers_dir.mkdir(parents=True, exist_ok=True)
            (covers_dir / f"{key}.{ext}").write_bytes(data)
        except OSError:
            pass
        return data, mime
    return cover_bytes(path)


def _resolve_song_audio_path(services, kind: str, ident: str) -> tuple[Song | None, Path | None]:
    if kind not in ("spotify", "video", "song"):
        raise HTTPException(status_code=404, detail="Not found")
    song = services.library.get_song_by_identifier(kind, ident)
    jobs = [] if song is not None else _matching_jobs(services, kind, ident)
    if not jobs and song is None:
        raise HTTPException(status_code=404, detail="Unknown song")
    return song, _known_file(services, ident, jobs, song=song)


_AUDIO_MIME = {
    ".mp3": "audio/mpeg",
    ".m4a": "audio/mp4",
    ".opus": "audio/ogg",
    ".ogg": "audio/ogg",
    ".flac": "audio/flac",
    ".wav": "audio/wav",
}


def _song_stream_response(services, kind: str, ident: str) -> FileResponse:
    _, path = _resolve_song_audio_path(services, kind, ident)
    if path is None or not path.is_file():
        raise HTTPException(status_code=404, detail="Audio file not found")
    if services.music_dir is not None and not inside_music(services.music_dir, path):
        raise HTTPException(status_code=404, detail="Audio file not found")
    media_type = _AUDIO_MIME.get(path.suffix.lower(), "application/octet-stream")
    return FileResponse(path, media_type=media_type, filename=path.name)


def _song_cover_response(services, kind: str, ident: str, request: Request | None = None) -> Response:
    song, path = _resolve_song_audio_path(services, kind, ident)
    if path is None:
        raise HTTPException(status_code=404, detail="No cover")
    stamp = int(song.audio_mtime * 1000) if (song is not None and song.audio_mtime is not None) else path.stat().st_mtime_ns
    etag = f'"{song.id if song is not None else ident}-{stamp}"'
    headers = {"ETag": etag, "Cache-Control": "private, max-age=86400"}
    if request is not None and request.headers.get("if-none-match") == etag:
        return Response(status_code=304, headers=headers)
    found = _cached_cover(services, path, stamp)
    if found is None:
        raise HTTPException(status_code=404, detail="No cover")
    data, mime = found
    return Response(content=data, media_type=mime, headers=headers)


@router.get("/library/{kind}/{ident}/cover", **PAGE)
def song_cover(request: Request, kind: str, ident: str):
    return _song_cover_response(get_services(request), kind, ident, request=request)


def _target_kbps(bitrate: str) -> int:
    match = re.match(r"^(\d+)k$", (bitrate or "").strip().lower())
    return int(match.group(1)) if match else 0


def _quality_tier(fmt: str, kbps: int) -> int:
    if fmt in {"flac", "wav", "alac"}:
        return 100
    if fmt == "opus" and (kbps >= 192 or kbps == 0):
        return 80
    if fmt in {"m4a", "aac", "ogg"} and (kbps >= 240 or kbps == 0):
        return 80
    if fmt == "mp3" and kbps >= 300:
        return 75
    if kbps >= 180 or (fmt == "opus" and kbps >= 120):
        return 60
    return 40


def _parse_quality(row: SimpleNamespace) -> tuple[str, int]:
    quality = (row.quality or "").lower()
    actual_fmt = quality.split("·", 1)[0].strip()
    if actual_fmt == "aac":
        actual_fmt = "m4a"
    elif actual_fmt == "mpeg audio":
        actual_fmt = "mp3"
    kbps_match = re.search(r"(\d+)\s*kbps", quality)
    actual_kbps = int(kbps_match.group(1)) if kbps_match else 0
    return actual_fmt, actual_kbps


def _is_upgradable(row: SimpleNamespace, settings) -> bool:
    if not row.path or not row.quality:
        return False
    actual_fmt, actual_kbps = _parse_quality(row)

    target_fmt = (settings.format or "").strip().lower()
    explicit_kbps = _target_kbps(settings.bitrate)
    if explicit_kbps > 0:
        eff_target_kbps = explicit_kbps
    elif target_fmt == "mp3":
        eff_target_kbps = 320
    else:
        eff_target_kbps = 256

    actual_tier = _quality_tier(actual_fmt, actual_kbps)
    target_tier = _quality_tier(target_fmt, eff_target_kbps)
    if actual_tier > target_tier:
        return False
    if actual_tier < target_tier:
        return True
    if target_fmt and actual_fmt and actual_fmt != target_fmt:
        return True
    if explicit_kbps > 0 and actual_kbps > 0 and actual_kbps < explicit_kbps - 16:
        return True
    return False


def _find_duplicates(services) -> list[dict]:
    music_root = services.music_dir.resolve() if services.music_dir is not None else None
    grouped: dict[tuple[str, str, tuple[str, ...]], list[SimpleNamespace]] = {}
    for row in _collect_rows(services):
        if not row.path or row.color != "green":
            continue
        artist_key = normalize(_primary_artist(row.artist) or row.artist)
        title_key = normalize(clean_title(row.title, row.artist) or row.title)
        if not artist_key or not title_key:
            continue
        editions = tuple(sorted(edition_flags(row.title)))
        grouped.setdefault((artist_key, title_key, editions), []).append(row)

    groups: list[dict] = []
    for (artist_key, title_key, editions), items in grouped.items():
        distinct_paths = {r.path for r in items}
        if len(distinct_paths) < 2:
            continue

        def _rank(r: SimpleNamespace) -> tuple[int, int, int]:
            fmt, kbps = _parse_quality(r)
            if not fmt and r.path:
                fmt = Path(r.path).suffix.lstrip(".").lower()
            return (_quality_tier(fmt, kbps) if fmt else 0, kbps, r.size or 0)

        ordered = sorted(items, key=_rank, reverse=True)
        group_items = []
        for idx, r in enumerate(ordered):
            rel_path = r.path
            if music_root is not None:
                try:
                    rel_path = str(Path(r.path).resolve().relative_to(music_root))
                except (OSError, ValueError):
                    rel_path = r.path
            group_items.append(
                {
                    "kind": r.kind,
                    "ident": r.ident,
                    "href": r.href,
                    "artist": r.artist,
                    "title": r.title,
                    "album": r.album,
                    "quality": r.quality,
                    "size": r.size,
                    "size_human": r.size_human,
                    "rel_path": rel_path,
                    "cover": r.cover,
                    "recommended": idx == 0,
                }
            )
        groups.append(
            {
                "key": f"{artist_key}::{title_key}::{'+'.join(editions)}",
                "artist": ordered[0].artist,
                "title": clean_title(ordered[0].title, ordered[0].artist) or ordered[0].title,
                "count": len(group_items),
                "items": group_items,
            }
        )
    groups.sort(key=lambda g: (g["artist"].casefold(), g["title"].casefold()))
    return groups


def _collect_rows(services) -> list[SimpleNamespace]:
    music_root = services.music_dir.resolve() if services.music_dir is not None else None
    jobs_by_key = dict(_groups(services.library.list_jobs(limit=1000)))
    key_by_video = {
        job.video_id: key
        for key, jobs in jobs_by_key.items()
        for job in jobs
        if job.video_id
    }
    keys_by_name: dict[tuple[str, str], list[tuple[str, str]]] = {}
    keys_by_variant: dict[tuple[str, str], list[tuple[str, str]]] = {}
    for key, jobs in jobs_by_key.items():
        for job in jobs:
            ak, tk = normalize(job.artist), normalize(job.title)
            if ak and tk:
                keys_by_name.setdefault((ak, tk), []).append(key)
            fa = fold_diacritics(ak)
            if fa:
                for tv in title_variants(job.title, job.artist):
                    keys_by_variant.setdefault((fa, tv), []).append(key)
    seen: set[tuple[str, str]] = set()
    rows = []
    for song in services.library.list_songs():
        key = _song_key(song)
        seen.add(key)
        matched_jobs = list(jobs_by_key.get(key, []))
        if not matched_jobs and song.video_id and song.video_id in key_by_video:
            alt_key = key_by_video[song.video_id]
            seen.add(alt_key)
            matched_jobs.extend(jobs_by_key.get(alt_key, []))
        if song.spotify_id:
            sp_key = ("spotify", song.spotify_id)
            if sp_key not in seen and sp_key in jobs_by_key:
                seen.add(sp_key)
                matched_jobs.extend(jobs_by_key[sp_key])
        for alt_key in keys_by_name.get((song.artist_key, song.title_key), ()):
            if alt_key not in seen:
                seen.add(alt_key)
                matched_jobs.extend(jobs_by_key.get(alt_key, []))
        fa = fold_diacritics(song.artist_key)
        if fa:
            for tv in title_variants(song.title, song.artist):
                for alt_key in keys_by_variant.get((fa, tv), ()):
                    if alt_key not in seen:
                        seen.add(alt_key)
                        matched_jobs.extend(jobs_by_key.get(alt_key, []))
        rows.append(_row(services, key, matched_jobs, song=song, verify_disk=False, music_root=music_root))
    for key, jobs in jobs_by_key.items():
        if key not in seen:
            rows.append(_row(services, key, jobs, verify_disk=False, music_root=music_root))
    return rows


def _format_bytes(total: int) -> str:
    if total >= 1024 ** 3:
        return f"{total / (1024 ** 3):.2f} GB"
    if total >= 1024 ** 2:
        return f"{total / (1024 ** 2):.1f} MB"
    return f"{total // 1024} KB"


def _library_stats(rows: list[SimpleNamespace]) -> str:
    total_size = sum(r.size for r in rows if r.size)
    owned = sum(1 for r in rows if r.color == "green")
    bookmarked = sum(1 for r in rows if r.color == "blue")
    missing = sum(1 for r in rows if r.color == "red")
    active = sum(1 for r in rows if r.color == "yellow")
    formats: dict[str, int] = {}
    for r in rows:
        if r.quality:
            fmt = r.quality.split("·", 1)[0].strip()
            if fmt:
                formats[fmt] = formats.get(fmt, 0) + 1
    parts = [f"{owned} on disk"]
    if bookmarked:
        parts.append(f"{bookmarked} bookmarked")
    if missing:
        parts.append(f"{missing} missing")
    if active:
        parts.append(f"{active} queued")
    parts.append(_format_bytes(total_size))
    if formats:
        parts.append(" · ".join(f"{k}: {v}" for k, v in sorted(formats.items())))
    return " · ".join(parts)


def _primary_artist(artist: str) -> str:
    return artist.split(",", 1)[0].strip() if artist else ""


def _is_single_release(row: SimpleNamespace) -> bool:
    # Untyped local files lack album_type; spotDL tags singles with album == title.
    album = (row.album or "").strip()
    if album.casefold() == "single":
        return True
    title = (row.title or "").strip()
    if album.casefold() == title.casefold():
        return True
    norm_album = normalize(album)
    return bool(norm_album) and norm_album == normalize(title)


def _group_albums(all_rows: list[SimpleNamespace]) -> tuple[list[dict], set[tuple[str, str]]]:
    rg_by_name: dict[tuple[str, str], str] = {}
    for row in all_rows:
        album_name = (row.album or "").strip()
        if album_name and row.deezer_album_id:
            group_artist = getattr(row, "album_artist", "") or _primary_artist(row.artist)
            rg_by_name.setdefault(
                (album_name.casefold(), normalize(group_artist)),
                row.deezer_album_id,
            )
            rg_by_name.setdefault(
                (album_name.casefold(), normalize(_primary_artist(row.artist))),
                row.deezer_album_id,
            )

    grouped: dict[tuple[str, str], list[SimpleNamespace]] = {}
    for row in all_rows:
        album_name = (row.album or "").strip()
        if not album_name:
            continue
        group_artist = getattr(row, "album_artist", "") or _primary_artist(row.artist)
        rg_id = (
            row.deezer_album_id
            or rg_by_name.get((album_name.casefold(), normalize(group_artist)))
            or rg_by_name.get((album_name.casefold(), normalize(_primary_artist(row.artist))))
        )
        if rg_id:
            key = ("rg", rg_id)
        else:
            key = (album_name.casefold(), normalize(group_artist))
        grouped.setdefault(key, []).append(row)

    albums: list[dict] = []
    album_row_keys: set[tuple[str, str]] = set()
    for (ident_part, artist_part), group_rows in grouped.items():
        album_type = next(((r.album_type or "").lower() for r in group_rows if r.album_type), "")
        if album_type == "single" and len(group_rows) <= 6:
            continue
        if album_type == "single":
            album_type = "album"
        if album_type not in {"album", "ep"} and (
            (group_rows[0].album or "").strip().casefold() == "single"
            or (len(group_rows) == 1 and _is_single_release(group_rows[0]))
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
            album_row_keys.add((r.kind, r.ident))
        first = ordered_rows[0]
        album_counts = Counter(r.album for r in ordered_rows if r.album)
        album_title = album_counts.most_common(1)[0][0] if album_counts else first.album
        local_cover = next((r.cover for r in ordered_rows if r.cover and r.cover.startswith("/")), "")
        cover_url = next((r.cover_url for r in ordered_rows if r.cover_url), "")
        cover = local_cover or cover_url or next((r.cover for r in ordered_rows if r.cover), "")
        mb_rg_id = next((r.deezer_album_id for r in ordered_rows if r.deezer_album_id), "")
        album_year = next((r.year for r in ordered_rows if getattr(r, "year", "")), "")
        album_genre = next((r.genre for r in ordered_rows if getattr(r, "genre", "")), "")
        albums.append(
            {
                "key": f"{ident_part}::{artist_part}",
                "album": album_title,
                "artist": getattr(first, "album_artist", "") or _primary_artist(first.artist) or first.artist,
                "deezer_album_id": mb_rg_id,
                "album_type": album_type or "album",
                "year": album_year,
                "genre": album_genre,
                "cover": cover,
                "cover_url": cover_url,
                "track_count": len(ordered_rows),
                "owned_count": sum(1 for r in ordered_rows if r.color == "green"),
                "active_count": sum(1 for r in ordered_rows if r.color == "yellow"),
                "missing_count": sum(1 for r in ordered_rows if r.color in {"red", "blue"}),
                "tracks": ordered_rows,
            }
        )
    return albums, album_row_keys


def _sort_rows(rows: list[SimpleNamespace], sort: str, order: str = "") -> list[SimpleNamespace]:
    resolved_order = order if order in ("asc", "desc") else ("desc" if sort == "size" else "asc")
    reverse = resolved_order == "desc"
    if sort == "title":
        return sorted(
            rows,
            key=lambda r: ((r.title or "").casefold(), (r.artist or "").casefold()),
            reverse=reverse,
        )
    if sort == "size":
        return sorted(
            rows,
            key=lambda r: (r.size or 0, (r.title or "").casefold()),
            reverse=reverse,
        )
    if sort == "completion":
        return sorted(
            rows,
            key=lambda r: (
                0 if r.color in {"red", "blue"} else 1 if r.color == "yellow" else 2,
                (r.artist or "").casefold(),
                (r.title or "").casefold(),
            ),
            reverse=reverse,
        )
    return sorted(
        rows,
        key=lambda r: ((r.artist or "").casefold(), (r.title or "").casefold()),
        reverse=reverse,
    )


def _row_artist_name(row: SimpleNamespace) -> str:
    return (getattr(row, "album_artist", "") or _primary_artist(row.artist) or row.artist or "").strip()


def _artist_group_key(name: str) -> str:
    return normalize(name) or name.casefold() or "unknown"


ARTIST_COVER_TTL = timedelta(days=30)
ARTIST_COVER_MISS_TTL = timedelta(days=7)


def _is_artist_cover_fresh(cover_url: str, fetched_at: str, now: datetime) -> bool:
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


def _group_artists(
    rows: list[SimpleNamespace],
    albums: list[dict],
    artist_covers: dict[str, tuple[str, str]] | None = None,
) -> tuple[list[dict], dict[tuple[str, str], str]]:
    grouped_rows: dict[str, list[SimpleNamespace]] = {}
    row_to_artist: dict[tuple[str, str], str] = {}
    for row in rows:
        name = _row_artist_name(row)
        key = _artist_group_key(name)
        grouped_rows.setdefault(key, []).append(row)
        row_to_artist[(row.kind, row.ident)] = key

    albums_by_artist: dict[str, list[dict]] = {}
    for album in albums:
        key = _artist_group_key((album.get("artist") or "").strip())
        albums_by_artist.setdefault(key, []).append(album)

    now = datetime.now(timezone.utc)
    covers_map = artist_covers or {}
    artists: list[dict] = []
    for key, artist_rows in grouped_rows.items():
        name_counts = Counter(_row_artist_name(r) for r in artist_rows if _row_artist_name(r))
        display_name = name_counts.most_common(1)[0][0] if name_counts else "Unknown Artist"
        artist_albums = albums_by_artist.get(key, [])
        cached = covers_map.get(key)
        cached_url = cached[0] if cached else ""
        cover_cached = bool(cached and _is_artist_cover_fresh(cached[0], cached[1], now))
        local_cover = next(
            (a["cover"] for a in artist_albums if a.get("cover", "").startswith("/")),
            "",
        ) or next((r.cover for r in artist_rows if r.cover and r.cover.startswith("/")), "")
        cover_url = next((a["cover_url"] for a in artist_albums if a.get("cover_url")), "") or next(
            (r.cover_url for r in artist_rows if r.cover_url), ""
        )
        cover = (
            cached_url
            or local_cover
            or cover_url
            or next((a["cover"] for a in artist_albums if a.get("cover")), "")
            or next((r.cover for r in artist_rows if r.cover), "")
        )
        total_size = sum(r.size for r in artist_rows if r.size)
        artists.append(
            {
                "key": key,
                "artist": display_name,
                "cover": cover,
                "cover_cached": cover_cached,
                "album_count": len(artist_albums),
                "track_count": len(artist_rows),
                "owned_count": sum(1 for r in artist_rows if r.color == "green"),
                "active_count": sum(1 for r in artist_rows if r.color == "yellow"),
                "missing_count": sum(1 for r in artist_rows if r.color in {"red", "blue"}),
                "size": total_size,
                "size_human": _format_bytes(total_size) if total_size else "",
            }
        )
    return artists, row_to_artist


def _library_page_data(
    services,
    filter: str = "all",
    q: str = "",
    sort: str = "artist",
    order: str = "",
    artist: str = "",
    view: str = "all",
    limit: int = 0,
    offset: int = 0,
) -> dict:
    settings = services.spotdl.settings
    all_rows = _collect_rows(services)

    artist_q = artist.strip().casefold()
    query = fold_diacritics(q.strip())
    query_tokens = [t for t in re.findall(r"\w+", query) if t]
    fts_ids = services.library.search_song_ids(q) if query else None
    if sort not in ("title", "size", "completion"):
        sort = "artist"
    resolved_order = order if order in ("asc", "desc") else ("desc" if sort == "size" else "asc")
    reverse = resolved_order == "desc"

    def _matches_scope(r: SimpleNamespace) -> bool:
        if artist_q:
            artist_hay = (r.artist or "").casefold()
            album_artist_hay = (getattr(r, "album_artist", "") or "").casefold()
            if artist_q not in artist_hay and artist_q not in album_artist_hay:
                return False
        if query:
            song_id = getattr(r, "song_id", None)
            fts_hit = fts_ids is not None and song_id is not None and song_id in fts_ids
            haystack = fold_diacritics(f"{r.artist or ''} {r.title or ''} {r.album or ''}")
            sub_hit = query in haystack or (
                bool(query_tokens) and all(tok in haystack for tok in query_tokens)
            )
            if not (fts_hit or sub_hit):
                return False
        return True

    scoped_rows = [r for r in all_rows if _matches_scope(r)] if (artist_q or query) else all_rows
    missing_keys = {
        (r.kind, r.ident) for r in scoped_rows if not r.path and r.label not in {"queued", "running"}
    }
    upgradable_keys = {(r.kind, r.ident) for r in scoped_rows if _is_upgradable(r, settings)}
    unmatched_keys = {(r.kind, r.ident) for r in scoped_rows if r.kind == "song"}
    in_album_keys = {(r.kind, r.ident) for r in scoped_rows if r.album}
    no_album_keys = {(r.kind, r.ident) for r in scoped_rows if not r.album}

    filter_sets = {
        "missing": missing_keys,
        "upgradable": upgradable_keys,
        "unmatched": unmatched_keys,
        "in_album": in_album_keys,
        "no_album": no_album_keys,
    }
    if filter not in filter_sets:
        filter = "all"
    active_keys = filter_sets.get(filter)

    def _matches(r: SimpleNamespace) -> bool:
        if active_keys is not None and (r.kind, r.ident) not in active_keys:
            return False
        return _matches_scope(r)

    all_albums, album_row_keys = _group_albums(all_rows)
    scoped_albums = (
        [a for a in all_albums if any(_matches_scope(t) for t in a["tracks"])]
        if (artist_q or query)
        else all_albums
    )
    scoped_non_album_count = sum(1 for r in scoped_rows if (r.kind, r.ident) not in album_row_keys)
    artist_covers = services.library.get_artist_covers()
    scoped_artists, row_to_artist = _group_artists(
        scoped_rows, scoped_albums, artist_covers=artist_covers
    )

    filtered_albums: list[dict] = []
    if view not in ("non-albums", "artists"):
        filtered_albums = [a for a in scoped_albums if any(_matches(t) for t in a["tracks"])]
        if sort == "title":
            filtered_albums.sort(
                key=lambda a: ((a["album"] or "").casefold(), (a["artist"] or "").casefold()),
                reverse=reverse,
            )
        elif sort == "size":
            filtered_albums.sort(
                key=lambda a: (a["track_count"], (a["album"] or "").casefold()),
                reverse=reverse,
            )
        elif sort == "completion":
            filtered_albums.sort(
                key=lambda a: (
                    (a["owned_count"] / a["track_count"]) if a["track_count"] else 1.0,
                    a["owned_count"],
                    (a["artist"] or "").casefold(),
                    (a["album"] or "").casefold(),
                ),
                reverse=reverse,
            )
        else:
            filtered_albums.sort(
                key=lambda a: ((a["artist"] or "").casefold(), (a["album"] or "").casefold()),
                reverse=reverse,
            )

    filtered_artists: list[dict] = []
    if view == "artists":
        if active_keys is not None:
            matching_artist_keys = {
                row_to_artist[(r.kind, r.ident)]
                for r in scoped_rows
                if (r.kind, r.ident) in active_keys and (r.kind, r.ident) in row_to_artist
            }
            filtered_artists = [a for a in scoped_artists if a["key"] in matching_artist_keys]
        else:
            filtered_artists = list(scoped_artists)
        if sort == "size":
            filtered_artists.sort(
                key=lambda a: (a["size"], (a["artist"] or "").casefold()),
                reverse=reverse,
            )
        elif sort == "completion":
            filtered_artists.sort(
                key=lambda a: (
                    (a["owned_count"] / a["track_count"]) if a["track_count"] else 1.0,
                    (a["artist"] or "").casefold(),
                ),
                reverse=reverse,
            )
        else:
            filtered_artists.sort(
                key=lambda a: (a["artist"] or "").casefold(),
                reverse=reverse,
            )

    non_album_rows: list[SimpleNamespace] = []
    if view not in ("albums", "artists"):
        non_album_rows = _sort_rows(
            [r for r in scoped_rows if (r.kind, r.ident) not in album_row_keys and _matches(r)],
            sort,
            resolved_order,
        )

    def _slice(items: list) -> list:
        start = max(0, offset)
        return items[start : start + limit] if limit > 0 else (items[start:] if start else items)

    if view == "albums":
        rows = []
        non_album_rows = []
        filtered_albums = _slice(filtered_albums)
        filtered_artists = []
    elif view == "non-albums":
        rows = _slice(non_album_rows)
        non_album_rows = []
        filtered_albums = []
        filtered_artists = []
    elif view == "artists":
        rows = []
        non_album_rows = []
        filtered_albums = []
        filtered_artists = _slice(filtered_artists)
    else:
        rows = _slice(_sort_rows([r for r in scoped_rows if _matches(r)], sort, resolved_order))

    scoped_size = sum(r.size for r in scoped_rows if r.size)
    scoped_owned_count = sum(1 for r in scoped_rows if r.color == "green")
    artist_cover = ""
    artist_cover_cached = True
    if artist.strip():
        artist_key = _artist_group_key(artist.strip())
        cached_artist = artist_covers.get(artist_key)
        artist_cover = cached_artist[0] if cached_artist else ""
        artist_cover_cached = bool(
            cached_artist
            and _is_artist_cover_fresh(cached_artist[0], cached_artist[1], datetime.now(timezone.utc))
        )
    return {
        "rows": rows,
        "non_album_rows": non_album_rows,
        "albums": filtered_albums,
        "artists": filtered_artists,
        "filter": filter,
        "q": q,
        "sort": sort,
        "order": resolved_order,
        "artist": artist,
        "artist_cover": artist_cover,
        "artist_cover_cached": artist_cover_cached,
        "view": view,
        "stats": _library_stats(all_rows),
        "scoped_size": scoped_size,
        "scoped_size_human": _format_bytes(scoped_size) if scoped_size else "",
        "scoped_owned_count": scoped_owned_count,
        "total_count": len(scoped_rows),
        "missing_count": len(missing_keys),
        "upgradable_count": len(upgradable_keys),
        "unmatched_count": len(unmatched_keys),
        "in_album_count": len(in_album_keys),
        "no_album_count": len(no_album_keys),
        "albums_count": len(scoped_albums),
        "non_album_count": scoped_non_album_count,
        "artists_count": len(scoped_artists),
    }


def _rescan_library(services) -> int:
    if services.music_dir is not None:
        scan(services.music_dir, services.library)
    return len(_collect_rows(services))


def _plan_organize(services) -> list[dict]:
    moves = []
    if services.music_dir is not None:
        settings = services.spotdl.settings
        for song, src, target in plan_organize(
            services.music_dir,
            services.library,
            settings.output_template,
            max_length=settings.max_filename_length,
        ):
            moves.append(
                {
                    "artist": song.artist,
                    "title": song.title,
                    "src": str(src.relative_to(services.music_dir)),
                    "dst": str(target.relative_to(services.music_dir)),
                }
            )
    return moves


def _organize_library(services) -> int:
    if services.music_dir is None:
        return 0
    settings = services.spotdl.settings
    return organize_library(
        services.music_dir,
        services.library,
        settings.output_template,
        max_length=settings.max_filename_length,
    )


def _bulk_library_items(services, action: str, items: list[str]) -> None:
    if action not in ("redownload", "delete"):
        raise HTTPException(status_code=400, detail="Invalid action")
    for raw in items:
        if ":" not in raw:
            continue
        kind, ident = raw.split(":", 1)
        if kind not in ("spotify", "video", "song"):
            continue
        song = services.library.get_song_by_identifier(kind, ident)
        jobs = _matching_jobs(services, kind, ident)
        if not jobs and song is None:
            continue
        if action == "redownload":
            try:
                _redownload(services, kind, ident, jobs, allow_upgrade=True)
            except HTTPException:
                continue
        elif action == "delete":
            if any(job.status in {"queued", "running"} for job in jobs):
                continue
            path = _known_file(services, ident, jobs, song=song)
            if path is not None and services.music_dir is not None and inside_music(services.music_dir, path):
                move_to_recycle(services.music_dir, path, library=services.library)
            if kind == "spotify":
                services.library.forget_spotify(ident)
                services.library.drop_spotify_jobs(ident)
            elif kind == "video":
                services.library.forget_video(ident)
                services.library.drop_video_jobs(ident)
            elif song is not None:
                services.library.forget_song(song.id)
            title = song.title if song is not None else jobs[0].title
            services.library.record_event(title, "deleted", "bulk")


def _link_song_item(services, ident: str, video_id: str, artist: str, title: str):
    try:
        song_id = int(ident)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Unknown song") from exc
    linked = services.library.link_song(song_id, video_id.strip(), artist.strip(), title.strip())
    if linked is None:
        raise HTTPException(status_code=404, detail="Unknown song")
    return linked


def _restore_trash_item(services, name: str) -> None:
    if services.music_dir is None:
        return
    try:
        restore_from_recycle(services.music_dir, name, services.library)
        services.library.record_event(name, "restored")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Not found") from exc


def _delete_trash_item(services, name: str) -> None:
    if services.music_dir is None:
        return
    try:
        delete_from_recycle(services.music_dir, name, library=services.library)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Not found") from exc


def _empty_trash(services) -> None:
    if services.music_dir is not None:
        empty_recycle(services.music_dir, library=services.library)


def _song_view(services, kind: str, ident: str) -> tuple[SimpleNamespace, list[SimpleNamespace]]:
    if kind not in ("spotify", "video", "song"):
        raise HTTPException(status_code=404, detail="Not found")
    if kind == "song":
        try:
            song_id = int(ident)
        except ValueError as exc:
            raise HTTPException(status_code=404, detail="Unknown song") from exc
        song = services.library.get_song(song_id)
        if song is None:
            raise HTTPException(status_code=404, detail="Unknown song")
        jobs: list[Job] = []
        ident_key = str(song_id)
    else:
        song = services.library.get_song_by_identifier(kind, ident)
        jobs = _matching_jobs(services, kind, ident)
        if not jobs and song is None:
            raise HTTPException(status_code=404, detail="Unknown song")
        ident_key = ident
    row = _row(services, (kind, ident_key), jobs, song=song)
    return row, _job_lines(services, jobs)


def _delete_song_item(services, kind: str, ident: str, scope: str = "") -> None:
    if kind not in ("spotify", "video", "song"):
        raise HTTPException(status_code=404, detail="Not found")
    song = services.library.get_song_by_identifier(kind, ident)
    jobs = _matching_jobs(services, kind, ident)
    if not jobs and song is None:
        raise HTTPException(status_code=404, detail="Unknown song")
    if scope == "library" and any(job.status in {"queued", "running"} for job in jobs):
        raise HTTPException(status_code=409, detail="This song is still downloading.")
    music = services.music_dir
    raw = song.audio_path if song is not None else services.library.audio_path(ident)
    path = Path(raw) if raw else None
    if path is not None and (music is None or not inside_music(music, path)):
        raise HTTPException(status_code=400, detail="Path is outside the music folder")
    if path is not None and path.is_file():
        move_to_recycle(music, path, library=services.library)
    if scope == "library":
        if kind == "spotify":
            services.library.forget_spotify(ident)
            services.library.drop_spotify_jobs(ident)
        elif kind == "video":
            services.library.forget_video(ident)
            services.library.drop_video_jobs(ident)
        elif song is not None:
            services.library.forget_song(song.id)
    else:
        if song is not None:
            services.library.set_song_audio_path(song.id, None, file_state="missing")
        if kind == "spotify" or (song is not None and song.spotify_id):
            services.library.drop_archive_track((song.spotify_id if song is not None else None) or ident)
    label = f"{song.artist} - {song.title}" if song is not None else (f"{jobs[0].artist} - {jobs[0].title}" if jobs else ident)
    services.library.record_event(label, "deleted", scope)


def _redownload(services, kind: str, ident: str, jobs: list[Job], *, allow_upgrade: bool = False):
    song = services.library.get_song_by_identifier(kind, ident)
    if not jobs:
        if song is None:
            raise HTTPException(status_code=404, detail="Unknown song")
        path = _known_file(services, ident, jobs, song=song)
        if path is not None:
            if not allow_upgrade:
                raise HTTPException(status_code=409, detail="The file is already on disk.")
            if services.music_dir is not None and inside_music(services.music_dir, path):
                move_to_recycle(services.music_dir, path, library=services.library)
        require_download(services)
        if song.audio_path is not None:
            services.library.set_song_audio_path(song.id, None)
        if song.spotify_id or kind == "spotify":
            services.library.drop_archive_track(song.spotify_id or ident)
        spotify_url = (
            f"https://open.spotify.com/track/{song.spotify_id}"
            if song.spotify_id
            else None
        )
        job = services.worker.submit(
            song.video_id or synthetic_dz_id(song.artist, song.title),
            song.artist,
            song.title,
            source="library",
            spotify_url=spotify_url,
            spotify_id=song.spotify_id,
            allow_missing=True,
        )
        if job is None:
            raise HTTPException(status_code=409, detail="Already in the library.")
        return queued(job)

    live = next((job for job in jobs if job.status in {"queued", "running"}), None)
    if live is not None:
        return queued(live)
    path = _known_file(services, ident, jobs, song=song)
    if path is not None:
        if not allow_upgrade:
            raise HTTPException(status_code=409, detail="The file is already on disk.")
        if services.music_dir is not None and inside_music(services.music_dir, path):
            move_to_recycle(services.music_dir, path, library=services.library)
    require_download(services)
    if song is not None:
        if song.audio_path is not None:
            services.library.set_song_audio_path(song.id, None)
        if song.spotify_id or kind == "spotify":
            services.library.drop_archive_track(song.spotify_id or ident)
    elif kind == "spotify":
        services.library.drop_archive_track(ident)
    failed = next((job for job in jobs if job.status == "failed"), None)
    if failed is not None:
        return queued(services.worker.retry(failed.id))
    newest = jobs[0]
    spotify_url = newest.spotify_url or (
        f"https://open.spotify.com/track/{newest.spotify_id}" if newest.spotify_id else None
    )
    job = services.worker.submit(
        newest.video_id, newest.artist, newest.title,
        source="library", spotify_url=spotify_url, spotify_id=newest.spotify_id,
        allow_missing=True,
    )
    if job is None:
        raise HTTPException(status_code=409, detail="Already in the library.")
    return queued(job)


def _redownload_missing(services) -> int:
    require_download(services)
    jobs_by_key = dict(_groups(services.library.list_jobs(limit=1000)))
    count = 0
    for row in _collect_rows(services):
        if row.path or row.label in {"queued", "running"}:
            continue
        jobs = jobs_by_key.get((row.kind, row.ident), [])
        try:
            _redownload(services, row.kind, row.ident, jobs)
            count += 1
        except HTTPException:
            continue
    return count


def _upgrade_all(services) -> int:
    require_download(services)
    settings = services.spotdl.settings
    jobs_by_key = dict(_groups(services.library.list_jobs(limit=1000)))
    count = 0
    for row in _collect_rows(services):
        if not _is_upgradable(row, settings):
            continue
        jobs = jobs_by_key.get((row.kind, row.ident), [])
        try:
            _redownload(services, row.kind, row.ident, jobs, allow_upgrade=True)
            count += 1
        except HTTPException:
            continue
    return count


@router.post("/api/library/spotify/{spotify_id}/download", **API)
def download_spotify(request: Request, spotify_id: str):
    services = get_services(request)
    jobs = _matching_jobs(services, "spotify", spotify_id)
    return _redownload(services, "spotify", spotify_id, jobs)


@router.post("/api/library/video/{video_id}/download", **API)
def download_video(request: Request, video_id: str):
    services = get_services(request)
    jobs = [
        job for job in _matching_jobs(services, "video", video_id)
        if job.spotify_id is None
    ]
    return _redownload(services, "video", video_id, jobs)


def _catalog_http_error(exc: CatalogError) -> HTTPException:
    msg = str(exc)
    status = 503 if "not configured" in msg.lower() else 502
    return HTTPException(status_code=status, detail=msg)


class AddTrackRequest(BaseModel):
    title: str
    artists: list[str] = []
    artist: str = ""
    album: str | None = None
    album_type: str | None = None
    deezer_album_id: str | None = None
    video_id: str | None = None
    recording_id: str | None = None
    cover_url: str | None = None
    track_number: int | None = None
    disc_number: int | None = None


class AddAlbumTrack(BaseModel):
    title: str
    artists: list[str] = []
    artist: str = ""
    video_id: str | None = None
    recording_id: str | None = None
    track_number: int | None = None
    disc_number: int | None = None


class AddAlbumRequest(BaseModel):
    rg_id: str | None = None
    album: str = ""
    artist: str = ""
    album_type: str | None = None
    cover_url: str | None = None
    tracks: list[AddAlbumTrack] = []


class SyncAlbumRequest(BaseModel):
    album: str = ""
    artist: str = ""
    rg_id: str | None = None


def _bookmark_deezer_tracks(
    services,
    fetched,
    *,
    album_name: str,
    album_type: str | None,
    rg_id: str | None,
    cover_url: str | None,
    fallback_artist: str,
):
    added = []
    for tr in fetched:
        tr_artist = tr.artist or fallback_artist
        tr_vid = synthetic_dz_id(tr_artist, tr.title, tr.recording_id)
        song = services.library.add_to_library(
            tr_artist,
            tr.title,
            album=tr.album or album_name or None,
            album_type=tr.album_type or album_type,
            deezer_album_id=tr.rg_id or rg_id or None,
            video_id=tr_vid,
            cover_url=tr.cover_url or cover_url,
            track_number=tr.track_number,
            disc_number=tr.disc_number,
            year=getattr(tr, "year", "") or None,
            genre=getattr(tr, "genre", "") or None,
        )
        if song.audio_path:
            audio_path = Path(song.audio_path)
            if audio_path.is_file() and (services.music_dir is None or inside_music(services.music_dir, audio_path)):
                write_tags(
                    audio_path,
                    artist=song.artist,
                    title=song.title,
                    album=song.album or "",
                    album_artist=song.album_artist or "",
                    track_number=song.track_number,
                    disc_number=song.disc_number,
                    year=song.year or "",
                    genre=song.genre or "",
                )
                refresh_song_cache(services.library, "song", str(song.id), audio_path)
                song = services.library.get_song(song.id) or song
        added.append(song)
    return added


@router.post("/api/library/tracks", **API)
def add_library_track(request: Request, body: AddTrackRequest):
    artist = body.artist.strip() or ", ".join(a.strip() for a in body.artists if a.strip())
    title = body.title.strip()
    if not artist or not title:
        raise HTTPException(status_code=400, detail="Artist and title are required")
    services = get_services(request)
    video_id = (body.video_id or "").strip() or synthetic_dz_id(artist, title, body.recording_id)
    song = services.library.add_to_library(
        artist,
        title,
        album=body.album or None,
        album_type=body.album_type or None,
        deezer_album_id=body.deezer_album_id or None,
        video_id=video_id,
        cover_url=body.cover_url or None,
        track_number=body.track_number,
        disc_number=body.disc_number,
    )
    return {"song": asdict(song)}


@router.post("/api/library/albums", **API)
def add_library_album(request: Request, body: AddAlbumRequest):
    services = get_services(request)
    fetched = []
    if not body.tracks:
        if not body.rg_id:
            raise HTTPException(status_code=400, detail="Either rg_id or tracks is required")
        try:
            fetched = services.deezer.release_group_tracks(
                body.rg_id,
                album_title=body.album,
                artist_name=body.artist,
                album_type=body.album_type or "",
            )
        except DeezerError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

    album_name = body.album.strip() or (fetched[0].album if fetched else "")
    album_type = ((fetched[0].album_type if fetched else "") or body.album_type or "").lower() or None
    cover_url = body.cover_url or (fetched[0].cover_url if fetched else None) or None

    added = []
    if body.tracks:
        for tr in body.tracks:
            tr_artist = tr.artist.strip() or ", ".join(a.strip() for a in tr.artists if a.strip()) or body.artist.strip()
            tr_title = tr.title.strip()
            if not tr_artist or not tr_title:
                continue
            tr_vid = (tr.video_id or "").strip() or synthetic_dz_id(tr_artist, tr_title, tr.recording_id)
            added.append(
                services.library.add_to_library(
                    tr_artist,
                    tr_title,
                    album=album_name or None,
                    album_type=album_type,
                    deezer_album_id=body.rg_id or None,
                    video_id=tr_vid,
                    cover_url=cover_url,
                    track_number=tr.track_number,
                    disc_number=tr.disc_number,
                )
            )
    else:
        added = _bookmark_deezer_tracks(
            services,
            fetched,
            album_name=album_name,
            album_type=album_type,
            rg_id=body.rg_id,
            cover_url=cover_url,
            fallback_artist=body.artist.strip(),
        )
    return {"added": len(added), "album": album_name, "tracks": [asdict(s) for s in added]}


@router.post("/api/library/albums/sync", **API)
def sync_album_from_deezer(request: Request, body: SyncAlbumRequest):
    services = get_services(request)
    rg_id = (body.rg_id or "").strip()
    album_query = body.album.strip()
    artist_query = _primary_artist(body.artist)
    if not rg_id and not album_query:
        raise HTTPException(status_code=400, detail="Either rg_id or album is required")

    matched = None
    if not rg_id:
        try:
            candidates = services.deezer.search_albums(f"{artist_query} {album_query}".strip(), limit=10)
        except DeezerError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        want_artist = normalize(artist_query)
        for cand in candidates:
            if not albums_match(cand.title, album_query):
                continue
            cand_artist = normalize(cand.artist)
            if not want_artist or cand_artist == want_artist or want_artist in cand_artist or cand_artist in want_artist:
                matched = cand
                break
        if matched is None:
            return {"found": False, "rg_id": None, "album": album_query, "added": 0}
        rg_id = matched.rg_id

    try:
        fetched = services.deezer.release_group_tracks(
            rg_id,
            album_title=matched.title if matched else album_query,
            artist_name=matched.artist if matched else artist_query,
            album_type=matched.primary_type if matched else "",
        )
    except DeezerError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    if not fetched:
        return {"found": False, "rg_id": rg_id, "album": album_query, "added": 0}

    album_name = (matched.title if matched else "") or fetched[0].album or album_query
    album_type = ((fetched[0].album_type if fetched else "") or (matched.primary_type if matched else "") or "").lower() or None
    cover_url = (matched.cover_url if matched else None) or fetched[0].cover_url or None
    added = _bookmark_deezer_tracks(
        services,
        fetched,
        album_name=album_name,
        album_type=album_type,
        rg_id=rg_id,
        cover_url=cover_url,
        fallback_artist=(matched.artist if matched else artist_query),
    )
    return {"found": True, "rg_id": rg_id, "album": album_name, "added": len(added)}


@router.get("/api/library/release-group/{rg_id}/tracks", **API)
def release_group_tracks_route(request: Request, rg_id: str):
    services = get_services(request)
    try:
        mb_tracks = services.deezer.release_group_tracks(rg_id)
    except DeezerError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    tracks = [
        {
            "recording_id": tr.recording_id,
            "title": tr.title,
            "artist": tr.artist,
            "album": tr.album,
            "rg_id": tr.rg_id,
            "album_type": tr.album_type,
            "track_number": tr.track_number,
            "disc_number": tr.disc_number,
            "track_count": tr.track_count,
            "cover_url": tr.cover_url,
            "preview_url": tr.preview_url,
        }
        for tr in mb_tracks
    ]
    annotate_songs(services, tracks)
    return {"rg_id": rg_id, "tracks": tracks}


@router.get("/api/library/artist-check", **API)
def check_artist_releases(request: Request, artist: str = ""):
    query = artist.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Artist name is required")
    services = get_services(request)
    try:
        mbid, mb_artist_name, groups = services.deezer.artist_release_groups(query)
    except DeezerError as exc:
        if not services.catalog.is_configured():
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        mbid, mb_artist_name, groups = None, "", []

    if mbid is not None:
        all_songs = services.library.list_songs()
        library_rgs = {s.deezer_album_id for s in all_songs if s.deezer_album_id}
        album_artists: dict[str, list[tuple[str, str]]] = {}
        title_artists: dict[str, list[tuple[str, str]]] = {}
        for s in all_songs:
            pair = (s.artist, s.album_artist or "")
            if s.album:
                alb_key = fold_diacritics(normalize(s.album))
                if alb_key:
                    album_artists.setdefault(alb_key, []).append(pair)
            if s.title:
                title_key = fold_diacritics(normalize(s.title))
                if title_key:
                    title_artists.setdefault(title_key, []).append(pair)

        release_groups = []
        for rg in groups:
            rg_key = fold_diacritics(normalize(rg.title or ""))
            rg_artist = rg.artist or mb_artist_name or query
            in_lib = (bool(rg.rg_id) and rg.rg_id in library_rgs) or any(
                artists_overlap(rg_artist, s_a) or (s_aa and artists_overlap(rg_artist, s_aa))
                for s_a, s_aa in album_artists.get(rg_key, ())
            )
            if not in_lib and (rg.primary_type or "").lower() == "single":
                in_lib = any(
                    artists_overlap(rg_artist, s_a) or (s_aa and artists_overlap(rg_artist, s_aa))
                    for s_a, s_aa in title_artists.get(rg_key, ())
                )
            release_groups.append(
                {
                    "rg_id": rg.rg_id,
                    "title": rg.title,
                    "artist": rg.artist,
                    "primary_type": rg.primary_type,
                    "first_release_date": rg.first_release_date,
                    "cover_url": rg.cover_url,
                    "in_library": in_lib,
                }
            )
        return {
            "found": True,
            "source": "deezer",
            "artist": mb_artist_name or query,
            "mbid": mbid,
            "channel_id": None,
            "total": len(release_groups),
            "release_groups": release_groups,
            "tracks": [],
        }

    if not services.catalog.is_configured():
        return {
            "found": False,
            "artist": query,
            "channel_id": None,
            "source": "ytm",
            "total": 0,
            "owned_count": 0,
            "missing_count": 0,
            "tracks": [],
            "release_groups": [],
        }

    try:
        found = services.catalog.find_artist(query)
        if found is None:
            return {
                "found": False,
                "source": "ytm",
                "artist": query,
                "channel_id": None,
                "total": 0,
                "owned_count": 0,
                "missing_count": 0,
                "release_groups": [],
                "tracks": [],
            }
        channel_id, _ = found
        resolved_name, songs = services.catalog.artist_releases(channel_id)
    except CatalogError as exc:
        raise _catalog_http_error(exc) from exc

    tracks = []
    owned_count = 0
    active_vids = services.library.active_job_video_ids()
    for row in songs:
        artists_str = row.all_artists or resolved_name or query
        owned = services.library.is_owned(row.video_id, artists_str, row.title, album=row.album or "")
        if owned:
            owned_count += 1
        tracks.append(
            {
                "video_id": row.video_id,
                "title": row.title,
                "artists": artists_str,
                "album": row.album or "",
                "in_album": bool(row.album),
                "owned": owned,
                "active": row.video_id in active_vids,
            }
        )
    return {
        "found": True,
        "source": "ytm",
        "artist": resolved_name or query,
        "channel_id": channel_id,
        "total": len(tracks),
        "owned_count": owned_count,
        "missing_count": len(tracks) - owned_count,
        "release_groups": [],
        "tracks": tracks,
    }


@router.post("/api/library/{kind}/{ident}/check-album", **API)
def check_song_album(request: Request, kind: str, ident: str):
    if kind not in ("spotify", "video", "song"):
        raise HTTPException(status_code=404, detail="Not found")
    services = get_services(request)
    song = services.library.get_song_by_identifier(kind, ident)
    jobs = _matching_jobs(services, kind, ident)
    if song is None and not jobs:
        raise HTTPException(status_code=404, detail="Unknown song")
    artist = song.artist if song is not None else jobs[0].artist
    title = song.title if song is not None else jobs[0].title
    video_id = song.video_id if song is not None else jobs[0].video_id
    try:
        candidates = services.catalog.search(f"{artist} {title}".strip())
    except CatalogError as exc:
        raise _catalog_http_error(exc) from exc

    matched = next((r for r in candidates if video_id and r.video_id == video_id), None)
    if matched is None:
        matched = next(
            (r for r in candidates if is_close(Name(artist, title), Name(r.all_artists, r.title))),
            None,
        )
    if matched is not None and matched.album:
        if song is not None:
            services.library.set_song_album(song.id, matched.album)
        return {"found": True, "album": matched.album, "video_id": matched.video_id}
    return {"found": False, "album": "", "video_id": matched.video_id if matched else ""}


class ArtistCoverItem(BaseModel):
    key: str = ""
    artist: str


class ArtistCoversRequest(BaseModel):
    artists: list[ArtistCoverItem]


@router.post("/api/library/artist-covers", **API)
def resolve_artist_covers(request: Request, body: ArtistCoversRequest):
    services = get_services(request)
    existing = services.library.get_artist_covers()
    now = datetime.now(timezone.utc)
    seen_keys: set[str] = set()
    covers: dict[str, str] = {}
    for item in body.artists:
        if len(seen_keys) >= 30:
            break
        name = item.artist.strip()
        if not name:
            continue
        key = item.key.strip() or _artist_group_key(name)
        if key in seen_keys:
            continue
        seen_keys.add(key)
        cached = existing.get(key)
        if cached and _is_artist_cover_fresh(cached[0], cached[1], now):
            if cached[0]:
                covers[key] = cached[0]
            continue
        try:
            url = services.deezer.artist_picture(name)
        except DeezerError:
            continue
        services.library.set_artist_cover(key, name, url)
        if url:
            covers[key] = url
    return {"covers": covers}
