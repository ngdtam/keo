"""Media streaming and cover art endpoints shared by player and manager modes."""

from __future__ import annotations

import hashlib
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse, Response

from keo.audio_info import cover_bytes
from keo.core.auth import get_services
from keo.core.catalog_reader import Song, inside_music, resolve_audio_path
from keo.player.auth import require_media_access, require_media_page

router = APIRouter(tags=["Library"])
player_media_router = APIRouter(tags=["Player"])

_COVER_MIME_TO_EXT = {"image/png": "png", "image/webp": "webp", "image/jpeg": "jpg"}
_COVER_EXT_TO_MIME = (("jpg", "image/jpeg"), ("png", "image/png"), ("webp", "image/webp"))
_AUDIO_MIME = {
    ".mp3": "audio/mpeg",
    ".m4a": "audio/mp4",
    ".opus": "audio/ogg",
    ".ogg": "audio/ogg",
    ".flac": "audio/flac",
    ".wav": "audio/wav",
}


def _cover_cache_dir(services) -> Path | None:
    player_dir = getattr(services, "cover_cache_dir", None)
    if player_dir is not None:
        return player_dir
    data_dir = getattr(services, "data_dir", None)
    if data_dir is not None:
        return data_dir / "covers"
    return None


def _cached_cover(services, path: Path, cache_stamp: int) -> tuple[bytes, str] | None:
    covers_dir = _cover_cache_dir(services)
    if covers_dir is not None:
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


def _matching_jobs_for_media(services, kind: str, ident: str) -> list:
    library = getattr(services, "library", None)
    if library is None:
        return []
    return [
        job for job in library.list_jobs(limit=1000)
        if (
            job.spotify_id == ident if kind == "spotify"
            else job.video_id == ident if kind == "video"
            else False
        )
    ]


def _resolve_song_audio_path(services, kind: str, ident: str) -> tuple[Song | None, Path | None]:
    if kind not in ("spotify", "video", "song", "uuid"):
        raise HTTPException(status_code=404, detail="Not found")
    library = getattr(services, "library", None)
    reader = library if library is not None else services.catalog_reader
    song = reader.get_song_by_identifier(kind, ident)
    jobs = [] if song is not None or kind == "uuid" else _matching_jobs_for_media(services, kind, ident)
    if not jobs and song is None:
        raise HTTPException(status_code=404, detail="Unknown song")
    music = services.music_dir
    if music is None:
        return song, None
    if song is not None:
        return song, resolve_audio_path(music, song.audio_rel_path, song.audio_path)
    raw = reader.audio_path(ident)
    return song, resolve_audio_path(music, None, raw)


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
    stamp = (
        int(song.audio_mtime * 1000)
        if (song is not None and song.audio_mtime is not None)
        else path.stat().st_mtime_ns
    )
    etag = f'"{song.id if song is not None else ident}-{stamp}"'
    headers = {"ETag": etag, "Cache-Control": "private, max-age=86400"}
    if request is not None and request.headers.get("if-none-match") == etag:
        return Response(status_code=304, headers=headers)
    found = _cached_cover(services, path, stamp)
    if found is None:
        raise HTTPException(status_code=404, detail="No cover")
    data, mime = found
    return Response(content=data, media_type=mime, headers=headers)


@router.get("/library/{kind}/{ident}/cover", dependencies=[Depends(require_media_page)])
def song_cover(request: Request, kind: str, ident: str):
    return _song_cover_response(get_services(request), kind, ident, request=request)


@router.get("/api/library/{kind}/{ident}/cover", dependencies=[Depends(require_media_access)])
def api_library_cover(request: Request, kind: str, ident: str):
    return _song_cover_response(get_services(request), kind, ident, request=request)


@router.get("/api/library/{kind}/{ident}/stream", dependencies=[Depends(require_media_access)])
def api_library_stream(request: Request, kind: str, ident: str):
    return _song_stream_response(get_services(request), kind, ident)


@player_media_router.get(
    "/api/player/tracks/{track_uuid}/cover",
    dependencies=[Depends(require_media_access)],
)
def api_player_track_cover(request: Request, track_uuid: str):
    return _song_cover_response(get_services(request), "uuid", track_uuid, request=request)


@player_media_router.get(
    "/api/player/tracks/{track_uuid}/stream",
    dependencies=[Depends(require_media_access)],
)
def api_player_track_stream(request: Request, track_uuid: str):
    return _song_stream_response(get_services(request), "uuid", track_uuid)
