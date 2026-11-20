"""Search MusicBrainz (albums + songs) and YouTube Music."""

from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException, Request

from keo.catalog import CatalogError
from keo.musicbrainz import MusicBrainzError
from keo.web.deps import get_services, require_api, song_json

router = APIRouter(tags=["Search"])


@router.get("/api/search", dependencies=[Depends(require_api)])
def api_search(request: Request, q: str, source: str | None = None):
    services = get_services(request)
    if source is None:
        return [song_json(song) for song in services.catalog.search(q)]

    if source == "ytm":
        return {
            "source": "ytm",
            "songs": [song_json(song) for song in services.catalog.search(q)],
            "albums": [],
        }

    if source != "musicbrainz":
        raise HTTPException(status_code=400, detail="Invalid search source")

    try:
        albums = [asdict(rg) for rg in services.musicbrainz.search_albums(q)]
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
            }
            for tr in services.musicbrainz.search_tracks(q)
        ]
    except MusicBrainzError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    if not albums and not tracks and services.catalog.is_configured():
        try:
            ytm_songs = [song_json(song) for song in services.catalog.search(q)]
        except CatalogError:
            ytm_songs = []
        if ytm_songs:
            return {"source": "ytm", "songs": ytm_songs, "albums": []}

    return {"source": "musicbrainz", "songs": tracks, "albums": albums}


@router.get("/api/suggestions", dependencies=[Depends(require_api)])
def api_suggestions(request: Request, q: str):
    return get_services(request).catalog.suggestions(q)
