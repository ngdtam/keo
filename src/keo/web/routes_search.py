"""Search Deezer (albums + songs) with YouTube Music fallback."""

from __future__ import annotations

from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException, Request

from keo.catalog import CatalogError
from keo.deezer import DeezerError
from keo.match import artists_overlap, fold_diacritics, normalize
from keo.web.deps import annotate_songs, get_services, require_api, song_json

router = APIRouter(tags=["Search"])


def _annotate_search_results(
    services,
    songs: list[dict],
    albums: list[dict],
    artists: list[dict] | None = None,
) -> None:
    annotate_songs(services, songs)
    if not albums and not artists:
        return
    all_songs = services.library.list_songs()
    if albums:
        library_rgs = {s.mb_release_group_id for s in all_songs if s.mb_release_group_id}
        album_artists: dict[str, list[tuple[str, str]]] = {}
        for s in all_songs:
            if s.album:
                alb_key = fold_diacritics(normalize(s.album))
                if alb_key:
                    album_artists.setdefault(alb_key, []).append((s.artist, s.album_artist or ""))
        for alb in albums:
            rg_id = alb.get("rg_id") or ""
            alb_key = fold_diacritics(normalize(alb.get("title") or ""))
            alb_artist = alb.get("artist") or ""
            alb["in_library"] = (bool(rg_id) and rg_id in library_rgs) or any(
                artists_overlap(alb_artist, s_artist) or (s_aa and artists_overlap(alb_artist, s_aa))
                for s_artist, s_aa in album_artists.get(alb_key, ())
            )
    if artists:
        known_artists = {(s.artist, s.album_artist or "") for s in all_songs if s.artist or s.album_artist}
        for art in artists:
            art_name = art.get("name") or ""
            art["in_library"] = bool(art_name) and any(
                artists_overlap(art_name, s_artist) or (s_aa and artists_overlap(art_name, s_aa))
                for s_artist, s_aa in known_artists
            )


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
            "artists": [],
        }

    if source not in ("deezer", "musicbrainz"):
        raise HTTPException(status_code=400, detail="Invalid search source")

    try:
        artists = [asdict(a) for a in services.deezer.search_artists(q)]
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
                return {"source": "ytm", "songs": ytm_songs, "albums": [], "artists": []}
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    if not artists and not albums and not tracks and services.catalog.is_configured():
        try:
            ytm_songs = [song_json(song) for song in services.catalog.search(q)]
        except CatalogError:
            ytm_songs = []
        if ytm_songs:
            _annotate_search_results(services, ytm_songs, [])
            return {"source": "ytm", "songs": ytm_songs, "albums": [], "artists": []}

    _annotate_search_results(services, tracks, albums, artists)
    return {"source": "deezer", "songs": tracks, "albums": albums, "artists": artists}


@router.get("/api/suggestions", dependencies=[Depends(require_api)])
def api_suggestions(request: Request, q: str):
    return get_services(request).catalog.suggestions(q)
