"""Plain records passed between Kéo modules."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SongRow:
    video_id: str
    title: str
    artists: tuple[str, ...]
    album: str | None
    thumbnail_url: str | None = None
    duration_seconds: int | None = None

    @property
    def primary_artist(self) -> str:
        return self.artists[0] if self.artists else ""

    @property
    def all_artists(self) -> str:
        return ", ".join(self.artists)


@dataclass(frozen=True)
class PlaylistRef:
    playlist_id: str
    title: str
    thumbnail_url: str | None = None
    subtitle: str = ""


@dataclass(frozen=True)
class ChartArtistRef:
    channel_id: str
    name: str
    thumbnail_url: str | None = None
    subscribers: str = ""
    rank: str = ""
    trend: str = ""


@dataclass(frozen=True)
class MoodRef:
    params: str
    title: str


@dataclass(frozen=True)
class HistoryItem:
    video_id: str
    artist: str
    title: str
    played_label: str
    thumbnail_url: str | None = None
    album: str | None = None
