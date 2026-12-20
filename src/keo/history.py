"""The daily YouTube Music history check.

Songs played today are matched on Spotify and added to the review list for a
tap.
"""

from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable
from datetime import date, datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from keo.catalog import Catalog, CatalogError
from keo.cookies import CookieGate
from keo.jobs import Worker
from keo.library import Library
from keo.recycle import cleanup_recycle
from keo.config import DownloadConfig
from keo.scan import scan
from keo.system import backup_data, last_backup_date

log = logging.getLogger(__name__)

PLAYS_TO_QUALIFY = 1
CHECK_EVERY_SECONDS = 60


class HistoryProgress:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.active: bool = False
        self.stage: str = "idle"
        self.total: int = 0
        self.current: int = 0

    @property
    def percent(self) -> int:
        with self._lock:
            if not self.active or self.total <= 0:
                return 0
            return min(100, int((self.current / self.total) * 100))

    def try_start_fetching(self) -> bool:
        with self._lock:
            if self.active:
                return False
            self.active = True
            self.stage = "fetching"
            self.total = 0
            self.current = 0
            return True

    def start_fetching(self) -> None:
        with self._lock:
            self.active = True
            self.stage = "fetching"
            self.total = 0
            self.current = 0

    def start_processing(self, total: int) -> None:
        with self._lock:
            self.active = True
            self.stage = "processing"
            self.total = total
            self.current = 0

    def step(self) -> None:
        with self._lock:
            self.current += 1

    def finish(self) -> None:
        with self._lock:
            self.active = False
            self.stage = "idle"

    def snapshot(self) -> dict[str, object]:
        with self._lock:
            pct = 0 if not self.active or self.total <= 0 else min(100, int((self.current / self.total) * 100))
            return {
                "active": self.active,
                "stage": self.stage,
                "current": self.current,
                "total": self.total,
                "percent": pct,
            }


def run_pull(
    *,
    catalog: Catalog,
    library: Library,
    now: datetime,
    worker: Worker | None = None,
    spotdl: DownloadConfig | None = None,
    cookies: CookieGate | None = None,
    progress: HistoryProgress | None = None,
) -> int | None:
    if progress:
        progress.start_fetching()
    started_at = now.isoformat(timespec="seconds")
    log.info("Starting history pull at %s", started_at)
    try:
        try:
            items = catalog.history()
        except CatalogError as exc:
            log.warning("History pull failed: %s", exc)
            library.record_pull(started_at, "failed", str(exc), [])
            library.record_event("History pull", "pull_failed", str(exc), level="warn", component="scheduler")
            return None
        pull_id = library.record_pull(started_at, "ok", None, items)
        recent = library.count_recent(pull_id)
        meta_by_id: dict[str, tuple[str, str | None, str | None]] = {}
        for item in items:
            if item.video_id not in meta_by_id:
                meta_by_id[item.video_id] = (item.played_label, item.thumbnail_url, item.album)
        qualifying = []
        for heard in recent:
            if heard.plays < PLAYS_TO_QUALIFY:
                continue
            _, _, album = meta_by_id.get(heard.video_id, ("", None, None))
            if library.is_owned(heard.video_id, heard.artist, heard.title, album=album or ""):
                if library.get_review(heard.video_id) is not None:
                    library.dismiss(heard.video_id)
                log.info("Skipping '%s - %s' (%s): already in library", heard.artist, heard.title, heard.video_id)
                continue
            if library.is_dismissed(heard.video_id):
                log.info("Skipping '%s - %s' (%s): permanently dismissed", heard.artist, heard.title, heard.video_id)
                continue
            if library.active_job(heard.video_id) is not None:
                log.info("Skipping '%s - %s' (%s): download already active", heard.artist, heard.title, heard.video_id)
                continue
            qualifying.append(heard)

        if progress:
            progress.start_processing(len(qualifying))
        log.info(
            "Fetched %d history items from YouTube Music (%d qualifying in recent shelves: Today, Yesterday, This week)",
            len(items), len(qualifying),
        )
        added = 0
        for heard in qualifying:
            if library.get_review(heard.video_id) is None:
                played_label, thumb, album = meta_by_id.get(heard.video_id, ("", None, None))
                library.add_review(
                    heard.video_id,
                    heard.artist,
                    heard.title,
                    reason="pending",
                    source_type="history",
                    source_label=played_label or "History",
                    played_label=played_label or None,
                    thumbnail_url=thumb,
                    heard_album=album,
                )
                log.info("Added '%s - %s' (%s) to review", heard.artist, heard.title, heard.video_id)
                added += 1
            if progress:
                progress.step()
        library.record_task_run("history_pull", 24)
        log.info("History pull completed: %d new item(s) added to review", added)
        return pull_id
    finally:
        if progress:
            progress.finish()


def sync_watched_playlists(
    *,
    catalog: Catalog,
    library: Library,
    worker: Worker,
    now: datetime | None = None,
    limit: int | None = None,
    sleep: Callable[[float], None] = time.sleep,
    pace_seconds: float = 0.25,
) -> int:
    """Diff watched playlists against the library and add new tracks to review or queue."""
    watched = library.list_watched_playlists()
    if not watched:
        return 0
    synced_at = (now or datetime.now(timezone.utc)).isoformat(timespec="seconds")
    added = 0
    for idx, wp in enumerate(watched):
        if idx > 0 and pace_seconds > 0:
            sleep(pace_seconds)
        try:
            title, songs = (
                catalog.playlist(wp.playlist_id, limit=limit)
                if limit is not None
                else catalog.playlist(wp.playlist_id)
            )
        except CatalogError as exc:
            log.warning("Watched playlist %s sync failed: %s", wp.playlist_id, exc)
            continue
        for song in songs:
            artist = song.all_artists
            if library.is_owned(song.video_id, artist, song.title, album=song.album or ""):
                if library.get_review(song.video_id) is not None:
                    library.dismiss(song.video_id)
                continue
            if library.is_dismissed(song.video_id):
                continue
            if library.active_job(song.video_id) is not None:
                continue
            if wp.auto_queue and worker.cookie_block_reason() is None:
                if worker.submit(song.video_id, artist, song.title, source="history") is not None:
                    added += 1
            elif library.get_review(song.video_id) is None:
                library.add_review(
                    song.video_id,
                    artist,
                    song.title,
                    reason="pending",
                    source_type="playlist",
                    source_label=title or wp.title,
                    thumbnail_url=song.thumbnail_url,
                    heard_album=song.album,
                )
                added += 1
        library.set_watched_playlist_synced(wp.playlist_id, synced_at, title=title or wp.title)
    return added


def sync_followed_artists(
    *,
    catalog: Catalog,
    library: Library,
    worker: Worker | None = None,
    now: datetime | None = None,
) -> int:
    """Check followed artists for new singles/albums/songs and send unseen ones to review or queue."""
    artists = library.list_followed_artists()
    if not artists:
        return 0
    synced_at = (now or datetime.now(timezone.utc)).isoformat(timespec="seconds")
    added = 0
    for fa in artists:
        try:
            name, songs = catalog.artist_releases(fa.channel_id)
        except CatalogError as exc:
            log.warning("Followed artist %s sync failed: %s", fa.channel_id, exc)
            continue
        for song in songs:
            artist = song.all_artists
            if library.is_owned(song.video_id, artist, song.title, album=song.album or ""):
                if library.get_review(song.video_id) is not None:
                    library.dismiss(song.video_id)
                continue
            if library.is_dismissed(song.video_id):
                continue
            if library.active_job(song.video_id) is not None:
                continue
            if fa.auto_queue and worker is not None and worker.cookie_block_reason() is None:
                if worker.submit(song.video_id, artist, song.title, source="history") is not None:
                    added += 1
            elif library.get_review(song.video_id) is None:
                library.add_review(
                    song.video_id,
                    artist,
                    song.title,
                    reason="pending",
                    source_type="artist",
                    source_label=name or fa.name,
                    thumbnail_url=song.thumbnail_url,
                    heard_album=song.album,
                )
                added += 1
        library.set_followed_artist_synced(fa.channel_id, synced_at, name=name or fa.name)
    return added


def is_due(now: datetime, hour: int, library: Library, last_attempt: date | None) -> bool:
    today = now.date()
    return (
        now.hour >= hour
        and last_attempt != today
        and not library.has_ok_pull_on(today.isoformat())
    )


class Scheduler:
    def __init__(
        self,
        *,
        catalog: Catalog,
        library: Library,
        worker: Worker,
        spotdl: DownloadConfig,
        cookies: CookieGate,
        timezone: str,
        hour: int,
        clock: Callable[[], datetime] | None = None,
        progress: HistoryProgress | None = None,
        music_dir: Path | None = None,
        scanner: Callable[[Path, Library], object] = scan,
        recycle_days: int | Callable[[], int] = 7,
        data_dir: Path | None = None,
        config_path: Path | None = None,
        playlist_sync_limit: int = 200,
    ) -> None:
        zone = ZoneInfo(timezone)
        self._zone = zone
        self._catalog = catalog
        self._library = library
        self._worker = worker
        self._spotdl = spotdl
        self._cookies = cookies
        self._hour = hour
        self._clock = clock or (lambda: datetime.now(zone))
        self._progress = progress
        self._music_dir = music_dir
        self._scanner = scanner
        self._get_recycle_days = recycle_days if callable(recycle_days) else (lambda: recycle_days)
        self._data_dir = data_dir
        self._config_path = config_path
        self._playlist_sync_limit = playlist_sync_limit
        self._last_attempt: date | None = None
        self._last_scan: date | None = None
        self._last_housekeep: date | None = None
        self._last_playlist_sync: date | None = None
        self._last_artist_sync: date | None = None
        self._last_backup: date | None = None
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def _ran_on_date(self, task_name: str, local_day: date) -> bool:
        last = self._library.get_task_last_run(task_name)
        if not last:
            return False
        try:
            dt = datetime.fromisoformat(last)
        except ValueError:
            return False
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(self._zone).date() == local_day

    def tick(self) -> bool:
        now = self._clock()
        today = now.date()
        if (
            self._music_dir is not None
            and now.hour >= self._hour
            and self._last_scan != today
            and not self._ran_on_date("library_scan", today)
        ):
            self._last_scan = today
            self._scanner(self._music_dir, self._library)
            self._library.record_task_run("library_scan", 24)
            cleanup_recycle(self._music_dir, self._get_recycle_days(), library=self._library)
            self._library.record_task_run("recycle_sweep", 24)
        if (
            now.hour >= self._hour
            and self._last_housekeep != today
            and not self._ran_on_date("housekeeping", today)
        ):
            self._last_housekeep = today
            self._library.housekeep()
            if self._data_dir is not None:
                self._library.gc_covers(self._data_dir / "covers")
            self._library.record_task_run("housekeeping", 24)
        if (
            self._catalog.is_configured()
            and now.hour >= self._hour
            and self._last_playlist_sync != today
            and not self._ran_on_date("playlist_sync", today)
        ):
            self._last_playlist_sync = today
            sync_watched_playlists(
                catalog=self._catalog,
                library=self._library,
                worker=self._worker,
                now=now,
                limit=self._playlist_sync_limit,
            )
            self._library.record_task_run("playlist_sync", 24)
        if (
            self._catalog.is_configured()
            and now.hour >= self._hour
            and self._last_artist_sync != today
            and not self._ran_on_date("artist_sync", today)
        ):
            self._last_artist_sync = today
            sync_followed_artists(
                catalog=self._catalog, library=self._library, worker=self._worker, now=now
            )
            self._library.record_task_run("artist_sync", 24)
        if (
            self._data_dir is not None
            and now.hour >= self._hour
            and self._last_backup != today
            and not self._ran_on_date("backup", today)
        ):
            self._last_backup = today
            last = last_backup_date(self._data_dir)
            if last is None or (today - last).days >= 7:
                backup_data(self._data_dir, self._config_path, today=today)
                self._library.record_task_run("backup", 168)
        if not self._catalog.is_configured():
            return False
        if not is_due(now, self._hour, self._library, self._last_attempt):
            return False
        if self._progress is not None and not self._progress.try_start_fetching():
            return False
        self._last_attempt = today
        run_pull(
            catalog=self._catalog, library=self._library,
            worker=self._worker, spotdl=self._spotdl, cookies=self._cookies, now=now,
            progress=self._progress,
        )
        return True

    def start(self) -> None:
        self._thread = threading.Thread(target=self._loop, name="keo-history", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=5)

    def _loop(self) -> None:
        while not self._stop.is_set():
            try:
                self.tick()
            except Exception:
                log.exception("History check crashed")
            self._stop.wait(CHECK_EVERY_SECONDS)
