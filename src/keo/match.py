"""Decide whether a YouTube Music song and a Spotify result are the same song."""

from __future__ import annotations

import re
import unicodedata
from typing import NamedTuple

_FEAT_GROUP = re.compile(r"[(\[]\s*(?:feat|ft)\b[^)\]]*[)\]]")
_FEAT_TAIL = re.compile(r"\s(?:feat|ft)\b.*$")
# YouTube MV/audio noise that does not overlap with _EDITION_PATTERNS
_MV_PIPE_TAIL = re.compile(r"\s+\|.*$")
_MV_BRACKET_NOISE = re.compile(
    r"\s*[(\[](?:[^)\]]*\b(?:official(?:\s+music)?\s+video|lyric\s+video|official\s+audio|visualizer|mini\s+album)\b[^)\]]*|mv)[)\]]",
    re.IGNORECASE,
)


def clean_title(title: str, artist: str = "") -> str:
    """Strip YouTube MV suffixes and redundant 'Artist - ' prefixes without touching edition tags."""
    cleaned = _MV_PIPE_TAIL.sub("", title)
    cleaned = _MV_BRACKET_NOISE.sub("", cleaned)
    if artist and " - " in cleaned:
        prefix, rest = cleaned.split(" - ", 1)
        if _artists_close(normalize(artist), normalize(prefix)):
            cleaned = rest
    return " ".join(cleaned.split())


class Name(NamedTuple):
    artist: str
    title: str


def fold_diacritics(text: str) -> str:
    """Casefold text and strip diacritics, including Vietnamese đ/Đ."""
    stripped = "".join(
        ch for ch in unicodedata.normalize("NFD", text)
        if unicodedata.category(ch) != "Mn"
    )
    return unicodedata.normalize("NFC", stripped).replace("đ", "d").replace("Đ", "d").casefold()


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).casefold()
    text = _FEAT_GROUP.sub(" ", text)
    text = _FEAT_TAIL.sub("", text)
    text = "".join(ch for ch in text if ch.isalnum() or ch.isspace())
    return " ".join(text.split())


def is_close(heard: Name, candidate: Name) -> bool:
    return normalize(clean_title(heard.title, heard.artist)) == normalize(
        clean_title(candidate.title, candidate.artist)
    ) and _artists_close(normalize(heard.artist), normalize(candidate.artist))


_EDITION_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (label, re.compile(rf"\b{re.escape(label)}\b", re.IGNORECASE))
    for label in (
        "live",
        "remix",
        "cover",
        "karaoke",
        "instrumental",
        "sped up",
        "nightcore",
        "slowed",
        "1 hour",
        "10 hours",
    )
)


def edition_flags(title: str) -> tuple[str, ...]:
    """Return probable alternate-edition markers found in a track title."""
    return tuple(label for label, pat in _EDITION_PATTERNS if pat.search(title))


def is_synthetic_id(video_id: str | None) -> bool:
    """Return True for synthetic catalog IDs (MusicBrainz / Deezer) that are not YouTube video IDs."""
    return bool(video_id) and video_id.startswith(("mb:", "dz:"))


def _artists_close(left: str, right: str) -> bool:
    if not left or not right:
        return False
    shorter, longer = sorted((left, right), key=len)
    return f" {shorter} " in f" {longer} "
