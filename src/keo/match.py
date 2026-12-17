"""Decide whether a YouTube Music song and a Spotify result are the same song."""

from __future__ import annotations

import re
import unicodedata
from typing import NamedTuple

_FEAT_GROUP = re.compile(r"[(\[]\s*(?:feat|ft)\b[^)\]]*[)\]]")
_FEAT_TAIL = re.compile(r"\s(?:feat|ft)\b.*$")
_WITH_GROUP = re.compile(r"[(\[]\s*with\s+[^)\]]+[)\]]", re.IGNORECASE)
_OST_PAREN = re.compile(
    r"\s*[(\[][^)\]]*\b(?:theme\s+song\s+from|original\s+(?:motion\s+picture\s+)?soundtrack|ost)\b[^)\]]*[)\]]",
    re.IGNORECASE,
)
_ARTIST_SPLIT = re.compile(r"[,&+]|//|\s+x\s+|\b(?:feat|ft)\.?\b", re.IGNORECASE)
_ARTIST_PAREN_TAIL = re.compile(r"\s+[(\[][^)\]]+[)\]]\s*$")
_NON_LATIN_SCRIPT = re.compile(r"\d*[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]+")
_LATIN_CHAR = re.compile(r"[A-Za-z]")
_DASH_SPLIT = re.compile(r"\s+[-–—]\s+")
_ACRONYM_PAREN_TAIL = re.compile(r"\s*\(([^()]{2,10})\)\s*$")
_ALBUM_SUBTITLE_RE = re.compile(r"\s*[:\-–—]\s+.*$|\s*[\(\[].*?[\)\]]\s*$")
# YouTube MV/audio noise that does not overlap with _EDITION_PATTERNS
_MV_PIPE_TAIL = re.compile(r"\s+\|.*$")
_MV_BRACKET_NOISE = re.compile(
    r"\s*[(\[](?:[^)\]]*\b(?:official(?:\s+music)?\s+video|lyrics?\s+video|official\s+audio|visualizer|mini\s+album)\b[^)\]]*|mv)[)\]]",
    re.IGNORECASE,
)


def _side_matches_artist(side: str, artist: str) -> bool:
    if not side or not artist or edition_flags(side):
        return False
    if artists_overlap(artist, side):
        return True
    lt = artist_tokens(artist)
    rt = artist_tokens(side)
    if lt & rt:
        return True
    return any(
        not edition_flags(a)
        and not edition_flags(b)
        and min(len(a), len(b)) >= 3
        and _artists_close(a, b)
        for a in lt
        for b in rt
    )


def clean_title(title: str, artist: str = "") -> str:
    """Strip YouTube MV suffixes and redundant 'Artist - ' prefixes/suffixes without touching edition tags."""
    cleaned = _MV_PIPE_TAIL.sub("", title)
    cleaned = _MV_BRACKET_NOISE.sub("", cleaned)
    if artist:
        parts = _DASH_SPLIT.split(cleaned, maxsplit=1)
        if len(parts) == 2:
            left, right = parts[0].strip(), parts[1].strip()
            if _side_matches_artist(left, artist) and right:
                cleaned = right
            elif _side_matches_artist(right, artist) and left:
                cleaned = left
    return " ".join(cleaned.split())


def is_mv_title(title: str, artist: str = "") -> bool:
    """Return True when *title* carries YouTube MV/lyrics/channel-artist clutter."""
    return bool(
        _MV_PIPE_TAIL.search(title)
        or _MV_BRACKET_NOISE.search(title)
        or clean_title(title, artist) != " ".join(title.split())
    )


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
        "acoustic",
        "beat",
        "bootleg",
        "mashup",
        "lofi",
        "lo-fi",
        "phiên bản",
        "sped up",
        "nightcore",
        "slowed",
        "1 hour",
        "10 hours",
    )
)


_EDITION_WORDS = frozenset(
    {w for label, _ in _EDITION_PATTERNS for w in label.split()}
    | {"ver", "version", "acoustic", "edit", "mix"}
)
_SEQUEL_WORDS = frozenset({"part", "pt", "vol", "ii", "iii", "iv", "intro", "outro", "interlude"})


def edition_flags(title: str) -> tuple[str, ...]:
    """Return probable alternate-edition markers found in a track title."""
    return tuple(label for label, pat in _EDITION_PATTERNS if pat.search(title))


def is_synthetic_id(video_id: str | None) -> bool:
    """Return True for synthetic catalog IDs (Deezer) that are not YouTube video IDs."""
    return bool(video_id) and video_id.startswith("dz:")


def _artists_close(left: str, right: str) -> bool:
    if not left or not right:
        return False
    shorter, longer = sorted((left, right), key=len)
    return f" {shorter} " in f" {longer} "


def artist_tokens(artist: str) -> set[str]:
    """Return diacritic-folded normalized artist tokens, stripping trailing native/group aliases."""
    base = _ARTIST_PAREN_TAIL.sub("", artist).strip() or artist
    return {
        norm
        for part in _ARTIST_SPLIT.split(base)
        if (norm := fold_diacritics(normalize(part)))
    }


def artists_overlap(left: str, right: str) -> bool:
    """Return True if two artist credits share a normalized artist or safe stage-name alias."""
    if not left or not right:
        return False
    fl = fold_diacritics(normalize(left))
    fr = fold_diacritics(normalize(right))
    if not fl or not fr:
        return False
    if fl == fr:
        return True
    lt = artist_tokens(left)
    rt = artist_tokens(right)
    if lt & rt:
        return True
    for a in lt:
        if edition_flags(a):
            continue
        for b in rt:
            if not edition_flags(b) and min(len(a), len(b)) >= 4 and _artists_close(a, b):
                return True
    return False


def title_variants(title: str, artist: str = "") -> set[str]:
    """Return diacritic-folded normalized title keys for matching across catalog metadata variants."""
    cleaned = clean_title(title, artist)
    stripped = _OST_PAREN.sub("", _WITH_GROUP.sub(" ", cleaned)).strip() or cleaned
    candidates = [cleaned, stripped]
    acronym_match = _ACRONYM_PAREN_TAIL.search(stripped)
    if acronym_match:
        inner = acronym_match.group(1).strip()
        without_acronym = stripped[: acronym_match.start()].strip()
        if (
            without_acronym
            and inner.isalpha()
            and inner.isupper()
            and inner.casefold() not in (_EDITION_WORDS | {"vip", "demo", "full", "raw"})
            and edition_flags(without_acronym) == edition_flags(stripped)
        ):
            candidates.append(without_acronym)
    keys = {
        k
        for raw in candidates
        if (k := fold_diacritics(normalize(raw)))
    }
    if _NON_LATIN_SCRIPT.search(stripped) and _LATIN_CHAR.search(stripped):
        latin_only = _NON_LATIN_SCRIPT.sub(" ", stripped)
        latin_key = fold_diacritics(normalize(latin_only))
        if (
            len(latin_key) >= 4
            and edition_flags(stripped) == edition_flags(latin_only)
            and any(w not in _EDITION_WORDS for w in latin_key.split())
        ):
            keys.add(latin_key)
    return keys


def album_base(album: str) -> str:
    """Return diacritic-folded normalized album title with trailing subtitles or parentheticals stripped."""
    raw = album.strip()
    base = _ALBUM_SUBTITLE_RE.sub("", raw).strip() or raw
    return fold_diacritics(normalize(base))


def albums_match(left: str, right: str) -> bool:
    """Return True when two album titles match directly or via base title (ignoring subtitles/editions)."""
    lf = fold_diacritics(normalize(left))
    rf = fold_diacritics(normalize(right))
    if not lf or not rf:
        return False
    if lf == rf:
        return True
    lb = album_base(left)
    rb = album_base(right)
    return lb == rf or rb == lf or (len(lb) >= 3 and lb == rb)


def titles_subsequence_match(left: str, right: str) -> bool:
    """Return True when two >=4-word titles share edition flags and differ by <=2 non-sequel tokens in order."""
    if edition_flags(left) != edition_flags(right):
        return False
    lt = fold_diacritics(normalize(clean_title(left))).split()
    rt = fold_diacritics(normalize(clean_title(right))).split()
    if min(len(lt), len(rt)) < 4 or abs(len(lt) - len(rt)) > 2:
        return False
    shorter, longer = (lt, rt) if len(lt) <= len(rt) else (rt, lt)
    si = 0
    extras: list[str] = []
    for tok in longer:
        if si < len(shorter) and tok == shorter[si]:
            si += 1
        else:
            extras.append(tok)
    if si != len(shorter):
        return False
    return not any(tok in _SEQUEL_WORDS or any(c.isdigit() for c in tok) for tok in extras)


def artist_matches_song(
    artist: str,
    album: str,
    title: str,
    db_artist: str,
    db_album_artist: str,
    db_title: str,
) -> bool:
    """Return True if artist overlaps song artist/album_artist, or compilation album names the song artist."""
    if artists_overlap(artist, db_artist) or (
        db_album_artist and artists_overlap(artist, db_album_artist)
    ):
        return True
    if album and edition_flags(title) == edition_flags(db_title):
        return artists_overlap(album, db_artist) or bool(
            db_album_artist and artists_overlap(album, db_album_artist)
        )
    return False
