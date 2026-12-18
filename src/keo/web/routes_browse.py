"""Browse charts, moods, playlists, and radio."""

from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends, Request

from keo.config import charts_country_label
from keo.match import is_synthetic_id
from keo.web.deps import annotate_songs, get_services, require_api, song_json

router = APIRouter(tags=["Browse"])
API = {"dependencies": [Depends(require_api)]}


@router.get("/api/charts", **API)
def api_charts(request: Request):
    services = get_services(request)
    country = services.charts_country
    if hasattr(services.catalog, "charts_full"):
        playlists, artists = services.catalog.charts_full(country)
    else:
        playlists = services.catalog.charts(country)
        artists = []
    return {
        "country": country,
        "label": charts_country_label(country),
        "playlists": [asdict(playlist) for playlist in playlists],
        "artists": [asdict(artist) for artist in artists],
    }


@router.get("/api/moods", **API)
def api_moods(request: Request):
    return {
        section: [asdict(mood) for mood in moods]
        for section, moods in get_services(request).catalog.moods().items()
    }


@router.get("/api/moods/{params}", **API)
def api_mood(request: Request, params: str):
    return [asdict(p) for p in get_services(request).catalog.mood_playlists(params)]


@router.get("/api/playlists/{playlist_id}", **API)
def api_playlist(request: Request, playlist_id: str):
    services = get_services(request)
    title, songs = services.catalog.playlist(playlist_id)
    items = [song_json(song) for song in songs]
    annotate_songs(services, items)
    return {"title": title, "songs": items}


@router.get("/api/songs/{video_id}/radio", **API)
def api_radio(request: Request, video_id: str):
    services = get_services(request)
    target_id = video_id
    if is_synthetic_id(video_id):
        song = services.library.get_song_by_identifier("video", video_id)
        if song is not None:
            matches = services.catalog.search(f"{song.artist} {song.title}".strip())
            if not matches:
                return []
            target_id = matches[0].video_id
    items = [song_json(song) for song in services.catalog.radio(target_id)]
    annotate_songs(services, items)
    return items
