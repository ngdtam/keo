"""Non-destructive ReplayGain loudness measurement (via ffmpeg ebur128) and tag writing."""

from __future__ import annotations

import logging
import re
import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import Any

from keo.library import Library, inside_music
from keo.scan import refresh_song_cache

log = logging.getLogger(__name__)
Runner = Callable[..., subprocess.CompletedProcess[str]]
EBUR128_TIMEOUT_SECONDS = 60
REPLAYGAIN_REFERENCE_LUFS = -18.0
R128_REFERENCE_LUFS = -23.0

_INTEGRATED_RE = re.compile(r"\bI:\s*(-?\d+(?:\.\d+)?)\s*LUFS\b")
_PEAK_RE = re.compile(r"\bPeak:\s*(-?\d+(?:\.\d+)?)\s*dBFS\b")


def has_replaygain_tags(path: Path) -> bool:
    """Return True when ``path`` already carries ReplayGain / R128 track gain tags."""
    try:
        import mutagen
        from mutagen.mp3 import MP3
        from mutagen.mp4 import MP4
        from mutagen.oggopus import OggOpus

        audio = mutagen.File(str(path))
        if audio is None or getattr(audio, "tags", None) is None:
            return False
        tags = audio.tags
        if isinstance(audio, MP3):
            return any(k.upper() == "TXXX:REPLAYGAIN_TRACK_GAIN" for k in tags.keys())
        if isinstance(audio, MP4):
            return any(
                k.lower() == "----:com.apple.itunes:replaygain_track_gain" for k in tags.keys()
            )
        if isinstance(audio, OggOpus):
            return any(
                k.lower() in {"r128_track_gain", "replaygain_track_gain"} for k in tags.keys()
            )
        return any(k.lower() == "replaygain_track_gain" for k in tags.keys())
    except Exception:
        return False


def parse_ebur128_output(stderr: str) -> tuple[float, float] | None:
    """Parse ``(integrated_lufs, peak_linear)`` from ffmpeg ebur128 Summary stderr."""
    if not stderr:
        return None
    summary_idx = stderr.rfind("Summary:")
    section = stderr[summary_idx:] if summary_idx != -1 else stderr
    i_matches = _INTEGRATED_RE.findall(section)
    p_matches = _PEAK_RE.findall(section)
    if not i_matches:
        return None
    try:
        integrated_lufs = float(i_matches[-1])
        peak_dbfs = float(p_matches[-1]) if p_matches else 0.0
    except ValueError:
        return None
    peak_linear = max(0.0, 10.0 ** (peak_dbfs / 20.0))
    return integrated_lufs, peak_linear


def measure_loudness(
    path: Path,
    *,
    runner: Runner = subprocess.run,
) -> tuple[float, float] | None:
    """Measure ``(integrated_lufs, peak_linear)`` using ffmpeg's ebur128 filter."""
    binary = shutil.which("ffmpeg") or "ffmpeg"
    args = [
        binary,
        "-nostats",
        "-i",
        str(path),
        "-filter:a",
        "ebur128=peak=true",
        "-f",
        "null",
        "-",
    ]
    try:
        proc = runner(
            args,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=EBUR128_TIMEOUT_SECONDS,
        )
    except Exception:
        log.debug("ffmpeg ebur128 failed for %s", path, exc_info=True)
        return None
    if proc.returncode != 0:
        return None
    return parse_ebur128_output(proc.stderr or "")


def write_replaygain_tags(
    path: Path,
    integrated_lufs: float,
    peak_linear: float,
) -> bool:
    """Write container-appropriate ReplayGain (and R128 for Opus) track tags without re-encoding."""
    gain_db = REPLAYGAIN_REFERENCE_LUFS - integrated_lufs
    gain_str = f"{gain_db:+.2f} dB"
    peak_str = f"{max(0.0, peak_linear):.6f}"
    try:
        import mutagen
        from mutagen.flac import FLAC
        from mutagen.id3 import TXXX
        from mutagen.mp3 import MP3
        from mutagen.mp4 import MP4, MP4FreeForm
        from mutagen.oggopus import OggOpus
        from mutagen.oggvorbis import OggVorbis

        audio = mutagen.File(str(path))
        if audio is None:
            return False
        if isinstance(audio, MP3):
            if audio.tags is None:
                audio.add_tags()
            for key in list(audio.tags.keys()):
                if key.upper() in {"TXXX:REPLAYGAIN_TRACK_GAIN", "TXXX:REPLAYGAIN_TRACK_PEAK"}:
                    del audio.tags[key]
            audio.tags.add(TXXX(encoding=3, desc="REPLAYGAIN_TRACK_GAIN", text=gain_str))
            audio.tags.add(TXXX(encoding=3, desc="REPLAYGAIN_TRACK_PEAK", text=peak_str))
        elif isinstance(audio, MP4):
            if audio.tags is None:
                audio.add_tags()
            audio.tags["----:com.apple.iTunes:replaygain_track_gain"] = [
                MP4FreeForm(gain_str.encode("utf-8"))
            ]
            audio.tags["----:com.apple.iTunes:replaygain_track_peak"] = [
                MP4FreeForm(peak_str.encode("utf-8"))
            ]
        elif isinstance(audio, OggOpus):
            if audio.tags is None:
                audio.add_tags()
            r128_q78 = int(round((R128_REFERENCE_LUFS - integrated_lufs) * 256))
            audio.tags["R128_TRACK_GAIN"] = [str(r128_q78)]
            audio.tags["REPLAYGAIN_TRACK_GAIN"] = [gain_str]
            audio.tags["REPLAYGAIN_TRACK_PEAK"] = [peak_str]
        elif isinstance(audio, (FLAC, OggVorbis)) or hasattr(audio, "tags"):
            if audio.tags is None:
                audio.add_tags()
            audio.tags["REPLAYGAIN_TRACK_GAIN"] = [gain_str]
            audio.tags["REPLAYGAIN_TRACK_PEAK"] = [peak_str]
        else:
            return False
        audio.save()
        return True
    except Exception:
        log.debug("Could not write ReplayGain tags on %s", path, exc_info=True)
        return False


def tag_replaygain(
    path: Path,
    *,
    runner: Runner = subprocess.run,
    force: bool = False,
) -> bool:
    """Measure and write ReplayGain tags on ``path`` unless already present."""
    if not force and has_replaygain_tags(path):
        return False
    measured = measure_loudness(path, runner=runner)
    if measured is None:
        return False
    lufs, peak = measured
    return write_replaygain_tags(path, lufs, peak)


def backfill_replaygain(
    music_dir: Path,
    library: Library,
    *,
    runner: Runner = subprocess.run,
) -> tuple[int, int]:
    """Tag missing ReplayGain metadata across on-disk tracks; returns ``(tagged, skipped)``."""
    tagged = 0
    skipped = 0
    for song in library.list_songs():
        if not song.audio_path:
            continue
        path = Path(song.audio_path)
        if not path.is_file() or not inside_music(music_dir, path):
            continue
        if has_replaygain_tags(path):
            skipped += 1
            continue
        if tag_replaygain(path, runner=runner):
            tagged += 1
            refresh_song_cache(library, "song", str(song.id), path)
        else:
            skipped += 1
    return tagged, skipped
