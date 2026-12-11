"""Build and run spotDL commands. Only one spotDL process runs at a time.

spotDL exits 0 even when the one song fails, so a download counts as finished
only when the Spotify URL also landed in the archive file.
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
import threading
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from keo.archive import archive_ids, track_id
from keo.config import FORMATS, SpotdlSettings
from keo.cookies import settings_are_premium
from keo.match import is_synthetic_id

Operation = Literal["save", "download"]
Runner = Callable[..., subprocess.CompletedProcess]

SAVE_TIMEOUT_SECONDS = 300
DOWNLOAD_TIMEOUT_SECONDS = 1800
TAIL_LINES = 40


@dataclass(frozen=True)
class Paths:
    music_dir: Path
    data_dir: Path

    @property
    def archive(self) -> Path:
        return self.data_dir / "archive.txt"

    @property
    def home(self) -> Path:
        return self.data_dir / "spotdl-home"


@dataclass(frozen=True)
class Candidate:
    name: str
    artist: str
    artists: tuple[str, ...]
    url: str
    song_id: str

    @property
    def primary_artist(self) -> str:
        return self.artists[0] if self.artists else self.artist


@dataclass(frozen=True)
class Lookup:
    candidate: Candidate | None
    output: str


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


def build_args(
    settings: SpotdlSettings,
    paths: Paths,
    operation: Operation,
    query: str,
    *,
    output_dir: Path | None = None,
    audio_format: str | None = None,
) -> list[str]:
    s = settings
    target_dir = output_dir or paths.music_dir
    target_format = audio_format or s.format
    args = [operation, query]
    if operation == "save":
        args += ["--save-file", "-"]
        _flag(args, "--preload", s.preload)
    else:
        args += [
            "--output", str(target_dir / s.output_template),
            "--archive", str(paths.archive),
            "--overwrite", "skip",
            "--detect-formats", *FORMATS,
            "--format", target_format,
            "--bitrate", s.bitrate,
            "--id3-separator", s.id3_separator,
        ]
        _flag(args, "--sponsor-block", s.sponsor_block)
        _value(args, "--ffmpeg-args", s.ffmpeg_args)
        _flag(args, "--generate-lrc", s.generate_lrc)
        _flag(args, "--skip-album-art", s.skip_album_art)
        _flag(args, "--skip-explicit", s.skip_explicit)
        _value(args, "--restrict", s.restrict)
        if s.max_filename_length:
            args += ["--max-filename-length", str(s.max_filename_length)]
        _value(args, "--yt-dlp-args", s.yt_dlp_args)
    args += [
        "--threads", "1",
        "--max-retries", str(s.max_retries),
        "--audio", *s.audio,
        "--lyrics", *s.lyrics,
    ]
    _value(args, "--genius-access-token", s.genius_access_token)
    _value(args, "--search-query", s.search_query)
    _value(args, "--album-type", s.album_type)
    _flag(args, "--only-verified-results", s.only_verified_results)
    _flag(args, "--dont-filter-results", s.dont_filter_results)
    _value(args, "--proxy", s.proxy)
    _value(args, "--client-id", s.client_id)
    _value(args, "--client-secret", s.client_secret)
    if settings_are_premium(s):
        _value(args, "--cookie-file", s.cookie_file)
    return args


def parse_save_output(stdout: str) -> Candidate | None:
    decoder = json.JSONDecoder()
    start = stdout.find("[")
    while start != -1:
        try:
            value, _ = decoder.raw_decode(stdout, start)
        except json.JSONDecodeError:
            value = None
        if isinstance(value, list) and (not value or isinstance(value[0], dict)):
            return _candidate(value[0]) if value else None
        start = stdout.find("[", start + 1)
    return None


def tail(text: str, lines: int = TAIL_LINES) -> str:
    return "\n".join(text.strip().splitlines()[-lines:])


class Spotdl:
    def __init__(
        self,
        settings: SpotdlSettings,
        paths: Paths,
        binary: str = "spotdl",
        runner: Runner = subprocess.run,
    ) -> None:
        self._settings = settings
        self._paths = paths
        self._binary = binary
        self._runner = runner
        self._lock = threading.Lock()
        self._proc_lock = threading.Lock()
        self._active_proc: subprocess.Popen[str] | None = None

    def terminate_active(self) -> None:
        with self._proc_lock:
            proc = self._active_proc
        terminate_proc(proc)

    def _set_active_proc(self, proc: subprocess.Popen[str] | None) -> None:
        with self._proc_lock:
            self._active_proc = proc

    @property
    def settings(self) -> SpotdlSettings:
        return self._settings

    def use(self, settings: SpotdlSettings) -> None:
        self._settings = settings

    def lookup(self, query: str) -> Lookup:
        proc = self._run("save", query, SAVE_TIMEOUT_SECONDS)
        if proc is None:
            return Lookup(None, "spotDL lookup timed out")
        candidate = parse_save_output(proc.stdout) if proc.returncode == 0 else None
        return Lookup(candidate, tail(f"{proc.stdout}\n{proc.stderr}"))

    def download(
        self,
        url: str,
        spotify_id: str | None,
        *,
        video_id: str | None = None,
        output_dir: Path | None = None,
        audio_format: str | None = None,
    ) -> DownloadResult:
        has_yt = bool(video_id) and not is_synthetic_id(video_id)
        query = f"https://music.youtube.com/watch?v={video_id}|{url}" if has_yt else url
        proc = self._run(
            "download",
            query,
            DOWNLOAD_TIMEOUT_SECONDS,
            output_dir=output_dir,
            audio_format=audio_format,
        )
        if proc is None:
            return DownloadResult(False, "spotDL download timed out")
        song_id = spotify_id or track_id(url)
        finished = proc.returncode == 0 and song_id in archive_ids(self._paths.archive)
        return DownloadResult(finished, tail(f"{proc.stdout}\n{proc.stderr}"))

    def _run(
        self,
        operation: Operation,
        query: str,
        timeout: int,
        *,
        output_dir: Path | None = None,
        audio_format: str | None = None,
    ) -> subprocess.CompletedProcess | None:
        args = [
            self._binary,
            *build_args(
                self._settings,
                self._paths,
                operation,
                query,
                output_dir=output_dir,
                audio_format=audio_format,
            ),
        ]
        with self._lock:
            _prepare_home(self._paths.home)
            try:
                return run_tracked_subprocess(
                    args,
                    timeout=timeout,
                    env={**os.environ, "HOME": str(self._paths.home)},
                    runner=self._runner,
                    on_proc=self._set_active_proc,
                )
            except subprocess.TimeoutExpired:
                return None


def _prepare_home(home: Path) -> None:
    for folder in (home / ".config" / "spotdl", home / ".spotdl"):
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "config.json").write_text('{"load_config": false}\n', encoding="utf-8")


def _candidate(data: dict[str, Any]) -> Candidate | None:
    url, song_id = data.get("url"), data.get("song_id")
    if not url or not song_id:
        return None
    artists = tuple(a for a in data.get("artists") or [] if isinstance(a, str))
    return Candidate(
        name=data.get("name") or "",
        artist=data.get("artist") or "",
        artists=artists,
        url=url,
        song_id=song_id,
    )


def _flag(args: list[str], flag: str, enabled: bool) -> None:
    if enabled:
        args.append(flag)


def _value(args: list[str], flag: str, value: str) -> None:
    if value:
        args += [flag, value]
