"""Download audio natively from YouTube via yt-dlp."""

from __future__ import annotations

import json
import logging
import re
import shutil
import subprocess
import threading
import urllib.parse
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from keo.match import is_synthetic_id
from keo.spotdl_cmd import run_tracked_subprocess, terminate_proc

log = logging.getLogger(__name__)
_ACTIVE_PROC_LOCK = threading.Lock()
_ACTIVE_YT_PROC: subprocess.Popen[str] | None = None


def _set_active_yt_proc(proc: subprocess.Popen[str] | None) -> None:
    global _ACTIVE_YT_PROC
    with _ACTIVE_PROC_LOCK:
        _ACTIVE_YT_PROC = proc


def terminate_active_youtube() -> None:
    with _ACTIVE_PROC_LOCK:
        proc = _ACTIVE_YT_PROC
    terminate_proc(proc)

Runner = Callable[..., subprocess.CompletedProcess]
DOWNLOAD_TIMEOUT_SECONDS = 600
LRCLIB_URL = "https://lrclib.net/api/get"
LRCLIB_USER_AGENT = "keo/0.1.0 (https://github.com/ngdtam/keo)"
LRCLIB_TIMEOUT_SECONDS = 8


@dataclass(frozen=True)
class DownloadResult:
    ok: bool
    output: str


def sanitize_filename(name: str) -> str:
    """Strip or replace characters unsafe across Linux/macOS/Windows filesystems."""
    return re.sub(r'[/\\:*?"<>|]', "_", name).strip()


def format_output_template(
    template: str,
    artist: str,
    title: str,
    *,
    max_length: int = 0,
) -> str:
    safe_artist = sanitize_filename(artist)
    safe_title = sanitize_filename(title)
    if not (safe_artist and safe_title):
        return "%(artist,uploader)s - %(title)s.%(ext)s"
    rendered = (
        template.replace("{artists}", safe_artist)
        .replace("{artist}", safe_artist)
        .replace("{title}", safe_title)
        .replace(".{output-ext}", "")
        .replace("{output-ext}", "")
    )
    parts = [
        part.strip(" .")
        for part in rendered.replace("\\", "/").split("/")
        if part.strip(" .") and part.strip() not in {".", ".."}
    ]
    if not parts:
        parts = [f"{safe_artist} - {safe_title}"]
    if max_length > 0:
        parts[-1] = parts[-1][:max_length].rstrip(" .") or safe_title
    return f"{'/'.join(parts)}.%(ext)s"


def write_tags(
    path: Path,
    *,
    artist: str = "",
    title: str = "",
    album: str = "",
    album_artist: str = "",
    track_number: int | None = None,
    disc_number: int | None = None,
) -> None:
    try:
        import mutagen
        audio = mutagen.File(path, easy=True)
        if audio is None or getattr(audio, "tags", None) is None:
            return
        if artist:
            audio.tags["artist"] = [artist]
        if title:
            audio.tags["title"] = [title]
        if album:
            audio.tags["album"] = [album]
        if album_artist:
            audio.tags["albumartist"] = [album_artist]
        if track_number is not None and track_number > 0:
            audio.tags["tracknumber"] = [str(track_number)]
        if disc_number is not None and disc_number > 0:
            audio.tags["discnumber"] = [str(disc_number)]
        audio.save()
    except Exception:
        log.debug("Could not write tags on %s", path, exc_info=True)


def resolve_yt_dlp_output(
    output: str,
    music_dir: Path,
    *,
    artist: str,
    title: str,
    audio_format: str = "mp3",
    output_template: str = "{artists} - {title}.{output-ext}",
    max_filename_length: int = 0,
) -> Path | None:
    root = music_dir.resolve()
    for line in reversed(output.splitlines()):
        text = line.strip()
        if not text:
            continue
        cand = Path(text)
        try:
            resolved = cand.resolve()
        except OSError:
            continue
        if (resolved == root or root in resolved.parents) and cand.is_file():
            return cand
    rel = format_output_template(
        output_template, artist, title, max_length=max_filename_length
    )
    if rel.endswith(".%(ext)s") and "%(" not in rel[:-8]:
        expected = music_dir / (rel[:-8] + f".{audio_format}")
        if expected.is_file():
            return expected
    return None


def build_yt_dlp_args(
    video_id: str,
    artist: str,
    title: str,
    music_dir: Path,
    *,
    audio_format: str = "mp3",
    bitrate: str = "auto",
    cookie_file: str | None = None,
    output_template: str = "{artists} - {title}.{output-ext}",
    max_filename_length: int = 0,
    max_duration: int = 0,
) -> list[str]:
    filename = format_output_template(
        output_template, artist, title, max_length=max_filename_length
    )
    template_path = str(music_dir / filename)

    b = (bitrate or "").strip()
    if b.lower() in ("", "auto", "disable"):
        audio_quality = "256K" if audio_format == "m4a" else "0"
    else:
        audio_quality = b

    binary = shutil.which("yt-dlp") or "yt-dlp"
    args = [
        binary,
        "--no-progress",
        "--no-simulate",
        "--print", "after_move:filepath",
    ]
    if audio_format == "m4a":
        args.extend(["-f", "bestaudio[ext=m4a]/bestaudio"])
    elif audio_format == "opus":
        args.extend(["-f", "bestaudio[acodec=opus]/bestaudio"])
    args.extend([
        "--extract-audio",
        "--audio-format", audio_format,
        "--audio-quality", audio_quality,
        "--embed-metadata",
        "--embed-thumbnail",
        "-o", template_path,
    ])
    if cookie_file and Path(cookie_file).is_file():
        args.extend(["--cookies", str(cookie_file)])
    if max_duration > 0:
        args.extend(["--match-filter", f"duration <= {max_duration}"])
    target = (
        f"ytsearch1:{artist} - {title}"
        if not video_id or is_synthetic_id(video_id)
        else f"https://www.youtube.com/watch?v={video_id}"
    )
    args.append(target)
    return args


def download_youtube_audio(
    video_id: str,
    artist: str,
    title: str,
    music_dir: Path,
    *,
    audio_format: str = "mp3",
    bitrate: str = "auto",
    cookie_file: str | None = None,
    output_template: str = "{artists} - {title}.{output-ext}",
    max_filename_length: int = 0,
    max_duration: int = 0,
    runner: Runner = subprocess.run,
) -> DownloadResult:
    args = build_yt_dlp_args(
        video_id,
        artist,
        title,
        music_dir,
        audio_format=audio_format,
        bitrate=bitrate,
        cookie_file=cookie_file,
        output_template=output_template,
        max_filename_length=max_filename_length,
        max_duration=max_duration,
    )
    music_dir.mkdir(parents=True, exist_ok=True)
    try:
        proc = run_tracked_subprocess(
            args,
            timeout=DOWNLOAD_TIMEOUT_SECONDS,
            runner=runner,
            on_proc=_set_active_yt_proc,
        )
        output = (proc.stdout or "") + (proc.stderr or "")
        return DownloadResult(ok=proc.returncode == 0, output=output)
    except subprocess.TimeoutExpired:
        return DownloadResult(ok=False, output=f"YouTube download timed out after {DOWNLOAD_TIMEOUT_SECONDS}s")
    except Exception as exc:
        return DownloadResult(ok=False, output=f"Failed to run yt-dlp: {exc}")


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


def fetch_lrclib_lrc(
    artist: str,
    title: str,
    *,
    album: str = "",
    duration: float | None = None,
    opener: Callable[..., Any] = urllib.request.urlopen,
) -> str | None:
    """Fetch synced ``.lrc`` lyrics from LRCLIB (zero-key); return ``None`` on miss or error."""
    artist_clean = artist.strip()
    title_clean = title.strip()
    if not artist_clean or not title_clean:
        return None
    params: dict[str, str] = {
        "artist_name": artist_clean,
        "track_name": title_clean,
    }
    if album.strip():
        params["album_name"] = album.strip()
    if duration is not None and duration > 0:
        params["duration"] = str(int(round(duration)))
    url = f"{LRCLIB_URL}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(
        url,
        headers={"User-Agent": LRCLIB_USER_AGENT, "Accept": "application/json"},
    )
    try:
        with opener(req, timeout=LRCLIB_TIMEOUT_SECONDS) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        log.debug("LRCLIB lookup missed for '%s - %s': %s", artist_clean, title_clean, exc)
        return None
    if not isinstance(payload, dict):
        return None
    synced = payload.get("syncedLyrics")
    if isinstance(synced, str) and synced.strip():
        return synced.rstrip() + "\n"
    return None

