"""Deezer Public API metadata client (zero-auth, fast album/track discovery)."""

from __future__ import annotations

import hashlib
import json
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from keo.core.catalog_grouping import is_placeholder_artist_cover
from keo.match import (
    _artists_close,
    artist_tokens,
    artists_overlap,
    clean_title,
    edition_flags,
    normalize,
    title_variants,
)

_BASE_URL = "https://api.deezer.com"
_USER_AGENT = "keo/0.1.0 (https://github.com/ngdtam/keo)"
_REQUEST_TIMEOUT = 15


class DeezerError(Exception):
    """Deezer Public API request failed."""


@dataclass(frozen=True)
class DeezerArtist:
    artist_id: str
    name: str
    picture_url: str
    nb_album: int = 0
    nb_fan: int = 0


@dataclass(frozen=True)
class DeezerAlbum:
    rg_id: str
    title: str
    artist: str
    primary_type: str
    first_release_date: str
    cover_url: str


@dataclass(frozen=True)
class DeezerTrack:
    recording_id: str
    title: str
    artist: str
    album: str
    rg_id: str
    album_type: str
    track_number: int
    track_count: int
    cover_url: str
    disc_number: int = 1
    preview_url: str = ""
    year: str = ""
    genre: str = ""


def synthetic_dz_id(artist: str, title: str, recording_id: str | None = None) -> str:
    """Return a stable synthetic ``dz:`` identifier for Deezer catalog tracks."""
    rec = (recording_id or "").strip()
    if rec:
        return f"dz:{rec}"
    digest = hashlib.sha1(f"{artist}\0{title}".encode("utf-8")).hexdigest()[:12]
    return f"dz:{digest}"


def _default_fetch(url: str) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=_REQUEST_TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8"))


class Deezer:
    """Metadata client for Deezer Public API returning DeezerAlbum and DeezerTrack shapes."""

    def __init__(
        self,
        fetcher: Callable[[str], dict[str, Any]] | None = None,
        *,
        min_interval: float | None = None,
    ) -> None:
        self._fetcher = fetcher or _default_fetch
        self._min_interval = (0.0 if fetcher is not None else 0.12) if min_interval is None else min_interval
        self._rate_lock = threading.Lock()
        self._next_allowed = 0.0

    def _get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        url = f"{_BASE_URL}/{path.lstrip('/')}"
        if params:
            url = f"{url}?{urllib.parse.urlencode(params)}"
        wait = 0.0
        with self._rate_lock:
            if self._min_interval > 0:
                now = time.monotonic()
                wait = max(0.0, self._next_allowed - now)
                self._next_allowed = max(now, self._next_allowed) + self._min_interval
        if wait > 0:
            time.sleep(wait)
        try:
            data = self._fetcher(url)
        except (
            urllib.error.HTTPError,
            urllib.error.URLError,
            TimeoutError,
            OSError,
            ValueError,
        ) as exc:
            raise DeezerError(f"Deezer request failed: {exc}") from exc
        if isinstance(data, dict) and isinstance(data.get("error"), dict):
            msg = data["error"].get("message") or data["error"].get("type") or "API error"
            raise DeezerError(f"Deezer API error: {msg}")
        return data

    def artist_release_groups(
        self, query: str, limit: int = 50
    ) -> tuple[str | None, str, list[DeezerAlbum]]:
        q = query.strip()
        if not q:
            return None, "", []
        artist_data = self._get("search/artist", {"q": q, "limit": 1})
        artists = artist_data.get("data") or []
        if not artists:
            return None, "", []
        artist = artists[0]
        aid = str(artist.get("id") or "")
        if not aid:
            return None, "", []
        artist_name = str(artist.get("name") or q)
        albums_data = self._get(f"artist/{aid}/albums", {"limit": limit})
        groups = [
            _album_to_rg(item, fallback_artist=artist_name)
            for item in (albums_data.get("data") or [])
            if item.get("id")
        ]
        return aid, artist_name, groups

    def artist_picture(self, query: str) -> str:
        """Return a Deezer portrait URL for the best matching artist, or ''."""
        q = query.strip()
        if not q or q.casefold() == "unknown artist":
            return ""
        data = self._get("search/artist", {"q": q, "limit": 5})
        for item in data.get("data") or []:
            cand_name = str(item.get("name") or "")
            if not cand_name or not _deezer_artist_matches(q, cand_name):
                continue
            url = str(item.get("picture_medium") or item.get("picture_big") or item.get("picture") or "")
            if is_placeholder_artist_cover(url):
                return ""
            return url
        return ""

    def release_group_tracks(
        self,
        rg_id: str,
        *,
        album_title: str = "",
        artist_name: str = "",
        album_type: str = "",
    ) -> list[DeezerTrack]:
        rid = (rg_id or "").strip()
        if not rid:
            return []
        data = self._get(f"album/{rid}")
        raw_tracks = ((data.get("tracks") or {}).get("data") or [])
        if not raw_tracks:
            return []
        total = len(raw_tracks)
        resolved_album = str(data.get("title") or "") or album_title
        resolved_type = (album_type or str(data.get("record_type") or "")).lower()
        # Deezer sometimes tags full albums as "single" (e.g. nb_tracks=14).
        if resolved_type == "single" and total > 6:
            resolved_type = "album"
        fallback_artist = str((data.get("artist") or {}).get("name") or artist_name)
        cover = str(data.get("cover_medium") or data.get("cover") or "")
        raw_date = str(data.get("release_date") or "").strip()
        year = raw_date[:4] if len(raw_date) >= 4 and raw_date[:4].isdigit() else ""
        genre_items = ((data.get("genres") or {}).get("data") or [])
        genre = next(
            (
                str(g.get("name") or "").strip()
                for g in genre_items
                if isinstance(g, dict) and str(g.get("name") or "").strip()
            ),
            "",
        )

        tracks: list[DeezerTrack] = []
        for idx, tr in enumerate(raw_tracks, start=1):
            tid = str(tr.get("id") or "")
            title = str(tr.get("title") or "")
            tr_artist = str((tr.get("artist") or {}).get("name") or fallback_artist)
            pos = tr.get("track_position")
            track_num = int(pos) if isinstance(pos, int) and pos > 0 else idx
            disc = tr.get("disk_number")
            disc_num = int(disc) if isinstance(disc, int) and disc > 0 else 1
            tracks.append(
                DeezerTrack(
                    recording_id=tid,
                    title=title,
                    artist=tr_artist,
                    album=resolved_album,
                    rg_id=rid,
                    album_type=resolved_type,
                    track_number=track_num,
                    track_count=total,
                    cover_url=cover,
                    disc_number=disc_num,
                    preview_url=str(tr.get("preview") or ""),
                    year=year,
                    genre=genre,
                )
            )
        return tracks

    def search_artists(self, query: str, limit: int = 6) -> list[DeezerArtist]:
        q = query.strip()
        if not q:
            return []
        data = self._get("search/artist", {"q": q, "limit": limit})
        artists: list[DeezerArtist] = []
        for item in (data.get("data") or []):
            aid = str(item.get("id") or "")
            name = str(item.get("name") or "")
            if not aid or not name:
                continue
            pic = str(item.get("picture_medium") or item.get("picture_big") or item.get("picture") or "")
            if is_placeholder_artist_cover(pic):
                pic = ""
            try:
                nb_album = int(item.get("nb_album") or 0)
            except (TypeError, ValueError):
                nb_album = 0
            try:
                nb_fan = int(item.get("nb_fan") or 0)
            except (TypeError, ValueError):
                nb_fan = 0
            artists.append(
                DeezerArtist(
                    artist_id=aid,
                    name=name,
                    picture_url=pic,
                    nb_album=nb_album,
                    nb_fan=nb_fan,
                )
            )
        return artists

    def search_albums(self, query: str, limit: int = 10) -> list[DeezerAlbum]:
        q = query.strip()
        if not q:
            return []
        data = self._get("search/album", {"q": q, "limit": limit})
        return [
            _album_to_rg(item)
            for item in (data.get("data") or [])
            if item.get("id")
        ]

    def search_tracks(self, query: str, limit: int = 20) -> list[DeezerTrack]:
        q = query.strip()
        if not q:
            return []
        data = self._get("search/track", {"q": q, "limit": limit})
        tracks: list[DeezerTrack] = []
        for item in (data.get("data") or []):
            tid = str(item.get("id") or "")
            if not tid:
                continue
            alb = item.get("album") or {}
            alb_id = str(alb.get("id") or "")
            tr_artist = str((item.get("artist") or {}).get("name") or "")
            pos = item.get("track_position")
            track_num = int(pos) if isinstance(pos, int) and pos > 0 else 1
            disc = item.get("disk_number")
            disc_num = int(disc) if isinstance(disc, int) and disc > 0 else 1
            tracks.append(
                DeezerTrack(
                    recording_id=tid,
                    title=str(item.get("title") or ""),
                    artist=tr_artist,
                    album=str(alb.get("title") or ""),
                    rg_id=alb_id,
                    album_type="",
                    track_number=track_num,
                    track_count=0,
                    cover_url=str(alb.get("cover_medium") or alb.get("cover") or ""),
                    disc_number=disc_num,
                    preview_url=str(item.get("preview") or ""),
                )
            )
        return tracks


def _album_to_rg(item: dict[str, Any], *, fallback_artist: str = "") -> DeezerAlbum:
    raw_type = str(item.get("record_type") or "album").lower()
    primary_type = "EP" if raw_type == "ep" else raw_type.capitalize()
    artist = str((item.get("artist") or {}).get("name") or fallback_artist)
    return DeezerAlbum(
        rg_id=str(item.get("id") or ""),
        title=str(item.get("title") or ""),
        artist=artist,
        primary_type=primary_type,
        first_release_date=str(item.get("release_date") or ""),
        cover_url=str(item.get("cover_medium") or item.get("cover") or ""),
    )


_QUERY_ARTIST_SPLIT = re.compile(r"[,&+]|//")
_QUERY_FEAT_TAIL = re.compile(r"\s+(?:feat|ft)\.?\b.*$", re.IGNORECASE)
_QUERY_ACRONYM_TAIL = re.compile(r"\s*\(([^()]{2,10})\)\s*$")


def _looks_like_album_track(track: DeezerTrack) -> bool:
    alb = (track.album or "").strip()
    if not alb or alb.casefold() == "single":
        return False
    return normalize(alb) != normalize(track.title)


def _deezer_artist_matches(artist: str, cand_artist: str) -> bool:
    if artists_overlap(artist, cand_artist):
        return True
    lt = artist_tokens(artist)
    rt = artist_tokens(cand_artist)
    return any(
        not edition_flags(a)
        and not edition_flags(b)
        and min(len(a), len(b)) >= 3
        and _artists_close(a, b)
        for a in lt
        for b in rt
    )


def match_deezer_track(
    deezer: Any, artist: str, title: str, *, album: str = ""
) -> DeezerTrack | None:
    """Find a clean Deezer album/track match for an untagged, MV-titled, or compilation song."""
    if deezer is None or edition_flags(title):
        return None
    cleaned = clean_title(title, artist)
    if not cleaned:
        return None

    primary_artist = _QUERY_ARTIST_SPLIT.split(artist, maxsplit=1)[0].strip()
    query_title = _QUERY_FEAT_TAIL.sub("", cleaned).strip() or cleaned
    acronym = _QUERY_ACRONYM_TAIL.search(query_title)
    if acronym and acronym.group(1).strip().isalpha() and acronym.group(1).strip().isupper():
        query_title = query_title[: acronym.start()].strip() or query_title
    query = f"{primary_artist} {query_title}".strip()

    try:
        candidates: list[DeezerTrack] = deezer.search_tracks(query, limit=15)
    except Exception:
        return None

    want_titles = title_variants(title, artist)
    if not want_titles:
        return None

    matched = [
        cand
        for cand in candidates
        if cand.title
        and not edition_flags(cand.title)
        and (want_titles & title_variants(cand.title, cand.artist))
        and _deezer_artist_matches(artist, cand.artist)
    ]
    if not matched and album.strip() and len(query_title.split()) >= 2:
        try:
            fallback_candidates: list[DeezerTrack] = deezer.search_tracks(query_title, limit=15)
        except Exception:
            return None
        matched = [
            cand
            for cand in fallback_candidates
            if cand.title
            and not edition_flags(cand.title)
            and (want_titles & title_variants(cand.title, cand.artist))
            and _deezer_artist_matches(album, cand.artist)
        ]
    if not matched:
        return None

    ranked = sorted(
        enumerate(matched),
        key=lambda pair: (0 if _looks_like_album_track(pair[1]) else 1, pair[0]),
    )
    best = ranked[0][1]

    resolved_album_candidates = [cand for _, cand in ranked if _looks_like_album_track(cand)][:2]
    for cand in resolved_album_candidates or [best]:
        if not cand.rg_id:
            continue
        try:
            rg_tracks = deezer.release_group_tracks(cand.rg_id)
        except Exception:
            rg_tracks = []
        hit = next(
            (
                tr
                for tr in rg_tracks
                if (cand.recording_id and tr.recording_id == cand.recording_id)
                or (want_titles & title_variants(tr.title, tr.artist))
            ),
            None,
        )
        if hit is not None:
            if hit.album_type.lower() in {"album", "ep"} or cand == best:
                return hit
    return best
