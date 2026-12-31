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
from keo.core.catalog_reader import resolve_audio_path
from keo.core.media_read import read_audio_duration
from keo.deezer import _deezer_artist_matches, match_deezer_track
from keo.library import Job, Library
from keo.match import Name, clean_title, edition_flags, is_close, is_mv_title, is_synthetic_id, normalize, title_variants
from keo.replaygain import tag_replaygain
from keo.scan import _read_easy_tags, refresh_song_cache
from keo.youtube_dl import (
    Runner,
    download_youtube_audio,
    embed_cover_art,
    embed_lyrics,
    fetch_lrclib_lyrics,
    resolve_yt_dlp_output,
    terminate_active_youtube,
    write_tags,
)

log = logging.getLogger(__name__)
IDLE_WAIT_SECONDS = 5
MIN_FREE_BYTES = 100 * 1024 * 1024
BACKOFF_STEPS = (60, 300, 900, 3600)
DEFAULT_RETRY_DELAY = 120.0


def _extract_yt_dlp_reason(output: str) -> str:
    lines = [line.strip() for line in (output or "").splitlines() if line.strip()]
    if not lines:
        return ""
    keywords = ("does not pass filter", "skipping", "error:", "warning:")
    preferred = [line for line in lines if any(k in line.casefold() for k in keywords)]
    reason = preferred[-1] if preferred else lines[-1]
    return reason[:200]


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
        deezer: Any = None,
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
        self._deezer = deezer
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
        self._paused = threading.Event()
        self._ctrl_lock = threading.Lock()
        self._current_job_id: int | None = None
        self._cancelled_job_ids: set[int] = set()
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

    def pause(self) -> None:
        self._paused.set()

    def resume(self) -> None:
        self._paused.clear()
        self._wake.set()

    def is_paused(self) -> bool:
        return self._paused.is_set()

    def cancel(self, job_id: int) -> bool:
        job = self._library.get_job(job_id)
        if job is None or job.status not in ("queued", "running"):
            return False
        if self._library.delete_job(job_id, only_statuses=("queued",)):
            self._library.record_event(f"{job.artist} - {job.title}", "cancelled", "")
            return True
        with self._ctrl_lock:
            if self._current_job_id == job_id or job.status == "running":
                self._cancelled_job_ids.add(job_id)
                terminate_active_youtube()
                return True
        return False

    def clear_failed(self) -> int:
        return self._library.clear_failed_jobs()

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
            self._library.record_event("Worker", "backoff", self._backoff_reason, level="warn", component="worker")

    def _reset_backoff(self) -> None:
        self._backoff_failures = 0
        self._backoff_until = 0.0
        self._backoff_reason = ""

    def run_once(self) -> bool:
        if self._paused.is_set():
            return False
        now = self._mono_clock()
        if now < self._backoff_until:
            return False
        now_iso = datetime.now(timezone.utc).isoformat(timespec="microseconds")
        self._library.requeue_due_retries(now_iso)
        job = self._library.claim_next()
        if job is None:
            return False
        with self._ctrl_lock:
            self._current_job_id = job.id
        try:
            self._process(job)
        except Exception as exc:
            log.exception("Job %s crashed", job.id)
            self._library.finish(job.id, ok=False, error=f"Kéo error: {exc}")
        finally:
            with self._ctrl_lock:
                self._current_job_id = None
                self._cancelled_job_ids.discard(job.id)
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

    def _resolve_youtube_video_id(
        self,
        job: Job,
        *,
        artist: str = "",
        title: str = "",
        allow_swap: bool = False,
    ) -> str:
        synthetic = is_synthetic_id(job.video_id)
        if job.video_id and not synthetic and not allow_swap:
            return job.video_id
        if self._catalog is None or not self._catalog.is_configured():
            return job.video_id
        if allow_swap and not synthetic and edition_flags(job.title):
            return job.video_id
        search_artist = artist or job.artist
        raw_title = title or job.title
        query_title = clean_title(raw_title, search_artist) or raw_title
        try:
            rows = self._catalog.search(f"{search_artist} - {query_title}")
        except Exception:
            log.debug("YouTube Music lookup failed for '%s - %s'", search_artist, raw_title, exc_info=True)
            return job.video_id
        want = Name(search_artist, raw_title)
        want_titles = title_variants(raw_title, search_artist) | title_variants(job.title, job.artist)
        fallback_vid: str | None = None
        for row in rows:
            vid = getattr(row, "video_id", None)
            if not vid:
                continue
            if allow_swap and not synthetic and edition_flags(row.title):
                continue
            matched = is_close(want, Name(row.all_artists, row.title)) or (
                bool(want_titles & title_variants(row.title, row.all_artists))
                and (
                    _deezer_artist_matches(search_artist, row.all_artists)
                    or _deezer_artist_matches(job.artist, row.all_artists)
                )
            )
            if not matched:
                continue
            if not allow_swap:
                return vid
            if getattr(row, "album", None):
                return vid
            if fallback_vid is None:
                fallback_vid = vid
        return fallback_vid if fallback_vid is not None else job.video_id

    def _finalize_audio_file(
        self,
        path: Path,
        *,
        settings: Any,
        song_meta: Any,
        tag_artist: str,
        tag_title: str,
        lyric_artist: str,
        lyric_title: str,
        cache_vid: str,
        song_id: int | None,
    ) -> None:
        write_tags(
            path,
            artist=tag_artist,
            title=tag_title,
            album=(song_meta.album or "") if song_meta else "",
            album_artist=(song_meta.album_artist or "") if song_meta else "",
            track_number=song_meta.track_number if song_meta else None,
            disc_number=song_meta.disc_number if song_meta else None,
            year=(song_meta.year or "") if song_meta else "",
            genre=(song_meta.genre or "") if song_meta else "",
        )
        if song_meta and song_meta.cover_url and not settings.skip_album_art:
            embed_cover_art(path, song_meta.cover_url)
        lrc_path = path.with_suffix(".lrc")
        if settings.generate_lrc and not lrc_path.is_file():
            synced_lrc, plain_lyrics = fetch_lrclib_lyrics(
                lyric_artist,
                lyric_title,
                album=(song_meta.album or "") if song_meta else "",
                duration=read_audio_duration(path),
            )
            if synced_lrc:
                try:
                    lrc_path.write_text(synced_lrc, encoding="utf-8")
                except OSError:
                    log.debug("Could not write lyrics file %s", lrc_path)
                embed_lyrics(path, synced_lrc)
            elif plain_lyrics:
                embed_lyrics(path, plain_lyrics)
        if getattr(settings, "replay_gain", False):
            try:
                tag_replaygain(path)
            except Exception:
                log.debug("ReplayGain tagging failed for %s", path, exc_info=True)
        if song_id is not None:
            self._library.set_song_audio_path(song_id, str(path))
        else:
            self._library.set_audio_path(cache_vid, str(path))
        refresh_song_cache(self._library, "video", cache_vid, path)

    def _process_youtube(self, job: Job, *, is_fallback: bool = False) -> None:
        music_dir = self._music or Path("music")
        settings = self._spotdl.settings
        audio_format = job.format or settings.format or "mp3"
        existing_song = self._library.get_song_by_identifier("video", job.video_id)
        existing_album = (existing_song.album or "").strip() if existing_song else ""
        can_enrich = (
            job.source != "youtube"
            and not edition_flags(job.title)
            and not (existing_song and existing_song.deezer_album_id)
        )
        enriched = (
            match_deezer_track(self._deezer, job.artist, job.title, album=existing_album)
            if can_enrich
            else None
        )
        dl_artist = enriched.artist if enriched else job.artist
        dl_title = enriched.title if enriched else job.title
        dl_album = (
            (enriched.album if enriched and enriched.album else None)
            or (existing_song.album if existing_song and existing_song.album else None)
            or ""
        )
        dl_album_artist = (
            (existing_song.album_artist if existing_song and existing_song.album_artist else None)
            or dl_artist
        )
        dl_track_number = (
            (enriched.track_number if enriched and enriched.track_number else None)
            or (existing_song.track_number if existing_song else None)
        )
        dl_disc_number = (
            (enriched.disc_number if enriched and enriched.disc_number else None)
            or (existing_song.disc_number if existing_song else None)
        )
        allow_swap = can_enrich and (
            is_mv_title(job.title, job.artist) or not (existing_song and existing_song.album)
        )
        target_video_id = self._resolve_youtube_video_id(
            job, artist=dl_artist, title=dl_title, allow_swap=allow_swap
        )
        # Guard against duplicate jobs for a video_id that is already downloaded on disk.
        for check_vid in dict.fromkeys(v for v in (job.video_id, target_video_id) if v):
            already = self._library.find_alive_on_disk_by_video_or_external(check_vid)
            if already is None:
                continue
            if self._music is not None:
                on_disk_path = resolve_audio_path(
                    self._music, already.audio_rel_path, already.audio_path
                )
                if on_disk_path is None:
                    continue
            self._reset_backoff()
            self._library.finish(job.id, ok=True)
            self._library.record_event(f"{job.artist} - {job.title}", "skipped", "already on disk")
            return
        kwargs = {}
        if self._youtube_runner is not None:
            kwargs["runner"] = self._youtube_runner
        result = download_youtube_audio(
            video_id=target_video_id,
            artist=dl_artist,
            title=dl_title,
            music_dir=music_dir,
            album=dl_album,
            album_artist=dl_album_artist,
            track_number=dl_track_number,
            disc_number=dl_disc_number,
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
            path: Path | None = None
            if self._music is not None:
                path = resolve_yt_dlp_output(
                    result.output,
                    music_dir,
                    artist=dl_artist,
                    title=dl_title,
                    album=dl_album,
                    album_artist=dl_album_artist,
                    track_number=dl_track_number,
                    disc_number=dl_disc_number,
                    audio_format=audio_format,
                    output_template=settings.output_template,
                    max_filename_length=settings.max_filename_length,
                )
                if path is None and existing_song and existing_song.audio_path:
                    cand = Path(existing_song.audio_path)
                    if cand.is_file():
                        path = cand
                if path is None:
                    reason = _extract_yt_dlp_reason(result.output)
                    error = (
                        f"YouTube download completed without producing an audio file ({reason})"
                        if reason
                        else "YouTube download completed without producing an audio file"
                    )
                    self._library.finish(job.id, ok=False, error=error)
                    self._library.record_event(f"{job.artist} - {job.title}", "failed", error)
                    if self._on_failure is not None:
                        self._on_failure(job, error)
                    return

            if enriched is None and can_enrich and path is not None:
                try:
                    file_album = (_read_easy_tags(path).album or "").strip()
                except Exception:
                    file_album = ""
                if file_album and file_album != existing_album:
                    enriched = match_deezer_track(self._deezer, job.artist, job.title, album=file_album)
                    if enriched is not None:
                        dl_artist = enriched.artist
                        dl_title = enriched.title

            final_video_id: str | None = None
            if enriched is not None:
                row_video_id = (
                    job.video_id
                    if (is_synthetic_id(job.video_id) or existing_song is not None)
                    else target_video_id
                )
                song_meta = self._library.add_to_library(
                    enriched.artist,
                    enriched.title,
                    album=enriched.album or None,
                    album_type=(enriched.album_type or "").lower() or None,
                    deezer_album_id=enriched.rg_id or None,
                    video_id=row_video_id,
                    cover_url=enriched.cover_url or None,
                    track_number=enriched.track_number or None,
                    disc_number=enriched.disc_number or None,
                    year=enriched.year or None,
                    genre=enriched.genre or None,
                )
                if song_meta.artist != enriched.artist or song_meta.title != enriched.title:
                    self._library.sync_song_metadata(
                        song_meta.id, artist=enriched.artist, title=enriched.title
                    )
                    song_meta = self._library.get_song(song_meta.id) or song_meta
                owned_vid = song_meta.video_id or row_video_id
                final_video_id = owned_vid
                self._library.mark_owned(owned_vid, song_meta.artist, song_meta.title, None)
                if owned_vid != job.video_id:
                    self._library.dismiss(job.video_id)
                if path is not None:
                    self._finalize_audio_file(
                        path,
                        settings=settings,
                        song_meta=song_meta,
                        tag_artist=song_meta.artist,
                        tag_title=song_meta.title,
                        lyric_artist=dl_artist,
                        lyric_title=dl_title,
                        cache_vid=owned_vid,
                        song_id=song_meta.id,
                    )
            else:
                self._library.mark_owned(job.video_id, job.artist, job.title, None)
                if path is not None:
                    song_meta = self._library.get_song_by_identifier("video", job.video_id) or existing_song
                    use_meta_name = bool(song_meta and song_meta.deezer_album_id)
                    self._finalize_audio_file(
                        path,
                        settings=settings,
                        song_meta=song_meta,
                        tag_artist=song_meta.artist if use_meta_name else job.artist,
                        tag_title=song_meta.title if use_meta_name else job.title,
                        lyric_artist=job.artist,
                        lyric_title=job.title,
                        cache_vid=job.video_id,
                        song_id=None,
                    )
            self._reset_backoff()
            self._library.finish(
                job.id,
                ok=True,
                video_id=(final_video_id if final_video_id and final_video_id != job.video_id else None),
            )
            path_kind = "youtube-direct" if job.source == "youtube" else "yt-dlp"
            self._library.record_event(f"{job.artist} - {job.title}", "downloaded", path_kind)
            if self._on_success is not None:
                self._on_success(job)
        else:
            with self._ctrl_lock:
                cancelled = job.id in self._cancelled_job_ids
                if cancelled:
                    self._cancelled_job_ids.discard(job.id)
            if cancelled:
                self._library.delete_job(job.id)
                self._library.record_event(f"{job.artist} - {job.title}", "cancelled", "")
                return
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
