"""The download queue. One worker thread runs one job at a time."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import inspect
import logging
import shutil
import threading
import time
from collections.abc import Callable
from pathlib import Path

from keo.config import cookie_ready
from keo.cookies import CookieGate, settings_are_premium
from keo.library import Job, Library, list_audio
from keo.match import Name, clean_title, is_close, normalize
from keo.scan import refresh_song_cache
from keo.spotdl_cmd import Spotdl
from keo.youtube_dl import (
    Runner,
    download_youtube_audio,
    fetch_lrclib_lrc,
    read_audio_duration,
    resolve_yt_dlp_output,
    terminate_active_youtube,
    write_tags,
)

log = logging.getLogger(__name__)
IDLE_WAIT_SECONDS = 5
MIN_FREE_BYTES = 100 * 1024 * 1024
BACKOFF_STEPS = (60, 300, 900, 3600)
DEFAULT_RETRY_DELAY = 120.0


def _is_provider_error(output: str) -> bool:
    low = output.casefold()
    return any(
        token in low
        for token in (
            "429",
            "rate limit",
            "too many requests",
            "cookies are no longer valid",
            "sign in to confirm",
        )
    )


class Worker:
    def __init__(
        self,
        library: Library,
        spotdl: Spotdl,
        music_dir: Path | None = None,
        *,
        cookies: CookieGate,
        youtube_runner: Runner | None = None,
        min_free_bytes: int = MIN_FREE_BYTES,
        retry_delay_seconds: float = DEFAULT_RETRY_DELAY,
        max_fallback_duration: int = 600,
        mono_clock: Callable[[], float] = time.monotonic,
        on_success: Callable[[Job], None] | None = None,
        on_failure: Callable[[Job, str], None] | None = None,
    ) -> None:
        self._library = library
        self._spotdl = spotdl
        self._music = music_dir
        self.cookies = cookies
        self._youtube_runner = youtube_runner
        self._min_free_bytes = min_free_bytes
        self._retry_delay = retry_delay_seconds
        self._max_fallback_duration = max_fallback_duration
        self._mono_clock = mono_clock
        self._on_success = on_success
        self._on_failure = on_failure
        self._backoff_failures = 0
        self._backoff_until = 0.0
        self._backoff_reason = ""
        self._wake = threading.Event()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def _is_owned_for_submit(
        self,
        video_id: str,
        artist: str,
        title: str,
        spotify_id: str | None,
        *,
        allow_missing: bool,
    ) -> bool:
        if not self._library.is_owned(video_id, artist, title):
            return False
        if not allow_missing:
            return True
        return self._library.has_audio_on_disk(video_id, artist, title, spotify_id)

    def submit(
        self,
        video_id: str,
        artist: str,
        title: str,
        *,
        source: str = "manual",
        spotify_url: str | None = None,
        spotify_id: str | None = None,
        allow_missing: bool = False,
    ) -> Job | None:
        """Queue one download. Returns None when the song is already owned."""
        if self._is_owned_for_submit(
            video_id, artist, title, spotify_id, allow_missing=allow_missing
        ):
            return None
        settings = self._spotdl.settings
        premium = int(settings_are_premium(settings) and cookie_ready(settings))
        job = self._library.enqueue(
            video_id, artist, title,
            source=source, spotify_url=spotify_url, spotify_id=spotify_id,
            format=settings.format, premium=premium,
        )
        self._wake.set()
        return job

    def retry(self, job_id: int) -> Job | None:
        job = self._library.retry(job_id)
        self._wake.set()
        return job

    def cookie_block_reason(self) -> str | None:
        return self.cookies.allow(self._spotdl.settings)

    def backoff_status(self) -> dict:
        remaining = max(0, int(self._backoff_until - self._mono_clock()))
        return {
            "active": remaining > 0,
            "seconds_remaining": remaining,
            "failures": self._backoff_failures,
            "reason": self._backoff_reason,
        }

    def _record_provider_error(self, output: str) -> None:
        if _is_provider_error(output):
            self._backoff_failures += 1
            delay = BACKOFF_STEPS[min(self._backoff_failures - 1, len(BACKOFF_STEPS) - 1)]
            self._backoff_until = self._mono_clock() + delay
            self._backoff_reason = "rate limit or refused cookie"

    def _reset_backoff(self) -> None:
        self._backoff_failures = 0
        self._backoff_until = 0.0
        self._backoff_reason = ""

    def run_once(self) -> bool:
        now = self._mono_clock()
        if now < self._backoff_until:
            return False
        now_iso = datetime.now(timezone.utc).isoformat(timespec="microseconds")
        self._library.requeue_due_retries(now_iso)
        job = self._library.claim_next()
        if job is None:
            return False
        try:
            self._process(job)
        except Exception as exc:
            log.exception("Job %s crashed", job.id)
            self._library.finish(job.id, ok=False, error=f"Kéo error: {exc}")
        return True

    def _sweep_tmp(self) -> None:
        if self._music is None:
            return
        tmp_root = self._music / ".tmp"
        if tmp_root.is_dir():
            for entry in tmp_root.iterdir():
                if entry.is_dir() and entry.name.startswith("job_"):
                    shutil.rmtree(entry, ignore_errors=True)

    def start(self) -> None:
        self._sweep_tmp()
        self._thread = threading.Thread(target=self._loop, name="keo-worker", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        self._wake.set()
        terminate = getattr(self._spotdl, "terminate_active", None)
        if callable(terminate):
            terminate()
        terminate_active_youtube()
        if self._thread is not None:
            self._thread.join(timeout=5)

    def _loop(self) -> None:
        while not self._stop.is_set():
            try:
                if self.run_once():
                    continue
            except Exception:
                log.exception("Download worker crashed")
                if self._stop.is_set():
                    break
            self._wake.wait(timeout=IDLE_WAIT_SECONDS)
            self._wake.clear()

    def _process(self, job: Job) -> None:
        if self._music is not None and self._min_free_bytes > 0 and self._music.exists():
            free = shutil.disk_usage(self._music).free
            if free < self._min_free_bytes:
                free_mb = free // (1024 * 1024)
                need_mb = self._min_free_bytes // (1024 * 1024)
                self._library.finish(
                    job.id,
                    ok=False,
                    error=f"Not enough free disk space in {self._music}: {free_mb} MB free (need at least {need_mb} MB)",
                )
                return

        reason = self.cookies.allow(self._spotdl.settings)
        if reason is not None:
            self._library.finish(job.id, ok=False, error=reason)
            return

        if job.source == "youtube":
            self._process_youtube(job, is_fallback=False)
            return

        url, spotify_id = job.spotify_url, job.spotify_id
        if url is None and spotify_id:
            url = f"https://open.spotify.com/track/{spotify_id}"
        if url is None:
            lookup_title = clean_title(job.title, job.artist) or job.title
            lookup = self._spotdl.lookup(f"{job.artist} - {lookup_title}")
            cand = lookup.candidate
            if cand is None:
                log.info("No Spotify metadata for '%s - %s' -> falling back to YouTube audio download", job.artist, job.title)
                self._process_youtube(job, is_fallback=True)
                return
            if not is_close(Name(job.artist, job.title), Name(cand.primary_artist, cand.name)):
                log.info(
                    "Weak Spotify match for '%s - %s' -> candidate '%s - %s' -> falling back to YouTube audio download",
                    job.artist, job.title, cand.primary_artist, cand.name,
                )
                self._process_youtube(job, is_fallback=True)
                return
            url, spotify_id = cand.url, cand.song_id
            self._library.set_candidate(job.id, url, spotify_id)

        if spotify_id and self._library.is_owned_spotify(spotify_id):
            existing_sp = self._library.get_song_by_identifier("spotify", spotify_id)
            has_audio = existing_sp is not None and (
                existing_sp.audio_path is not None
                and (self._music is None or Path(existing_sp.audio_path).is_file())
            )
            if has_audio:
                self._library.mark_owned(job.video_id, job.artist, job.title, spotify_id)
                self._library.finish(job.id, ok=True)
                return
            self._library.drop_archive_track(spotify_id)

        dl_params = inspect.signature(self._spotdl.download).parameters
        use_staging = self._music is not None and "output_dir" in dl_params
        staging_dir = (self._music / ".tmp" / f"job_{job.id}") if (use_staging and self._music is not None) else None
        before = list_audio(self._music) if (self._music and not use_staging) else set()
        if staging_dir is not None:
            shutil.rmtree(staging_dir, ignore_errors=True)
            staging_dir.mkdir(parents=True, exist_ok=True)
        try:
            if use_staging:
                dl_kwargs: dict[str, object] = {"video_id": job.video_id, "output_dir": staging_dir}
                if "audio_format" in dl_params and job.format:
                    dl_kwargs["audio_format"] = job.format
                result = self._spotdl.download(url, spotify_id, **dl_kwargs)
            else:
                result = self._spotdl.download(url, spotify_id, video_id=job.video_id)

            if result.ok:
                resolved_path: Path | None = None
                if staging_dir is not None and self._music is not None:
                    resolved_path = _move_staged_audio(staging_dir, self._music)
                elif self._music is not None:
                    appeared = list_audio(self._music) - before
                    if len(appeared) == 1:
                        resolved_path = appeared.pop()
                    elif len(appeared) > 1:
                        resolved_path = max(appeared, key=lambda p: p.stat().st_mtime)
                if resolved_path is None and spotify_id:
                    existing_song = self._library.get_song_by_identifier("spotify", spotify_id)
                    if existing_song and existing_song.audio_path:
                        existing_path = Path(existing_song.audio_path)
                        if existing_path.is_file():
                            resolved_path = existing_path

                if self._music is not None and resolved_path is None:
                    log.warning(
                        "spotDL exited 0 for '%s - %s' without producing an audio file -> falling back to YouTube",
                        job.artist,
                        job.title,
                    )
                    if spotify_id:
                        self._library.drop_archive_track(spotify_id)
                    self._process_youtube(job, is_fallback=True)
                    return

                self._reset_backoff()
                self._library.mark_owned(job.video_id, job.artist, job.title, spotify_id)
                if resolved_path is not None and spotify_id:
                    self._library.set_audio_path(spotify_id, str(resolved_path))
                    refresh_song_cache(self._library, "spotify", spotify_id, resolved_path)
                elif resolved_path is not None:
                    self._library.set_audio_path(job.video_id, str(resolved_path))
                    refresh_song_cache(self._library, "video", job.video_id, resolved_path)
                self._library.finish(job.id, ok=True)
                detail = f"spotdl · {url}" if url else f"spotdl · {job.source}"
                self._library.record_event(f"{job.artist} - {job.title}", "downloaded", detail)
                if self._on_success is not None:
                    self._on_success(job)
            else:
                self._record_provider_error(result.output)
                if job.retry_count == 0:
                    next_retry_at = (
                        datetime.now(timezone.utc) + timedelta(seconds=self._retry_delay)
                    ).isoformat(timespec="microseconds")
                    self._library.schedule_retry(job.id, next_retry_at, result.output)
                else:
                    self._process_youtube(job, is_fallback=True)
        finally:
            if staging_dir is not None:
                shutil.rmtree(staging_dir, ignore_errors=True)

    def _process_youtube(self, job: Job, *, is_fallback: bool = False) -> None:
        music_dir = self._music or Path("music")
        audio_format = job.format or self._spotdl.settings.format or "mp3"
        kwargs = {}
        if self._youtube_runner is not None:
            kwargs["runner"] = self._youtube_runner
        result = download_youtube_audio(
            video_id=job.video_id,
            artist=job.artist,
            title=job.title,
            music_dir=music_dir,
            audio_format=audio_format,
            bitrate=self._spotdl.settings.bitrate,
            cookie_file=self._spotdl.settings.cookie_file if self._spotdl.settings.cookie_file else None,
            output_template=self._spotdl.settings.output_template,
            max_filename_length=self._spotdl.settings.max_filename_length,
            max_duration=self._max_fallback_duration if is_fallback else 0,
            **kwargs,
        )
        if result.ok:
            existing_song = self._library.get_song_by_identifier("video", job.video_id)
            path: Path | None = None
            if self._music is not None:
                path = resolve_yt_dlp_output(
                    result.output,
                    music_dir,
                    artist=job.artist,
                    title=job.title,
                    audio_format=audio_format,
                    output_template=self._spotdl.settings.output_template,
                    max_filename_length=self._spotdl.settings.max_filename_length,
                )
                if path is None and existing_song and existing_song.audio_path:
                    cand = Path(existing_song.audio_path)
                    if cand.is_file():
                        path = cand
                if path is None:
                    error = "YouTube download completed without producing an audio file"
                    self._library.finish(job.id, ok=False, error=error)
                    self._library.record_event(f"{job.artist} - {job.title}", "failed", error)
                    if self._on_failure is not None:
                        self._on_failure(job, error)
                    return
            self._library.mark_owned(job.video_id, job.artist, job.title, None)
            if path is not None:
                song_meta = self._library.get_song_by_identifier("video", job.video_id) or existing_song
                write_tags(
                    path,
                    artist=job.artist,
                    title=job.title,
                    album=(song_meta.album or "") if song_meta else "",
                    album_artist=(song_meta.album_artist or "") if song_meta else "",
                    track_number=song_meta.track_number if song_meta else None,
                    disc_number=song_meta.disc_number if song_meta else None,
                )
                self._library.set_audio_path(job.video_id, str(path))
                refresh_song_cache(self._library, "video", job.video_id, path)
                lrc_path = path.with_suffix(".lrc")
                if (
                    self._spotdl.settings.generate_lrc
                    and "synced" in self._spotdl.settings.lyrics
                    and not lrc_path.is_file()
                ):
                    lrc = fetch_lrclib_lrc(
                        job.artist,
                        job.title,
                        album=(song_meta.album or "") if song_meta else "",
                        duration=read_audio_duration(path),
                    )
                    if lrc:
                        try:
                            lrc_path.write_text(lrc, encoding="utf-8")
                        except OSError:
                            log.debug("Could not write lyrics file %s", lrc_path)
            self._reset_backoff()
            self._library.finish(job.id, ok=True)
            path_kind = "youtube-fallback" if is_fallback else "youtube-direct"
            self._library.record_event(f"{job.artist} - {job.title}", "downloaded", path_kind)
            if self._on_success is not None:
                self._on_success(job)
        else:
            self._record_provider_error(result.output)
            self._library.finish(job.id, ok=False, error=result.output)
            self._library.record_event(f"{job.artist} - {job.title}", "failed", result.output[:200])
            if self._on_failure is not None:
                self._on_failure(job, result.output)


def _move_staged_audio(staging_dir: Path, music_dir: Path) -> Path | None:
    staged = list_audio(staging_dir)
    if not staged:
        return None
    src = staged.pop() if len(staged) == 1 else max(staged, key=lambda p: p.stat().st_mtime)
    dest = music_dir / src.relative_to(staging_dir)
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dest))
    lrc_src = src.with_suffix(".lrc")
    if lrc_src.is_file():
        shutil.move(str(lrc_src), str(dest.with_suffix(".lrc")))
    return dest
