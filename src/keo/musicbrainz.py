"""Rate-limited MusicBrainz and Cover Art Archive metadata client."""

from __future__ import annotations

import hashlib
import json
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

_BASE_URL = "https://musicbrainz.org/ws/2"
_CAA_COVER_URL = "https://coverartarchive.org/release-group/{rg_id}/front-250"
USER_AGENT = "keo/0.1.0 (https://github.com/ngdtam/keo)"
_MIN_INTERVAL = 1.05
_REQUEST_TIMEOUT = 15


class MusicBrainzError(Exception):
    """MusicBrainz or Cover Art Archive request failed."""


@dataclass(frozen=True)
class ReleaseGroup:
    rg_id: str
    title: str
    artist: str
    primary_type: str
    first_release_date: str
    cover_url: str


@dataclass(frozen=True)
class MBTrack:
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


def _default_fetch(url: str, headers: dict[str, str]) -> dict[str, Any]:
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=_REQUEST_TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _cover_url(rg_id: str) -> str:
    return _CAA_COVER_URL.format(rg_id=rg_id) if rg_id else ""


def _retry_after_seconds(exc: urllib.error.HTTPError) -> float:
    raw = exc.headers.get("Retry-After") if exc.headers else None
    if raw:
        try:
            return min(5.0, max(_MIN_INTERVAL, float(raw)))
        except ValueError:
            pass
    return _MIN_INTERVAL


def synthetic_mb_id(artist: str, title: str, recording_id: str | None = None) -> str:
    """Return a stable synthetic ``mb:`` identifier for MusicBrainz-sourced tracks."""
    rec = (recording_id or "").strip()
    if rec:
        return f"mb:{rec}"
    digest = hashlib.sha1(f"{artist}\0{title}".encode("utf-8")).hexdigest()[:12]
    return f"mb:{digest}"


def _artist_credit_name(credits: list[dict[str, Any]] | None) -> str:
    if not credits:
        return ""
    parts: list[str] = []
    for credit in credits:
        name = credit.get("name") or (credit.get("artist") or {}).get("name") or ""
        joinphrase = credit.get("joinphrase") or ""
        if name:
            parts.append(f"{name}{joinphrase}")
    return "".join(parts).strip()


def _parse_track_number(raw: Any, default: int = 0) -> int:
    if raw is None or isinstance(raw, bool):
        return default
    if isinstance(raw, int):
        return raw if raw > 0 else default
    try:
        num = int(str(raw).strip())
        return num if num > 0 else default
    except ValueError:
        return default


def _release_group(item: dict[str, Any], *, fallback_artist: str = "") -> ReleaseGroup:
    rg_id = item.get("id") or ""
    return ReleaseGroup(
        rg_id=rg_id,
        title=item.get("title") or "",
        artist=_artist_credit_name(item.get("artist-credit")) or fallback_artist,
        primary_type=item.get("primary-type") or "",
        first_release_date=item.get("first-release-date") or "",
        cover_url=_cover_url(rg_id),
    )


def _pick_best_release(releases: list[dict[str, Any]]) -> dict[str, Any] | None:
    candidates = [
        rel
        for rel in releases
        if any(medium.get("tracks") for medium in (rel.get("media") or []))
    ]
    if not candidates:
        return None
    # Prefer Official releases while keeping the first matching candidate on ties.
    return max(
        candidates,
        key=lambda rel: 1 if (rel.get("status") or "").casefold() == "official" else 0,
    )


def _pick_recording_release(releases: list[dict[str, Any]]) -> dict[str, Any]:
    if not releases:
        return {}

    def _score(rel: dict[str, Any]) -> tuple[int, int, int, int]:
        rg = rel.get("release-group") or {}
        has_rg = 1 if rg.get("id") else 0
        is_official = 1 if (rel.get("status") or "").casefold() == "official" else 0
        is_album = 1 if (rg.get("primary-type") or "").casefold() == "album" else 0
        no_secondary = 0 if rg.get("secondary-types") else 1
        return (has_rg, is_official, is_album, no_secondary)

    return max(releases, key=_score)


def _track_from_recording(rec: dict[str, Any]) -> MBTrack | None:
    recording_id = rec.get("id") or ""
    if not recording_id:
        return None
    rel = _pick_recording_release(rec.get("releases") or [])
    rg = rel.get("release-group") or {}
    rg_id = rg.get("id") or ""
    media = rel.get("media") or []

    track_number = 0
    track_count = 0
    for medium in media:
        count = medium.get("track-count")
        if isinstance(count, int) and count > 0:
            track_count += count
        if track_number == 0:
            for tr in medium.get("track") or medium.get("tracks") or []:
                track_number = _parse_track_number(tr.get("position") or tr.get("number"))
                if track_number:
                    break
    if track_count == 0 and isinstance(rel.get("track-count"), int):
        track_count = rel["track-count"]

    return MBTrack(
        recording_id=recording_id,
        title=rec.get("title") or "",
        artist=_artist_credit_name(rec.get("artist-credit")),
        album=rel.get("title") or rg.get("title") or "",
        rg_id=rg_id,
        album_type=(rg.get("primary-type") or "").lower(),
        track_number=track_number,
        track_count=track_count,
        cover_url=_cover_url(rg_id),
    )


class MusicBrainz:
    """Thread-safe, rate-limited client for MusicBrainz WS/2 and Cover Art Archive."""

    def __init__(
        self,
        fetcher: Callable[[str, dict[str, str]], dict[str, Any]] | None = None,
        sleep: Callable[[float], None] = time.sleep,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._fetcher = fetcher or _default_fetch
        self._sleep = sleep
        self._clock = clock
        self._lock = threading.Lock()
        self._last_request: float | None = None

    def _get(self, path: str, params: dict[str, Any]) -> dict[str, Any]:
        query = urllib.parse.urlencode(params)
        url = f"{_BASE_URL}/{path}?{query}"
        headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
        with self._lock:
            for attempt in range(3):
                if self._last_request is not None:
                    elapsed = self._clock() - self._last_request
                    if elapsed < _MIN_INTERVAL:
                        self._sleep(_MIN_INTERVAL - elapsed)
                try:
                    return self._fetcher(url, headers)
                except urllib.error.HTTPError as exc:
                    if exc.code in (429, 503) and attempt < 2:
                        retry_after = _retry_after_seconds(exc)
                        self._last_request = self._clock()
                        if retry_after > _MIN_INTERVAL:
                            self._sleep(retry_after - _MIN_INTERVAL)
                        continue
                    raise MusicBrainzError(f"MusicBrainz request failed: {exc}") from exc
                except (
                    urllib.error.URLError,
                    TimeoutError,
                    OSError,
                    ValueError,
                ) as exc:
                    raise MusicBrainzError(f"MusicBrainz request failed: {exc}") from exc
                finally:
                    self._last_request = self._clock()
        raise MusicBrainzError("MusicBrainz request failed: exhausted retries")

    def artist_release_groups(
        self, query: str, limit: int = 50
    ) -> tuple[str | None, str, list[ReleaseGroup]]:
        q = query.strip()
        if not q:
            return None, "", []
        artist_data = self._get("artist", {"query": q, "limit": 1, "fmt": "json"})
        artists = artist_data.get("artists") or []
        if not artists:
            return None, "", []
        artist = artists[0]
        mbid = artist.get("id") or ""
        if not mbid:
            return None, "", []
        artist_name = artist.get("name") or q
        rg_data = self._get("release-group", {"artist": mbid, "limit": limit, "fmt": "json"})
        groups = [
            _release_group(item, fallback_artist=artist_name)
            for item in (rg_data.get("release-groups") or [])
            if item.get("id")
        ]
        return mbid, artist_name, groups

    def release_group_tracks(
        self,
        rg_id: str,
        *,
        album_title: str = "",
        artist_name: str = "",
        album_type: str = "",
    ) -> list[MBTrack]:
        if not rg_id:
            return []
        data = self._get(
            "release",
            {
                "release-group": rg_id,
                "inc": "recordings artist-credits",
                "limit": 5,
                "fmt": "json",
            },
        )
        release = _pick_best_release(data.get("releases") or [])
        if release is None:
            return []

        raw_tracks = [
            (_parse_track_number(medium.get("position"), default=med_idx), tr)
            for med_idx, medium in enumerate(release.get("media") or [], start=1)
            for tr in (medium.get("tracks") or [])
        ]
        total = len(raw_tracks)
        resolved_album = album_title or release.get("title") or ""
        resolved_type = album_type or (
            (release.get("release-group") or {}).get("primary-type") or ""
        ).lower()
        fallback_artist = _artist_credit_name(release.get("artist-credit")) or artist_name
        cover = _cover_url(rg_id)

        tracks: list[MBTrack] = []
        for idx, (disc_number, tr) in enumerate(raw_tracks, start=1):
            recording = tr.get("recording") or {}
            recording_id = recording.get("id") or tr.get("id") or ""
            title = tr.get("title") or recording.get("title") or ""
            track_artist = (
                _artist_credit_name(tr.get("artist-credit"))
                or _artist_credit_name(recording.get("artist-credit"))
                or fallback_artist
            )
            track_number = _parse_track_number(tr.get("position") or tr.get("number"), default=idx)
            tracks.append(
                MBTrack(
                    recording_id=recording_id,
                    title=title,
                    artist=track_artist,
                    album=resolved_album,
                    rg_id=rg_id,
                    album_type=resolved_type,
                    track_number=track_number,
                    track_count=total,
                    cover_url=cover,
                    disc_number=disc_number,
                )
            )
        return tracks

    def search_albums(self, query: str, limit: int = 10) -> list[ReleaseGroup]:
        q = query.strip()
        if not q:
            return []
        data = self._get("release-group", {"query": q, "limit": limit, "fmt": "json"})
        return [
            _release_group(item)
            for item in (data.get("release-groups") or [])
            if item.get("id")
        ]

    def search_tracks(self, query: str, limit: int = 20) -> list[MBTrack]:
        q = query.strip()
        if not q:
            return []
        data = self._get("recording", {"query": q, "limit": limit, "fmt": "json"})
        return [
            track
            for rec in (data.get("recordings") or [])
            if (track := _track_from_recording(rec)) is not None
        ]
