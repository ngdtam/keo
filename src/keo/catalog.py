"""YouTube Music lookups through ytmusicapi, returned as plain records."""

from __future__ import annotations

import json
import re
import threading
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any, TypeVar

from ytmusicapi import OAuthCredentials, YTMusic
from ytmusicapi.helpers import get_authorization, initialize_headers
from ytmusicapi.navigation import (
    CAROUSEL_CONTENTS,
    GRID_ITEMS,
    NAVIGATION_BROWSE_ID,
    SECTION_LIST,
    SINGLE_COLUMN_TAB,
    THUMBNAIL_RENDERER,
    TITLE,
    TITLE_TEXT,
    nav,
)

from keo.records import ChartArtistRef, HistoryItem, MoodRef, PlaylistRef, SongRow

T = TypeVar("T")
CHART_CAROUSELS = ("daily", "weekly", "videos", "genres", "languages")
MOOD_SECTION_PATHS = (
    ("gridRenderer", GRID_ITEMS),
    ("musicCarouselShelfRenderer", CAROUSEL_CONTENTS),
    ("musicImmersiveCarouselShelfRenderer", ["musicImmersiveCarouselShelfRenderer", "contents"]),
)


_UNCONFIGURED_MSG = "YouTube Music is not configured yet. Set it up in Setup or Settings."
# ytmusicapi puts OMV/UGC view counts ("30M views") in artists with id=None
_VIEW_COUNT_RE = re.compile(r"^\d[\d.,]*\s*[KMB]?\s+views?$", re.IGNORECASE)


class CatalogError(Exception):
    """YouTube Music failed or rejected the request."""


def open_ytmusic(auth_path: Path, client_id: str, client_secret: str) -> YTMusic:
    auth = json.loads(auth_path.read_text(encoding="utf-8"))
    if "refresh_token" in auth:
        credentials = OAuthCredentials(client_id=client_id, client_secret=client_secret)
        return YTMusic(str(auth_path), language="en", oauth_credentials=credentials)
    return YTMusic(str(auth_path), language="en")


def browser_json_from_cookies_txt(raw: str, *, authuser: str = "0") -> str:
    """Build ytmusicapi browser.json contents from a Netscape cookies.txt string."""
    authuser_clean = authuser.strip() or "0"
    if not authuser_clean.isdigit():
        raise ValueError("authuser must be a non-negative integer")

    pairs: dict[str, str] = {}
    music_pairs: dict[str, str] = {}
    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("#HttpOnly_"):
            stripped = stripped.removeprefix("#HttpOnly_")
        elif stripped.startswith("#"):
            continue
        parts = stripped.split("\t")
        if len(parts) < 7:
            continue
        domain = parts[0].strip().lstrip(".").lower()
        if domain != "youtube.com" and not domain.endswith(".youtube.com"):
            continue
        name = parts[5].strip()
        if not name:
            continue
        value = parts[6]
        if domain == "music.youtube.com":
            music_pairs[name] = value
        else:
            pairs[name] = value

    merged = {**pairs, **music_pairs}
    sapisid = merged.get("__Secure-3PAPISID")
    if not sapisid:
        raise ValueError(
            "cookies.txt is missing __Secure-3PAPISID - export cookies from music.youtube.com while signed in."
        )

    headers = dict(initialize_headers())
    headers["cookie"] = "; ".join(f"{k}={v}" for k, v in merged.items())
    headers["x-goog-authuser"] = authuser_clean
    headers["authorization"] = get_authorization(f"{sapisid} https://music.youtube.com")
    return json.dumps(headers, indent=2, sort_keys=True)


class Catalog:
    def __init__(self, ytm: Any = None) -> None:
        self._lock = threading.RLock()
        self._ytm = ytm

    def is_configured(self) -> bool:
        with self._lock:
            return self._ytm is not None

    def use(self, ytm: Any) -> None:
        with self._lock:
            self._ytm = ytm

    def _require_ytm(self) -> Any:
        with self._lock:
            ytm = self._ytm
        if ytm is None:
            raise CatalogError(_UNCONFIGURED_MSG)
        return ytm

    def search(self, query: str) -> list[SongRow]:
        ytm = self._require_ytm()
        return _songs(self._call(ytm.search, query, filter="songs", limit=20))

    def suggestions(self, query: str) -> list[str]:
        ytm = self._require_ytm()
        return list(self._call(ytm.get_search_suggestions, query))

    def charts_full(self, country: str = "VN") -> tuple[list[PlaylistRef], list[ChartArtistRef]]:
        ytm = self._require_ytm()
        data = self._call(ytm.get_charts, country or "VN")
        playlists = [
            PlaylistRef(
                item["playlistId"],
                item.get("title") or "",
                thumbnail_url=_best_thumb(item.get("thumbnails")),
            )
            for key in CHART_CAROUSELS
            for item in data.get(key) or []
            if item.get("playlistId")
        ]
        artists = [
            ChartArtistRef(
                channel_id=item["browseId"],
                name=item.get("title") or "",
                thumbnail_url=_best_thumb(item.get("thumbnails")),
                subscribers=str(item.get("subscribers") or ""),
                rank=str(item.get("rank") or ""),
                trend=str(item.get("trend") or ""),
            )
            for item in data.get("artists") or []
            if item.get("browseId")
        ]
        return playlists, artists

    def charts(self, country: str = "VN") -> list[PlaylistRef]:
        return self.charts_full(country)[0]

    def moods(self) -> dict[str, list[MoodRef]]:
        ytm = self._require_ytm()
        data = self._call(ytm.get_mood_categories)
        return {
            section: [MoodRef(item["params"], item["title"]) for item in items]
            for section, items in data.items()
        }

    def mood_playlists(self, params: str) -> list[PlaylistRef]:
        ytm = self._require_ytm()
        # ytmusicapi.get_mood_playlists crashes on genre pages that include Songs or Music videos.
        if isinstance(ytm, YTMusic):
            data = self._call(
                ytm._send_request,
                "browse",
                {"browseId": "FEmusic_moods_and_genres_category", "params": params},
            )
            return _mood_playlists_from_browse(data)
        return [
            PlaylistRef(
                item["playlistId"],
                item.get("title") or "",
                thumbnail_url=_best_thumb(item.get("thumbnails")),
                subtitle=str(item.get("description") or ""),
            )
            for item in self._call(ytm.get_mood_playlists, params)
            if item.get("playlistId")
        ]

    def playlist(self, playlist_id: str, *, limit: int | None = 100) -> tuple[str, list[SongRow]]:
        ytm = self._require_ytm()
        if playlist_id in {"LM", "liked"}:
            liked_limit = 1000 if (limit is None or limit <= 0) else limit
            data = self._call(ytm.get_liked_songs, limit=liked_limit)
            return data.get("title") or "Liked Music", _songs(data.get("tracks") or [])
        pl_limit = None if (limit is None or limit <= 0) else limit
        data = self._call(ytm.get_playlist, playlist_id, limit=pl_limit)
        return data.get("title") or "", _songs(data.get("tracks") or [])

    def find_artist(self, query: str) -> tuple[str, str] | None:
        ytm = self._require_ytm()
        results = self._call(ytm.search, query, filter="artists", limit=1)
        for item in results:
            cid = item.get("browseId")
            name = item.get("artist") or ""
            if cid:
                return cid, name or cid
        return None

    def artist_releases(self, channel_id: str) -> tuple[str, list[SongRow]]:
        ytm = self._require_ytm()
        data = self._call(ytm.get_artist, channel_id)
        name = data.get("name") or ""
        seen: set[str] = set()
        songs: list[SongRow] = []

        def _add(rows: list[SongRow]) -> None:
            for row in rows:
                if row.video_id in seen:
                    continue
                seen.add(row.video_id)
                if not row.artists and name:
                    row = SongRow(row.video_id, row.title, (name,), row.album)
                songs.append(row)

        _add(_songs((data.get("songs") or {}).get("results") or []))
        releases = [
            *((data.get("singles") or {}).get("results") or [])[:3],
            *((data.get("albums") or {}).get("results") or [])[:2],
        ]
        for rel in releases:
            bid = rel.get("browseId")
            if not bid:
                continue
            album = self._call(ytm.get_album, bid)
            _add(_songs(album.get("tracks") or []))
        return name, songs

    def radio(self, video_id: str) -> list[SongRow]:
        ytm = self._require_ytm()
        data = self._call(ytm.get_watch_playlist, videoId=video_id, limit=25)
        return _songs(data.get("tracks") or [])

    def history(self) -> list[HistoryItem]:
        ytm = self._require_ytm()
        items = []
        for item in self._call(ytm.get_history):
            song = _song(item)
            if song is not None:
                items.append(
                    HistoryItem(
                        song.video_id,
                        song.all_artists,
                        song.title,
                        item.get("played") or "",
                        thumbnail_url=song.thumbnail_url,
                        album=song.album,
                    )
                )
        return items

    def _call(self, fn: Callable[..., T], *args: Any, **kwargs: Any) -> T:
        with self._lock:
            ytm = self._ytm
            if ytm is None:
                raise CatalogError(_UNCONFIGURED_MSG)
            try:
                return fn(*args, **kwargs)
            except Exception as exc:
                raise CatalogError(f"YouTube Music request failed: {exc}") from exc


def _parse_duration(item: dict[str, Any]) -> int | None:
    raw_sec = item.get("duration_seconds")
    if isinstance(raw_sec, int) and raw_sec > 0:
        return raw_sec
    raw_str = item.get("duration")
    if not isinstance(raw_str, str) or ":" not in raw_str:
        return None
    parts = raw_str.strip().split(":")
    try:
        nums = [int(p) for p in parts]
    except ValueError:
        return None
    if len(nums) == 2:
        return nums[0] * 60 + nums[1]
    if len(nums) == 3:
        return nums[0] * 3600 + nums[1] * 60 + nums[2]
    return None


def _song(item: dict[str, Any]) -> SongRow | None:
    video_id = item.get("videoId")
    if not video_id:
        return None
    artists = tuple(
        a["name"]
        for a in item.get("artists") or []
        if a.get("name") and not (a.get("id") is None and _VIEW_COUNT_RE.match(a["name"].strip()))
    )
    album = item.get("album")
    thumbs = item.get("thumbnails") or []
    thumb_url = thumbs[-1].get("url") if thumbs and isinstance(thumbs[-1], dict) else None
    return SongRow(
        video_id=video_id,
        title=item.get("title") or "",
        artists=artists,
        album=album.get("name") if isinstance(album, dict) else None,
        thumbnail_url=thumb_url,
        duration_seconds=_parse_duration(item),
    )


def _songs(items: Iterable[dict[str, Any]]) -> list[SongRow]:
    return [song for song in map(_song, items) if song is not None]


def _best_thumb(thumbnails: Any) -> str | None:
    if not isinstance(thumbnails, list) or not thumbnails:
        return None
    last = thumbnails[-1]
    return last.get("url") if isinstance(last, dict) else None


def _mood_playlists_from_browse(response: dict[str, Any]) -> list[PlaylistRef]:
    playlists: list[PlaylistRef] = []
    for section in nav(response, SINGLE_COLUMN_TAB + SECTION_LIST, none_if_absent=True) or []:
        items = next(
            (nav(section, path, none_if_absent=True) or [] for key, path in MOOD_SECTION_PATHS if key in section),
            (),
        )
        for item in items:
            renderer = item.get("musicTwoRowItemRenderer")
            if not renderer:
                continue
            browse_id = nav(renderer, TITLE + NAVIGATION_BROWSE_ID, none_if_absent=True)
            if not isinstance(browse_id, str) or not browse_id.startswith("VL"):
                continue
            title = nav(renderer, TITLE_TEXT, none_if_absent=True) or ""
            thumb = _best_thumb(nav(renderer, THUMBNAIL_RENDERER, none_if_absent=True))
            subtitle = "".join(
                str(r.get("text") or "")
                for r in (renderer.get("subtitle") or {}).get("runs") or []
                if isinstance(r, dict)
            ).strip()
            playlists.append(PlaylistRef(browse_id[2:], title, thumbnail_url=thumb, subtitle=subtitle))
    return playlists
