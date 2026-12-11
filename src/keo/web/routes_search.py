"""Search Deezer (albums + songs) with YouTube Music fallback."""

from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException, Request

from keo.catalog import CatalogError
from keo.deezer import DeezerError, synthetic_mb_id
from keo.match import normalize
from keo.web.deps import get_services, require_api, song_json

router = APIRouter(tags=["Search"])


def _annotate_search_results(services, songs: list[dict], albums: list[dict]) -> None:
    all_songs = services.library.list_songs()
    library_videos = {s.video_id for s in all_songs if s.video_id}
    library_keys = {(s.artist_key, s.title_key) for s in all_songs}
    owned_videos = {s.video_id for s in all_songs if s.audio_path and s.video_id}
    owned_keys = {(s.artist_key, s.title_key) for s in all_songs if s.audio_path}
    library_rgs = {s.mb_release_group_id for s in all_songs if s.mb_release_group_id}
    library_album_keys = {
        (s.album.casefold(), normalize(s.artist.split(",", 1)[0]))
        for s in all_songs
        if s.album
    }
    active_vids = {
        j.video_id
        for j in services.library.list_jobs(limit=200)
        if j.status in {"queued", "running"} and j.video_id
    }

    for item in songs:
        artist = item.get("artist") or ", ".join(item.get("artists") or [])
        title = item.get("title") or ""
        rec_id = item.get("recording_id") or ""
        vid = item.get("video_id") or (synthetic_mb_id(artist, title, rec_id) if rec_id else "")
        key = (normalize(artist), normalize(title))
        item["in_library"] = (bool(vid) and vid in library_videos) or key in library_keys
        item["owned"] = (bool(vid) and vid in owned_videos) or key in owned_keys
        item["active"] = bool(vid) and vid in active_vids

    for alb in albums:
        rg_id = alb.get("rg_id") or ""
        alb_key = ((alb.get("title") or "").casefold(), normalize((alb.get("artist") or "").split(",", 1)[0]))
        alb["in_library"] = (bool(rg_id) and rg_id in library_rgs) or alb_key in library_album_keys


@router.get("/api/search", dependencies=[Depends(require_api)])
def api_search(request: Request, q: str, source: str | None = None):
    services = get_services(request)
    if source is None:
        return [song_json(song) for song in services.catalog.search(q)]

    if source == "ytm":
        ytm_songs = [song_json(song) for song in services.catalog.search(q)]
        _annotate_search_results(services, ytm_songs, [])
        return {
            "source": "ytm",
            "songs": ytm_songs,
            "albums": [],
        }

    if source not in ("deezer", "musicbrainz"):
        raise HTTPException(status_code=400, detail="Invalid search source")

    try:
        albums = [asdict(rg) for rg in services.deezer.search_albums(q)]
        tracks = [
            {
                "recording_id": tr.recording_id,
                "title": tr.title,
                "artists": [tr.artist] if tr.artist else [],
                "artist": tr.artist,
                "album": tr.album,
                "rg_id": tr.rg_id,
                "album_type": tr.album_type,
                "track_number": tr.track_number,
                "track_count": tr.track_count,
                "cover_url": tr.cover_url,
                "preview_url": tr.preview_url,
            }
            for tr in services.deezer.search_tracks(q)
        ]
    except DeezerError as exc:
        if services.catalog.is_configured():
            try:
                ytm_songs = [song_json(song) for song in services.catalog.search(q)]
            except CatalogError:
                ytm_songs = []
            if ytm_songs:
                _annotate_search_results(services, ytm_songs, [])
                return {"source": "ytm", "songs": ytm_songs, "albums": []}
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    if not albums and not tracks and services.catalog.is_configured():
        try:
            ytm_songs = [song_json(song) for song in services.catalog.search(q)]
        except CatalogError:
            ytm_songs = []
        if ytm_songs:
            _annotate_search_results(services, ytm_songs, [])
            return {"source": "ytm", "songs": ytm_songs, "albums": []}

    _annotate_search_results(services, tracks, albums)
    return {"source": "deezer", "songs": tracks, "albums": albums}


@router.get("/api/suggestions", dependencies=[Depends(require_api)])
def api_suggestions(request: Request, q: str):
    return get_services(request).catalog.suggestions(q)
