"""Download audio natively from YouTube via yt-dlp."""

from __future__ import annotations

import base64
import json
import logging
import os
import re
import shlex
import shutil
import signal
import subprocess
import threading
import urllib.parse
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from keo.config import DEFAULT_OUTPUT_TEMPLATE
from keo.match import is_synthetic_id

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


def terminate_proc(proc: subprocess.Popen[str] | None) -> None:
    """Terminate an active subprocess (and its POSIX process group) safely."""
    if proc is None or proc.poll() is not None:
        return
    try:
        if os.name != "nt":
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        else:
            proc.terminate()
    except OSError:
        return
    try:
        proc.wait(timeout=3)
    except subprocess.TimeoutExpired:
        try:
            if os.name != "nt":
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
            else:
                proc.kill()
        except OSError:
            pass


def run_tracked_subprocess(
    args: list[str],
    *,
    timeout: int,
    env: dict[str, str] | None = None,
    runner: Runner = subprocess.run,
    on_proc: Callable[[subprocess.Popen[str] | None], None] | None = None,
) -> subprocess.CompletedProcess[str]:
    """Execute *args* using *runner*, or via Popen with process-group cleanup when using default runner."""
    if runner is not subprocess.run:
        kwargs: dict[str, Any] = {
            "capture_output": True,
            "text": True,
            "timeout": timeout,
            "check": False,
        }
        if env is not None:
            kwargs["env"] = env
        return runner(args, **kwargs)
    proc = subprocess.Popen(
        args,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
        start_new_session=(os.name != "nt"),
    )
    if on_proc is not None:
        on_proc(proc)
    try:
        stdout, stderr = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        terminate_proc(proc)
        try:
            proc.communicate(timeout=1)
        except Exception:
            pass
        raise
    finally:
        if on_proc is not None:
            on_proc(None)
    return subprocess.CompletedProcess(args, proc.returncode, stdout or "", stderr or "")


def sanitize_filename(name: str) -> str:
    """Strip or replace characters unsafe across Linux/macOS/Windows filesystems."""
    return re.sub(r'[/\\:*?"<>|]', "_", name).strip()


def format_output_template(
    template: str,
    artist: str,
    title: str,
    *,
    album: str = "",
    album_artist: str = "",
    track_number: int | None = None,
    disc_number: int | None = None,
    max_length: int = 0,
) -> str:
    safe_artist = sanitize_filename(artist)
    safe_title = sanitize_filename(title)
    if not (safe_artist and safe_title):
        return "%(artist,uploader)s - %(title)s.%(ext)s"
    safe_album_artist = sanitize_filename(album_artist).strip(" .") or safe_artist
    safe_album = sanitize_filename(album).strip(" .") or "Singles"
    track_str = f"{track_number:02d}" if track_number is not None and track_number > 0 else ""
    disc_str = str(disc_number) if disc_number is not None and disc_number > 0 else ""
    rendered = (
        template.replace("{album-artist}", safe_album_artist)
        .replace("{album}", safe_album)
        .replace("{artists}", safe_artist)
        .replace("{artist}", safe_artist)
        .replace("{title}", safe_title)
        .replace(".{output-ext}", "")
        .replace("{output-ext}", "")
    )
    if disc_str:
        rendered = rendered.replace("{disc-number}", disc_str)
    else:
        rendered = re.sub(r"\{disc-number\}\s*[-.]?\s*", "", rendered)
    if track_str:
        rendered = rendered.replace("{track-number}", track_str)
    else:
        rendered = re.sub(r"\{track-number\}\s*[-.]?\s*", "", rendered)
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
    year: str = "",
    genre: str = "",
) -> None:
    if not any((
        artist,
        title,
        album,
        album_artist,
        track_number is not None and track_number > 0,
        disc_number is not None and disc_number > 0,
        year,
        genre,
    )):
        return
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
        if year:
            audio.tags["date"] = [year]
        if genre:
            audio.tags["genre"] = [genre]
        audio.save()
    except Exception:
        log.debug("Could not write tags on %s", path, exc_info=True)


def resolve_yt_dlp_output(
    output: str,
    music_dir: Path,
    *,
    artist: str,
    title: str,
    album: str = "",
    album_artist: str = "",
    track_number: int | None = None,
    disc_number: int | None = None,
    audio_format: str = "mp3",
    output_template: str = DEFAULT_OUTPUT_TEMPLATE,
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
        output_template,
        artist,
        title,
        album=album,
        album_artist=album_artist,
        track_number=track_number,
        disc_number=disc_number,
        max_length=max_filename_length,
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
    album: str = "",
    album_artist: str = "",
    track_number: int | None = None,
    disc_number: int | None = None,
    audio_format: str = "mp3",
    bitrate: str = "auto",
    cookie_file: str | None = None,
    output_template: str = DEFAULT_OUTPUT_TEMPLATE,
    max_filename_length: int = 0,
    max_duration: int = 0,
    skip_album_art: bool = False,
    sponsor_block: bool = False,
    ffmpeg_args: str = "",
    restrict: str = "",
    proxy: str = "",
    yt_dlp_args: str = "",
) -> list[str]:
    filename = format_output_template(
        output_template,
        artist,
        title,
        album=album,
        album_artist=album_artist,
        track_number=track_number,
        disc_number=disc_number,
        max_length=max_filename_length,
    )
    template_path = str(music_dir / filename)

    b = (bitrate or "").strip()
    if b.lower() in ("", "auto", "disable"):
        audio_quality = "256K" if audio_format == "m4a" else "0"
    else:
        audio_quality = b

    has_cookies = bool(cookie_file and Path(cookie_file).is_file())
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
    ])
    if not skip_album_art:
        args.append("--embed-thumbnail")
    if sponsor_block:
        args.extend(["--sponsorblock-remove", "music_offtopic"])
    if restrict in ("strict", "ascii"):
        args.append("--restrict-filenames")
    if proxy and proxy.strip():
        args.extend(["--proxy", proxy.strip()])
    if ffmpeg_args and ffmpeg_args.strip():
        args.extend(["--postprocessor-args", f"ffmpeg:{ffmpeg_args.strip()}"])
    if yt_dlp_args and yt_dlp_args.strip():
        try:
            args.extend(shlex.split(yt_dlp_args.strip()))
        except ValueError:
            log.debug("Ignoring malformed yt_dlp_args: %s", yt_dlp_args)
    args.extend(["-o", template_path])
    if has_cookies:
        args.extend(["--cookies", str(cookie_file)])
    if max_duration > 0:
        args.extend(["--match-filter", f"duration <= {max_duration}"])
    if not video_id or is_synthetic_id(video_id):
        target = f"ytsearch1:{artist} - {title}"
    elif has_cookies:
        target = f"https://music.youtube.com/watch?v={video_id}"
    else:
        target = f"https://www.youtube.com/watch?v={video_id}"
    args.append(target)
    return args


def download_youtube_audio(
    video_id: str,
    artist: str,
    title: str,
    music_dir: Path,
    *,
    album: str = "",
    album_artist: str = "",
    track_number: int | None = None,
    disc_number: int | None = None,
    audio_format: str = "mp3",
    bitrate: str = "auto",
    cookie_file: str | None = None,
    output_template: str = DEFAULT_OUTPUT_TEMPLATE,
    max_filename_length: int = 0,
    max_duration: int = 0,
    skip_album_art: bool = False,
    sponsor_block: bool = False,
    ffmpeg_args: str = "",
    restrict: str = "",
    proxy: str = "",
    yt_dlp_args: str = "",
    runner: Runner = subprocess.run,
) -> DownloadResult:
    args = build_yt_dlp_args(
        video_id,
        artist,
        title,
        music_dir,
        album=album,
        album_artist=album_artist,
        track_number=track_number,
        disc_number=disc_number,
        audio_format=audio_format,
        bitrate=bitrate,
        cookie_file=cookie_file,
        output_template=output_template,
        max_filename_length=max_filename_length,
        max_duration=max_duration,
        skip_album_art=skip_album_art,
        sponsor_block=sponsor_block,
        ffmpeg_args=ffmpeg_args,
        restrict=restrict,
        proxy=proxy,
        yt_dlp_args=yt_dlp_args,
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


MAX_COVER_BYTES = 5 * 1024 * 1024


def embed_cover_art(
    path: Path,
    cover_url: str,
    *,
    opener: Callable[..., Any] = urllib.request.urlopen,
) -> bool:
    """Download ``cover_url`` and embed it as album artwork on ``path``."""
    url = (cover_url or "").strip()
    if not url.startswith(("http://", "https://")):
        return False
    req = urllib.request.Request(url, headers={"User-Agent": LRCLIB_USER_AGENT})
    try:
        with opener(req, timeout=15) as resp:
            data = resp.read(MAX_COVER_BYTES + 1)
    except Exception:
        log.debug("Could not fetch cover art from %s", url, exc_info=True)
        return False
    if not data or len(data) > MAX_COVER_BYTES:
        return False

    is_png = data.startswith(b"\x89PNG\r\n\x1a\n")
    mime = "image/png" if is_png else "image/jpeg"
    try:
        import mutagen
        from mutagen.flac import FLAC, Picture
        from mutagen.id3 import APIC
        from mutagen.mp3 import MP3
        from mutagen.mp4 import MP4, MP4Cover
        from mutagen.oggopus import OggOpus
        from mutagen.oggvorbis import OggVorbis

        audio = mutagen.File(str(path))
        if audio is None:
            return False
        if isinstance(audio, MP4):
            if audio.tags is None:
                audio.add_tags()
            fmt = MP4Cover.FORMAT_PNG if is_png else MP4Cover.FORMAT_JPEG
            audio.tags["covr"] = [MP4Cover(data, imageformat=fmt)]
        elif isinstance(audio, MP3):
            if audio.tags is None:
                audio.add_tags()
            audio.tags.delall("APIC")
            audio.tags.add(APIC(encoding=3, mime=mime, type=3, desc="Cover", data=data))
        elif isinstance(audio, FLAC) or hasattr(audio, "add_picture"):
            pic = Picture()
            pic.type = 3
            pic.mime = mime
            pic.data = data
            audio.clear_pictures()
            audio.add_picture(pic)
        elif isinstance(audio, (OggOpus, OggVorbis)):
            if audio.tags is None:
                audio.add_tags()
            pic = Picture()
            pic.type = 3
            pic.mime = mime
            pic.data = data
            audio.tags["metadata_block_picture"] = [base64.b64encode(pic.write()).decode("ascii")]
        else:
            return False
        audio.save()
        return True
    except Exception:
        log.debug("Could not embed cover art on %s", path, exc_info=True)
        return False


def embed_lyrics(path: Path, text: str) -> bool:
    """Embed lyrics text into ``path`` audio tags."""
    if not text or not text.strip():
        return False
    try:
        import mutagen
        from mutagen.flac import FLAC
        from mutagen.id3 import USLT
        from mutagen.mp3 import MP3
        from mutagen.mp4 import MP4
        from mutagen.oggopus import OggOpus
        from mutagen.oggvorbis import OggVorbis

        audio = mutagen.File(str(path))
        if audio is None:
            return False
        if isinstance(audio, MP4):
            if audio.tags is None:
                audio.add_tags()
            audio.tags["\xa9lyr"] = [text]
        elif isinstance(audio, MP3):
            if audio.tags is None:
                audio.add_tags()
            audio.tags.delall("USLT")
            audio.tags.add(USLT(encoding=3, lang="eng", desc="", text=text))
        elif isinstance(audio, (FLAC, OggOpus, OggVorbis)):
            if audio.tags is None:
                audio.add_tags()
            audio.tags["lyrics"] = [text]
        else:
            return False
        audio.save()
        return True
    except Exception:
        log.debug("Could not embed lyrics on %s", path, exc_info=True)
        return False


def fetch_lrclib_lyrics(
    artist: str,
    title: str,
    *,
    album: str = "",
    duration: float | None = None,
    opener: Callable[..., Any] = urllib.request.urlopen,
) -> tuple[str | None, str | None]:
    """Fetch ``(synced, plain)`` lyrics from LRCLIB (zero-key); return ``None`` per missing field."""
    artist_clean = artist.strip()
    title_clean = title.strip()
    if not artist_clean or not title_clean:
        return (None, None)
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
        return (None, None)
    if not isinstance(payload, dict):
        return (None, None)
    synced = payload.get("syncedLyrics")
    plain = payload.get("plainLyrics")
    return (
        synced.rstrip() + "\n" if isinstance(synced, str) and synced.strip() else None,
        plain.rstrip() + "\n" if isinstance(plain, str) and plain.strip() else None,
    )


def fetch_lrclib_lrc(
    artist: str,
    title: str,
    *,
    album: str = "",
    duration: float | None = None,
    opener: Callable[..., Any] = urllib.request.urlopen,
) -> str | None:
    """Fetch synced ``.lrc`` lyrics from LRCLIB (zero-key); return ``None`` on miss or error."""
    return fetch_lrclib_lyrics(
        artist, title, album=album, duration=duration, opener=opener
    )[0]


_LRC_LINE_RE = re.compile(r"^\[\d{2}:\d{2}(?:\.\d{1,3})?\]", re.M)
_LRC_PREFIX_RE = re.compile(r"^(?:\[\d{2}:\d{2}(?:\.\d{1,3})?\]\s*)+")
_LRC_HEADER_RE = re.compile(r"^\[(?:ar|ti|al|au|by|re|ve|length|offset):[^\]]*\]$", re.I)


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


def clear_embedded_lyrics(path: Path) -> bool:
    """Remove embedded lyrics tags from ``path``."""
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
            return False
        changed = False
        if isinstance(audio, MP4):
            if "\xa9lyr" in tags:
                del tags["\xa9lyr"]
                changed = True
        elif isinstance(audio, MP3):
            if hasattr(tags, "getall") and tags.getall("USLT"):
                tags.delall("USLT")
                changed = True
        elif isinstance(audio, (FLAC, OggOpus, OggVorbis)):
            for key in ("lyrics", "LYRICS"):
                if key in tags:
                    del tags[key]
                    changed = True
        if changed:
            audio.save()
        return changed
    except Exception:
        log.debug("Could not clear embedded lyrics on %s", path, exc_info=True)
        return False


def _touch_parent_dir(path: Path) -> None:
    """Bump parent folder mtime so media servers (Navidrome) detect in-place tag edits."""
    try:
        os.utime(path.parent, None)
    except OSError:
        pass


def save_lyrics(
    path: Path,
    text: str,
    *,
    plain_override: str | None = None,
) -> tuple[str, str]:
    """Save synced LRC (sidecar + embedded) or plain embedded lyrics; empty text clears both."""
    cleaned = (text or "").strip()
    lrc_path = path.with_suffix(".lrc")
    if not cleaned:
        try:
            lrc_path.unlink(missing_ok=True)
        except OSError:
            pass
        clear_embedded_lyrics(path)
        _touch_parent_dir(path)
        return ("", "")

    normalized = cleaned + "\n"
    if is_synced_lrc(cleaned):
        lrc_path.write_text(normalized, encoding="utf-8")
        # Navidrome reads embedded tags before .lrc and needs [mm:ss.xx] timestamps for synced display.
        embed_lyrics(path, normalized)
        _touch_parent_dir(path)
        return (normalized, "lrc")

    try:
        lrc_path.unlink(missing_ok=True)
    except OSError:
        pass
    embed_lyrics(path, normalized)
    _touch_parent_dir(path)
    return (normalized, "embedded")

