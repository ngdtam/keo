"""SQLite store for owned songs, download jobs, the review list, and history pulls.

This is the only module that writes the database. One lock serializes access
because the web threads, the worker, and the scheduler share one connection.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import re
import secrets
import sqlite3
import threading
import uuid
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from keo.core.catalog_reader import (
    AUDIO_EXT,
    AuthUser,
    Song,
    _row_to_auth_user,
    _row_to_song,
    derive_audio_rel_path,
    external_id_for_video_id,
    inside_music,
    list_audio,
    resolve_track_uuid,
)
from keo.match import (
    albums_match,
    artist_matches_song,
    artists_overlap,
    clean_title,
    fold_diacritics,
    normalize,
    title_variants,
    titles_subsequence_match,
)
from keo.records import HistoryItem


SCHEMA = """
CREATE TABLE IF NOT EXISTS history_pulls (
    id INTEGER PRIMARY KEY,
    started_at TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('ok', 'failed')),
    error TEXT
);
CREATE TABLE IF NOT EXISTS history_items (
    id INTEGER PRIMARY KEY,
    pull_id INTEGER NOT NULL REFERENCES history_pulls (id),
    video_id TEXT NOT NULL,
    artist TEXT NOT NULL,
    title TEXT NOT NULL,
    played_label TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS songs (
    id INTEGER PRIMARY KEY,
    video_id TEXT,
    artist_key TEXT NOT NULL,
    title_key TEXT NOT NULL,
    spotify_id TEXT,
    artist TEXT NOT NULL,
    title TEXT NOT NULL,
    audio_path TEXT,
    audio_mtime REAL,
    audio_size INTEGER,
    audio_card TEXT,
    audio_details TEXT,
    has_cover INTEGER,
    album TEXT,
    album_key TEXT NOT NULL DEFAULT '',
    album_artist TEXT,
    deezer_album_id TEXT,
    cover_url TEXT,
    album_type TEXT,
    track_number INTEGER,
    disc_number INTEGER,
    year TEXT,
    genre TEXT,
    file_state TEXT NOT NULL DEFAULT 'bookmarked',
    tag_schema_version INTEGER NOT NULL DEFAULT 0,
    track_uuid TEXT NOT NULL,
    deleted_at TEXT,
    audio_rel_path TEXT
);
CREATE TABLE IF NOT EXISTS track_external_ids (
    provider TEXT NOT NULL,
    external_id TEXT NOT NULL,
    track_uuid TEXT NOT NULL,
    PRIMARY KEY (provider, external_id)
);
CREATE TABLE IF NOT EXISTS track_aliases (
    old_track_uuid TEXT PRIMARY KEY,
    canonical_track_uuid TEXT NOT NULL,
    reason TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE VIRTUAL TABLE IF NOT EXISTS songs_fts USING fts5(
    artist,
    title,
    album,
    tokenize='unicode61 remove_diacritics 2'
);
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY,
    video_id TEXT NOT NULL,
    artist TEXT NOT NULL,
    title TEXT NOT NULL,
    spotify_url TEXT,
    spotify_id TEXT,
    status TEXT NOT NULL CHECK (status IN ('queued', 'running', 'succeeded', 'failed')),
    source TEXT NOT NULL CHECK (source IN ('manual', 'history', 'review', 'library', 'youtube')),
    error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    format TEXT,
    premium INTEGER,
    retry_count INTEGER NOT NULL DEFAULT 0,
    next_retry_at TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS jobs_one_active
    ON jobs (video_id) WHERE status IN ('queued', 'running');
CREATE TABLE IF NOT EXISTS recycle_entries (
    recycle_name TEXT PRIMARY KEY,
    original_rel_path TEXT NOT NULL,
    deleted_at TEXT NOT NULL,
    size INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS review (
    video_id TEXT PRIMARY KEY,
    heard_artist TEXT NOT NULL,
    heard_title TEXT NOT NULL,
    candidate_artist TEXT,
    candidate_title TEXT,
    spotify_url TEXT,
    spotify_id TEXT,
    reason TEXT NOT NULL CHECK (reason IN ('pending', 'close_match', 'weak_match', 'no_metadata')),
    created_at TEXT NOT NULL,
    source_type TEXT,
    source_label TEXT,
    played_label TEXT,
    thumbnail_url TEXT,
    heard_album TEXT
);
CREATE TABLE IF NOT EXISTS dismissed (
    video_id TEXT PRIMARY KEY,
    artist TEXT NOT NULL DEFAULT '',
    title TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS watched_playlists (
    playlist_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    auto_queue INTEGER NOT NULL DEFAULT 0,
    last_synced_at TEXT,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS followed_artists (
    channel_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    auto_queue INTEGER NOT NULL DEFAULT 0,
    last_synced_at TEXT,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY,
    created_at TEXT NOT NULL,
    song TEXT NOT NULL,
    kind TEXT NOT NULL,
    detail TEXT NOT NULL DEFAULT '',
    level TEXT NOT NULL DEFAULT 'info',
    component TEXT NOT NULL DEFAULT 'activity'
);
CREATE TABLE IF NOT EXISTS scheduled_tasks (
    name TEXT PRIMARY KEY,
    interval_hours INTEGER NOT NULL,
    last_run TEXT,
    last_duration_ms INTEGER,
    last_summary TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS auth_user (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    username TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    api_key TEXT NOT NULL,
    api_key_rotated INTEGER NOT NULL DEFAULT 0,
    session_secret TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS auth_sessions (
    token_hash TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    last_seen_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS artist_covers (
    artist_key TEXT PRIMARY KEY,
    artist_name TEXT NOT NULL,
    cover_url TEXT NOT NULL DEFAULT '',
    fetched_at TEXT NOT NULL
);
"""


@dataclass(frozen=True)
class Job:
    id: int
    video_id: str
    artist: str
    title: str
    spotify_url: str | None
    spotify_id: str | None
    status: str
    source: str
    error: str | None
    created_at: str
    updated_at: str
    format: str | None = None
    premium: int | None = None
    retry_count: int = 0
    next_retry_at: str | None = None


@dataclass(frozen=True)
class ReviewRow:
    video_id: str
    heard_artist: str
    heard_title: str
    candidate_artist: str | None
    candidate_title: str | None
    spotify_url: str | None
    spotify_id: str | None
    reason: str
    created_at: str
    source_type: str | None = None
    source_label: str | None = None
    played_label: str | None = None
    thumbnail_url: str | None = None
    heard_album: str | None = None


@dataclass(frozen=True)
class DismissedRow:
    video_id: str
    artist: str
    title: str
    created_at: str


@dataclass(frozen=True)
class HeardCount:
    video_id: str
    artist: str
    title: str
    plays: int


@dataclass(frozen=True)
class WatchedPlaylist:
    playlist_id: str
    title: str
    auto_queue: bool
    last_synced_at: str | None
    created_at: str


@dataclass(frozen=True)
class FollowedArtist:
    channel_id: str
    name: str
    last_synced_at: str | None
    created_at: str
    auto_queue: bool = False


@dataclass(frozen=True)
class Event:
    id: int
    created_at: str
    song: str
    kind: str
    detail: str
    level: str = "info"
    component: str = "activity"


@dataclass(frozen=True)
class HistoryPull:
    id: int
    started_at: str
    status: str
    error: str | None


@dataclass(frozen=True)
class ScheduledTask:
    name: str
    interval_hours: int
    last_run: str | None
    last_duration_ms: int | None = None
    last_summary: str = ""


class SetupAlreadyCompleteError(Exception):
    """Raised when initial user setup is attempted after credentials are already set."""


def _validate_credentials(username: str, password: str) -> str:
    norm_username = username.strip().lower()
    if not norm_username:
        raise ValueError("Username must not be empty")
    if not password or not password.strip():
        raise ValueError("Password must not be empty")
    return norm_username


def hash_password(password: str, salt_hex: str) -> str:
    return hashlib.pbkdf2_hmac(
        "sha512",
        password.encode("utf-8"),
        bytes.fromhex(salt_hex),
        100_000,
        dklen=32,
    ).hex()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


RECENT_PLAYED_LABELS: tuple[str, ...] = ("Today", "Yesterday", "This week")


artists_overlap = artists_overlap


def _artist_in_filename(artist: str, audio_path: str) -> bool:
    if not artist or not audio_path:
        return False
    filename = Path(audio_path).stem
    artist_norm = normalize(artist)
    filename_norm = normalize(filename)
    return bool(artist_norm) and f" {artist_norm} " in f" {filename_norm} "


LATEST_VERSION = 26


class Library:
    def __init__(
        self,
        db_path: Path,
        archive_path: Path | None = None,
        *,
        music_dir: Path | None = None,
    ) -> None:
        self._archive_path = archive_path
        self._music_dir = music_dir
        self._lock = threading.Lock()
        self._db = sqlite3.connect(db_path, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._db.execute("PRAGMA journal_mode = WAL")
        self._db.execute("PRAGMA synchronous = NORMAL")
        self._db.execute("PRAGMA foreign_keys = ON")
        self._db.execute("PRAGMA busy_timeout = 5000")
        self._db.execute("PRAGMA temp_store = MEMORY")
        is_fresh = (
            self._db.execute(
                "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
            ).fetchone()
            is None
        )
        self._db.executescript(SCHEMA)
        self._migrate(is_fresh)

    def _ensure_indexes_and_triggers(self) -> None:
        with self._db:
            self._db.execute("CREATE INDEX IF NOT EXISTS idx_songs_title_key ON songs (title_key)")
            self._db.execute(
                "CREATE INDEX IF NOT EXISTS idx_songs_audio_path ON songs (audio_path) WHERE audio_path IS NOT NULL"
            )
            self._db.execute(
                "CREATE INDEX IF NOT EXISTS idx_songs_deezer_album_id ON songs (deezer_album_id) WHERE deezer_album_id IS NOT NULL"
            )
            self._db.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_songs_track_uuid ON songs (track_uuid)"
            )
            self._db.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_songs_video_id_alive"
                " ON songs (video_id) WHERE video_id IS NOT NULL AND deleted_at IS NULL"
            )
            self._db.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_songs_spotify_id_alive"
                " ON songs (spotify_id) WHERE spotify_id IS NOT NULL AND deleted_at IS NULL"
            )
            self._db.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_songs_identity_alive"
                " ON songs (artist_key, title_key, album_key) WHERE deleted_at IS NULL"
            )
            self._db.execute(
                "CREATE INDEX IF NOT EXISTS idx_track_external_ids_uuid"
                " ON track_external_ids (track_uuid)"
            )
            self._db.execute(
                "CREATE INDEX IF NOT EXISTS idx_track_aliases_canonical"
                " ON track_aliases (canonical_track_uuid)"
            )
            self._db.execute("CREATE INDEX IF NOT EXISTS idx_jobs_status_created ON jobs (status, created_at)")
            self._db.execute(
                "CREATE INDEX IF NOT EXISTS idx_jobs_spotify_id ON jobs (spotify_id) WHERE spotify_id IS NOT NULL"
            )
            self._db.execute("CREATE INDEX IF NOT EXISTS idx_history_items_pull_id ON history_items (pull_id)")
            self._db.execute("CREATE INDEX IF NOT EXISTS idx_auth_sessions_expires ON auth_sessions (expires_at)")
            self._db.execute(
                "CREATE INDEX IF NOT EXISTS idx_jobs_retry ON jobs (status, next_retry_at)"
                " WHERE next_retry_at IS NOT NULL"
            )
            # Recreate FTS triggers so tombstoned rows are never indexed.
            self._db.execute("DROP TRIGGER IF EXISTS songs_fts_ai")
            self._db.execute("DROP TRIGGER IF EXISTS songs_fts_ad")
            self._db.execute("DROP TRIGGER IF EXISTS songs_fts_au")
            self._db.execute("DROP TRIGGER IF EXISTS songs_fts_au_alive")
            self._db.execute("DROP TRIGGER IF EXISTS songs_fts_au_tombstone")
            self._db.execute(
                """
                CREATE TRIGGER songs_fts_ai AFTER INSERT ON songs
                WHEN NEW.deleted_at IS NULL BEGIN
                    INSERT OR REPLACE INTO songs_fts(rowid, artist, title, album)
                    VALUES (NEW.id, NEW.artist, NEW.title, COALESCE(NEW.album, ''));
                END
                """
            )
            self._db.execute(
                """
                CREATE TRIGGER songs_fts_ad AFTER DELETE ON songs BEGIN
                    DELETE FROM songs_fts WHERE rowid = OLD.id;
                END
                """
            )
            self._db.execute(
                """
                CREATE TRIGGER songs_fts_au_alive AFTER UPDATE OF artist, title, album, deleted_at ON songs
                WHEN NEW.deleted_at IS NULL BEGIN
                    INSERT OR REPLACE INTO songs_fts(rowid, artist, title, album)
                    VALUES (NEW.id, NEW.artist, NEW.title, COALESCE(NEW.album, ''));
                END
                """
            )
            self._db.execute(
                """
                CREATE TRIGGER songs_fts_au_tombstone AFTER UPDATE OF deleted_at ON songs
                WHEN NEW.deleted_at IS NOT NULL BEGIN
                    DELETE FROM songs_fts WHERE rowid = OLD.id;
                END
                """
            )

    def _migrate(self, is_fresh: bool) -> None:
        version = self._db.execute("PRAGMA user_version").fetchone()[0]
        if is_fresh and version == 0:
            self._ensure_indexes_and_triggers()
            with self._db:
                self._db.execute(f"PRAGMA user_version = {LATEST_VERSION}")
            return
        if version < 1:
            columns = {row[1] for row in self._db.execute("PRAGMA table_info(jobs)")}
            song_columns = {row[1] for row in self._db.execute("PRAGMA table_info(songs)")}
            with self._db:
                if "format" not in columns:
                    self._db.execute("ALTER TABLE jobs ADD COLUMN format TEXT")
                if "premium" not in columns:
                    self._db.execute("ALTER TABLE jobs ADD COLUMN premium INTEGER")
                if "audio_path" not in song_columns:
                    self._db.execute("ALTER TABLE songs ADD COLUMN audio_path TEXT")
            self._accept_library_source()
            self._accept_close_match_review()
            with self._db:
                self._db.execute("PRAGMA user_version = 1")
        if version < 2:
            song_columns = {row[1] for row in self._db.execute("PRAGMA table_info(songs)")}
            with self._db:
                for col, col_type in (
                    ("audio_mtime", "REAL"),
                    ("audio_size", "INTEGER"),
                    ("audio_card", "TEXT"),
                    ("audio_details", "TEXT"),
                    ("has_cover", "INTEGER"),
                ):
                    if col not in song_columns:
                        self._db.execute(f"ALTER TABLE songs ADD COLUMN {col} {col_type}")
                self._db.execute("PRAGMA user_version = 2")
        if version < 3:
            with self._db:
                self._db.execute("PRAGMA user_version = 3")
        if version < 4:
            with self._db:
                self._db.execute("PRAGMA user_version = 4")
        if version < 5:
            with self._db:
                self._db.execute("PRAGMA user_version = 5")
        if version < 6:
            with self._db:
                self._db.execute("PRAGMA user_version = 6")
        if version < 7:
            with self._db:
                self._db.execute(
                    """
                    CREATE TABLE IF NOT EXISTS auth_user (
                        id INTEGER PRIMARY KEY CHECK (id = 1),
                        username TEXT NOT NULL,
                        password_hash TEXT NOT NULL,
                        salt TEXT NOT NULL,
                        api_key TEXT NOT NULL,
                        api_key_rotated INTEGER NOT NULL DEFAULT 0,
                        updated_at TEXT NOT NULL
                    )
                    """
                )
                self._db.execute("PRAGMA user_version = 7")
        if version < 8:
            auth_columns = {row[1] for row in self._db.execute("PRAGMA table_info(auth_user)")}
            with self._db:
                if "session_secret" not in auth_columns:
                    self._db.execute(
                        "ALTER TABLE auth_user ADD COLUMN session_secret TEXT NOT NULL DEFAULT ''"
                    )
                self._db.execute("PRAGMA user_version = 8")
        if version < 9:
            song_columns = {row[1] for row in self._db.execute("PRAGMA table_info(songs)")}
            with self._db:
                if "album" not in song_columns:
                    self._db.execute("ALTER TABLE songs ADD COLUMN album TEXT")
                self._db.execute("PRAGMA user_version = 9")
        if version < 10:
            song_columns = {row[1] for row in self._db.execute("PRAGMA table_info(songs)")}
            with self._db:
                for col, col_type in (
                    ("mb_release_group_id", "TEXT"),
                    ("cover_url", "TEXT"),
                    ("album_type", "TEXT"),
                ):
                    if col not in song_columns:
                        self._db.execute(f"ALTER TABLE songs ADD COLUMN {col} {col_type}")
                self._db.execute("PRAGMA user_version = 10")
        if version < 11:
            song_columns = {row[1] for row in self._db.execute("PRAGMA table_info(songs)")}
            with self._db:
                for col, col_type in (
                    ("track_number", "INTEGER"),
                    ("disc_number", "INTEGER"),
                ):
                    if col not in song_columns:
                        self._db.execute(f"ALTER TABLE songs ADD COLUMN {col} {col_type}")
                self._db.execute("PRAGMA user_version = 11")
        if version < 12:
            self._add_album_key_unique()
            with self._db:
                self._db.execute("PRAGMA user_version = 12")
        if version < 13:
            song_columns = {row[1] for row in self._db.execute("PRAGMA table_info(songs)")}
            with self._db:
                if "album_artist" not in song_columns:
                    self._db.execute("ALTER TABLE songs ADD COLUMN album_artist TEXT")
                self._db.execute("PRAGMA user_version = 13")
            self.rebuild_search_index()
        if version < 14:
            dismissed_cols = {row[1] for row in self._db.execute("PRAGMA table_info(dismissed)")}
            with self._db:
                for col in ("artist", "title"):
                    if col not in dismissed_cols:
                        self._db.execute(f"ALTER TABLE dismissed ADD COLUMN {col} TEXT NOT NULL DEFAULT ''")
                self._db.execute("PRAGMA user_version = 14")
        if version < 15:
            review_cols = {row[1] for row in self._db.execute("PRAGMA table_info(review)")}
            with self._db:
                for col in ("source_type", "source_label", "played_label", "thumbnail_url"):
                    if col not in review_cols:
                        self._db.execute(f"ALTER TABLE review ADD COLUMN {col} TEXT")
                self._db.execute("PRAGMA user_version = 15")
        if version < 16:
            fa_cols = {row[1] for row in self._db.execute("PRAGMA table_info(followed_artists)")}
            with self._db:
                if "auto_queue" not in fa_cols:
                    self._db.execute(
                        "ALTER TABLE followed_artists ADD COLUMN auto_queue INTEGER NOT NULL DEFAULT 0"
                    )
                self._db.execute("PRAGMA user_version = 16")
        if version < 17:
            song_columns = {row[1] for row in self._db.execute("PRAGMA table_info(songs)")}
            rg_col = "deezer_album_id" if "deezer_album_id" in song_columns else "mb_release_group_id"
            with self._db:
                dup_rows = self._db.execute(
                    f"SELECT b.id FROM songs b"
                    f" WHERE b.audio_path IS NULL"
                    f"   AND b.{rg_col} IS NOT NULL AND b.{rg_col} != ''"
                    f"   AND EXISTS ("
                    f"     SELECT 1 FROM songs o"
                    f"     WHERE o.id != b.id AND o.audio_path IS NOT NULL"
                    f"       AND o.{rg_col} = b.{rg_col}"
                    f"       AND o.title_key = b.title_key"
                    f"   )"
                ).fetchall()
                deleted_ids = [int(r["id"]) for r in dup_rows]
                if deleted_ids:
                    placeholders = ", ".join("?" for _ in deleted_ids)
                    self._db.execute(f"DELETE FROM songs WHERE id IN ({placeholders})", deleted_ids)
                    self._delete_fts_locked(deleted_ids)

                rg_rows = self._db.execute(
                    f"SELECT id, album, album_key, {rg_col} FROM songs"
                    f" WHERE {rg_col} IS NOT NULL AND {rg_col} != ''"
                    f"   AND album IS NOT NULL AND album != ''"
                    f" ORDER BY id"
                ).fetchall()
                by_rg: dict[str, list[sqlite3.Row]] = {}
                for r in rg_rows:
                    by_rg.setdefault(str(r[rg_col]), []).append(r)
                for rows in by_rg.values():
                    if len({r["album"] for r in rows}) <= 1:
                        continue
                    counts = Counter(str(r["album"]) for r in rows)
                    matching_key = {
                        str(r["album"]) for r in rows if normalize(str(r["album"])) == r["album_key"]
                    }
                    majority_album = max(
                        counts,
                        key=lambda name: (counts[name], name in matching_key),
                    )
                    majority_key = normalize(majority_album)
                    for r in rows:
                        if r["album"] != majority_album or r["album_key"] != majority_key:
                            try:
                                self._db.execute(
                                    "UPDATE songs SET album = ?, album_key = ? WHERE id = ?",
                                    (majority_album, majority_key, r["id"]),
                                )
                            except sqlite3.IntegrityError:
                                self._db.execute(
                                    "UPDATE songs SET album = ? WHERE id = ?",
                                    (majority_album, r["id"]),
                                )
                            self._sync_fts_locked(int(r["id"]))
                self._db.execute("PRAGMA user_version = 17")
        if version < 18:
            song_columns = {row[1] for row in self._db.execute("PRAGMA table_info(songs)")}
            with self._db:
                if "file_state" not in song_columns:
                    self._db.execute(
                        "ALTER TABLE songs ADD COLUMN file_state TEXT NOT NULL DEFAULT 'bookmarked'"
                    )
                if "tag_schema_version" not in song_columns:
                    self._db.execute(
                        "ALTER TABLE songs ADD COLUMN tag_schema_version INTEGER NOT NULL DEFAULT 0"
                    )
                self._db.execute(
                    """
                    CREATE TABLE IF NOT EXISTS recycle_entries (
                        recycle_name TEXT PRIMARY KEY,
                        original_rel_path TEXT NOT NULL,
                        deleted_at TEXT NOT NULL,
                        size INTEGER NOT NULL DEFAULT 0
                    )
                    """
                )
                self._db.execute(
                    "UPDATE songs SET file_state = 'on_disk' WHERE audio_path IS NOT NULL"
                )
                self._db.execute(
                    "UPDATE songs SET file_state = 'missing'"
                    " WHERE audio_path IS NULL AND ("
                    "   EXISTS (SELECT 1 FROM jobs j WHERE j.video_id = songs.video_id)"
                    "   OR (songs.spotify_id IS NOT NULL AND EXISTS (SELECT 1 FROM jobs j WHERE j.spotify_id = songs.spotify_id))"
                    " )"
                )
                self._db.execute("DELETE FROM songs_fts")
                self._db.execute(
                    "INSERT INTO songs_fts(rowid, artist, title, album)"
                    " SELECT id, artist, title, COALESCE(album, '') FROM songs"
                )
                self._db.execute("INSERT INTO songs_fts(songs_fts) VALUES('optimize')")
                self._db.execute("PRAGMA user_version = 18")
        if version < 19:
            job_columns = {row[1] for row in self._db.execute("PRAGMA table_info(jobs)")}
            with self._db:
                if "retry_count" not in job_columns:
                    self._db.execute(
                        "ALTER TABLE jobs ADD COLUMN retry_count INTEGER NOT NULL DEFAULT 0"
                    )
                if "next_retry_at" not in job_columns:
                    self._db.execute("ALTER TABLE jobs ADD COLUMN next_retry_at TEXT")
                self._db.execute(
                    """
                    CREATE TABLE IF NOT EXISTS auth_sessions (
                        token_hash TEXT PRIMARY KEY,
                        created_at TEXT NOT NULL,
                        expires_at TEXT NOT NULL,
                        last_seen_at TEXT NOT NULL
                    )
                    """
                )
                self._db.execute("PRAGMA user_version = 19")
        if version < 20:
            with self._db:
                self._db.execute("DROP TABLE IF EXISTS songs_fts")
                self._db.execute(
                    """
                    CREATE VIRTUAL TABLE songs_fts USING fts5(
                        artist,
                        title,
                        album,
                        tokenize='unicode61 remove_diacritics 2'
                    )
                    """
                )
                self._db.execute(
                    "INSERT INTO songs_fts(rowid, artist, title, album)"
                    " SELECT id, artist, title, COALESCE(album, '') FROM songs"
                )
                self._db.execute("INSERT INTO songs_fts(songs_fts) VALUES('optimize')")
                self._db.execute("PRAGMA user_version = 20")
        if version < 21:
            with self._db:
                self._db.execute(
                    """
                    CREATE TABLE IF NOT EXISTS artist_covers (
                        artist_key TEXT PRIMARY KEY,
                        artist_name TEXT NOT NULL,
                        cover_url TEXT NOT NULL DEFAULT '',
                        fetched_at TEXT NOT NULL
                    )
                    """
                )
                self._db.execute("PRAGMA user_version = 21")
        if version < 22:
            with self._db:
                self._db.execute("DROP INDEX IF EXISTS idx_songs_rg_id")
                song_columns = {row[1] for row in self._db.execute("PRAGMA table_info(songs)")}
                if "mb_release_group_id" in song_columns and "deezer_album_id" not in song_columns:
                    self._db.execute("ALTER TABLE songs RENAME COLUMN mb_release_group_id TO deezer_album_id")
                mb_rows = self._db.execute(
                    "SELECT id, video_id, audio_path FROM songs WHERE video_id LIKE 'mb:%'"
                ).fetchall()
                for r in mb_rows:
                    new_vid = "dz:" + str(r["video_id"])[3:]
                    conflict = self._db.execute(
                        "SELECT id FROM songs WHERE video_id = ? AND id != ?",
                        (new_vid, r["id"]),
                    ).fetchone()
                    if conflict is not None:
                        if r["audio_path"] is None:
                            self._db.execute("DELETE FROM songs WHERE id = ?", (r["id"],))
                    else:
                        self._db.execute(
                            "UPDATE songs SET video_id = ? WHERE id = ?",
                            (new_vid, r["id"]),
                        )
                self._db.execute(
                    "UPDATE jobs SET video_id = 'dz:' || substr(video_id, 4) WHERE video_id LIKE 'mb:%'"
                )
                self._merge_unlinked_album_tracks()
                self._db.execute("PRAGMA user_version = 22")
        if version < 23:
            review_cols = {row[1] for row in self._db.execute("PRAGMA table_info(review)")}
            with self._db:
                if "heard_album" not in review_cols:
                    self._db.execute("ALTER TABLE review ADD COLUMN heard_album TEXT")
                self._db.execute("PRAGMA user_version = 23")
        if version < 24:
            song_columns = {row[1] for row in self._db.execute("PRAGMA table_info(songs)")}
            with self._db:
                if "year" not in song_columns:
                    self._db.execute("ALTER TABLE songs ADD COLUMN year TEXT")
                if "genre" not in song_columns:
                    self._db.execute("ALTER TABLE songs ADD COLUMN genre TEXT")
                self._db.execute("PRAGMA user_version = 24")
        if version < 25:
            event_cols = {row[1] for row in self._db.execute("PRAGMA table_info(events)")}
            task_cols = {row[1] for row in self._db.execute("PRAGMA table_info(scheduled_tasks)")}
            with self._db:
                if "level" not in event_cols:
                    self._db.execute("ALTER TABLE events ADD COLUMN level TEXT NOT NULL DEFAULT 'info'")
                if "component" not in event_cols:
                    self._db.execute("ALTER TABLE events ADD COLUMN component TEXT NOT NULL DEFAULT 'activity'")
                if "last_duration_ms" not in task_cols:
                    self._db.execute("ALTER TABLE scheduled_tasks ADD COLUMN last_duration_ms INTEGER")
                if "last_summary" not in task_cols:
                    self._db.execute("ALTER TABLE scheduled_tasks ADD COLUMN last_summary TEXT NOT NULL DEFAULT ''")
                self._db.execute("PRAGMA user_version = 25")
        if version < 26:
            self._migrate_v26()
        self._ensure_indexes_and_triggers()

    def _migrate_v26(self) -> None:
        """Rebuild songs for stable track_uuid, tombstones, partial unique indexes, and aliases."""
        song_columns = {row[1] for row in self._db.execute("PRAGMA table_info(songs)")}
        with self._db:
            self._db.execute("DROP TABLE IF EXISTS songs_next")
            self._db.execute(
                """
                CREATE TABLE songs_next (
                    id INTEGER PRIMARY KEY,
                    video_id TEXT,
                    artist_key TEXT NOT NULL,
                    title_key TEXT NOT NULL,
                    spotify_id TEXT,
                    artist TEXT NOT NULL,
                    title TEXT NOT NULL,
                    audio_path TEXT,
                    audio_mtime REAL,
                    audio_size INTEGER,
                    audio_card TEXT,
                    audio_details TEXT,
                    has_cover INTEGER,
                    album TEXT,
                    album_key TEXT NOT NULL DEFAULT '',
                    album_artist TEXT,
                    deezer_album_id TEXT,
                    cover_url TEXT,
                    album_type TEXT,
                    track_number INTEGER,
                    disc_number INTEGER,
                    year TEXT,
                    genre TEXT,
                    file_state TEXT NOT NULL DEFAULT 'bookmarked',
                    tag_schema_version INTEGER NOT NULL DEFAULT 0,
                    track_uuid TEXT NOT NULL,
                    deleted_at TEXT,
                    audio_rel_path TEXT
                )
                """
            )
            self._db.execute(
                """
                CREATE TABLE IF NOT EXISTS track_external_ids (
                    provider TEXT NOT NULL,
                    external_id TEXT NOT NULL,
                    track_uuid TEXT NOT NULL,
                    PRIMARY KEY (provider, external_id)
                )
                """
            )
            self._db.execute(
                """
                CREATE TABLE IF NOT EXISTS track_aliases (
                    old_track_uuid TEXT PRIMARY KEY,
                    canonical_track_uuid TEXT NOT NULL,
                    reason TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL
                )
                """
            )
            rows = self._db.execute("SELECT * FROM songs ORDER BY id").fetchall()
            for r in rows:
                keys = r.keys()
                raw_uuid = r["track_uuid"] if "track_uuid" in keys else None
                track_uuid = str(raw_uuid).strip() if raw_uuid else str(uuid.uuid4())
                deleted_at = r["deleted_at"] if "deleted_at" in keys else None
                existing_rel = r["audio_rel_path"] if "audio_rel_path" in keys else None
                audio_rel_path = (
                    existing_rel
                    if existing_rel
                    else derive_audio_rel_path(r["audio_path"], self._music_dir)
                )
                self._db.execute(
                    """
                    INSERT INTO songs_next (
                        id, video_id, artist_key, title_key, spotify_id, artist, title,
                        audio_path, audio_mtime, audio_size, audio_card, audio_details, has_cover,
                        album, album_key, album_artist, deezer_album_id, cover_url, album_type,
                        track_number, disc_number, year, genre, file_state, tag_schema_version,
                        track_uuid, deleted_at, audio_rel_path
                    ) VALUES (
                        ?, ?, ?, ?, ?, ?, ?,
                        ?, ?, ?, ?, ?, ?,
                        ?, ?, ?, ?, ?, ?,
                        ?, ?, ?, ?, ?, ?,
                        ?, ?, ?
                    )
                    """,
                    (
                        r["id"], r["video_id"], r["artist_key"], r["title_key"],
                        r["spotify_id"], r["artist"], r["title"],
                        r["audio_path"], r["audio_mtime"], r["audio_size"],
                        r["audio_card"], r["audio_details"], r["has_cover"],
                        r["album"],
                        r["album_key"] if "album_key" in keys else normalize(r["album"] or ""),
                        r["album_artist"] if "album_artist" in keys else None,
                        r["deezer_album_id"] if "deezer_album_id" in keys else None,
                        r["cover_url"] if "cover_url" in keys else None,
                        r["album_type"] if "album_type" in keys else None,
                        r["track_number"] if "track_number" in keys else None,
                        r["disc_number"] if "disc_number" in keys else None,
                        r["year"] if "year" in keys else None,
                        r["genre"] if "genre" in keys else None,
                        r["file_state"] if "file_state" in keys else "bookmarked",
                        r["tag_schema_version"] if "tag_schema_version" in keys else 0,
                        track_uuid,
                        deleted_at,
                        audio_rel_path,
                    ),
                )
                vid = r["video_id"]
                if vid:
                    provider, ext_id = external_id_for_video_id(str(vid))
                    self._db.execute(
                        "INSERT OR IGNORE INTO track_external_ids (provider, external_id, track_uuid)"
                        " VALUES (?, ?, ?)",
                        (provider, ext_id, track_uuid),
                    )
                sp_id = r["spotify_id"]
                if sp_id:
                    self._db.execute(
                        "INSERT OR IGNORE INTO track_external_ids (provider, external_id, track_uuid)"
                        " VALUES ('spotify', ?, ?)",
                        (str(sp_id), track_uuid),
                    )
            self._db.execute("DROP TABLE songs")
            self._db.execute("ALTER TABLE songs_next RENAME TO songs")
            self._db.execute("DELETE FROM songs_fts")
            self._db.execute(
                "INSERT INTO songs_fts(rowid, artist, title, album)"
                " SELECT id, artist, title, COALESCE(album, '') FROM songs WHERE deleted_at IS NULL"
            )
            self._db.execute("INSERT INTO songs_fts(songs_fts) VALUES('optimize')")
            self._db.execute("PRAGMA user_version = 26")
        _ = song_columns

    def _merge_unlinked_album_tracks(self) -> int:
        """Merge unlinked on-disk album tracks (e.g. subtitle variants) into bookmarked release rows."""
        bookmarks = self._db.execute(
            "SELECT * FROM songs"
            " WHERE audio_path IS NULL AND deezer_album_id IS NOT NULL AND deezer_album_id != ''"
            "   AND album IS NOT NULL AND album != ''"
        ).fetchall()
        unlinked = self._db.execute(
            "SELECT * FROM songs"
            " WHERE audio_path IS NOT NULL AND (deezer_album_id IS NULL OR deezer_album_id = '')"
            "   AND album IS NOT NULL AND album != ''"
        ).fetchall()
        merged = 0
        used_ids: set[int] = set()
        for bm in bookmarks:
            bm_variants = title_variants(str(bm["title"] or ""), str(bm["artist"] or ""))
            if not bm_variants:
                continue
            bm_artist = str(bm["artist"] or "")
            bm_album = str(bm["album"] or "")
            match_cand = None
            for cand in unlinked:
                cid = int(cand["id"])
                if cid in used_ids:
                    continue
                cand_artist = str(cand["artist"] or "")
                if not (bm_variants & title_variants(str(cand["title"] or ""), cand_artist)):
                    continue
                cand_aa = str(cand["album_artist"] or "")
                if not (
                    artists_overlap(bm_artist, cand_artist)
                    or (cand_aa and artists_overlap(bm_artist, cand_aa))
                ):
                    continue
                if not albums_match(bm_album, str(cand["album"] or "")):
                    continue
                match_cand = cand
                break
            if match_cand is None:
                continue
            cid = int(match_cand["id"])
            used_ids.add(cid)
            if "track_uuid" in bm.keys():
                self._merge_song_into_locked(int(bm["id"]), cid, "merge_unlinked_album_track")
            else:
                self._db.execute("DELETE FROM songs WHERE id = ?", (bm["id"],))
            target_album_key = normalize(bm_album)
            dup = self._db.execute(
                "SELECT id FROM songs WHERE artist_key = ? AND title_key = ? AND album_key = ? AND id != ?",
                (match_cand["artist_key"], match_cand["title_key"], target_album_key, cid),
            ).fetchone()
            if dup is None:
                self._db.execute(
                    "UPDATE songs SET"
                    " album = ?,"
                    " album_key = ?,"
                    " album_type = COALESCE(album_type, ?),"
                    " deezer_album_id = ?,"
                    " cover_url = COALESCE(cover_url, ?),"
                    " track_number = COALESCE(track_number, ?),"
                    " disc_number = COALESCE(disc_number, ?)"
                    " WHERE id = ?",
                    (
                        bm_album,
                        target_album_key,
                        bm["album_type"],
                        bm["deezer_album_id"],
                        bm["cover_url"],
                        bm["track_number"],
                        bm["disc_number"],
                        cid,
                    ),
                )
            else:
                self._db.execute(
                    "UPDATE songs SET"
                    " album_type = COALESCE(album_type, ?),"
                    " deezer_album_id = ?,"
                    " cover_url = COALESCE(cover_url, ?),"
                    " track_number = COALESCE(track_number, ?),"
                    " disc_number = COALESCE(disc_number, ?)"
                    " WHERE id = ?",
                    (
                        bm["album_type"],
                        bm["deezer_album_id"],
                        bm["cover_url"],
                        bm["track_number"],
                        bm["disc_number"],
                        cid,
                    ),
                )
            merged += 1
        return merged

    def _add_album_key_unique(self) -> None:
        song_columns = {row[1] for row in self._db.execute("PRAGMA table_info(songs)")}
        if "album_key" in song_columns:
            return
        with self._db:
            self._db.execute("DROP TABLE IF EXISTS songs_next")
            self._db.execute(
                """
                CREATE TABLE songs_next (
                    id INTEGER PRIMARY KEY,
                    video_id TEXT UNIQUE,
                    artist_key TEXT NOT NULL,
                    title_key TEXT NOT NULL,
                    spotify_id TEXT UNIQUE,
                    artist TEXT NOT NULL,
                    title TEXT NOT NULL,
                    audio_path TEXT,
                    audio_mtime REAL,
                    audio_size INTEGER,
                    audio_card TEXT,
                    audio_details TEXT,
                    has_cover INTEGER,
                    album TEXT,
                    album_key TEXT NOT NULL DEFAULT '',
                    deezer_album_id TEXT,
                    cover_url TEXT,
                    album_type TEXT,
                    track_number INTEGER,
                    disc_number INTEGER,
                    UNIQUE (artist_key, title_key, album_key)
                )
                """
            )
            rows = self._db.execute("SELECT * FROM songs").fetchall()
            col = "deezer_album_id" if "deezer_album_id" in song_columns else "mb_release_group_id"
            for r in rows:
                self._db.execute(
                    """
                    INSERT OR IGNORE INTO songs_next (
                        id, video_id, artist_key, title_key, spotify_id, artist, title,
                        audio_path, audio_mtime, audio_size, audio_card, audio_details, has_cover,
                        album, album_key, deezer_album_id, cover_url, album_type,
                        track_number, disc_number
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        r["id"], r["video_id"], r["artist_key"], r["title_key"], r["spotify_id"],
                        r["artist"], r["title"], r["audio_path"], r["audio_mtime"], r["audio_size"],
                        r["audio_card"], r["audio_details"], r["has_cover"], r["album"],
                        normalize(r["album"] or ""), r[col], r["cover_url"],
                        r["album_type"], r["track_number"], r["disc_number"],
                    ),
                )
            self._db.execute("DROP TABLE songs")
            self._db.execute("ALTER TABLE songs_next RENAME TO songs")

    def _accept_close_match_review(self) -> None:
        row = self._db.execute(
            "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'review'"
        ).fetchone()
        if row is None or ("'close_match'" in (row[0] or "") and "'pending'" in (row[0] or "")):
            return
        with self._db:
            self._db.execute("DROP TABLE IF EXISTS review_next")
            self._db.execute(
                """
                CREATE TABLE review_next (
                    video_id TEXT PRIMARY KEY,
                    heard_artist TEXT NOT NULL,
                    heard_title TEXT NOT NULL,
                    candidate_artist TEXT,
                    candidate_title TEXT,
                    spotify_url TEXT,
                    spotify_id TEXT,
                    reason TEXT NOT NULL CHECK (reason IN ('pending', 'close_match', 'weak_match', 'no_metadata')),
                    created_at TEXT NOT NULL
                )
                """
            )
            self._db.execute(
                """
                INSERT INTO review_next
                SELECT video_id, heard_artist, heard_title, candidate_artist, candidate_title,
                       spotify_url, spotify_id, reason, created_at
                FROM review
                """
            )
            self._db.execute("DROP TABLE review")
            self._db.execute("ALTER TABLE review_next RENAME TO review")

    def _accept_library_source(self) -> None:
        # SQLite cannot change a CHECK. Rebuild jobs so source may be 'library' and 'youtube'.
        row = self._db.execute(
            "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'jobs'"
        ).fetchone()
        if row is None or ("'library'" in (row[0] or "") and "'youtube'" in (row[0] or "")):
            return
        with self._db:
            self._db.execute("DROP TABLE IF EXISTS jobs_next")
            self._db.execute(
                """
                CREATE TABLE jobs_next (
                    id INTEGER PRIMARY KEY,
                    video_id TEXT NOT NULL,
                    artist TEXT NOT NULL,
                    title TEXT NOT NULL,
                    spotify_url TEXT,
                    spotify_id TEXT,
                    status TEXT NOT NULL CHECK (status IN ('queued', 'running', 'succeeded', 'failed')),
                    source TEXT NOT NULL CHECK (source IN ('manual', 'history', 'review', 'library', 'youtube')),
                    error TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    format TEXT,
                    premium INTEGER
                )
                """
            )
            self._db.execute(
                """
                INSERT INTO jobs_next (
                    id, video_id, artist, title, spotify_url, spotify_id, status, source,
                    error, created_at, updated_at, format, premium
                )
                SELECT
                    id, video_id, artist, title, spotify_url, spotify_id, status, source,
                    error, created_at, updated_at, format, premium
                FROM jobs
                """
            )
            self._db.execute("DROP TABLE jobs")
            self._db.execute("ALTER TABLE jobs_next RENAME TO jobs")
            self._db.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS jobs_one_active"
                " ON jobs (video_id) WHERE status IN ('queued', 'running')"
            )

    # Track identity helpers

    def _record_external_ids_locked(
        self,
        track_uuid: str,
        *,
        video_id: str | None = None,
        spotify_id: str | None = None,
    ) -> None:
        if not track_uuid:
            return
        if video_id:
            provider, ext_id = external_id_for_video_id(str(video_id))
            self._db.execute(
                "INSERT INTO track_external_ids (provider, external_id, track_uuid)"
                " VALUES (?, ?, ?)"
                " ON CONFLICT(provider, external_id) DO UPDATE SET track_uuid = excluded.track_uuid",
                (provider, ext_id, track_uuid),
            )
        if spotify_id:
            self._db.execute(
                "INSERT INTO track_external_ids (provider, external_id, track_uuid)"
                " VALUES ('spotify', ?, ?)"
                " ON CONFLICT(provider, external_id) DO UPDATE SET track_uuid = excluded.track_uuid",
                (str(spotify_id), track_uuid),
            )

    def _tombstone_song_locked(self, song_id: int) -> None:
        self._db.execute(
            "UPDATE songs SET deleted_at = ?, audio_path = NULL, audio_rel_path = NULL,"
            " audio_mtime = NULL, audio_size = NULL, audio_card = NULL, audio_details = NULL,"
            " has_cover = NULL WHERE id = ? AND deleted_at IS NULL",
            (_now(), song_id),
        )

    def _merge_song_into_locked(self, loser_id: int, winner_id: int, reason: str) -> None:
        if loser_id == winner_id:
            return
        loser = self._db.execute(
            "SELECT id, track_uuid, video_id, spotify_id FROM songs WHERE id = ?",
            (loser_id,),
        ).fetchone()
        winner = self._db.execute(
            "SELECT id, track_uuid FROM songs WHERE id = ?",
            (winner_id,),
        ).fetchone()
        if loser is None or winner is None:
            return
        loser_uuid = str(loser["track_uuid"])
        winner_uuid = resolve_track_uuid(self._db, str(winner["track_uuid"]))
        if loser_uuid and winner_uuid and loser_uuid != winner_uuid:
            self._db.execute(
                "INSERT OR REPLACE INTO track_aliases (old_track_uuid, canonical_track_uuid, reason, created_at)"
                " VALUES (?, ?, ?, ?)",
                (loser_uuid, winner_uuid, reason, _now()),
            )
            self._db.execute(
                "UPDATE track_external_ids SET track_uuid = ? WHERE track_uuid = ?",
                (winner_uuid, loser_uuid),
            )
        self._tombstone_song_locked(loser_id)

    def _find_tombstone_locked(
        self,
        *,
        video_id: str | None = None,
        spotify_id: str | None = None,
        artist_key: str = "",
        title_key: str = "",
        album_key: str = "",
    ) -> sqlite3.Row | None:
        # 1. External ID lookup (follows aliases to canonical row)
        ext_lookups: list[tuple[str, str]] = []
        if video_id:
            ext_lookups.append(external_id_for_video_id(str(video_id)))
        if spotify_id:
            ext_lookups.append(("spotify", str(spotify_id)))
        for provider, ext_id in ext_lookups:
            ext_row = self._db.execute(
                "SELECT track_uuid FROM track_external_ids WHERE provider = ? AND external_id = ?",
                (provider, ext_id),
            ).fetchone()
            if ext_row is not None:
                canonical = resolve_track_uuid(self._db, str(ext_row["track_uuid"]))
                song = self._db.execute(
                    "SELECT * FROM songs WHERE track_uuid = ?", (canonical,)
                ).fetchone()
                if song is not None:
                    return song
        # 2. Direct tombstone lookup by video_id / spotify_id / identity keys
        if video_id:
            row = self._db.execute(
                "SELECT * FROM songs WHERE video_id = ? AND deleted_at IS NOT NULL ORDER BY id DESC LIMIT 1",
                (video_id,),
            ).fetchone()
            if row is not None:
                canonical = resolve_track_uuid(self._db, str(row["track_uuid"]))
                canon_row = self._db.execute("SELECT * FROM songs WHERE track_uuid = ?", (canonical,)).fetchone()
                return canon_row or row
        if spotify_id:
            row = self._db.execute(
                "SELECT * FROM songs WHERE spotify_id = ? AND deleted_at IS NOT NULL ORDER BY id DESC LIMIT 1",
                (spotify_id,),
            ).fetchone()
            if row is not None:
                canonical = resolve_track_uuid(self._db, str(row["track_uuid"]))
                canon_row = self._db.execute("SELECT * FROM songs WHERE track_uuid = ?", (canonical,)).fetchone()
                return canon_row or row
        if artist_key or title_key:
            row = self._db.execute(
                "SELECT * FROM songs WHERE artist_key = ? AND title_key = ? AND album_key = ? AND deleted_at IS NOT NULL"
                " ORDER BY id DESC LIMIT 1",
                (artist_key, title_key, album_key),
            ).fetchone()
            if row is not None:
                canonical = resolve_track_uuid(self._db, str(row["track_uuid"]))
                canon_row = self._db.execute("SELECT * FROM songs WHERE track_uuid = ?", (canonical,)).fetchone()
                return canon_row or row
        return None

    def resolve_track_uuid(self, track_uuid: str) -> str:
        with self._lock:
            return resolve_track_uuid(self._db, track_uuid)

    def get_song_by_uuid(self, track_uuid: str) -> Song | None:
        with self._lock:
            canonical = resolve_track_uuid(self._db, track_uuid)
            if not canonical:
                return None
            row = self._db.execute(
                "SELECT * FROM songs WHERE track_uuid = ? AND deleted_at IS NULL",
                (canonical,),
            ).fetchone()
        return _row_to_song(row) if row is not None else None

    def find_alive_on_disk_by_video_or_external(self, video_id: str) -> Song | None:
        if not video_id:
            return None
        provider, ext_id = external_id_for_video_id(str(video_id))
        with self._lock:
            row = self._db.execute(
                "SELECT * FROM songs WHERE video_id = ? AND deleted_at IS NULL AND audio_path IS NOT NULL",
                (video_id,),
            ).fetchone()
            if row is None:
                ext_row = self._db.execute(
                    "SELECT track_uuid FROM track_external_ids WHERE provider = ? AND external_id = ?",
                    (provider, ext_id),
                ).fetchone()
                if ext_row is not None:
                    canonical = resolve_track_uuid(self._db, str(ext_row["track_uuid"]))
                    row = self._db.execute(
                        "SELECT * FROM songs WHERE track_uuid = ? AND deleted_at IS NULL AND audio_path IS NOT NULL",
                        (canonical,),
                    ).fetchone()
        return _row_to_song(row) if row is not None else None

    # Owned songs

    def is_owned(self, video_id: str, artist: str, title: str, *, album: str = "") -> bool:
        norm_title = normalize(clean_title(title, artist))
        norm_artist = normalize(artist)
        with self._lock:
            # 1. Match video_id in songs or jobs linked to an existing song
            if self._db.execute("SELECT 1 FROM songs WHERE video_id = ? AND file_state != 'missing' AND deleted_at IS NULL", (video_id,)).fetchone() is not None:
                return True
            if self._db.execute(
                "SELECT 1 FROM songs s JOIN jobs j ON (s.spotify_id = j.spotify_id)"
                " WHERE j.video_id = ? AND j.spotify_id IS NOT NULL AND s.file_state != 'missing' AND s.deleted_at IS NULL",
                (video_id,),
            ).fetchone() is not None:
                return True

            # 2. Exact match on (artist_key, title_key)
            if self._db.execute("SELECT 1 FROM songs WHERE artist_key = ? AND title_key = ? AND file_state != 'missing' AND deleted_at IS NULL", (norm_artist, norm_title)).fetchone() is not None:
                return True

            # 3. Match by title with artist overlap or audio_path filename match
            cursor = self._db.execute("SELECT artist, audio_path FROM songs WHERE title_key = ? AND file_state != 'missing' AND deleted_at IS NULL", (norm_title,))
            for s_row in cursor.fetchall():
                db_artist = str(s_row["artist"] or "")
                raw_path = str(s_row["audio_path"] or "")
                if artists_overlap(artist, db_artist):
                    return True
                if raw_path and _artist_in_filename(artist, raw_path):
                    return True

            # 4. Folded/bilingual title variants or >=4-word subsequence + artist/album-hint/filename overlap
            want_variants = title_variants(title, artist)
            can_subseq = len(fold_diacritics(normalize(clean_title(title, artist))).split()) >= 4
            if want_variants or can_subseq:
                # shortcut: linear scan over non-missing songs in is_owned fallback, add folded_title_key index if >10k rows
                for s_row in self._db.execute(
                    "SELECT artist, album_artist, title, audio_path FROM songs WHERE file_state != 'missing' AND deleted_at IS NULL"
                ).fetchall():
                    db_artist = str(s_row["artist"] or "")
                    db_title = str(s_row["title"] or "")
                    title_ok = bool(want_variants and (want_variants & title_variants(db_title, db_artist))) or (
                        can_subseq and titles_subsequence_match(title, db_title)
                    )
                    if not title_ok:
                        continue
                    db_aa = str(s_row["album_artist"] or "")
                    raw_path = str(s_row["audio_path"] or "")
                    if artist_matches_song(artist, album, title, db_artist, db_aa, db_title):
                        return True
                    if raw_path and _artist_in_filename(artist, raw_path):
                        return True

        return False

    def is_owned_spotify(self, spotify_id: str) -> bool:
        with self._lock:
            row = self._db.execute(
                "SELECT 1 FROM songs WHERE spotify_id = ? AND deleted_at IS NULL", (spotify_id,)
            ).fetchone()
        return row is not None

    def has_spotify(self, spotify_id: str) -> bool:
        with self._lock:
            row = self._db.execute(
                "SELECT 1 FROM songs WHERE spotify_id = ? AND deleted_at IS NULL", (spotify_id,)
            ).fetchone()
        return row is not None

    def has_song(self, identifier: str) -> bool:
        with self._lock:
            row = self._db.execute(
                "SELECT 1 FROM songs WHERE (spotify_id = ? OR video_id = ?) AND deleted_at IS NULL",
                (identifier, identifier),
            ).fetchone()
        return row is not None

    def audio_path(self, identifier: str) -> str | None:
        with self._lock:
            row = self._db.execute(
                "SELECT audio_path FROM songs WHERE (spotify_id = ? OR video_id = ?) AND deleted_at IS NULL",
                (identifier, identifier),
            ).fetchone()
        if row is None or row["audio_path"] is None:
            return None
        return str(row["audio_path"])

    def song_title(self, identifier: str) -> str | None:
        with self._lock:
            row = self._db.execute(
                "SELECT title FROM songs WHERE (spotify_id = ? OR video_id = ?) AND deleted_at IS NULL",
                (identifier, identifier),
            ).fetchone()
        return str(row["title"]) if row else None

    def set_audio_path(self, identifier: str, path: str) -> None:
        rel_path = derive_audio_rel_path(path, self._music_dir)
        with self._lock, self._db:
            self._db.execute(
                "UPDATE songs SET audio_path = ?, audio_rel_path = ?, file_state = 'on_disk'"
                " WHERE (spotify_id = ? OR video_id = ?) AND deleted_at IS NULL",
                (path, rel_path, identifier, identifier),
            )

    def forget_spotify(self, spotify_id: str) -> None:
        with self._lock, self._db:
            for row in self._db.execute(
                "SELECT id FROM songs WHERE spotify_id = ? AND deleted_at IS NULL",
                (spotify_id,),
            ).fetchall():
                self._tombstone_song_locked(int(row["id"]))

    def drop_archive_track(self, spotify_id: str) -> None:
        return None

    def forget_video(self, video_id: str) -> None:
        with self._lock, self._db:
            for row in self._db.execute(
                "SELECT id FROM songs WHERE video_id = ? AND deleted_at IS NULL",
                (video_id,),
            ).fetchall():
                self._tombstone_song_locked(int(row["id"]))

    def forget_song(self, song_id: int) -> None:
        with self._lock, self._db:
            self._tombstone_song_locked(song_id)

    def list_songs(self) -> list[Song]:
        with self._lock:
            rows = self._db.execute("SELECT * FROM songs WHERE deleted_at IS NULL ORDER BY id DESC").fetchall()
        return [_row_to_song(row) for row in rows]

    def get_song(self, song_id: int) -> Song | None:
        with self._lock:
            row = self._db.execute(
                "SELECT * FROM songs WHERE id = ? AND deleted_at IS NULL", (song_id,)
            ).fetchone()
        return _row_to_song(row) if row else None

    def get_song_by_identifier(self, kind: str, ident: str) -> Song | None:
        with self._lock:
            if kind == "spotify":
                row = self._db.execute(
                    "SELECT * FROM songs WHERE spotify_id = ? AND deleted_at IS NULL", (ident,)
                ).fetchone()
            elif kind == "video":
                row = self._db.execute(
                    "SELECT * FROM songs WHERE video_id = ? AND deleted_at IS NULL", (ident,)
                ).fetchone()
            elif kind == "song":
                try:
                    song_id = int(ident)
                except ValueError:
                    return None
                row = self._db.execute(
                    "SELECT * FROM songs WHERE id = ? AND deleted_at IS NULL", (song_id,)
                ).fetchone()
            elif kind == "uuid":
                canonical = resolve_track_uuid(self._db, ident)
                if not canonical:
                    return None
                row = self._db.execute(
                    "SELECT * FROM songs WHERE track_uuid = ? AND deleted_at IS NULL", (canonical,)
                ).fetchone()
            else:
                row = None
        return _row_to_song(row) if row else None

    def upsert_scanned_song(self, artist: str, title: str, audio_path: str, *, album: str = "") -> Song:
        norm_artist = normalize(artist)
        norm_title = normalize(title)
        clean_album = album.strip() or None
        norm_album = normalize(clean_album or "")
        rel_path = derive_audio_rel_path(audio_path, self._music_dir)
        with self._lock, self._db:
            row = self._db.execute(
                "SELECT * FROM songs WHERE audio_path = ? AND deleted_at IS NULL", (audio_path,)
            ).fetchone()
            if row is None and rel_path:
                row = self._db.execute(
                    "SELECT * FROM songs WHERE audio_rel_path = ? AND deleted_at IS NULL", (rel_path,)
                ).fetchone()
            if row is None and (norm_artist or norm_title):
                row = self._db.execute(
                    "SELECT * FROM songs WHERE artist_key = ? AND title_key = ? AND album_key = ? AND deleted_at IS NULL",
                    (norm_artist, norm_title, norm_album),
                ).fetchone()
                if row is None and norm_album:
                    row = self._db.execute(
                        "SELECT * FROM songs WHERE artist_key = ? AND title_key = ? AND album_key = '' AND deleted_at IS NULL"
                        " AND (audio_path IS NULL OR audio_path = ?)",
                        (norm_artist, norm_title, audio_path),
                    ).fetchone()
            if row is None:
                tomb = self._find_tombstone_locked(
                    artist_key=norm_artist, title_key=norm_title, album_key=norm_album
                )
                if tomb is not None and tomb["deleted_at"] is not None:
                    self._db.execute(
                        "UPDATE songs SET deleted_at = NULL, audio_path = ?, audio_rel_path = ?,"
                        " album = COALESCE(album, ?), file_state = 'on_disk' WHERE id = ?",
                        (audio_path, rel_path, clean_album, tomb["id"]),
                    )
                    row = self._db.execute("SELECT * FROM songs WHERE id = ?", (tomb["id"],)).fetchone()
                elif tomb is not None:
                    row = tomb
            if row is None:
                track_uuid = str(uuid.uuid4())
                self._db.execute(
                    "INSERT OR IGNORE INTO songs"
                    " (video_id, artist_key, title_key, album_key, spotify_id, artist, title, album,"
                    "  audio_path, audio_rel_path, file_state, track_uuid)"
                    " VALUES (NULL, ?, ?, ?, NULL, ?, ?, ?, ?, ?, 'on_disk', ?)",
                    (norm_artist, norm_title, norm_album, artist, title, clean_album, audio_path, rel_path, track_uuid),
                )
                row = self._db.execute(
                    "SELECT * FROM songs WHERE artist_key = ? AND title_key = ? AND album_key = ? AND deleted_at IS NULL",
                    (norm_artist, norm_title, norm_album),
                ).fetchone()
                if row is None:
                    row = self._db.execute(
                        "SELECT * FROM songs WHERE artist_key = ? AND title_key = ? AND deleted_at IS NULL",
                        (norm_artist, norm_title),
                    ).fetchone()
        assert row is not None
        return _row_to_song(row)

    def link_song(self, song_id: int, video_id: str, artist: str, title: str) -> Song | None:
        norm_artist = normalize(artist)
        norm_title = normalize(title)
        with self._lock, self._db:
            src = self._db.execute(
                "SELECT * FROM songs WHERE id = ? AND deleted_at IS NULL", (song_id,)
            ).fetchone()
            if src is None:
                return None
            existing = self._db.execute(
                "SELECT * FROM songs WHERE video_id = ? AND id != ? AND deleted_at IS NULL",
                (video_id, song_id),
            ).fetchone()
            if existing is None:
                tomb = self._find_tombstone_locked(video_id=video_id)
                if tomb is not None and int(tomb["id"]) != song_id:
                    if tomb["deleted_at"] is not None:
                        self._db.execute(
                            "UPDATE songs SET deleted_at = NULL WHERE id = ?",
                            (tomb["id"],),
                        )
                        existing = self._db.execute(
                            "SELECT * FROM songs WHERE id = ?", (tomb["id"],)
                        ).fetchone()
                    else:
                        existing = tomb
            if existing is not None:
                self._db.execute(
                    "UPDATE songs SET audio_path = COALESCE(audio_path, ?),"
                    " audio_rel_path = COALESCE(audio_rel_path, ?),"
                    " audio_mtime = COALESCE(audio_mtime, ?),"
                    " audio_size = COALESCE(audio_size, ?),"
                    " audio_card = COALESCE(audio_card, ?),"
                    " audio_details = COALESCE(audio_details, ?),"
                    " has_cover = COALESCE(has_cover, ?),"
                    " file_state = CASE WHEN COALESCE(audio_path, ?) IS NOT NULL THEN 'on_disk' ELSE file_state END"
                    " WHERE id = ?",
                    (
                        src["audio_path"],
                        src["audio_rel_path"],
                        src["audio_mtime"],
                        src["audio_size"],
                        src["audio_card"],
                        src["audio_details"],
                        src["has_cover"],
                        src["audio_path"],
                        existing["id"],
                    ),
                )
                self._merge_song_into_locked(song_id, int(existing["id"]), "link_song")
                self._record_external_ids_locked(str(existing["track_uuid"]), video_id=video_id)
                row = self._db.execute("SELECT * FROM songs WHERE id = ?", (existing["id"],)).fetchone()
            else:
                self._db.execute(
                    "UPDATE songs SET video_id = ?, artist = ?, title = ?, artist_key = ?, title_key = ?"
                    " WHERE id = ?",
                    (video_id, artist, title, norm_artist, norm_title, song_id),
                )
                self._record_external_ids_locked(str(src["track_uuid"]), video_id=video_id)
                row = self._db.execute("SELECT * FROM songs WHERE id = ?", (song_id,)).fetchone()
        return _row_to_song(row) if row is not None else None

    def set_audio_cache(
        self,
        song_id: int,
        *,
        audio_path: str,
        mtime: float,
        size: int,
        card: str | None,
        details: tuple[tuple[str, str], ...],
        has_cover: bool,
        album: str | None = None,
        album_artist: str | None = None,
        track_number: int | None = None,
        disc_number: int | None = None,
        year: str | None = None,
        genre: str | None = None,
        tag_schema_version: int | None = None,
    ) -> None:
        clean_album = album.strip() if album and album.strip() else None
        norm_album = normalize(clean_album or "")
        clean_aa = album_artist.strip() if album_artist and album_artist.strip() else None
        clean_year = year.strip() if year and year.strip() else None
        clean_genre = genre.strip() if genre and genre.strip() else None
        rel_path = derive_audio_rel_path(audio_path, self._music_dir)
        with self._lock, self._db:
            try:
                self._db.execute(
                    "UPDATE songs SET audio_path = ?, audio_rel_path = ?, audio_mtime = ?, audio_size = ?,"
                    " audio_card = ?, audio_details = ?, has_cover = ?, file_state = 'on_disk',"
                    " tag_schema_version = COALESCE(?, tag_schema_version),"
                    " album = CASE WHEN deezer_album_id IS NOT NULL AND deezer_album_id != '' THEN COALESCE(album, ?) ELSE COALESCE(?, album) END,"
                    " album_key = CASE WHEN album_key = '' AND ? != '' THEN ? ELSE album_key END,"
                    " album_artist = CASE WHEN deezer_album_id IS NOT NULL AND deezer_album_id != '' THEN COALESCE(album_artist, ?) ELSE COALESCE(?, album_artist) END,"
                    " track_number = CASE WHEN deezer_album_id IS NOT NULL AND deezer_album_id != '' THEN COALESCE(track_number, ?) ELSE COALESCE(?, track_number) END,"
                    " disc_number = CASE WHEN deezer_album_id IS NOT NULL AND deezer_album_id != '' THEN COALESCE(disc_number, ?) ELSE COALESCE(?, disc_number) END,"
                    " year = CASE WHEN deezer_album_id IS NOT NULL AND deezer_album_id != '' THEN COALESCE(year, ?) ELSE COALESCE(?, year) END,"
                    " genre = CASE WHEN deezer_album_id IS NOT NULL AND deezer_album_id != '' THEN COALESCE(genre, ?) ELSE COALESCE(?, genre) END"
                    " WHERE id = ?",
                    (
                        audio_path, rel_path, mtime, size, card, json.dumps(details), int(has_cover),
                        tag_schema_version,
                        clean_album, clean_album, norm_album, norm_album, clean_aa, clean_aa,
                        track_number, track_number, disc_number, disc_number,
                        clean_year, clean_year, clean_genre, clean_genre, song_id,
                    ),
                )
            except sqlite3.IntegrityError:
                self._db.execute(
                    "UPDATE songs SET audio_path = ?, audio_rel_path = ?, audio_mtime = ?, audio_size = ?,"
                    " audio_card = ?, audio_details = ?, has_cover = ?, file_state = 'on_disk',"
                    " tag_schema_version = COALESCE(?, tag_schema_version),"
                    " album = CASE WHEN deezer_album_id IS NOT NULL AND deezer_album_id != '' THEN COALESCE(album, ?) ELSE COALESCE(?, album) END,"
                    " album_artist = CASE WHEN deezer_album_id IS NOT NULL AND deezer_album_id != '' THEN COALESCE(album_artist, ?) ELSE COALESCE(?, album_artist) END,"
                    " track_number = CASE WHEN deezer_album_id IS NOT NULL AND deezer_album_id != '' THEN COALESCE(track_number, ?) ELSE COALESCE(?, track_number) END,"
                    " disc_number = CASE WHEN deezer_album_id IS NOT NULL AND deezer_album_id != '' THEN COALESCE(disc_number, ?) ELSE COALESCE(?, disc_number) END,"
                    " year = CASE WHEN deezer_album_id IS NOT NULL AND deezer_album_id != '' THEN COALESCE(year, ?) ELSE COALESCE(?, year) END,"
                    " genre = CASE WHEN deezer_album_id IS NOT NULL AND deezer_album_id != '' THEN COALESCE(genre, ?) ELSE COALESCE(?, genre) END"
                    " WHERE id = ?",
                    (
                        audio_path, rel_path, mtime, size, card, json.dumps(details), int(has_cover),
                        tag_schema_version,
                        clean_album, clean_album, clean_aa, clean_aa,
                        track_number, track_number, disc_number, disc_number,
                        clean_year, clean_year, clean_genre, clean_genre, song_id,
                    ),
                )

    def set_song_scan_tags(
        self,
        song_id: int,
        *,
        album: str | None = None,
        album_artist: str | None = None,
        track_number: int | None = None,
        disc_number: int | None = None,
        year: str | None = None,
        genre: str | None = None,
        tag_schema_version: int | None = None,
    ) -> None:
        clean_album = album.strip() if album and album.strip() else None
        clean_aa = album_artist.strip() if album_artist and album_artist.strip() else None
        clean_year = year.strip() if year and year.strip() else None
        clean_genre = genre.strip() if genre and genre.strip() else None
        norm_album = normalize(clean_album or "")
        if not any((clean_album, clean_aa, track_number is not None, disc_number is not None, clean_year, clean_genre, tag_schema_version is not None)):
            return
        with self._lock, self._db:
            try:
                self._db.execute(
                    "UPDATE songs SET"
                    " album = COALESCE(album, ?),"
                    " album_key = CASE WHEN album_key = '' AND ? != '' THEN ? ELSE album_key END,"
                    " album_artist = COALESCE(album_artist, ?),"
                    " track_number = COALESCE(track_number, ?),"
                    " disc_number = COALESCE(disc_number, ?),"
                    " year = COALESCE(year, ?),"
                    " genre = COALESCE(genre, ?),"
                    " tag_schema_version = COALESCE(?, tag_schema_version)"
                    " WHERE id = ?",
                    (clean_album, norm_album, norm_album, clean_aa, track_number, disc_number, clean_year, clean_genre, tag_schema_version, song_id),
                )
            except sqlite3.IntegrityError:
                self._db.execute(
                    "UPDATE songs SET"
                    " album = COALESCE(album, ?),"
                    " album_artist = COALESCE(album_artist, ?),"
                    " track_number = COALESCE(track_number, ?),"
                    " disc_number = COALESCE(disc_number, ?),"
                    " year = COALESCE(year, ?),"
                    " genre = COALESCE(genre, ?),"
                    " tag_schema_version = COALESCE(?, tag_schema_version)"
                    " WHERE id = ?",
                    (clean_album, clean_aa, track_number, disc_number, clean_year, clean_genre, tag_schema_version, song_id),
                )

    def set_song_album(self, song_id: int, album: str) -> None:
        clean = album.strip()
        if not clean:
            return
        norm_album = normalize(clean)
        with self._lock, self._db:
            try:
                self._db.execute(
                    "UPDATE songs SET album = ?, album_key = CASE WHEN album_key = '' THEN ? ELSE album_key END WHERE id = ?",
                    (clean, norm_album, song_id),
                )
            except sqlite3.IntegrityError:
                self._db.execute(
                    "UPDATE songs SET album = ? WHERE id = ?",
                    (clean, song_id),
                )

    def set_song_spotify_id(self, song_id: int, spotify_id: str) -> None:
        clean = spotify_id.strip()
        if not clean:
            return
        with self._lock, self._db:
            try:
                self._db.execute(
                    "UPDATE songs SET spotify_id = ? WHERE id = ? AND spotify_id IS NULL AND deleted_at IS NULL",
                    (clean, song_id),
                )
                row = self._db.execute(
                    "SELECT track_uuid FROM songs WHERE id = ? AND spotify_id = ? AND deleted_at IS NULL",
                    (song_id, clean),
                ).fetchone()
                if row is not None:
                    self._record_external_ids_locked(str(row["track_uuid"]), spotify_id=clean)
            except sqlite3.IntegrityError:
                pass

    def sync_song_metadata(
        self,
        song_id: int,
        *,
        artist: str | None = None,
        title: str | None = None,
    ) -> None:
        clean_artist = artist.strip() if artist and artist.strip() else None
        clean_title = title.strip() if title and title.strip() else None
        if not clean_artist and not clean_title:
            return
        with self._lock, self._db:
            row = self._db.execute("SELECT artist, title FROM songs WHERE id = ?", (song_id,)).fetchone()
            if row is None:
                return
            next_artist = clean_artist or row["artist"]
            next_title = clean_title or row["title"]
            if next_artist == row["artist"] and next_title == row["title"]:
                return
            try:
                self._db.execute(
                    "UPDATE songs SET artist = ?, title = ?, artist_key = ?, title_key = ? WHERE id = ?",
                    (next_artist, next_title, normalize(next_artist), normalize(next_title), song_id),
                )
            except sqlite3.IntegrityError:
                pass

    def set_song_audio_path(
        self, song_id: int, audio_path: str | None, *, file_state: str | None = None
    ) -> None:
        with self._lock, self._db:
            if audio_path is None:
                self._db.execute(
                    "UPDATE songs SET audio_path = NULL, audio_rel_path = NULL, audio_mtime = NULL, audio_size = NULL,"
                    " audio_card = NULL, audio_details = NULL, has_cover = NULL,"
                    " file_state = ?"
                    " WHERE id = ?",
                    (file_state or "missing", song_id),
                )
            else:
                rel_path = derive_audio_rel_path(audio_path, self._music_dir)
                self._db.execute(
                    "UPDATE songs SET audio_path = ?, audio_rel_path = ?, file_state = 'on_disk' WHERE id = ?",
                    (audio_path, rel_path, song_id),
                )

    def clear_missing_audio(self, existing_paths: set[str]) -> int:
        with self._lock, self._db:
            rows = self._db.execute(
                "SELECT id, audio_path FROM songs WHERE audio_path IS NOT NULL AND deleted_at IS NULL"
            ).fetchall()
            missing_ids = [row["id"] for row in rows if row["audio_path"] not in existing_paths]
            if missing_ids:
                placeholders = ", ".join("?" for _ in missing_ids)
                self._db.execute(
                    f"UPDATE songs SET audio_path = NULL, audio_rel_path = NULL, audio_mtime = NULL, audio_size = NULL,"
                    f" audio_card = NULL, audio_details = NULL, has_cover = NULL,"
                    f" file_state = 'missing'"
                    f" WHERE id IN ({placeholders})",
                    missing_ids,
                )
        return len(missing_ids)

    def drop_spotify_jobs(self, spotify_id: str) -> None:
        with self._lock, self._db:
            self._db.execute("DELETE FROM jobs WHERE spotify_id = ?", (spotify_id,))

    def drop_video_jobs(self, video_id: str) -> None:
        with self._lock, self._db:
            self._db.execute("DELETE FROM jobs WHERE video_id = ? AND spotify_id IS NULL", (video_id,))

    def add_to_library(
        self,
        artist: str,
        title: str,
        *,
        album: str | None = None,
        album_type: str | None = None,
        deezer_album_id: str | None = None,
        video_id: str | None = None,
        cover_url: str | None = None,
        track_number: int | None = None,
        disc_number: int | None = None,
        year: str | None = None,
        genre: str | None = None,
    ) -> Song:
        """Bookmark a track in ``songs`` without creating a download job or touching ``audio_path``."""
        norm_artist = normalize(artist)
        norm_title = normalize(title)
        norm_album = normalize(album or "")
        with self._lock, self._db:
            row = None
            if video_id:
                row = self._db.execute(
                    "SELECT * FROM songs WHERE video_id = ? AND deleted_at IS NULL", (video_id,)
                ).fetchone()
            if row is None:
                row = self._db.execute(
                    "SELECT * FROM songs WHERE artist_key = ? AND title_key = ? AND album_key = ? AND deleted_at IS NULL",
                    (norm_artist, norm_title, norm_album),
                ).fetchone()
            if row is None and norm_album:
                row = self._db.execute(
                    "SELECT * FROM songs WHERE artist_key = ? AND title_key = ? AND album_key = '' AND deleted_at IS NULL",
                    (norm_artist, norm_title),
                ).fetchone()
            if row is None and deezer_album_id:
                want_tokens = set(norm_artist.split())
                for cand in self._db.execute(
                    "SELECT * FROM songs WHERE deezer_album_id = ? AND title_key = ? AND deleted_at IS NULL",
                    (deezer_album_id, norm_title),
                ).fetchall():
                    cand_tokens = set((cand["artist_key"] or "").split())
                    if not want_tokens or not cand_tokens or want_tokens <= cand_tokens or cand_tokens <= want_tokens:
                        row = cand
                        break
            if row is None and album:
                # Match featured-artist local files (e.g. "SOOBIN, tlinh") against main-artist release tracks ("SOOBIN").
                want_tokens = set(norm_artist.split())
                want_album = album.strip().casefold()
                for cand in self._db.execute(
                    "SELECT * FROM songs WHERE title_key = ? AND album IS NOT NULL AND deleted_at IS NULL",
                    (norm_title,),
                ).fetchall():
                    cand_tokens = set((cand["artist_key"] or "").split())
                    if (cand["album"] or "").strip().casefold() == want_album and want_tokens and cand_tokens and (
                        want_tokens <= cand_tokens or cand_tokens <= want_tokens
                    ):
                        row = cand
                        break
            want_variants = title_variants(title, artist)
            want_album_fold = fold_diacritics(normalize(album or ""))
            is_single = (album_type or "").lower() == "single" or (
                bool(want_album_fold) and want_album_fold in want_variants
            )
            if (row is None or (row["audio_path"] is None and deezer_album_id and album)) and want_variants:
                unlinked_only = row is not None
                matched_on_disk = None
                # shortcut: linear scan over alive songs in add_to_library fallback, add folded_title_key index if >10k rows
                for cand in self._db.execute("SELECT * FROM songs WHERE deleted_at IS NULL").fetchall():
                    if unlinked_only and (cand["audio_path"] is None or cand["deezer_album_id"]):
                        continue
                    cand_artist = str(cand["artist"] or "")
                    if not (want_variants & title_variants(str(cand["title"] or ""), cand_artist)):
                        continue
                    cand_aa = str(cand["album_artist"] or "")
                    if not (
                        artists_overlap(artist, cand_artist)
                        or (cand_aa and artists_overlap(artist, cand_aa))
                    ):
                        continue
                    cand_album = str(cand["album"] or "").strip()
                    album_ok = (
                        not want_album_fold
                        or not cand_album
                        or fold_diacritics(normalize(cand_album)) == want_album_fold
                        or (
                            not cand["deezer_album_id"]
                            and bool(deezer_album_id)
                            and albums_match(cand_album, album or "")
                        )
                        or bool(deezer_album_id and cand["deezer_album_id"] == deezer_album_id)
                        or (cand["audio_path"] is not None and is_single)
                    )
                    if not album_ok:
                        continue
                    if matched_on_disk is None or (cand["audio_path"] is not None and matched_on_disk["audio_path"] is None):
                        matched_on_disk = cand
                        if matched_on_disk["audio_path"] is not None:
                            break
                if unlinked_only and matched_on_disk is not None:
                    self._merge_song_into_locked(int(row["id"]), int(matched_on_disk["id"]), "add_to_library_merge")
                    row = matched_on_disk
                elif row is None:
                    row = matched_on_disk
            if row is None:
                tomb = self._find_tombstone_locked(
                    video_id=video_id,
                    artist_key=norm_artist,
                    title_key=norm_title,
                    album_key=norm_album,
                )
                if tomb is not None:
                    if tomb["deleted_at"] is not None:
                        self._db.execute(
                            "UPDATE songs SET deleted_at = NULL, file_state = 'bookmarked' WHERE id = ?",
                            (tomb["id"],),
                        )
                        tomb = self._db.execute("SELECT * FROM songs WHERE id = ?", (tomb["id"],)).fetchone()
                    row = tomb
            if row is not None:
                new_vid = (
                    video_id
                    if (
                        video_id
                        and row["video_id"] is None
                        and self._db.execute(
                            "SELECT 1 FROM songs WHERE video_id = ? AND deleted_at IS NULL",
                            (video_id,),
                        ).fetchone()
                        is None
                    )
                    else None
                )
                promote_album = bool(deezer_album_id and album and not row["deezer_album_id"])
                next_album = album if promote_album else row["album"]
                next_album_key = norm_album if promote_album else (norm_album if row["album_key"] == "" and norm_album else row["album_key"])
                if promote_album and next_album_key != row["album_key"]:
                    conflict = self._db.execute(
                        "SELECT id, audio_path FROM songs WHERE artist_key = ? AND title_key = ? AND album_key = ? AND id != ? AND deleted_at IS NULL",
                        (row["artist_key"], row["title_key"], next_album_key, row["id"]),
                    ).fetchone()
                    if conflict is not None:
                        if conflict["audio_path"] is None:
                            self._merge_song_into_locked(int(conflict["id"]), int(row["id"]), "add_to_library_conflict")
                        else:
                            next_album = row["album"]
                            next_album_key = row["album_key"]
                self._db.execute(
                    "UPDATE songs SET"
                    " video_id = COALESCE(video_id, ?),"
                    " album = COALESCE(?, album),"
                    " album_key = ?,"
                    " album_type = COALESCE(album_type, ?),"
                    " deezer_album_id = COALESCE(deezer_album_id, ?),"
                    " cover_url = COALESCE(cover_url, ?),"
                    " track_number = COALESCE(track_number, ?),"
                    " disc_number = COALESCE(disc_number, ?),"
                    " year = COALESCE(year, ?),"
                    " genre = COALESCE(genre, ?)"
                    " WHERE id = ?",
                    (
                        new_vid,
                        next_album,
                        next_album_key,
                        album_type,
                        deezer_album_id,
                        cover_url,
                        track_number,
                        disc_number,
                        year,
                        genre,
                        row["id"],
                    ),
                )
                row = self._db.execute(
                    "SELECT * FROM songs WHERE id = ?", (row["id"],)
                ).fetchone()
                self._record_external_ids_locked(
                    str(row["track_uuid"]),
                    video_id=video_id if (video_id and row["video_id"] == video_id) else row["video_id"],
                )
            else:
                track_uuid = str(uuid.uuid4())
                cursor = self._db.execute(
                    "INSERT INTO songs"
                    " (video_id, artist_key, title_key, album_key, spotify_id, artist, title,"
                    "  album, album_type, deezer_album_id, cover_url, track_number, disc_number, year, genre, track_uuid)"
                    " VALUES (?, ?, ?, ?, NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        video_id,
                        norm_artist,
                        norm_title,
                        norm_album,
                        artist,
                        title,
                        album,
                        album_type,
                        deezer_album_id,
                        cover_url,
                        track_number,
                        disc_number,
                        year,
                        genre,
                        track_uuid,
                    ),
                )
                row = self._db.execute(
                    "SELECT * FROM songs WHERE id = ?", (cursor.lastrowid,)
                ).fetchone()
                self._record_external_ids_locked(track_uuid, video_id=video_id)
            assert row is not None
            self._prune_matching_review(
                row["video_id"], str(row["artist"] or ""), str(row["title"] or ""), str(row["album_artist"] or "")
            )
        return _row_to_song(row)

    def _prune_matching_review(
        self, video_id: str | None, artist: str, title: str, album_artist: str = ""
    ) -> None:
        """Remove review rows that match a newly added or downloaded song."""
        if video_id:
            self._db.execute("DELETE FROM review WHERE video_id = ?", (video_id,))
        review_rows = self._db.execute(
            "SELECT video_id, heard_artist, heard_title, heard_album FROM review"
        ).fetchall()
        if not review_rows:
            return
        db_variants = title_variants(title, artist)
        for r in review_rows:
            r_artist = str(r["heard_artist"] or "")
            r_title = str(r["heard_title"] or "")
            r_album = str(r["heard_album"] or "")
            r_variants = title_variants(r_title, r_artist)
            title_ok = bool(db_variants and r_variants and (db_variants & r_variants)) or (
                len(fold_diacritics(normalize(clean_title(r_title, r_artist))).split()) >= 4
                and titles_subsequence_match(r_title, title)
            )
            if title_ok and artist_matches_song(r_artist, r_album, r_title, artist, album_artist, title):
                self._db.execute("DELETE FROM review WHERE video_id = ?", (r["video_id"],))

    def mark_owned(self, video_id: str, artist: str, title: str, spotify_id: str | None) -> None:
        norm_title = normalize(title)
        norm_artist = normalize(artist)
        with self._lock, self._db:
            if spotify_id:
                self._db.execute(
                    "UPDATE songs SET video_id = coalesce(video_id, ?), file_state = 'on_disk'"
                    " WHERE spotify_id = ? AND deleted_at IS NULL",
                    (video_id, spotify_id),
                )
            existing = None
            if video_id:
                existing = self._db.execute(
                    "SELECT id, video_id, spotify_id, track_uuid FROM songs WHERE video_id = ? AND deleted_at IS NULL",
                    (video_id,),
                ).fetchone()
            if existing is None:
                existing = self._db.execute(
                    "SELECT id, video_id, spotify_id, track_uuid FROM songs WHERE artist_key = ? AND title_key = ? AND deleted_at IS NULL",
                    (norm_artist, norm_title),
                ).fetchone()
            if existing is None:
                tomb = self._find_tombstone_locked(
                    video_id=video_id,
                    spotify_id=spotify_id,
                    artist_key=norm_artist,
                    title_key=norm_title,
                    album_key="",
                )
                if tomb is not None:
                    if tomb["deleted_at"] is not None:
                        self._db.execute(
                            "UPDATE songs SET deleted_at = NULL, file_state = 'on_disk' WHERE id = ?",
                            (tomb["id"],),
                        )
                    existing = self._db.execute(
                        "SELECT id, video_id, spotify_id, track_uuid FROM songs WHERE id = ?",
                        (tomb["id"],),
                    ).fetchone()
            if existing is not None:
                new_vid = (
                    video_id
                    if existing["video_id"] is None
                    and self._db.execute(
                        "SELECT 1 FROM songs WHERE video_id = ? AND deleted_at IS NULL",
                        (video_id,),
                    ).fetchone() is None
                    else None
                )
                new_sp = (
                    spotify_id
                    if spotify_id
                    and existing["spotify_id"] is None
                    and self._db.execute(
                        "SELECT 1 FROM songs WHERE spotify_id = ? AND deleted_at IS NULL",
                        (spotify_id,),
                    ).fetchone() is None
                    else None
                )
                self._db.execute(
                    "UPDATE songs SET"
                    " video_id = COALESCE(video_id, ?),"
                    " spotify_id = COALESCE(spotify_id, ?),"
                    " file_state = 'on_disk'"
                    " WHERE id = ?",
                    (new_vid, new_sp, existing["id"]),
                )
                self._record_external_ids_locked(
                    str(existing["track_uuid"]),
                    video_id=new_vid or video_id,
                    spotify_id=new_sp or spotify_id,
                )
            else:
                track_uuid = str(uuid.uuid4())
                self._db.execute(
                    "INSERT OR IGNORE INTO songs"
                    " (video_id, artist_key, title_key, spotify_id, artist, title, file_state, track_uuid)"
                    " VALUES (?, ?, ?, ?, ?, ?, 'on_disk', ?)",
                    (video_id, norm_artist, norm_title, spotify_id, artist, title, track_uuid),
                )
                self._record_external_ids_locked(track_uuid, video_id=video_id, spotify_id=spotify_id)
            self._prune_matching_review(video_id, artist, title)

    # Jobs

    def enqueue(
        self,
        video_id: str,
        artist: str,
        title: str,
        *,
        source: str,
        spotify_url: str | None = None,
        spotify_id: str | None = None,
        format: str | None = None,
        premium: int | None = None,
    ) -> Job:
        now = _now()
        with self._lock, self._db:
            active = self._active(video_id)
            if active is not None:
                return active
            cursor = self._db.execute(
                "INSERT INTO jobs (video_id, artist, title, spotify_url, spotify_id,"
                " status, source, format, premium, created_at, updated_at)"
                " VALUES (?, ?, ?, ?, ?, 'queued', ?, ?, ?, ?, ?)",
                (video_id, artist, title, spotify_url, spotify_id, source, format, premium, now, now),
            )
            job = self._job(cursor.lastrowid)
        assert job is not None
        return job

    def claim_next(self) -> Job | None:
        with self._lock, self._db:
            row = self._db.execute(
                "SELECT id FROM jobs WHERE status = 'queued' ORDER BY id LIMIT 1"
            ).fetchone()
            if row is None:
                return None
            self._db.execute(
                "UPDATE jobs SET status = 'running', updated_at = ? WHERE id = ?",
                (_now(), row["id"]),
            )
            return self._job(row["id"])

    def set_candidate(self, job_id: int, spotify_url: str, spotify_id: str) -> None:
        with self._lock, self._db:
            self._db.execute(
                "UPDATE jobs SET spotify_url = ?, spotify_id = ?, updated_at = ? WHERE id = ?",
                (spotify_url, spotify_id, _now(), job_id),
            )

    def finish(
        self,
        job_id: int,
        *,
        ok: bool,
        error: str | None = None,
        video_id: str | None = None,
    ) -> None:
        with self._lock, self._db:
            if ok and video_id:
                self._db.execute(
                    "UPDATE jobs SET status = 'succeeded', error = ?, video_id = ?,"
                    " next_retry_at = NULL, updated_at = ? WHERE id = ?",
                    (error, video_id, _now(), job_id),
                )
            else:
                self._db.execute(
                    "UPDATE jobs SET status = ?, error = ?, next_retry_at = NULL, updated_at = ? WHERE id = ?",
                    ("succeeded" if ok else "failed", error, _now(), job_id),
                )

    def schedule_retry(
        self, job_id: int, next_retry_at: str, error: str | None = None
    ) -> None:
        with self._lock, self._db:
            self._db.execute(
                "UPDATE jobs SET status = 'failed', error = ?, retry_count = retry_count + 1,"
                " next_retry_at = ?, updated_at = ? WHERE id = ?",
                (error, next_retry_at, _now(), job_id),
            )

    def requeue_due_retries(self, now_iso: str) -> int:
        now = _now()
        with self._lock, self._db:
            cur = self._db.execute(
                "UPDATE jobs SET status = 'queued', next_retry_at = NULL, updated_at = ?"
                " WHERE status = 'failed' AND next_retry_at IS NOT NULL AND next_retry_at <= ?"
                " AND NOT EXISTS ("
                "   SELECT 1 FROM jobs a WHERE a.video_id = jobs.video_id AND a.status IN ('queued', 'running')"
                " )",
                (now, now_iso),
            )
            return int(cur.rowcount or 0)

    def get_job(self, job_id: int) -> Job | None:
        with self._lock:
            return self._job(job_id)

    def list_jobs(self, limit: int = 100) -> list[Job]:
        with self._lock:
            rows = self._db.execute(
                "SELECT * FROM jobs ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [Job(**dict(row)) for row in rows]

    def active_job(self, video_id: str) -> Job | None:
        with self._lock:
            return self._active(video_id)

    def count_active_jobs(self) -> int:
        with self._lock:
            row = self._db.execute(
                "SELECT COUNT(*) FROM jobs WHERE status IN ('queued', 'running')"
            ).fetchone()
        return int(row[0]) if row is not None else 0

    def retry(self, job_id: int) -> Job | None:
        with self._lock, self._db:
            job = self._job(job_id)
            if job is None or job.status != "failed":
                return job
            active = self._active(job.video_id)
            if active is not None:
                return active
            self._db.execute(
                "UPDATE jobs SET status = 'queued', error = NULL, retry_count = 0, next_retry_at = NULL, updated_at = ? WHERE id = ?",
                (_now(), job_id),
            )
            return self._job(job_id)

    def requeue_running(self) -> None:
        with self._lock, self._db:
            self._db.execute(
                "UPDATE jobs SET status = 'queued', updated_at = ? WHERE status = 'running'",
                (_now(),),
            )

    def delete_job(
        self, job_id: int, *, only_statuses: tuple[str, ...] | None = None
    ) -> bool:
        with self._lock, self._db:
            if only_statuses:
                placeholders = ",".join("?" for _ in only_statuses)
                cur = self._db.execute(
                    f"DELETE FROM jobs WHERE id = ? AND status IN ({placeholders})",
                    (job_id, *only_statuses),
                )
            else:
                cur = self._db.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
            return cur.rowcount > 0

    def clear_failed_jobs(self) -> int:
        with self._lock, self._db:
            cur = self._db.execute("DELETE FROM jobs WHERE status = 'failed'")
            return cur.rowcount

    # Review list

    def add_review(
        self,
        video_id: str,
        heard_artist: str,
        heard_title: str,
        *,
        reason: str,
        candidate_artist: str | None = None,
        candidate_title: str | None = None,
        spotify_url: str | None = None,
        spotify_id: str | None = None,
        source_type: str | None = None,
        source_label: str | None = None,
        played_label: str | None = None,
        thumbnail_url: str | None = None,
        heard_album: str | None = None,
        replace: bool = False,
    ) -> None:
        with self._lock, self._db:
            if not replace:
                existing = self._db.execute("SELECT reason FROM review WHERE video_id = ?", (video_id,)).fetchone()
                if existing and existing[0] != "pending":
                    return
            self._db.execute(
                "INSERT OR REPLACE INTO review (video_id, heard_artist, heard_title, candidate_artist,"
                " candidate_title, spotify_url, spotify_id, reason, created_at,"
                " source_type, source_label, played_label, thumbnail_url, heard_album)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    video_id, heard_artist, heard_title, candidate_artist, candidate_title,
                    spotify_url, spotify_id, reason, _now(),
                    source_type, source_label, played_label, thumbnail_url, heard_album,
                ),
            )

    def get_review(self, video_id: str) -> ReviewRow | None:
        with self._lock:
            row = self._db.execute(
                "SELECT * FROM review WHERE video_id = ?", (video_id,)
            ).fetchone()
        return ReviewRow(**dict(row)) if row else None

    def list_review(self) -> list[ReviewRow]:
        with self._lock:
            rows = self._db.execute("SELECT * FROM review ORDER BY created_at").fetchall()
        return [ReviewRow(**dict(row)) for row in rows]

    def dismiss(self, video_id: str, *, permanent: bool = False, artist: str = "", title: str = "") -> None:
        with self._lock, self._db:
            if permanent and (not artist or not title):
                row = self._db.execute(
                    "SELECT heard_artist, heard_title FROM review WHERE video_id = ?", (video_id,)
                ).fetchone()
                if row is not None:
                    artist = artist or row["heard_artist"]
                    title = title or row["heard_title"]
            self._prune_matching_review(video_id, artist, title)
            if permanent:
                self._db.execute(
                    "INSERT OR IGNORE INTO dismissed (video_id, artist, title, created_at) VALUES (?, ?, ?, ?)",
                    (video_id, artist, title, _now()),
                )

    def is_dismissed(self, video_id: str) -> bool:
        with self._lock:
            row = self._db.execute(
                "SELECT 1 FROM dismissed WHERE video_id = ?", (video_id,)
            ).fetchone()
        return row is not None

    def list_dismissed(self) -> list[DismissedRow]:
        with self._lock:
            rows = self._db.execute(
                "SELECT video_id, artist, title, created_at FROM dismissed ORDER BY created_at DESC"
            ).fetchall()
        return [DismissedRow(**dict(row)) for row in rows]

    def undismiss(self, video_id: str) -> None:
        with self._lock, self._db:
            self._db.execute("DELETE FROM dismissed WHERE video_id = ?", (video_id,))

    # Watched playlists

    def watch_playlist(self, playlist_id: str, title: str, *, auto_queue: bool = False) -> None:
        with self._lock, self._db:
            self._db.execute(
                "INSERT INTO watched_playlists (playlist_id, title, auto_queue, created_at)"
                " VALUES (?, ?, ?, ?)"
                " ON CONFLICT(playlist_id) DO UPDATE SET title = excluded.title, auto_queue = excluded.auto_queue",
                (playlist_id, title, int(auto_queue), _now()),
            )

    def unwatch_playlist(self, playlist_id: str) -> None:
        with self._lock, self._db:
            self._db.execute("DELETE FROM watched_playlists WHERE playlist_id = ?", (playlist_id,))

    def list_watched_playlists(self) -> list[WatchedPlaylist]:
        with self._lock:
            rows = self._db.execute(
                "SELECT playlist_id, title, auto_queue, last_synced_at, created_at"
                " FROM watched_playlists ORDER BY created_at"
            ).fetchall()
        return [
            WatchedPlaylist(
                playlist_id=row["playlist_id"],
                title=row["title"],
                auto_queue=bool(row["auto_queue"]),
                last_synced_at=row["last_synced_at"],
                created_at=row["created_at"],
            )
            for row in rows
        ]

    def set_watched_playlist_synced(
        self, playlist_id: str, synced_at: str, *, title: str | None = None
    ) -> None:
        with self._lock, self._db:
            if title:
                self._db.execute(
                    "UPDATE watched_playlists SET last_synced_at = ?, title = ? WHERE playlist_id = ?",
                    (synced_at, title, playlist_id),
                )
            else:
                self._db.execute(
                    "UPDATE watched_playlists SET last_synced_at = ? WHERE playlist_id = ?",
                    (synced_at, playlist_id),
                )

    # Followed artists

    def follow_artist(self, channel_id: str, name: str, *, auto_queue: bool = False) -> None:
        with self._lock, self._db:
            self._db.execute(
                "INSERT INTO followed_artists (channel_id, name, auto_queue, created_at) VALUES (?, ?, ?, ?)"
                " ON CONFLICT(channel_id) DO UPDATE SET name = excluded.name, auto_queue = excluded.auto_queue",
                (channel_id, name, int(auto_queue), _now()),
            )

    def unfollow_artist(self, channel_id: str) -> None:
        with self._lock, self._db:
            self._db.execute("DELETE FROM followed_artists WHERE channel_id = ?", (channel_id,))

    def list_followed_artists(self) -> list[FollowedArtist]:
        with self._lock:
            rows = self._db.execute(
                "SELECT channel_id, name, auto_queue, last_synced_at, created_at"
                " FROM followed_artists ORDER BY created_at"
            ).fetchall()
        return [
            FollowedArtist(
                channel_id=row["channel_id"],
                name=row["name"],
                auto_queue=bool(row["auto_queue"]),
                last_synced_at=row["last_synced_at"],
                created_at=row["created_at"],
            )
            for row in rows
        ]

    def set_followed_artist_synced(
        self, channel_id: str, synced_at: str, *, name: str | None = None
    ) -> None:
        with self._lock, self._db:
            if name:
                self._db.execute(
                    "UPDATE followed_artists SET last_synced_at = ?, name = ? WHERE channel_id = ?",
                    (synced_at, name, channel_id),
                )
            else:
                self._db.execute(
                    "UPDATE followed_artists SET last_synced_at = ? WHERE channel_id = ?",
                    (synced_at, channel_id),
                )

    # Activity events

    def record_event(
        self,
        song: str,
        kind: str,
        detail: str = "",
        *,
        level: str = "info",
        component: str = "activity",
    ) -> None:
        with self._lock, self._db:
            self._db.execute(
                "INSERT INTO events (created_at, song, kind, detail, level, component)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (_now(), song, kind, detail, level, component),
            )

    def list_events(self, limit: int = 200) -> list[Event]:
        with self._lock:
            rows = self._db.execute(
                "SELECT id, created_at, song, kind, detail, level, component"
                " FROM events ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [Event(**dict(row)) for row in rows]

    def query_events(
        self,
        *,
        level: str = "all",
        component: str = "all",
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[Event], int]:
        clauses: list[str] = []
        params: list[object] = []
        if level and level != "all":
            clauses.append("level = ?")
            params.append(level)
        if component and component != "all":
            clauses.append("component = ?")
            params.append(component)
        where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
        with self._lock:
            total = int(
                self._db.execute(f"SELECT COUNT(*) FROM events{where}", params).fetchone()[0]
            )
            rows = self._db.execute(
                f"SELECT id, created_at, song, kind, detail, level, component"
                f" FROM events{where} ORDER BY id DESC LIMIT ? OFFSET ?",
                [*params, limit, offset],
            ).fetchall()
        return [Event(**dict(row)) for row in rows], total

    def clear_events(self) -> int:
        with self._lock, self._db:
            return self._db.execute("DELETE FROM events").rowcount

    def daily_download_stats(self, days: int = 30) -> list[dict[str, object]]:
        """Return zero-filled daily downloaded/failed event counts using localtime."""
        clamped = max(1, min(days, 90))
        with self._lock:
            today_str = self._db.execute("SELECT date('now', 'localtime')").fetchone()[0]
            today = date.fromisoformat(today_str)
            rows = self._db.execute(
                "SELECT date(created_at, 'localtime') AS day, kind, COUNT(*) AS cnt"
                " FROM events"
                " WHERE kind IN ('downloaded', 'failed')"
                "   AND date(created_at, 'localtime') >= date('now', 'localtime', ?)"
                " GROUP BY day, kind",
                (f"-{clamped - 1} days",),
            ).fetchall()
        counts: dict[str, dict[str, int]] = {}
        for row in rows:
            day = str(row["day"])
            bucket = counts.setdefault(day, {"downloaded": 0, "failed": 0})
            kind = str(row["kind"])
            if kind in bucket:
                bucket[kind] = int(row["cnt"])
        result: list[dict[str, object]] = []
        for offset in range(clamped - 1, -1, -1):
            day_str = (today - timedelta(days=offset)).isoformat()
            bucket = counts.get(day_str, {"downloaded": 0, "failed": 0})
            result.append({
                "date": day_str,
                "downloaded": bucket["downloaded"],
                "failed": bucket["failed"],
            })
        return result

    def format_breakdown(self) -> list[dict[str, object]]:
        """Return on-disk audio format counts, bytes, and percentages."""
        with self._lock:
            rows = self._db.execute(
                "SELECT audio_path, audio_card, COALESCE(audio_size, 0) AS audio_size"
                " FROM songs"
                " WHERE audio_path IS NOT NULL AND audio_path != ''"
                "   AND COALESCE(file_state, 'on_disk') != 'missing'"
                "   AND deleted_at IS NULL"
            ).fetchall()
        buckets: dict[str, dict[str, int]] = {}
        for row in rows:
            ext = Path(row["audio_path"]).suffix.lower()
            card = (row["audio_card"] or "").lower()
            if ext == ".opus" or "opus" in card:
                label = "Opus"
            elif ext == ".m4a" or card.startswith("aac"):
                label = "M4A"
            elif ext == ".flac" or "flac" in card:
                label = "FLAC"
            else:
                label = "Other"
            entry = buckets.setdefault(label, {"count": 0, "bytes": 0})
            entry["count"] += 1
            entry["bytes"] += int(row["audio_size"] or 0)
        total = sum(entry["count"] for entry in buckets.values())
        if total == 0:
            return []
        ordered = sorted(
            buckets.items(),
            key=lambda item: (item[0] == "Other", -item[1]["count"], item[0]),
        )
        return [
            {
                "label": label,
                "count": entry["count"],
                "bytes": entry["bytes"],
                "percent": round(entry["count"] * 100 / total),
            }
            for label, entry in ordered
        ]

    def schema_version(self) -> int:
        with self._lock:
            return int(self._db.execute("PRAGMA user_version").fetchone()[0])

    def housekeep(
        self,
        *,
        keep_days: int = 30,
        keep_jobs: int = 500,
        now: datetime | None = None,
    ) -> tuple[int, int]:
        """Trim history pulls/items older than keep_days and finished jobs beyond keep_jobs."""
        now_dt = now or datetime.now(timezone.utc)
        cutoff = (now_dt - timedelta(days=keep_days)).isoformat(timespec="seconds")
        now_iso = now_dt.isoformat(timespec="seconds")
        with self._lock, self._db:
            self._db.execute("DELETE FROM auth_sessions WHERE expires_at <= ?", (now_iso,))
            self._db.execute(
                "DELETE FROM history_items WHERE pull_id IN "
                "(SELECT id FROM history_pulls WHERE started_at < ?)",
                (cutoff,),
            )
            pulls_deleted = self._db.execute(
                "DELETE FROM history_pulls WHERE started_at < ?",
                (cutoff,),
            ).rowcount
            self._db.execute("DELETE FROM events WHERE created_at < ?", (cutoff,))
            jobs_deleted = 0
            if keep_jobs >= 0:
                jobs_deleted = self._db.execute(
                    "DELETE FROM jobs WHERE status IN ('succeeded', 'failed') "
                    "AND id NOT IN ("
                    "SELECT id FROM jobs WHERE status IN ('succeeded', 'failed') "
                    "ORDER BY id DESC LIMIT ?"
                    ")",
                    (keep_jobs,),
                ).rowcount
        return pulls_deleted, jobs_deleted

    # History

    def record_pull(
        self, started_at: str, status: str, error: str | None, items: list[HistoryItem]
    ) -> int:
        with self._lock, self._db:
            cursor = self._db.execute(
                "INSERT INTO history_pulls (started_at, status, error) VALUES (?, ?, ?)",
                (started_at, status, error),
            )
            pull_id = cursor.lastrowid
            self._db.executemany(
                "INSERT INTO history_items (pull_id, video_id, artist, title, played_label)"
                " VALUES (?, ?, ?, ?, ?)",
                [
                    (pull_id, item.video_id, item.artist, item.title, item.played_label)
                    for item in items
                ],
            )
        assert pull_id is not None
        return pull_id

    def has_ok_pull_on(self, local_date: str) -> bool:
        with self._lock:
            row = self._db.execute(
                "SELECT 1 FROM history_pulls"
                " WHERE status = 'ok' AND substr(started_at, 1, 10) = ?",
                (local_date,),
            ).fetchone()
        return row is not None

    def last_pull(self) -> HistoryPull | None:
        with self._lock:
            row = self._db.execute(
                "SELECT id, started_at, status, error FROM history_pulls"
                " ORDER BY id DESC LIMIT 1"
            ).fetchone()
        if row is None:
            return None
        return HistoryPull(row[0], row[1], row[2], row[3])

    def count_recent(
        self, pull_id: int, labels: tuple[str, ...] = RECENT_PLAYED_LABELS
    ) -> list[HeardCount]:
        if not labels:
            return []
        placeholders = ", ".join("?" for _ in labels)
        with self._lock:
            rows = self._db.execute(
                f"SELECT video_id, artist, title, COUNT(*) AS plays FROM history_items"
                f" WHERE pull_id = ? AND played_label IN ({placeholders})"
                f" GROUP BY video_id ORDER BY MIN(id)",
                (pull_id, *labels),
            ).fetchall()
        return [HeardCount(**dict(row)) for row in rows]

    def record_task_run(
        self,
        name: str,
        interval_hours: int,
        *,
        duration_ms: int | None = None,
        summary: str = "",
    ) -> None:
        with self._lock, self._db:
            self._db.execute(
                "INSERT INTO scheduled_tasks (name, interval_hours, last_run, last_duration_ms, last_summary)"
                " VALUES (?, ?, ?, ?, ?)"
                " ON CONFLICT(name) DO UPDATE SET"
                " interval_hours = excluded.interval_hours,"
                " last_run = excluded.last_run,"
                " last_duration_ms = excluded.last_duration_ms,"
                " last_summary = excluded.last_summary",
                (name, interval_hours, _now(), duration_ms, summary),
            )

    def list_tasks(self) -> list[ScheduledTask]:
        defaults = [
            ("history_pull", 24),
            ("library_scan", 24),
            ("housekeeping", 24),
            ("recycle_sweep", 24),
            ("backup", 168),
            ("search_reindex", 168),
            ("replaygain_backfill", 168),
        ]
        with self._lock:
            rows = {
                row["name"]: ScheduledTask(
                    row["name"],
                    row["interval_hours"],
                    row["last_run"],
                    row["last_duration_ms"],
                    row["last_summary"] or "",
                )
                for row in self._db.execute(
                    "SELECT name, interval_hours, last_run, last_duration_ms, last_summary FROM scheduled_tasks"
                )
            }
        return [
            rows.get(name, ScheduledTask(name, hours, None))
            for name, hours in defaults
        ]

    def get_task_last_run(self, name: str) -> str | None:
        with self._lock:
            row = self._db.execute(
                "SELECT last_run FROM scheduled_tasks WHERE name = ?", (name,)
            ).fetchone()
        return str(row[0]) if row is not None and row[0] else None

    def has_audio_on_disk(
        self, video_id: str, artist: str, title: str, spotify_id: str | None = None
    ) -> bool:
        norm_artist = normalize(artist)
        norm_title = normalize(title)
        with self._lock:
            row = None
            if video_id:
                row = self._db.execute(
                    "SELECT audio_path, album_key FROM songs WHERE video_id = ? AND deleted_at IS NULL",
                    (video_id,),
                ).fetchone()
            if row is None and spotify_id:
                row = self._db.execute(
                    "SELECT audio_path, album_key FROM songs WHERE spotify_id = ? AND deleted_at IS NULL",
                    (spotify_id,),
                ).fetchone()
            if row is not None:
                if row["audio_path"] is not None:
                    return True
                if row["album_key"]:
                    return (
                        self._db.execute(
                            "SELECT 1 FROM songs WHERE artist_key = ? AND title_key = ? AND album_key = ? AND audio_path IS NOT NULL AND deleted_at IS NULL",
                            (norm_artist, norm_title, row["album_key"]),
                        ).fetchone()
                        is not None
                    )
            if (
                self._db.execute(
                    "SELECT 1 FROM songs WHERE artist_key = ? AND title_key = ? AND audio_path IS NOT NULL AND deleted_at IS NULL",
                    (norm_artist, norm_title),
                ).fetchone()
                is not None
            ):
                return True
        return False

    def count_tracked_audio(self) -> int:
        with self._lock:
            row = self._db.execute(
                "SELECT COUNT(*) FROM songs WHERE audio_path IS NOT NULL AND deleted_at IS NULL"
            ).fetchone()
        return int(row[0]) if row is not None else 0

    def count_review(self) -> int:
        with self._lock:
            row = self._db.execute("SELECT COUNT(*) FROM review").fetchone()
        return int(row[0]) if row is not None else 0

    def active_job_video_ids(self) -> set[str]:
        with self._lock:
            rows = self._db.execute(
                "SELECT video_id FROM jobs WHERE status IN ('queued', 'running')"
            ).fetchall()
        return {str(r[0]) for r in rows if r[0]}

    def record_recycle_entry(
        self, recycle_name: str, original_rel_path: str, deleted_at: str, size: int
    ) -> None:
        with self._lock, self._db:
            self._db.execute(
                "INSERT OR REPLACE INTO recycle_entries (recycle_name, original_rel_path, deleted_at, size)"
                " VALUES (?, ?, ?, ?)",
                (recycle_name, original_rel_path, deleted_at, size),
            )

    def pop_recycle_entry(self, recycle_name: str) -> str | None:
        with self._lock, self._db:
            row = self._db.execute(
                "SELECT original_rel_path FROM recycle_entries WHERE recycle_name = ?",
                (recycle_name,),
            ).fetchone()
            if row is not None:
                self._db.execute(
                    "DELETE FROM recycle_entries WHERE recycle_name = ?",
                    (recycle_name,),
                )
                return str(row[0])
        return None

    def delete_recycle_entries(self, names: list[str] | None = None) -> None:
        with self._lock, self._db:
            if names is None:
                self._db.execute("DELETE FROM recycle_entries")
            elif names:
                placeholders = ", ".join("?" for _ in names)
                self._db.execute(
                    f"DELETE FROM recycle_entries WHERE recycle_name IN ({placeholders})",
                    names,
                )

    def gc_covers(self, covers_dir: Path) -> int:
        if not covers_dir.is_dir():
            return 0
        with self._lock:
            rows = self._db.execute(
                "SELECT audio_path, audio_mtime FROM songs"
                " WHERE audio_path IS NOT NULL AND audio_mtime IS NOT NULL AND deleted_at IS NULL"
            ).fetchall()
        keep_keys = {
            hashlib.sha1(f"{r['audio_path']}:{int(float(r['audio_mtime']) * 1000)}".encode("utf-8")).hexdigest()
            for r in rows
        }
        removed = 0
        for path in list(covers_dir.iterdir()):
            if path.is_file() and path.stem not in keep_keys:
                try:
                    path.unlink()
                    removed += 1
                except OSError:
                    continue
        return removed

    # Auth user

    def get_auth_user(self) -> AuthUser | None:
        with self._lock:
            row = self._db.execute(
                "SELECT username, password_hash, salt, api_key, api_key_rotated, session_secret, updated_at"
                " FROM auth_user WHERE id = 1"
            ).fetchone()
        return _row_to_auth_user(row) if row is not None else None

    def needs_setup(self) -> bool:
        """Return True when no user or no password has been configured yet."""
        user = self.get_auth_user()
        return user is None or not user.password_hash

    def ensure_auth_user(
        self,
        default_password: str,
        default_username: str = "admin",
        default_api_key: str = "",
        reset_password: bool = False,
    ) -> AuthUser:
        if not reset_password:
            existing = self.get_auth_user()
            if existing is not None:
                return existing
        norm_username = default_username.strip().lower() or "admin"
        with self._lock, self._db:
            row = self._db.execute(
                "SELECT username, password_hash, salt, api_key, api_key_rotated, session_secret, updated_at"
                " FROM auth_user WHERE id = 1"
            ).fetchone()
            if row is None:
                salt = secrets.token_hex(16)
                pw_hash = hash_password(default_password, salt)
                api_key = default_api_key.strip() or secrets.token_hex(16)
                session_secret = secrets.token_hex(32)
                now = _now()
                self._db.execute(
                    "INSERT INTO auth_user"
                    " (id, username, password_hash, salt, api_key, api_key_rotated, session_secret, updated_at)"
                    " VALUES (1, ?, ?, ?, ?, 0, ?, ?)",
                    (norm_username, pw_hash, salt, api_key, session_secret, now),
                )
                return AuthUser(
                    username=norm_username,
                    password_hash=pw_hash,
                    salt=salt,
                    api_key=api_key,
                    api_key_rotated=False,
                    updated_at=now,
                    session_secret=session_secret,
                )
            if reset_password:
                salt = secrets.token_hex(16)
                pw_hash = hash_password(default_password, salt)
                session_secret = secrets.token_hex(32)
                now = _now()
                self._db.execute(
                    "UPDATE auth_user SET username = ?, password_hash = ?, salt = ?, session_secret = ?, updated_at = ?"
                    " WHERE id = 1",
                    (norm_username, pw_hash, salt, session_secret, now),
                )
                self._db.execute("DELETE FROM auth_sessions")
                return AuthUser(
                    username=norm_username,
                    password_hash=pw_hash,
                    salt=salt,
                    api_key=row["api_key"],
                    api_key_rotated=bool(row["api_key_rotated"]),
                    updated_at=now,
                    session_secret=session_secret,
                )
            return _row_to_auth_user(row)

    def verify_user(self, username: str, password: str) -> AuthUser | None:
        norm_username = username.strip().lower()
        if not norm_username or not password:
            return None
        user = self.get_auth_user()
        if user is None or not user.password_hash or not user.salt:
            return None
        if not hmac.compare_digest(norm_username.encode("utf-8"), user.username.encode("utf-8")):
            return None
        candidate = hash_password(password, user.salt)
        if not hmac.compare_digest(candidate.encode("utf-8"), user.password_hash.encode("utf-8")):
            return None
        return user

    def create_initial_user(self, username: str, password: str) -> AuthUser:
        """Create the initial auth user once, preserving any existing pre-seeded API key."""
        norm_username = _validate_credentials(username, password)
        with self._lock, self._db:
            row = self._db.execute(
                "SELECT api_key, api_key_rotated, password_hash FROM auth_user WHERE id = 1"
            ).fetchone()
            if row is not None and row["password_hash"]:
                raise SetupAlreadyCompleteError("Setup is already complete")
            salt = secrets.token_hex(16)
            pw_hash = hash_password(password, salt)
            session_secret = secrets.token_hex(32)
            now = _now()
            return self._upsert_auth_user_locked(
                row, norm_username, pw_hash, salt, session_secret, now
            )

    def ensure_session_secret(self) -> AuthUser | None:
        """Backfill session_secret for an existing user (e.g. migrated from schema v7)."""
        with self._lock, self._db:
            row = self._db.execute(
                "SELECT username, password_hash, salt, api_key, api_key_rotated, session_secret, updated_at"
                " FROM auth_user WHERE id = 1"
            ).fetchone()
            if row is None:
                return None
            user = _row_to_auth_user(row)
            if user.session_secret:
                return user
            session_secret = secrets.token_hex(32)
            now = _now()
            self._db.execute(
                "UPDATE auth_user SET session_secret = ?, updated_at = ? WHERE id = 1",
                (session_secret, now),
            )
        return AuthUser(
            username=user.username,
            password_hash=user.password_hash,
            salt=user.salt,
            api_key=user.api_key,
            api_key_rotated=user.api_key_rotated,
            updated_at=now,
            session_secret=session_secret,
        )

    def reset_auth_password(self) -> None:
        """Clear password credentials to re-enter setup while preserving API key and rotation state."""
        session_secret = secrets.token_hex(32)
        now = _now()
        with self._lock, self._db:
            self._db.execute(
                "UPDATE auth_user SET password_hash = '', salt = '', session_secret = ?, updated_at = ?"
                " WHERE id = 1",
                (session_secret, now),
            )
            self._db.execute("DELETE FROM auth_sessions")

    def update_credentials(self, username: str, password: str) -> AuthUser:
        norm_username = _validate_credentials(username, password)
        salt = secrets.token_hex(16)
        pw_hash = hash_password(password, salt)
        session_secret = secrets.token_hex(32)
        now = _now()
        with self._lock, self._db:
            row = self._db.execute(
                "SELECT api_key, api_key_rotated FROM auth_user WHERE id = 1"
            ).fetchone()
            self._db.execute("DELETE FROM auth_sessions")
            return self._upsert_auth_user_locked(
                row, norm_username, pw_hash, salt, session_secret, now
            )

    def create_session(self, ttl_seconds: int) -> str:
        """Create and persist a server-side auth session, returning the raw cookie token."""
        raw_token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
        now_dt = datetime.now(timezone.utc)
        now_iso = now_dt.isoformat(timespec="seconds")
        expires_iso = (now_dt + timedelta(seconds=max(1, ttl_seconds))).isoformat(timespec="seconds")
        with self._lock, self._db:
            self._db.execute(
                "INSERT INTO auth_sessions (token_hash, created_at, expires_at, last_seen_at)"
                " VALUES (?, ?, ?, ?)",
                (token_hash, now_iso, expires_iso, now_iso),
            )
        return raw_token

    def verify_session(self, raw_token: str) -> bool:
        """Verify a server-side session token; deletes and rejects expired tokens."""
        if not raw_token:
            return False
        token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
        now_iso = _now()
        with self._lock, self._db:
            row = self._db.execute(
                "SELECT expires_at, last_seen_at FROM auth_sessions WHERE token_hash = ?",
                (token_hash,),
            ).fetchone()
            if row is None:
                return False
            if str(row["expires_at"]) <= now_iso:
                self._db.execute("DELETE FROM auth_sessions WHERE token_hash = ?", (token_hash,))
                return False
            if str(row["last_seen_at"]) != now_iso:
                self._db.execute(
                    "UPDATE auth_sessions SET last_seen_at = ? WHERE token_hash = ?",
                    (now_iso, token_hash),
                )
        return True

    def delete_session(self, raw_token: str) -> None:
        if not raw_token:
            return
        token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
        with self._lock, self._db:
            self._db.execute("DELETE FROM auth_sessions WHERE token_hash = ?", (token_hash,))

    def clear_sessions(self) -> None:
        with self._lock, self._db:
            self._db.execute("DELETE FROM auth_sessions")

    def _upsert_auth_user_locked(
        self,
        row: sqlite3.Row | None,
        norm_username: str,
        pw_hash: str,
        salt: str,
        session_secret: str,
        now: str,
    ) -> AuthUser:
        if row is None:
            api_key = secrets.token_hex(16)
            rotated = False
            self._db.execute(
                "INSERT INTO auth_user"
                " (id, username, password_hash, salt, api_key, api_key_rotated, session_secret, updated_at)"
                " VALUES (1, ?, ?, ?, ?, 0, ?, ?)",
                (norm_username, pw_hash, salt, api_key, session_secret, now),
            )
        else:
            api_key = row["api_key"]
            rotated = bool(row["api_key_rotated"])
            self._db.execute(
                "UPDATE auth_user SET username = ?, password_hash = ?, salt = ?, session_secret = ?, updated_at = ?"
                " WHERE id = 1",
                (norm_username, pw_hash, salt, session_secret, now),
            )
        return AuthUser(
            username=norm_username,
            password_hash=pw_hash,
            salt=salt,
            api_key=api_key,
            api_key_rotated=rotated,
            updated_at=now,
            session_secret=session_secret,
        )

    def reset_api_key(self) -> str:
        new_key = secrets.token_hex(16)
        now = _now()
        with self._lock, self._db:
            cur = self._db.execute(
                "UPDATE auth_user SET api_key = ?, api_key_rotated = 1, updated_at = ? WHERE id = 1",
                (new_key, now),
            )
            if cur.rowcount == 0:
                raise RuntimeError("auth_user is not initialized")
        return new_key

    def rebuild_search_index(self) -> int:
        """Rebuild the disposable FTS5 virtual table from primary songs rows."""
        with self._lock, self._db:
            cols = {r[1] for r in self._db.execute("PRAGMA table_info(songs)").fetchall()}
            where = " WHERE deleted_at IS NULL" if "deleted_at" in cols else ""
            self._db.execute("DELETE FROM songs_fts")
            cur = self._db.execute(
                f"INSERT INTO songs_fts(rowid, artist, title, album)"
                f" SELECT id, artist, title, COALESCE(album, '') FROM songs{where}"
            )
            self._db.execute("INSERT INTO songs_fts(songs_fts) VALUES('optimize')")
            return int(cur.rowcount or 0)

    def search_song_ids(self, query: str) -> set[int] | None:
        """Return matching song row IDs from FTS5, or None if unavailable/unqueryable."""
        tokens = [t for t in re.findall(r"\w+", query.strip()) if t]
        if not tokens:
            return None
        match_expr = " AND ".join(f'"{t}"*' for t in tokens)
        with self._lock:
            try:
                rows = self._db.execute(
                    "SELECT rowid FROM songs_fts WHERE songs_fts MATCH ?",
                    (match_expr,),
                ).fetchall()
            except sqlite3.DatabaseError:
                return None
        return {int(r[0]) for r in rows}

    def get_artist_covers(self) -> dict[str, tuple[str, str]]:
        """Return cached artist cover URLs keyed by normalized artist_key."""
        with self._lock:
            rows = self._db.execute(
                "SELECT artist_key, cover_url, fetched_at FROM artist_covers"
            ).fetchall()
        return {str(r["artist_key"]): (str(r["cover_url"]), str(r["fetched_at"])) for r in rows}

    def set_artist_cover(self, artist_key: str, artist_name: str, cover_url: str) -> None:
        """Upsert a cached artist cover URL (empty string caches a negative miss)."""
        now = _now()
        with self._lock, self._db:
            self._db.execute(
                """
                INSERT INTO artist_covers (artist_key, artist_name, cover_url, fetched_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(artist_key) DO UPDATE SET
                    artist_name = excluded.artist_name,
                    cover_url = excluded.cover_url,
                    fetched_at = excluded.fetched_at
                """,
                (artist_key, artist_name, cover_url, now),
            )

    # Helpers that expect the lock to be held

    def _sync_fts_locked(self, song_id: int) -> None:
        try:
            row = self._db.execute(
                "SELECT artist, title, COALESCE(album, '') AS album FROM songs WHERE id = ? AND deleted_at IS NULL",
                (song_id,),
            ).fetchone()
            if row is not None:
                self._db.execute(
                    "INSERT OR REPLACE INTO songs_fts(rowid, artist, title, album) VALUES (?, ?, ?, ?)",
                    (song_id, row["artist"], row["title"], row["album"]),
                )
        except sqlite3.DatabaseError:
            pass

    def _delete_fts_locked(self, song_ids: list[int]) -> None:
        if not song_ids:
            return
        try:
            placeholders = ", ".join("?" for _ in song_ids)
            self._db.execute(f"DELETE FROM songs_fts WHERE rowid IN ({placeholders})", song_ids)
        except sqlite3.DatabaseError:
            pass

    def _job(self, job_id: int | None) -> Job | None:
        row = self._db.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        return Job(**dict(row)) if row else None

    def _active(self, video_id: str) -> Job | None:
        row = self._db.execute(
            "SELECT * FROM jobs WHERE video_id = ? AND status IN ('queued', 'running')",
            (video_id,),
        ).fetchone()
        return Job(**dict(row)) if row else None
