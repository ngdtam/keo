"""SQLite play-state store for Kéo Player (separate from the catalog DB)."""

from __future__ import annotations

import hashlib
import secrets
import sqlite3
import threading
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from keo.core.auth import hash_password, verify_password

PLAYER_SCHEMA_VERSION = 2

_SCHEMA = """
CREATE TABLE IF NOT EXISTS player_users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    display_name TEXT NOT NULL DEFAULT '',
    password_hash TEXT NOT NULL,
    password_salt TEXT NOT NULL,
    is_admin_listener INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    disabled_at TEXT
);
CREATE TABLE IF NOT EXISTS player_sessions (
    token_hash TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES player_users(id) ON DELETE CASCADE,
    expires_at TEXT NOT NULL,
    last_seen TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_player_sessions_user ON player_sessions (user_id);
CREATE TABLE IF NOT EXISTS playlists (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES player_users(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_playlists_user ON playlists (user_id);
CREATE TABLE IF NOT EXISTS playlist_items (
    playlist_id INTEGER NOT NULL REFERENCES playlists(id) ON DELETE CASCADE,
    position INTEGER NOT NULL,
    track_uuid TEXT NOT NULL,
    PRIMARY KEY (playlist_id, position)
);
CREATE TABLE IF NOT EXISTS stars (
    user_id INTEGER NOT NULL REFERENCES player_users(id) ON DELETE CASCADE,
    track_uuid TEXT NOT NULL,
    starred_at TEXT NOT NULL,
    PRIMARY KEY (user_id, track_uuid)
);
CREATE TABLE IF NOT EXISTS play_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES player_users(id) ON DELETE CASCADE,
    track_uuid TEXT NOT NULL,
    played_at TEXT NOT NULL,
    seconds_played INTEGER NOT NULL DEFAULT 0,
    completed INTEGER NOT NULL DEFAULT 0,
    client_play_id TEXT
);
CREATE INDEX IF NOT EXISTS idx_play_history_user_time ON play_history (user_id, played_at DESC, id DESC);
CREATE INDEX IF NOT EXISTS idx_play_history_user_track ON play_history (user_id, track_uuid);
"""


class UsernameExistsError(ValueError):
    """Raised when creating a listener whose username is already taken."""


class ClientPlayIdConflictError(ValueError):
    """Raised when reusing a client_play_id for a different track."""


@dataclass(frozen=True)
class PlayerUser:
    id: int
    username: str
    display_name: str
    is_admin_listener: bool
    created_at: str
    disabled_at: str | None = None

    def public_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "username": self.username,
            "display_name": self.display_name,
            "is_admin_listener": self.is_admin_listener,
            "created_at": self.created_at,
            "disabled_at": self.disabled_at,
        }


@dataclass(frozen=True)
class Playlist:
    id: int
    user_id: int
    name: str
    created_at: str
    updated_at: str


@dataclass(frozen=True)
class PlaylistItem:
    playlist_id: int
    position: int
    track_uuid: str


@dataclass(frozen=True)
class PlayHistoryEntry:
    id: int
    user_id: int
    track_uuid: str
    played_at: str
    seconds_played: int
    completed: bool
    client_play_id: str | None = None


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _parse_iso(raw: str) -> datetime | None:
    try:
        dt = datetime.fromisoformat(raw)
    except (TypeError, ValueError):
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def _hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def _normalize_username(username: str) -> str:
    norm = (username or "").strip().lower()
    if not norm:
        raise ValueError("Username must not be empty")
    return norm


def _validate_password(password: str) -> str:
    if not password or not password.strip():
        raise ValueError("Password must not be empty")
    return password


def _row_to_user(row: sqlite3.Row) -> PlayerUser:
    return PlayerUser(
        id=int(row["id"]),
        username=str(row["username"]),
        display_name=str(row["display_name"] or ""),
        is_admin_listener=bool(row["is_admin_listener"]),
        created_at=str(row["created_at"]),
        disabled_at=str(row["disabled_at"]) if row["disabled_at"] is not None else None,
    )


def _row_to_playlist(row: sqlite3.Row) -> Playlist:
    return Playlist(
        id=int(row["id"]),
        user_id=int(row["user_id"]),
        name=str(row["name"]),
        created_at=str(row["created_at"]),
        updated_at=str(row["updated_at"]),
    )


def _row_to_history(row: sqlite3.Row) -> PlayHistoryEntry:
    keys = row.keys()
    raw_cid = row["client_play_id"] if "client_play_id" in keys else None
    return PlayHistoryEntry(
        id=int(row["id"]),
        user_id=int(row["user_id"]),
        track_uuid=str(row["track_uuid"]),
        played_at=str(row["played_at"]),
        seconds_played=int(row["seconds_played"]),
        completed=bool(row["completed"]),
        client_play_id=str(raw_cid) if raw_cid is not None else None,
    )


class PlayerStore:
    """Thread-safe SQLite store for player users, sessions, playlists, stars, and history."""

    def __init__(self, db_path: Path) -> None:
        self._db_path = db_path
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._db = sqlite3.connect(str(db_path), check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._db.execute("PRAGMA journal_mode = WAL")
        self._db.execute("PRAGMA foreign_keys = ON")
        self._db.execute("PRAGMA busy_timeout = 5000")
        self._db.execute("PRAGMA synchronous = NORMAL")
        self._db.execute("PRAGMA temp_store = MEMORY")
        self._migrate()

    def _migrate(self) -> None:
        with self._lock, self._db:
            self._db.executescript(_SCHEMA)
            cols = {
                str(r["name"])
                for r in self._db.execute("PRAGMA table_info(play_history)").fetchall()
            }
            if "client_play_id" not in cols:
                self._db.execute("ALTER TABLE play_history ADD COLUMN client_play_id TEXT")
            self._db.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_play_history_user_client_play"
                " ON play_history (user_id, client_play_id)"
                " WHERE client_play_id IS NOT NULL"
            )
            current = int(self._db.execute("PRAGMA user_version").fetchone()[0])
            if current < PLAYER_SCHEMA_VERSION:
                self._db.execute(f"PRAGMA user_version = {PLAYER_SCHEMA_VERSION}")

    def close(self) -> None:
        with self._lock:
            try:
                self._db.close()
            except sqlite3.Error:
                pass

    def schema_version(self) -> int:
        with self._lock:
            return int(self._db.execute("PRAGMA user_version").fetchone()[0])

    # Users & Auth

    def count_users(self) -> int:
        with self._lock:
            return int(self._db.execute("SELECT COUNT(*) FROM player_users").fetchone()[0])

    def list_users(self) -> list[PlayerUser]:
        with self._lock:
            rows = self._db.execute(
                "SELECT id, username, display_name, is_admin_listener, created_at, disabled_at"
                " FROM player_users ORDER BY id ASC"
            ).fetchall()
        return [_row_to_user(r) for r in rows]

    def get_user(self, user_id: int) -> PlayerUser | None:
        with self._lock:
            row = self._db.execute(
                "SELECT id, username, display_name, is_admin_listener, created_at, disabled_at"
                " FROM player_users WHERE id = ?",
                (user_id,),
            ).fetchone()
        return _row_to_user(row) if row is not None else None

    def get_user_by_username(self, username: str) -> PlayerUser | None:
        norm = (username or "").strip().lower()
        if not norm:
            return None
        with self._lock:
            row = self._db.execute(
                "SELECT id, username, display_name, is_admin_listener, created_at, disabled_at"
                " FROM player_users WHERE username = ?",
                (norm,),
            ).fetchone()
        return _row_to_user(row) if row is not None else None

    def create_user(
        self,
        username: str,
        password: str,
        *,
        display_name: str = "",
        is_admin_listener: bool = False,
    ) -> PlayerUser:
        norm = _normalize_username(username)
        pw = _validate_password(password)
        salt_hex = secrets.token_hex(16)
        pw_hash = hash_password(pw, salt_hex)
        now = _now_iso()
        shown = display_name.strip() or norm
        with self._lock, self._db:
            try:
                cur = self._db.execute(
                    "INSERT INTO player_users"
                    " (username, display_name, password_hash, password_salt, is_admin_listener, created_at)"
                    " VALUES (?, ?, ?, ?, ?, ?)",
                    (norm, shown, pw_hash, salt_hex, 1 if is_admin_listener else 0, now),
                )
            except sqlite3.IntegrityError as exc:
                raise UsernameExistsError(f"Listener '{norm}' already exists") from exc
            user_id = int(cur.lastrowid)
        return PlayerUser(
            id=user_id,
            username=norm,
            display_name=shown,
            is_admin_listener=bool(is_admin_listener),
            created_at=now,
            disabled_at=None,
        )

    def verify_user(self, username: str, password: str) -> PlayerUser | None:
        norm = (username or "").strip().lower()
        if not norm or not password:
            return None
        with self._lock:
            row = self._db.execute(
                "SELECT id, username, display_name, password_hash, password_salt,"
                " is_admin_listener, created_at, disabled_at"
                " FROM player_users WHERE username = ?",
                (norm,),
            ).fetchone()
        if row is None or row["disabled_at"] is not None:
            return None
        if not verify_password(password, str(row["password_salt"]), str(row["password_hash"])):
            return None
        return _row_to_user(row)

    def reset_password(self, user_id: int, new_password: str) -> PlayerUser | None:
        pw = _validate_password(new_password)
        salt_hex = secrets.token_hex(16)
        pw_hash = hash_password(pw, salt_hex)
        with self._lock, self._db:
            cur = self._db.execute(
                "UPDATE player_users SET password_hash = ?, password_salt = ? WHERE id = ?",
                (pw_hash, salt_hex, user_id),
            )
            if cur.rowcount == 0:
                return None
            self._db.execute("DELETE FROM player_sessions WHERE user_id = ?", (user_id,))
            row = self._db.execute(
                "SELECT id, username, display_name, is_admin_listener, created_at, disabled_at"
                " FROM player_users WHERE id = ?",
                (user_id,),
            ).fetchone()
        return _row_to_user(row) if row is not None else None

    def set_disabled(self, user_id: int, disabled: bool) -> PlayerUser | None:
        disabled_at = _now_iso() if disabled else None
        with self._lock, self._db:
            cur = self._db.execute(
                "UPDATE player_users SET disabled_at = ? WHERE id = ?",
                (disabled_at, user_id),
            )
            if cur.rowcount == 0:
                return None
            if disabled:
                self._db.execute("DELETE FROM player_sessions WHERE user_id = ?", (user_id,))
            row = self._db.execute(
                "SELECT id, username, display_name, is_admin_listener, created_at, disabled_at"
                " FROM player_users WHERE id = ?",
                (user_id,),
            ).fetchone()
        return _row_to_user(row) if row is not None else None

    # Sessions

    def create_session(self, user_id: int, ttl_seconds: int) -> str:
        raw_token = secrets.token_urlsafe(32)
        token_hash = _hash_token(raw_token)
        now = datetime.now(timezone.utc)
        now_iso = now.isoformat(timespec="seconds")
        expires_iso = (now + timedelta(seconds=max(1, int(ttl_seconds)))).isoformat(timespec="seconds")
        with self._lock, self._db:
            self._db.execute(
                "INSERT INTO player_sessions (token_hash, user_id, expires_at, last_seen)"
                " VALUES (?, ?, ?, ?)",
                (token_hash, user_id, expires_iso, now_iso),
            )
        return raw_token

    def verify_session(self, raw_token: str) -> PlayerUser | None:
        if not raw_token:
            return None
        token_hash = _hash_token(raw_token)
        now_iso = _now_iso()
        with self._lock, self._db:
            row = self._db.execute(
                "SELECT s.expires_at, u.id, u.username, u.display_name,"
                " u.is_admin_listener, u.created_at, u.disabled_at"
                " FROM player_sessions s"
                " JOIN player_users u ON u.id = s.user_id"
                " WHERE s.token_hash = ?",
                (token_hash,),
            ).fetchone()
            if row is None:
                return None
            if str(row["expires_at"]) <= now_iso or row["disabled_at"] is not None:
                self._db.execute("DELETE FROM player_sessions WHERE token_hash = ?", (token_hash,))
                return None
            self._db.execute(
                "UPDATE player_sessions SET last_seen = ? WHERE token_hash = ?",
                (now_iso, token_hash),
            )
            return _row_to_user(row)

    def delete_session(self, raw_token: str) -> None:
        if not raw_token:
            return
        token_hash = _hash_token(raw_token)
        with self._lock, self._db:
            self._db.execute("DELETE FROM player_sessions WHERE token_hash = ?", (token_hash,))

    def revoke_user_sessions(self, user_id: int) -> None:
        with self._lock, self._db:
            self._db.execute("DELETE FROM player_sessions WHERE user_id = ?", (user_id,))

    # Playlists (always scoped by user_id)

    def list_playlists(self, user_id: int) -> list[Playlist]:
        with self._lock:
            rows = self._db.execute(
                "SELECT id, user_id, name, created_at, updated_at"
                " FROM playlists WHERE user_id = ? ORDER BY updated_at DESC, id DESC",
                (user_id,),
            ).fetchall()
        return [_row_to_playlist(r) for r in rows]

    def get_playlist(self, user_id: int, playlist_id: int) -> Playlist | None:
        with self._lock:
            row = self._db.execute(
                "SELECT id, user_id, name, created_at, updated_at"
                " FROM playlists WHERE id = ? AND user_id = ?",
                (playlist_id, user_id),
            ).fetchone()
        return _row_to_playlist(row) if row is not None else None

    def create_playlist(self, user_id: int, name: str) -> Playlist:
        clean = (name or "").strip()
        if not clean:
            raise ValueError("Playlist name must not be empty")
        now = _now_iso()
        with self._lock, self._db:
            cur = self._db.execute(
                "INSERT INTO playlists (user_id, name, created_at, updated_at) VALUES (?, ?, ?, ?)",
                (user_id, clean, now, now),
            )
            pid = int(cur.lastrowid)
        return Playlist(id=pid, user_id=user_id, name=clean, created_at=now, updated_at=now)

    def rename_playlist(self, user_id: int, playlist_id: int, name: str) -> Playlist | None:
        clean = (name or "").strip()
        if not clean:
            raise ValueError("Playlist name must not be empty")
        now = _now_iso()
        with self._lock, self._db:
            cur = self._db.execute(
                "UPDATE playlists SET name = ?, updated_at = ? WHERE id = ? AND user_id = ?",
                (clean, now, playlist_id, user_id),
            )
            if cur.rowcount == 0:
                return None
            row = self._db.execute(
                "SELECT id, user_id, name, created_at, updated_at FROM playlists WHERE id = ?",
                (playlist_id,),
            ).fetchone()
        return _row_to_playlist(row) if row is not None else None

    def delete_playlist(self, user_id: int, playlist_id: int) -> bool:
        with self._lock, self._db:
            cur = self._db.execute(
                "DELETE FROM playlists WHERE id = ? AND user_id = ?",
                (playlist_id, user_id),
            )
            return cur.rowcount > 0

    def list_playlist_items(self, user_id: int, playlist_id: int) -> list[PlaylistItem] | None:
        with self._lock:
            owned = self._db.execute(
                "SELECT 1 FROM playlists WHERE id = ? AND user_id = ?",
                (playlist_id, user_id),
            ).fetchone()
            if owned is None:
                return None
            rows = self._db.execute(
                "SELECT playlist_id, position, track_uuid FROM playlist_items"
                " WHERE playlist_id = ? ORDER BY position ASC",
                (playlist_id,),
            ).fetchall()
        return [
            PlaylistItem(
                playlist_id=int(r["playlist_id"]),
                position=int(r["position"]),
                track_uuid=str(r["track_uuid"]),
            )
            for r in rows
        ]

    def add_playlist_items(
        self,
        user_id: int,
        playlist_id: int,
        track_uuids: list[str],
    ) -> list[PlaylistItem] | None:
        clean_uuids = [u.strip() for u in track_uuids if u and u.strip()]
        if not clean_uuids:
            raise ValueError("At least one track_uuid is required")
        now = _now_iso()
        with self._lock, self._db:
            owned = self._db.execute(
                "SELECT 1 FROM playlists WHERE id = ? AND user_id = ?",
                (playlist_id, user_id),
            ).fetchone()
            if owned is None:
                return None
            next_pos = int(
                self._db.execute(
                    "SELECT COALESCE(MAX(position) + 1, 0) FROM playlist_items WHERE playlist_id = ?",
                    (playlist_id,),
                ).fetchone()[0]
            )
            added: list[PlaylistItem] = []
            for offset, uuid_str in enumerate(clean_uuids):
                pos = next_pos + offset
                self._db.execute(
                    "INSERT INTO playlist_items (playlist_id, position, track_uuid) VALUES (?, ?, ?)",
                    (playlist_id, pos, uuid_str),
                )
                added.append(PlaylistItem(playlist_id=playlist_id, position=pos, track_uuid=uuid_str))
            self._db.execute("UPDATE playlists SET updated_at = ? WHERE id = ?", (now, playlist_id))
        return added

    def remove_playlist_item(
        self,
        user_id: int,
        playlist_id: int,
        position: int,
    ) -> bool | None:
        """Delete item at ``position`` and compact remaining positions atomically.

        Returns ``None`` if playlist does not exist/belong to user, ``False`` if
        position is absent, or ``True`` when removed.
        """
        now = _now_iso()
        with self._lock, self._db:
            owned = self._db.execute(
                "SELECT 1 FROM playlists WHERE id = ? AND user_id = ?",
                (playlist_id, user_id),
            ).fetchone()
            if owned is None:
                return None
            rows = self._db.execute(
                "SELECT position, track_uuid FROM playlist_items"
                " WHERE playlist_id = ? ORDER BY position ASC",
                (playlist_id,),
            ).fetchall()
            kept = [str(r["track_uuid"]) for r in rows if int(r["position"]) != position]
            if len(kept) == len(rows):
                return False
            self._db.execute("DELETE FROM playlist_items WHERE playlist_id = ?", (playlist_id,))
            self._db.executemany(
                "INSERT INTO playlist_items (playlist_id, position, track_uuid) VALUES (?, ?, ?)",
                [(playlist_id, idx, u) for idx, u in enumerate(kept)],
            )
            self._db.execute("UPDATE playlists SET updated_at = ? WHERE id = ?", (now, playlist_id))
        return True

    def reorder_playlist_items(
        self,
        user_id: int,
        playlist_id: int,
        order: list[int],
    ) -> list[PlaylistItem] | None:
        """Atomically reorder playlist items using a permutation of ``0..N-1``."""
        now = _now_iso()
        with self._lock, self._db:
            owned = self._db.execute(
                "SELECT 1 FROM playlists WHERE id = ? AND user_id = ?",
                (playlist_id, user_id),
            ).fetchone()
            if owned is None:
                return None
            rows = self._db.execute(
                "SELECT position, track_uuid FROM playlist_items"
                " WHERE playlist_id = ? ORDER BY position ASC",
                (playlist_id,),
            ).fetchall()
            by_pos = {int(r["position"]): str(r["track_uuid"]) for r in rows}
            expected = set(range(len(rows)))
            if len(order) != len(rows) or set(order) != expected or set(by_pos.keys()) != expected:
                raise ValueError(f"order must be a permutation of 0..{max(0, len(rows) - 1)}")
            reordered = [by_pos[pos] for pos in order]
            self._db.execute("DELETE FROM playlist_items WHERE playlist_id = ?", (playlist_id,))
            self._db.executemany(
                "INSERT INTO playlist_items (playlist_id, position, track_uuid) VALUES (?, ?, ?)",
                [(playlist_id, idx, u) for idx, u in enumerate(reordered)],
            )
            self._db.execute("UPDATE playlists SET updated_at = ? WHERE id = ?", (now, playlist_id))
        return [
            PlaylistItem(playlist_id=playlist_id, position=idx, track_uuid=u)
            for idx, u in enumerate(reordered)
        ]

    # Stars (scoped by user_id)

    def list_stars(self, user_id: int) -> list[tuple[str, str]]:
        with self._lock:
            rows = self._db.execute(
                "SELECT track_uuid, starred_at FROM stars"
                " WHERE user_id = ? ORDER BY starred_at DESC, track_uuid ASC",
                (user_id,),
            ).fetchall()
        return [(str(r["track_uuid"]), str(r["starred_at"])) for r in rows]

    def starred_uuids(self, user_id: int) -> set[str]:
        with self._lock:
            rows = self._db.execute(
                "SELECT track_uuid FROM stars WHERE user_id = ?",
                (user_id,),
            ).fetchall()
        return {str(r["track_uuid"]) for r in rows}

    def set_star(self, user_id: int, track_uuid: str, starred: bool) -> bool:
        with self._lock, self._db:
            if starred:
                self._db.execute(
                    "INSERT INTO stars (user_id, track_uuid, starred_at) VALUES (?, ?, ?)"
                    " ON CONFLICT(user_id, track_uuid) DO UPDATE SET starred_at = excluded.starred_at",
                    (user_id, track_uuid, _now_iso()),
                )
                return True
            self._db.execute(
                "DELETE FROM stars WHERE user_id = ? AND track_uuid = ?",
                (user_id, track_uuid),
            )
            return False

    def toggle_star(self, user_id: int, track_uuid: str) -> bool:
        with self._lock, self._db:
            exists = self._db.execute(
                "SELECT 1 FROM stars WHERE user_id = ? AND track_uuid = ?",
                (user_id, track_uuid),
            ).fetchone()
            if exists is not None:
                self._db.execute(
                    "DELETE FROM stars WHERE user_id = ? AND track_uuid = ?",
                    (user_id, track_uuid),
                )
                return False
            self._db.execute(
                "INSERT INTO stars (user_id, track_uuid, starred_at) VALUES (?, ?, ?)",
                (user_id, track_uuid, _now_iso()),
            )
            return True

    # Play history (scoped by user_id)

    def record_play(
        self,
        user_id: int,
        track_uuid: str,
        *,
        seconds_played: int,
        completed: bool,
        played_at: str | None = None,
        dedup_window_seconds: int = 30,
        client_play_id: str | None = None,
    ) -> tuple[PlayHistoryEntry, bool]:
        if seconds_played < 0 or seconds_played > 86400:
            raise ValueError("seconds_played must be between 0 and 86400")
        clean_play_id = client_play_id.strip() if isinstance(client_play_id, str) and client_play_id.strip() else None
        ts_str = played_at or _now_iso()
        ts_dt = _parse_iso(ts_str) or datetime.now(timezone.utc)
        ts_iso = ts_dt.isoformat(timespec="seconds")
        with self._lock, self._db:
            if clean_play_id is not None:
                existing = self._db.execute(
                    "SELECT id, user_id, track_uuid, played_at, seconds_played, completed, client_play_id"
                    " FROM play_history WHERE user_id = ? AND client_play_id = ?",
                    (user_id, clean_play_id),
                ).fetchone()
                if existing is not None:
                    if str(existing["track_uuid"]) != track_uuid:
                        raise ClientPlayIdConflictError(
                            "client_play_id already belongs to another track"
                        )
                    merged_seconds = max(int(existing["seconds_played"]), int(seconds_played))
                    merged_completed = bool(existing["completed"]) or bool(completed)
                    self._db.execute(
                        "UPDATE play_history SET seconds_played = ?, completed = ? WHERE id = ?",
                        (merged_seconds, 1 if merged_completed else 0, int(existing["id"])),
                    )
                    return (
                        PlayHistoryEntry(
                            id=int(existing["id"]),
                            user_id=user_id,
                            track_uuid=track_uuid,
                            played_at=str(existing["played_at"]),
                            seconds_played=merged_seconds,
                            completed=merged_completed,
                            client_play_id=clean_play_id,
                        ),
                        True,
                    )
                cur = self._db.execute(
                    "INSERT INTO play_history"
                    " (user_id, track_uuid, played_at, seconds_played, completed, client_play_id)"
                    " VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        user_id,
                        track_uuid,
                        ts_iso,
                        int(seconds_played),
                        1 if completed else 0,
                        clean_play_id,
                    ),
                )
                return (
                    PlayHistoryEntry(
                        id=int(cur.lastrowid),
                        user_id=user_id,
                        track_uuid=track_uuid,
                        played_at=ts_iso,
                        seconds_played=int(seconds_played),
                        completed=bool(completed),
                        client_play_id=clean_play_id,
                    ),
                    False,
                )

            latest = self._db.execute(
                "SELECT id, user_id, track_uuid, played_at, seconds_played, completed, client_play_id"
                " FROM play_history WHERE user_id = ? AND track_uuid = ?"
                " ORDER BY played_at DESC, id DESC LIMIT 1",
                (user_id, track_uuid),
            ).fetchone()
            if latest is not None and dedup_window_seconds > 0:
                prev_dt = _parse_iso(str(latest["played_at"]))
                if prev_dt is not None and abs((ts_dt - prev_dt).total_seconds()) <= dedup_window_seconds:
                    merged_seconds = max(int(latest["seconds_played"]), int(seconds_played))
                    merged_completed = bool(latest["completed"]) or bool(completed)
                    self._db.execute(
                        "UPDATE play_history SET seconds_played = ?, completed = ? WHERE id = ?",
                        (merged_seconds, 1 if merged_completed else 0, int(latest["id"])),
                    )
                    raw_cid = latest["client_play_id"]
                    return (
                        PlayHistoryEntry(
                            id=int(latest["id"]),
                            user_id=user_id,
                            track_uuid=track_uuid,
                            played_at=str(latest["played_at"]),
                            seconds_played=merged_seconds,
                            completed=merged_completed,
                            client_play_id=str(raw_cid) if raw_cid is not None else None,
                        ),
                        True,
                    )
            cur = self._db.execute(
                "INSERT INTO play_history (user_id, track_uuid, played_at, seconds_played, completed, client_play_id)"
                " VALUES (?, ?, ?, ?, ?, NULL)",
                (user_id, track_uuid, ts_iso, int(seconds_played), 1 if completed else 0),
            )
            entry_id = int(cur.lastrowid)
        return (
            PlayHistoryEntry(
                id=entry_id,
                user_id=user_id,
                track_uuid=track_uuid,
                played_at=ts_iso,
                seconds_played=int(seconds_played),
                completed=bool(completed),
                client_play_id=None,
            ),
            False,
        )

    def list_history(
        self,
        user_id: int,
        *,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[PlayHistoryEntry], int]:
        safe_limit = max(1, min(int(limit), 200))
        safe_offset = max(0, int(offset))
        with self._lock:
            total = int(
                self._db.execute(
                    "SELECT COUNT(*) FROM play_history WHERE user_id = ?",
                    (user_id,),
                ).fetchone()[0]
            )
            rows = self._db.execute(
                "SELECT id, user_id, track_uuid, played_at, seconds_played, completed, client_play_id"
                " FROM play_history WHERE user_id = ?"
                " ORDER BY played_at DESC, id DESC LIMIT ? OFFSET ?",
                (user_id, safe_limit, safe_offset),
            ).fetchall()
        return [_row_to_history(r) for r in rows], total

    def recently_played_uuids(self, user_id: int, *, limit: int = 20) -> list[str]:
        safe_limit = max(1, min(int(limit), 100))
        with self._lock:
            rows = self._db.execute(
                "SELECT track_uuid, MAX(played_at) AS last_played, MAX(id) AS last_id"
                " FROM play_history WHERE user_id = ?"
                " GROUP BY track_uuid ORDER BY last_played DESC, last_id DESC LIMIT ?",
                (user_id, safe_limit * 2),
            ).fetchall()
        return [str(r["track_uuid"]) for r in rows]

    def top_tracks(self, user_id: int, *, limit: int = 20) -> list[tuple[str, int, int]]:
        safe_limit = max(1, min(int(limit), 100))
        with self._lock:
            rows = self._db.execute(
                "SELECT track_uuid, COUNT(*) AS plays, COALESCE(SUM(seconds_played), 0) AS total_sec"
                " FROM play_history WHERE user_id = ?"
                " GROUP BY track_uuid ORDER BY plays DESC, total_sec DESC LIMIT ?",
                (user_id, safe_limit * 2),
            ).fetchall()
        return [(str(r["track_uuid"]), int(r["plays"]), int(r["total_sec"])) for r in rows]
