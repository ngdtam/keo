"""The download queue. One worker thread runs one job at a time."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import logging
import shutil
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from keo.config import DownloadConfig, cookie_ready
from keo.cookies import CookieGate, settings_are_premium
from keo.library import Job, Library
from keo.match import Name, clean_title, is_close, is_synthetic_id, normalize
from keo.scan import refresh_song_cache
from keo.youtube_dl import (
    Runner,
    download_youtube_audio,
    embed_cover_art,
    embed_lyrics,
    fetch_lrclib_lyrics,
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
        spotdl: DownloadConfig | Any,
        music_dir: Path | None = None,
        *,
        cookies: CookieGate,
        catalog: Any = None,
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
        self._catalog = catalog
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

        self._process_youtube(job, is_fallback=(job.source != "youtube"))

    def _resolve_youtube_video_id(self, job: Job) -> str:
        if job.video_id and not is_synthetic_id(job.video_id):
            return job.video_id
        if self._catalog is None or not self._catalog.is_configured():
            return job.video_id
        query_title = clean_title(job.title, job.artist) or job.title
        try:
            rows = self._catalog.search(f"{job.artist} - {query_title}")
        except Exception:
            log.debug("YouTube Music lookup failed for '%s - %s'", job.artist, job.title, exc_info=True)
            return job.video_id
        want = Name(job.artist, job.title)
        for row in rows:
            if getattr(row, "video_id", None) and is_close(want, Name(row.all_artists, row.title)):
                return row.video_id
        return job.video_id

    def _process_youtube(self, job: Job, *, is_fallback: bool = False) -> None:
        music_dir = self._music or Path("music")
        settings = self._spotdl.settings
        audio_format = job.format or settings.format or "mp3"
        target_video_id = self._resolve_youtube_video_id(job)
        kwargs = {}
        if self._youtube_runner is not None:
            kwargs["runner"] = self._youtube_runner
        result = download_youtube_audio(
            video_id=target_video_id,
            artist=job.artist,
            title=job.title,
            music_dir=music_dir,
            audio_format=audio_format,
            bitrate=settings.bitrate,
            cookie_file=settings.cookie_file if settings.cookie_file else None,
            output_template=settings.output_template,
            max_filename_length=settings.max_filename_length,
            max_duration=self._max_fallback_duration if is_fallback else 0,
            skip_album_art=settings.skip_album_art,
            sponsor_block=settings.sponsor_block,
            ffmpeg_args=settings.ffmpeg_args,
            restrict=settings.restrict,
            proxy=settings.proxy,
            yt_dlp_args=settings.yt_dlp_args,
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
                    output_template=settings.output_template,
                    max_filename_length=settings.max_filename_length,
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
                    artist=(song_meta.artist if song_meta and song_meta.mb_release_group_id else job.artist),
                    title=(song_meta.title if song_meta and song_meta.mb_release_group_id else job.title),
                    album=(song_meta.album or "") if song_meta else "",
                    album_artist=(song_meta.album_artist or "") if song_meta else "",
                    track_number=song_meta.track_number if song_meta else None,
                    disc_number=song_meta.disc_number if song_meta else None,
                )
                if song_meta and song_meta.cover_url and not settings.skip_album_art:
                    embed_cover_art(path, song_meta.cover_url)
                lrc_path = path.with_suffix(".lrc")
                if settings.generate_lrc and not lrc_path.is_file():
                    synced_lrc, plain_lyrics = fetch_lrclib_lyrics(
                        job.artist,
                        job.title,
                        album=(song_meta.album or "") if song_meta else "",
                        duration=read_audio_duration(path),
                    )
                    if synced_lrc:
                        try:
                            lrc_path.write_text(synced_lrc, encoding="utf-8")
                        except OSError:
                            log.debug("Could not write lyrics file %s", lrc_path)
                    elif plain_lyrics:
                        embed_lyrics(path, plain_lyrics)
                self._library.set_audio_path(job.video_id, str(path))
                refresh_song_cache(self._library, "video", job.video_id, path)
            self._reset_backoff()
            self._library.finish(job.id, ok=True)
            path_kind = "youtube-direct" if job.source == "youtube" else "yt-dlp"
            self._library.record_event(f"{job.artist} - {job.title}", "downloaded", path_kind)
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
                self._library.finish(job.id, ok=False, error=result.output)
                self._library.record_event(f"{job.artist} - {job.title}", "failed", result.output[:200])
                if self._on_failure is not None:
                    self._on_failure(job, result.output)
