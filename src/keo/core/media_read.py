"""Pure read-only media helpers shared across manager and player modes."""

from __future__ import annotations

import logging
import re
from pathlib import Path

log = logging.getLogger(__name__)

_LRC_LINE_RE = re.compile(r"^\[\d{2}:\d{2}(?:\.\d{1,3})?\]", re.M)
_LRC_PREFIX_RE = re.compile(r"^(?:\[\d{2}:\d{2}(?:\.\d{1,3})?\]\s*)+")
_LRC_HEADER_RE = re.compile(r"^\[(?:ar|ti|al|au|by|re|ve|length|offset):[^\]]*\]$", re.I)


def read_audio_duration(path: Path) -> float | None:
    """Return audio duration in seconds using Mutagen, or ``None`` if unavailable."""
    try:
        import mutagen

        audio = mutagen.File(str(path))
    except Exception:
        return None
    info = getattr(audio, "info", None) if audio is not None else None
    length = getattr(info, "length", None) if info is not None else None
    if isinstance(length, (int, float)) and length > 0:
        return float(length)
    return None


def song_duration_seconds(
    audio_details: tuple[tuple[str, str], ...],
    path: Path | None = None,
) -> int | None:
    """Parse duration in seconds from cached ``audio_details``, with optional disk fallback."""
    for key, raw in audio_details:
        if str(key).strip().casefold() != "duration":
            continue
        text = str(raw).strip()
        if not text:
            continue
        if ":" in text:
            parts = text.split(":")
            try:
                nums = [float(p) for p in parts]
            except ValueError:
                continue
            if len(nums) == 2:
                total = nums[0] * 60 + nums[1]
            elif len(nums) == 3:
                total = nums[0] * 3600 + nums[1] * 60 + nums[2]
            else:
                continue
            if total > 0:
                return int(round(total))
        else:
            try:
                total = float(text.split()[0])
            except ValueError:
                continue
            if total > 0:
                return int(round(total))
    if path is not None:
        length = read_audio_duration(path)
        if length is not None and length > 0:
            return int(round(length))
    return None


def is_synced_lrc(text: str) -> bool:
    """Return True when ``text`` contains timestamped LRC lines."""
    return bool(_LRC_LINE_RE.search(text or ""))


def strip_lrc_timestamps(text: str) -> str:
    """Strip LRC timestamps and metadata header lines into plain lyrics text."""
    lines: list[str] = []
    for raw in (text or "").splitlines():
        stripped = raw.strip()
        if _LRC_HEADER_RE.match(stripped):
            continue
        lines.append(_LRC_PREFIX_RE.sub("", stripped))
    return "\n".join(lines).strip()


def read_lyrics(path: Path) -> tuple[str, str]:
    """Return ``(text, source)`` from a ``.lrc`` sidecar or embedded tags, else ``("", "")``."""
    lrc_path = path.with_suffix(".lrc")
    if lrc_path.is_file():
        try:
            text = lrc_path.read_text(encoding="utf-8", errors="replace").strip()
            if text:
                return (text + "\n", "lrc")
        except OSError:
            pass
    try:
        import mutagen
        from mutagen.flac import FLAC
        from mutagen.mp3 import MP3
        from mutagen.mp4 import MP4
        from mutagen.oggopus import OggOpus
        from mutagen.oggvorbis import OggVorbis

        audio = mutagen.File(str(path))
        tags = getattr(audio, "tags", None)
        if audio is None or not tags:
            return ("", "")
        if isinstance(audio, MP4):
            vals = tags.get("\xa9lyr") or []
            text = str(vals[0]).strip() if vals else ""
        elif isinstance(audio, MP3):
            frames = tags.getall("USLT") if hasattr(tags, "getall") else []
            text = str(frames[0].text).strip() if frames else ""
        elif isinstance(audio, (FLAC, OggOpus, OggVorbis)):
            vals = tags.get("lyrics") or tags.get("LYRICS") or []
            text = str(vals[0]).strip() if vals else ""
        else:
            return ("", "")
        if text:
            return (text + "\n", "embedded")
    except Exception:
        log.debug("Could not read embedded lyrics from %s", path, exc_info=True)
    return ("", "")
