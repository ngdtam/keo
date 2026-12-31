"""Read-only catalog access and shared path/record primitives.

WAL note: opening a WAL-mode SQLite database with ``mode=ro`` still requires
SQLite to open or map the sibling ``-shm``/``-wal`` files when a writer is
active. If ``data/`` is mounted strictly read-only with no ``-shm`` write
access, Phase 6 must switch to ``immutable=1`` on quiescent snapshots or read
through an internal manager API.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import threading
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

AUDIO_EXT = {".mp3", ".m4a", ".opus", ".ogg", ".flac", ".wav"}


def list_audio(folder: Path) -> set[Path]:
    if not folder.is_dir():
        return set()
    return {
        path
        for path in folder.rglob("*")
        if path.is_file()
        and path.suffix.lower() in AUDIO_EXT
        and not any(part in {".recycle", ".tmp"} for part in path.relative_to(folder).parts)
    }


def inside_music(music: Path, candidate: Path) -> bool:
    root = music.resolve()
    try:
        resolved = candidate.resolve()
    except OSError:
        return False
    return resolved == root or root in resolved.parents


@dataclass(frozen=True)
class Song:
    id: int
    video_id: str | None
    artist_key: str
    title_key: str
    spotify_id: str | None
    artist: str
    title: str
    audio_path: str | None = None
    audio_mtime: float | None = None
    audio_size: int | None = None
    audio_card: str | None = None
    audio_details: tuple[tuple[str, str], ...] = ()
    has_cover: bool | None = None
    album: str | None = None
    deezer_album_id: str | None = None
    cover_url: str | None = None
    album_type: str | None = None
    track_number: int | None = None
    disc_number: int | None = None
    year: str | None = None
    genre: str | None = None
    album_artist: str | None = None
    file_state: str = "bookmarked"
    tag_schema_version: int = 0


@dataclass(frozen=True)
class AuthUser:
    username: str
    password_hash: str
    salt: str
    api_key: str
    api_key_rotated: bool
    updated_at: str
    session_secret: str = ""


def _row_to_song(row: sqlite3.Row) -> Song:
    raw_details = row["audio_details"]
    details: tuple[tuple[str, str], ...] = ()
    if raw_details:
        try:
            details = tuple((str(k), str(v)) for k, v in json.loads(raw_details))
        except (ValueError, TypeError):
            details = ()
    raw_cover = row["has_cover"]
    keys = row.keys()
    return Song(
        id=row["id"],
        video_id=row["video_id"],
        artist_key=row["artist_key"],
        title_key=row["title_key"],
        spotify_id=row["spotify_id"],
        artist=row["artist"],
        title=row["title"],
        audio_path=row["audio_path"],
        audio_mtime=row["audio_mtime"],
        audio_size=row["audio_size"],
        audio_card=row["audio_card"],
        audio_details=details,
        has_cover=None if raw_cover is None else bool(raw_cover),
        album=row["album"],
        deezer_album_id=row["deezer_album_id"],
        cover_url=row["cover_url"],
        album_type=row["album_type"],
        track_number=row["track_number"] if "track_number" in keys else None,
        disc_number=row["disc_number"] if "disc_number" in keys else None,
        year=row["year"] if "year" in keys else None,
        genre=row["genre"] if "genre" in keys else None,
        album_artist=row["album_artist"] if "album_artist" in keys else None,
        file_state=row["file_state"] if "file_state" in keys else "bookmarked",
        tag_schema_version=(
            int(row["tag_schema_version"])
            if "tag_schema_version" in keys and row["tag_schema_version"] is not None
            else 0
        ),
    )


def _row_to_auth_user(row: sqlite3.Row) -> AuthUser:
    return AuthUser(
        username=row["username"],
        password_hash=row["password_hash"],
        salt=row["salt"],
        api_key=row["api_key"],
        api_key_rotated=bool(row["api_key_rotated"]),
        updated_at=row["updated_at"],
        session_secret=row["session_secret"],
    )


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class CatalogReader:
    """Strictly read-only SQLite reader over the catalog database.

    Never creates tables, never migrates schema, and never executes writes.
    """

    def __init__(self, db_path: Path) -> None:
        self._db_path = db_path
        self._lock = threading.Lock()
        uri = f"file:{db_path.resolve().as_posix()}?mode=ro"
        self._db = sqlite3.connect(uri, uri=True, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._db.execute("PRAGMA query_only = ON")
        self._db.execute("PRAGMA busy_timeout = 5000")

    def close(self) -> None:
        with self._lock:
            self._db.close()

    def get_song(self, song_id: int) -> Song | None:
        with self._lock:
            try:
                row = self._db.execute("SELECT * FROM songs WHERE id = ?", (song_id,)).fetchone()
            except sqlite3.OperationalError:
                return None
        return _row_to_song(row) if row is not None else None

    def get_song_by_identifier(self, kind: str, ident: str) -> Song | None:
        with self._lock:
            try:
                if kind == "spotify":
                    row = self._db.execute(
                        "SELECT * FROM songs WHERE spotify_id = ?", (ident,)
                    ).fetchone()
                elif kind == "video":
                    row = self._db.execute(
                        "SELECT * FROM songs WHERE video_id = ?", (ident,)
                    ).fetchone()
                elif kind == "song":
                    try:
                        song_id = int(ident)
                    except ValueError:
                        return None
                    row = self._db.execute(
                        "SELECT * FROM songs WHERE id = ?", (song_id,)
                    ).fetchone()
                else:
                    row = None
            except sqlite3.OperationalError:
                return None
        return _row_to_song(row) if row is not None else None

    def list_songs(self) -> list[Song]:
        with self._lock:
            try:
                rows = self._db.execute("SELECT * FROM songs ORDER BY id DESC").fetchall()
            except sqlite3.OperationalError:
                return []
        return [_row_to_song(row) for row in rows]

    def audio_path(self, identifier: str) -> str | None:
        with self._lock:
            try:
                row = self._db.execute(
                    "SELECT audio_path FROM songs WHERE spotify_id = ? OR video_id = ?",
                    (identifier, identifier),
                ).fetchone()
            except sqlite3.OperationalError:
                return None
        if row is None or row["audio_path"] is None:
            return None
        return str(row["audio_path"])

    def get_artist_covers(self) -> dict[str, tuple[str, str]]:
        with self._lock:
            try:
                rows = self._db.execute(
                    "SELECT artist_key, cover_url, fetched_at FROM artist_covers"
                ).fetchall()
            except sqlite3.OperationalError:
                return {}
        return {str(r["artist_key"]): (str(r["cover_url"]), str(r["fetched_at"])) for r in rows}

    def get_auth_user(self) -> AuthUser | None:
        with self._lock:
            try:
                row = self._db.execute(
                    "SELECT username, password_hash, salt, api_key, api_key_rotated, session_secret, updated_at"
                    " FROM auth_user WHERE id = 1"
                ).fetchone()
            except sqlite3.OperationalError:
                return None
        return _row_to_auth_user(row) if row is not None else None

    def needs_setup(self) -> bool:
        user = self.get_auth_user()
        return user is None or not user.password_hash

    def verify_session(self, raw_token: str) -> bool:
        """Read-only session check (does not delete expired rows or update last_seen_at)."""
        if not raw_token:
            return False
        token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
        now_iso = _now_iso()
        with self._lock:
            try:
                row = self._db.execute(
                    "SELECT expires_at FROM auth_sessions WHERE token_hash = ?",
                    (token_hash,),
                ).fetchone()
            except sqlite3.OperationalError:
                return False
        if row is None:
            return False
        return str(row["expires_at"]) > now_iso
