"""Tests for Kéo Player backend: player.db, listener auth, catalog, play-state, and isolation."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from keo import main
from keo.config import DownloadConfig, SpotdlSettings
from keo.cookies import CookieGate
from keo.core.auth import PLAYER_COOKIE_NAME
from keo.core.catalog_grouping import album_id_for_key, artist_id_for_key
from keo.core.catalog_reader import CatalogReader
from keo.jobs import Worker
from keo.library import Library
from keo.player.app import create_player_app
from keo.player.services import PlayerServices
from keo.player.store import PLAYER_SCHEMA_VERSION, PlayerStore, UsernameExistsError
from keo.web import ManagerServices, create_app
from tests.fakes import FakeCatalog


def _seed_library(tmp_path: Path):
    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    data = tmp_path / "data"
    data.mkdir(parents=True, exist_ok=True)

    f1 = music / "Artist One" / "Album A" / "01 - Track One.m4a"
    f1.parent.mkdir(parents=True, exist_ok=True)
    f1.write_bytes(b"0123456789abcdef")
    f1.with_suffix(".lrc").write_text("[00:01.00]Hello synced world\n", encoding="utf-8")

    f2 = music / "Artist One" / "Album A" / "02 - Track Two.m4a"
    f2.write_bytes(b"fedcba9876543210")

    f3 = music / "Artist Two" / "Album B" / "01 - Plain Lyrics.m4a"
    f3.parent.mkdir(parents=True, exist_ok=True)
    f3.write_bytes(b"abcdefghijklmnop")
    f3.with_suffix(".lrc").write_text("Just plain words\nno timestamps\n", encoding="utf-8")

    lib = Library(data / "keo.db", music_dir=music)
    s1 = lib.upsert_scanned_song("Artist One", "Track One", str(f1), album="Album A")
    lib.set_audio_cache(
        s1.id,
        audio_path=str(f1),
        mtime=100.0,
        size=16,
        card="AAC · 256 kbps",
        details=(("Duration", "3:05"),),
        has_cover=True,
        album="Album A",
        album_artist="Artist One",
        track_number=1,
        disc_number=1,
    )
    s2 = lib.upsert_scanned_song("Artist One", "Track Two", str(f2), album="Album A")
    lib.set_audio_cache(
        s2.id,
        audio_path=str(f2),
        mtime=101.0,
        size=16,
        card="AAC · 256 kbps",
        details=(("Duration", "2:30"),),
        has_cover=False,
        album="Album A",
        album_artist="Artist One",
        track_number=2,
        disc_number=1,
    )
    s3 = lib.upsert_scanned_song("Artist Two", "Plain Lyrics", str(f3), album="Album B")
    lib.set_audio_cache(
        s3.id,
        audio_path=str(f3),
        mtime=102.0,
        size=16,
        card="AAC · 256 kbps",
        details=(("Duration", "4:00"),),
        has_cover=False,
        album="Album B",
        album_artist="Artist Two",
        track_number=1,
        disc_number=1,
    )
    bookmarked = lib.add_to_library("Artist One", "Only Bookmarked", album="Album A", album_type="album")
    admin = lib.ensure_auth_user("admin-pw", default_api_key="admin-api-key")
    return music, data, lib, admin, (s1, s2, s3, bookmarked)


def _make_all_app(tmp_path: Path):
    music, data, lib, admin, songs = _seed_library(tmp_path)
    store = PlayerStore(data / "player.db")
    spotdl = DownloadConfig(SpotdlSettings())
    catalog = FakeCatalog()
    cookies = CookieGate()
    worker = Worker(lib, spotdl, music, cookies=cookies, catalog=catalog)
    services = ManagerServices(
        token="admin-pw",
        catalog=catalog,
        library=lib,
        worker=worker,
        spotdl=spotdl,
        cookies=cookies,
        data_dir=data,
        music_dir=music,
        mode="all",
        player_store=store,
    )
    app = create_app(services, serve_ui=False)
    return app, lib, store, admin, songs, music, data


def test_player_db_migration_idempotent_and_wal(tmp_path):
    db_path = tmp_path / "data" / "player.db"
    s1 = PlayerStore(db_path)
    assert s1.schema_version() == PLAYER_SCHEMA_VERSION
    mode = s1._db.execute("PRAGMA journal_mode").fetchone()[0]
    assert str(mode).lower() == "wal"
    tables = {
        r[0]
        for r in s1._db.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        ).fetchall()
    }
    assert {
        "player_users",
        "player_sessions",
        "playlists",
        "playlist_items",
        "stars",
        "play_history",
    } <= tables
    u = s1.create_user("alice", "pw-1", display_name="Alice", is_admin_listener=True)
    s1.close()

    # Re-opening runs migration idempotently and preserves rows
    s2 = PlayerStore(db_path)
    try:
        assert s2.schema_version() == PLAYER_SCHEMA_VERSION
        assert s2.get_user(u.id) is not None
        with pytest.raises(UsernameExistsError):
            s2.create_user("alice", "pw-2")
    finally:
        s2.close()


def test_admin_bootstrap_listener_auth_rate_limit_and_csrf(tmp_path):
    app, lib, store, admin, _songs, _music, _data = _make_all_app(tmp_path)
    admin_headers = {"X-Api-Key": admin.api_key}
    try:
        with TestClient(app) as client:
            # Unauthenticated cannot access player API or admin bootstrap
            assert client.get("/api/player/auth/me").status_code == 401
            assert client.get("/api/player/home").status_code == 401
            assert client.post("/api/admin/listeners", json={"username": "u", "password": "p"}).status_code == 401

            # First listener defaults to is_admin_listener=True
            r1 = client.post(
                "/api/admin/listeners",
                headers=admin_headers,
                json={"username": "tam", "password": "pw-initial", "display_name": "Tâm"},
            )
            assert r1.status_code == 201
            u1 = r1.json()["user"]
            assert u1["is_admin_listener"] is True

            # Duplicate username rejected
            dup = client.post(
                "/api/admin/listeners",
                headers=admin_headers,
                json={"username": "tam", "password": "other"},
            )
            assert dup.status_code == 409

            # Second listener defaults to is_admin_listener=False
            r2 = client.post(
                "/api/admin/listeners",
                headers=admin_headers,
                json={"username": "guest", "password": "guest-pw"},
            )
            assert r2.status_code == 201
            u2 = r2.json()["user"]
            assert u2["is_admin_listener"] is False

            # Wrong password fails
            assert (
                client.post(
                    "/api/player/auth/login",
                    json={"username": "tam", "password": "wrong"},
                ).status_code
                == 401
            )

            # Correct login sets distinct player cookie and grants /me
            ok_login = client.post(
                "/api/player/auth/login",
                json={"username": "tam", "password": "pw-initial"},
            )
            assert ok_login.status_code == 200
            assert PLAYER_COOKIE_NAME in ok_login.cookies
            assert "keo_session" not in ok_login.cookies
            assert client.get("/api/player/auth/me").json()["user"]["username"] == "tam"

            # CSRF Origin mismatch blocked on cookie mutation
            csrf = client.post(
                "/api/player/playlists",
                headers={"Origin": "https://evil.example"},
                json={"name": "Blocked"},
            )
            assert csrf.status_code == 403

            # Expired session rejected and deleted
            raw_tok = store.create_session(u1["id"], 10)
            past = (datetime.now(timezone.utc) - timedelta(minutes=5)).isoformat(timespec="seconds")
            store._db.execute("UPDATE player_sessions SET expires_at = ? WHERE user_id = ?", (past, u1["id"]))
            store._db.commit()
            assert store.verify_session(raw_tok) is None
            assert client.get("/api/player/auth/me").status_code == 401

            # Re-login, change password revokes old cookie and issues a fresh valid one
            client.post("/api/player/auth/login", json={"username": "tam", "password": "pw-initial"})
            old_cookie = client.cookies.get(PLAYER_COOKIE_NAME)
            ch = client.post(
                "/api/player/auth/password",
                json={
                    "current_password": "pw-initial",
                    "new_password": "pw-new",
                    "new_password_confirmation": "pw-new",
                },
            )
            assert ch.status_code == 200
            assert store.verify_session(old_cookie or "") is None
            assert client.get("/api/player/auth/me").status_code == 200

            # Admin reset password revokes active session
            assert (
                client.post(
                    f"/api/admin/listeners/{u1['id']}/reset-password",
                    headers=admin_headers,
                    json={"password": "pw-reset"},
                ).status_code
                == 200
            )
            assert client.get("/api/player/auth/me").status_code == 401

            # Admin disable revokes session and blocks login
            client.post("/api/player/auth/login", json={"username": "guest", "password": "guest-pw"})
            assert client.get("/api/player/auth/me").status_code == 200
            assert (
                client.post(
                    f"/api/admin/listeners/{u2['id']}/disable",
                    headers=admin_headers,
                    json={"disabled": True},
                ).status_code
                == 200
            )
            assert client.get("/api/player/auth/me").status_code == 401
            assert (
                client.post(
                    "/api/player/auth/login",
                    json={"username": "guest", "password": "guest-pw"},
                ).status_code
                == 401
            )

            # Logout revokes session
            client.post("/api/player/auth/login", json={"username": "tam", "password": "pw-reset"})
            assert client.post("/api/player/auth/logout").status_code == 200
            assert client.get("/api/player/auth/me").status_code == 401

            # Rate limiting after 10 failures
            for _ in range(10):
                r = client.post(
                    "/api/player/auth/login",
                    json={"username": "victim", "password": "bad"},
                )
                assert r.status_code == 401
            assert (
                client.post(
                    "/api/player/auth/login",
                    json={"username": "victim", "password": "bad"},
                ).status_code
                == 429
            )
    finally:
        store.close()


def test_role_separation_and_stream_auth_all_and_player_modes(tmp_path, monkeypatch):
    app, lib, store, admin, (s1, _s2, _s3, _bm), music, data = _make_all_app(tmp_path)
    monkeypatch.setattr("keo.player.routes_media.cover_bytes", lambda _p: (b"\x89PNG\r\n\x1a\n", "image/png"))
    try:
        with TestClient(app) as client:
            client.post(
                "/api/admin/listeners",
                headers={"X-Api-Key": admin.api_key},
                json={"username": "listener1", "password": "pw1"},
            )
            assert (
                client.post(
                    "/api/player/auth/login",
                    json={"username": "listener1", "password": "pw1"},
                ).status_code
                == 200
            )
            # Listener cannot hit manager or admin endpoints in all mode
            for path in (
                "/api/jobs",
                "/api/settings",
                "/api/review",
                "/api/search?q=test",
                "/api/library/organize/preview",
                "/api/library/trash",
                "/api/admin/listeners",
            ):
                assert client.get(path).status_code == 401, path

            # Stream works with listener session (206 Range)
            ranged = client.get(
                f"/api/player/tracks/{s1.track_uuid}/stream",
                headers={"Range": "bytes=0-3"},
            )
            assert ranged.status_code == 206
            assert ranged.content == b"0123"

            # Unauthenticated stream returns 401
            anon = TestClient(app)
            assert anon.get(f"/api/player/tracks/{s1.track_uuid}/stream").status_code == 401
    finally:
        store.close()

    # Player mode: manager routes are 404, player routes & stream work
    reader = CatalogReader(data / "keo.db")
    pstore = PlayerStore(data / "player.db")
    pservices = PlayerServices(
        token="admin-pw",
        catalog_reader=reader,
        music_dir=music,
        cover_cache_dir=data / "player_covers",
        mode="player",
        player_store=pstore,
    )
    papp = create_player_app(pservices, serve_ui=False)
    with TestClient(papp) as pclient:
        assert pclient.get("/ping").status_code == 200
        for path in ("/api/jobs", "/api/settings", "/api/review", "/api/search", "/api/admin/listeners"):
            assert pclient.get(path).status_code == 404, path
        assert pclient.post("/api/player/auth/login", json={"username": "listener1", "password": "pw1"}).status_code == 200
        assert pclient.get("/api/player/tracks").status_code == 200
        r = pclient.get(f"/api/player/tracks/{s1.track_uuid}/stream", headers={"Range": "bytes=0-3"})
        assert r.status_code == 206
        assert r.content == b"0123"

    # Manager mode: all /api/player/* (including stream/cover) return 404, /api/admin/listeners works
    m_spotdl = DownloadConfig(SpotdlSettings())
    m_catalog = FakeCatalog()
    m_cookies = CookieGate()
    m_worker = Worker(lib, m_spotdl, music, cookies=m_cookies, catalog=m_catalog)
    m_services = ManagerServices(
        token="admin-pw",
        catalog=m_catalog,
        library=lib,
        worker=m_worker,
        spotdl=m_spotdl,
        cookies=m_cookies,
        data_dir=data,
        music_dir=music,
        mode="manager",
        player_store=PlayerStore(data / "player.db"),
    )
    mapp = create_app(m_services, serve_ui=False)
    try:
        with TestClient(mapp) as mclient:
            assert mclient.get("/api/admin/listeners", headers={"X-Api-Key": admin.api_key}).status_code == 200
            for path in (
                "/api/player/home",
                f"/api/player/tracks/{s1.track_uuid}/stream",
                f"/api/player/tracks/{s1.track_uuid}/cover",
            ):
                assert mclient.get(path, headers={"X-Api-Key": admin.api_key}).status_code == 404, path
    finally:
        m_services.player_store.close()


def test_user_isolation_playlist_reorder_stars_history_tombstone_and_alias(tmp_path):
    app, lib, store, admin, (s1, s2, s3, bm), _music, _data = _make_all_app(tmp_path)
    admin_headers = {"X-Api-Key": admin.api_key}
    try:
        with TestClient(app) as c_a, TestClient(app) as c_b:
            c_a.post("/api/admin/listeners", headers=admin_headers, json={"username": "alice", "password": "a"})
            c_a.post("/api/admin/listeners", headers=admin_headers, json={"username": "bob", "password": "b"})
            assert c_a.post("/api/player/auth/login", json={"username": "alice", "password": "a"}).status_code == 200
            assert c_b.post("/api/player/auth/login", json={"username": "bob", "password": "b"}).status_code == 200

            # Catalog excludes bookmarked tracks & exposes deterministic UUIDv5 IDs
            tracks = c_a.get("/api/player/tracks").json()["tracks"]
            uuids = {t["track_uuid"] for t in tracks}
            assert {s1.track_uuid, s2.track_uuid, s3.track_uuid} == uuids
            assert bm.track_uuid not in uuids
            t1 = next(t for t in tracks if t["track_uuid"] == s1.track_uuid)
            assert t1["duration"] == 185
            assert t1["album_id"] == album_id_for_key("artist one", "album a")
            assert t1["artist_id"] == artist_id_for_key("artist one")

            # Lyrics synced vs plain
            lyr_synced = c_a.get(f"/api/player/tracks/{s1.track_uuid}/lyrics").json()
            assert lyr_synced["synced"] is True
            assert lyr_synced["source"] == "lrc"
            lyr_plain = c_a.get(f"/api/player/tracks/{s3.track_uuid}/lyrics").json()
            assert lyr_plain["synced"] is False

            # Playlist CRUD + reorder
            pl_id = c_a.post("/api/player/playlists", json={"name": "Favs"}).json()["playlist"]["id"]
            add_r = c_a.post(
                f"/api/player/playlists/{pl_id}/items",
                json={"track_uuids": [s1.track_uuid, s2.track_uuid, s3.track_uuid]},
            )
            assert add_r.status_code == 201
            assert c_a.put(f"/api/player/playlists/{pl_id}/items/reorder", json={"order": [0, 0, 2]}).status_code == 400
            re_r = c_a.put(f"/api/player/playlists/{pl_id}/items/reorder", json={"order": [2, 0, 1]})
            assert re_r.status_code == 200
            assert [i["track_uuid"] for i in re_r.json()["items"]] == [
                s3.track_uuid,
                s1.track_uuid,
                s2.track_uuid,
            ]
            # Remove middle item compacts positions to 0, 1
            assert c_a.delete(f"/api/player/playlists/{pl_id}/items/1").status_code == 200
            items_after = c_a.get(f"/api/player/playlists/{pl_id}").json()["tracks"]
            assert [i["position"] for i in items_after] == [0, 1]
            assert [i["track_uuid"] for i in items_after] == [s3.track_uuid, s2.track_uuid]

            # Stars & history
            assert c_a.post(f"/api/player/stars/{s2.track_uuid}/toggle").json()["starred"] is True
            assert c_a.post("/api/player/history", json={"track_uuid": s2.track_uuid, "seconds_played": 0, "completed": False}).status_code == 400
            h1 = c_a.post("/api/player/history", json={"track_uuid": s2.track_uuid, "seconds_played": 60, "completed": False}).json()
            assert h1["deduplicated"] is False
            h2 = c_a.post("/api/player/history", json={"track_uuid": s2.track_uuid, "seconds_played": 120, "completed": True}).json()
            assert h2["deduplicated"] is True
            assert h2["entry"]["seconds_played"] == 120
            assert h2["entry"]["completed"] is True

            # Strict two-user isolation (Bob cannot read/modify Alice's playlist, stars, or history)
            assert c_b.get(f"/api/player/playlists/{pl_id}").status_code == 404
            assert c_b.patch(f"/api/player/playlists/{pl_id}", json={"name": "Hack"}).status_code == 404
            assert c_b.delete(f"/api/player/playlists/{pl_id}").status_code == 404
            assert c_b.post(f"/api/player/playlists/{pl_id}/items", json={"track_uuid": s1.track_uuid}).status_code == 404
            assert c_b.delete(f"/api/player/playlists/{pl_id}/items/0").status_code == 404
            assert c_b.put(f"/api/player/playlists/{pl_id}/items/reorder", json={"order": [1, 0]}).status_code == 404
            assert c_b.get("/api/player/stars").json()["tracks"] == []
            assert c_b.get("/api/player/history").json()["items"] == []

            # Add s1 back so we can test alias + tombstone
            c_a.post(f"/api/player/playlists/{pl_id}/items", json={"track_uuid": s1.track_uuid})
            c_a.post(f"/api/player/stars/{s1.track_uuid}/toggle")

            # Alias old_uuid -> s1.track_uuid resolves everywhere
            old_uuid = "11111111-1111-4111-8111-111111111111"
            with lib._lock, lib._db:
                lib._db.execute(
                    "INSERT INTO track_aliases (old_track_uuid, canonical_track_uuid, reason, created_at)"
                    " VALUES (?, ?, 'test_merge', '2026-12-31T00:00:00+00:00')",
                    (old_uuid, s1.track_uuid),
                )
            det = c_a.get(f"/api/player/tracks/{old_uuid}").json()["track"]
            assert det["track_uuid"] == s1.track_uuid
            assert c_a.get(f"/api/player/tracks/{old_uuid}/stream", headers={"Range": "bytes=0-3"}).status_code == 206
            assert c_a.get(f"/api/player/tracks/{old_uuid}/lyrics").json()["track_uuid"] == s1.track_uuid

            # Tombstone s2: hidden from catalog, search, home, playlist, stars, recent — kept in player.db & history
            lib.forget_song(s2.id)
            assert s2.track_uuid not in {t["track_uuid"] for t in c_a.get("/api/player/tracks").json()["tracks"]}
            assert s2.track_uuid not in {t["track_uuid"] for t in c_a.get("/api/player/search?q=Track").json()["tracks"]}
            assert s2.track_uuid not in {t["track_uuid"] for t in c_a.get("/api/player/home").json()["recently_played"]}
            assert s2.track_uuid not in {t["track_uuid"] for t in c_a.get(f"/api/player/playlists/{pl_id}").json()["tracks"]}
            assert s2.track_uuid not in {t["track_uuid"] for t in c_a.get("/api/player/stars").json()["tracks"]}
            hist = c_a.get("/api/player/history").json()["items"]
            assert any(h["track_uuid"] == s2.track_uuid and h["available"] is False and h["track"] is None for h in hist)
            pl_rows = store.list_playlist_items(1, pl_id) or []
            assert any(i.track_uuid == s2.track_uuid for i in pl_rows)
    finally:
        store.close()


def test_player_db_v1_to_v2_migration_and_client_play_id_upsert(tmp_path):
    # Create a v1 player.db (no client_play_id column) with 2 existing history rows
    db_path = tmp_path / "player_v1.db"
    conn = sqlite3.connect(str(db_path))
    conn.executescript(
        """
        CREATE TABLE player_users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            display_name TEXT NOT NULL DEFAULT '',
            password_hash TEXT NOT NULL,
            password_salt TEXT NOT NULL,
            is_admin_listener INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            disabled_at TEXT
        );
        CREATE TABLE player_sessions (
            token_hash TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES player_users(id) ON DELETE CASCADE,
            expires_at TEXT NOT NULL,
            last_seen TEXT NOT NULL
        );
        CREATE TABLE playlists (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES player_users(id) ON DELETE CASCADE,
            name TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE TABLE playlist_items (
            playlist_id INTEGER NOT NULL REFERENCES playlists(id) ON DELETE CASCADE,
            position INTEGER NOT NULL,
            track_uuid TEXT NOT NULL,
            PRIMARY KEY (playlist_id, position)
        );
        CREATE TABLE stars (
            user_id INTEGER NOT NULL REFERENCES player_users(id) ON DELETE CASCADE,
            track_uuid TEXT NOT NULL,
            starred_at TEXT NOT NULL,
            PRIMARY KEY (user_id, track_uuid)
        );
        CREATE TABLE play_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL REFERENCES player_users(id) ON DELETE CASCADE,
            track_uuid TEXT NOT NULL,
            played_at TEXT NOT NULL,
            seconds_played INTEGER NOT NULL DEFAULT 0,
            completed INTEGER NOT NULL DEFAULT 0
        );
        INSERT INTO player_users (username, display_name, password_hash, password_salt, is_admin_listener, created_at)
        VALUES ('alice', 'Alice', 'h', 's', 1, '2027-01-01T00:00:00+00:00');
        INSERT INTO play_history (user_id, track_uuid, played_at, seconds_played, completed)
        VALUES (1, 't-old', '2027-01-01T14:26:43+00:00', 30, 0),
               (1, 't-old', '2027-01-01T14:27:18+00:00', 64, 0);
        PRAGMA user_version = 1;
        """
    )
    conn.commit()
    conn.close()

    # Migrate v1 -> v2 and verify idempotency on second open
    s1 = PlayerStore(db_path)
    assert s1.schema_version() == 2
    rows, total = s1.list_history(1)
    assert total == 2
    assert all(r.client_play_id is None for r in rows)
    s1.close()

    s2 = PlayerStore(db_path)
    try:
        assert s2.schema_version() == 2
        _, total2 = s2.list_history(1)
        assert total2 == 2
        bob = s2.create_user("bob", "pw-b")

        # Continuous play: 30s -> 64s -> ended completed with same client_play_id => 1 row (64s, completed=True)
        e1, d1 = s2.record_play(
            bob.id, "t1", seconds_played=30, completed=False,
            played_at="2027-01-01T15:00:00+00:00", client_play_id="play-1",
        )
        e2, d2 = s2.record_play(
            bob.id, "t1", seconds_played=64, completed=False,
            played_at="2027-01-01T15:00:35+00:00", client_play_id="play-1",
        )
        e3, d3 = s2.record_play(
            bob.id, "t1", seconds_played=50, completed=True,
            played_at="2027-01-01T15:01:30+00:00", client_play_id="play-1",
        )
        assert (d1, d2, d3) == (False, True, True)
        assert e1.id == e2.id == e3.id
        assert e3.played_at == "2027-01-01T15:00:00+00:00"
        assert e3.seconds_played == 64
        assert e3.completed is True
        assert s2.top_tracks(bob.id) == [("t1", 1, 64)]

        # Replay same track with a different client_play_id => 2 rows
        _, d_replay = s2.record_play(
            bob.id, "t1", seconds_played=45, completed=False,
            played_at="2027-01-01T15:01:40+00:00", client_play_id="play-2",
        )
        assert d_replay is False
        assert s2.list_history(bob.id)[1] == 2

        # Two users / two devices same track same timestamp => separate rows
        _, d_dev2 = s2.record_play(
            bob.id, "t1", seconds_played=20, completed=False,
            played_at="2027-01-01T15:01:40+00:00", client_play_id="device-b-play",
        )
        _, d_other_user = s2.record_play(
            1, "t1", seconds_played=20, completed=False,
            played_at="2027-01-01T15:01:40+00:00", client_play_id="play-1",
        )
        assert d_dev2 is False
        assert d_other_user is False

        # Reusing same (user_id, client_play_id) for another track raises conflict
        from keo.player.store import ClientPlayIdConflictError

        with pytest.raises(ClientPlayIdConflictError):
            s2.record_play(bob.id, "t-other", seconds_played=10, completed=False, client_play_id="play-1")

        # Fallback without client_play_id keeps 30s dedup window
        _, df1 = s2.record_play(1, "t-legacy", seconds_played=15, completed=False, played_at="2027-01-01T16:00:00+00:00")
        _, df2 = s2.record_play(1, "t-legacy", seconds_played=28, completed=True, played_at="2027-01-01T16:00:20+00:00")
        assert (df1, df2) == (False, True)
    finally:
        s2.close()


def test_history_api_client_play_id_validation_and_conflict(tmp_path):
    app, _lib, store, admin, (s1, s2, _s3, _bm), _music, _data = _make_all_app(tmp_path)
    try:
        with TestClient(app) as client:
            client.post(
                "/api/admin/listeners",
                headers={"X-Api-Key": admin.api_key},
                json={"username": "listener1", "password": "pw1"},
            )
            assert client.post("/api/player/auth/login", json={"username": "listener1", "password": "pw1"}).status_code == 200

            # Validation rejects >64 chars, empty string, and unsafe chars with 422
            for bad in ("", "a" * 65, "has space", "../bad", "bad/slash"):
                r = client.post(
                    "/api/player/history",
                    json={"track_uuid": s1.track_uuid, "seconds_played": 10, "completed": False, "client_play_id": bad},
                )
                assert r.status_code == 422, bad

            # Valid upsert + conflict on different track_uuid -> 409
            ok1 = client.post(
                "/api/player/history",
                json={"track_uuid": s1.track_uuid, "seconds_played": 30, "completed": False, "client_play_id": "sess_01"},
            )
            assert ok1.status_code == 200
            assert ok1.json()["entry"]["client_play_id"] == "sess_01"
            ok2 = client.post(
                "/api/player/history",
                json={"track_uuid": s1.track_uuid, "seconds_played": 64, "completed": True, "client_play_id": "sess_01"},
            )
            assert ok2.status_code == 200
            assert ok2.json()["deduplicated"] is True
            assert ok2.json()["entry"]["seconds_played"] == 64
            assert ok2.json()["entry"]["completed"] is True

            conflict = client.post(
                "/api/player/history",
                json={"track_uuid": s2.track_uuid, "seconds_played": 10, "completed": False, "client_play_id": "sess_01"},
            )
            assert conflict.status_code == 409
    finally:
        store.close()


def test_player_tracks_sort_order_and_filter(tmp_path):
    app, lib, store, admin, (s1, s2, s3, _bm), music, _data = _make_all_app(tmp_path)
    # Add a Vietnamese-titled track to test diacritic-folding filter on /api/player/tracks
    f4 = music / "SOOBIN" / "BẬT NÓ LÊN" / "01 - giá như.m4a"
    f4.parent.mkdir(parents=True, exist_ok=True)
    f4.write_bytes(b"0123456789abcdef")
    s4 = lib.upsert_scanned_song("SOOBIN", "giá như", str(f4), album="BẬT NÓ LÊN")
    lib.set_audio_cache(
        s4.id,
        audio_path=str(f4),
        mtime=103.0,
        size=16,
        card="AAC · 256 kbps",
        details=(("Duration", "3:20"),),
        has_cover=False,
        album="BẬT NÓ LÊN",
        album_artist="SOOBIN",
        track_number=1,
        disc_number=1,
    )
    try:
        with TestClient(app) as client:
            client.post(
                "/api/admin/listeners",
                headers={"X-Api-Key": admin.api_key},
                json={"username": "listener_sort", "password": "pw1"},
            )
            assert client.post(
                "/api/player/auth/login",
                json={"username": "listener_sort", "password": "pw1"},
            ).status_code == 200

            # Recent default (desc) vs asc (reversed)
            recent_desc = client.get("/api/player/tracks?sort=recent").json()
            recent_asc = client.get("/api/player/tracks?sort=recent&order=asc").json()
            assert recent_desc["total"] == 4
            assert [t["track_uuid"] for t in recent_asc["tracks"]] == list(
                reversed([t["track_uuid"] for t in recent_desc["tracks"]])
            )

            # Title default (asc) vs desc
            title_asc = client.get("/api/player/tracks?sort=title").json()["tracks"]
            title_desc = client.get("/api/player/tracks?sort=title&order=desc").json()["tracks"]
            assert [t["title"] for t in title_asc] == sorted(
                [t["title"] for t in title_asc], key=str.casefold
            )
            assert [t["track_uuid"] for t in title_desc] == list(
                reversed([t["track_uuid"] for t in title_asc])
            )

            # Artist default (asc) vs desc
            artist_asc = client.get("/api/player/tracks?sort=artist").json()["tracks"]
            artist_desc = client.get("/api/player/tracks?sort=artist&order=desc").json()["tracks"]
            assert [t["artist"] for t in artist_asc] == sorted(
                [t["artist"] for t in artist_asc], key=str.casefold
            )
            assert [t["track_uuid"] for t in artist_desc] == list(
                reversed([t["track_uuid"] for t in artist_asc])
            )

            # Filter by title, artist, album, and Vietnamese diacritic folding
            by_title = client.get("/api/player/tracks?q=Plain").json()
            assert by_title["total"] == 1
            assert by_title["tracks"][0]["track_uuid"] == s3.track_uuid

            by_album = client.get("/api/player/tracks?q=Album A").json()
            assert by_album["total"] == 2
            assert {t["track_uuid"] for t in by_album["tracks"]} == {s1.track_uuid, s2.track_uuid}

            by_folded = client.get("/api/player/tracks?q=gia nhu bat no len").json()
            assert by_folded["total"] == 1
            assert by_folded["tracks"][0]["track_uuid"] == s4.track_uuid

            # Pagination after filter
            paged = client.get("/api/player/tracks?sort=title&limit=2&offset=1").json()
            assert paged["total"] == 4
            assert len(paged["tracks"]) == 2
            assert [t["track_uuid"] for t in paged["tracks"]] == [
                t["track_uuid"] for t in title_asc[1:3]
            ]
    finally:
        store.close()


def test_player_catalog_pagination_over_200(tmp_path):
    music = tmp_path / "music"
    data = tmp_path / "data"
    music.mkdir(parents=True, exist_ok=True)
    data.mkdir(parents=True, exist_ok=True)
    lib = Library(data / "keo.db", music_dir=music)
    total_count = 215
    for i in range(1, total_count + 1):
        artist = f"Artist {i:03d}"
        album = f"Album {i:03d}"
        title = f"Track {i:03d}"
        fp = music / artist / album / f"01 - {title}.m4a"
        fp.parent.mkdir(parents=True, exist_ok=True)
        fp.write_bytes(b"0123")
        row = lib.upsert_scanned_song(artist, title, str(fp), album=album)
        lib.set_audio_cache(
            row.id,
            audio_path=str(fp),
            mtime=float(1000 + i),
            size=4,
            card="AAC",
            details=(("Duration", "2:00"),),
            has_cover=False,
            album=album,
            album_artist=artist,
            track_number=1,
            disc_number=1,
        )
    admin = lib.ensure_auth_user("admin-pw", default_api_key="admin-api-key")
    store = PlayerStore(data / "player.db")
    spotdl = DownloadConfig(SpotdlSettings())
    catalog = FakeCatalog()
    cookies = CookieGate()
    worker = Worker(lib, spotdl, music, cookies=cookies, catalog=catalog)
    services = ManagerServices(
        token="admin-pw",
        catalog=catalog,
        library=lib,
        worker=worker,
        spotdl=spotdl,
        cookies=cookies,
        data_dir=data,
        music_dir=music,
        mode="all",
        player_store=store,
    )
    app = create_app(services, serve_ui=False)
    try:
        with TestClient(app) as client:
            client.post(
                "/api/admin/listeners",
                headers={"X-Api-Key": admin.api_key},
                json={"username": "pager", "password": "pw"},
            )
            assert client.post(
                "/api/player/auth/login",
                json={"username": "pager", "password": "pw"},
            ).status_code == 200

            for endpoint, key in (
                ("/api/player/albums", "albums"),
                ("/api/player/artists", "artists"),
                ("/api/player/tracks", "tracks"),
            ):
                p1 = client.get(f"{endpoint}?limit=100&offset=0").json()
                p2 = client.get(f"{endpoint}?limit=100&offset=100").json()
                p3 = client.get(f"{endpoint}?limit=100&offset=200").json()
                assert p1["total"] == total_count
                assert (len(p1[key]), len(p2[key]), len(p3[key])) == (100, 100, 15)
                id_key = "album_id" if key == "albums" else "artist_id" if key == "artists" else "track_uuid"
                seen = [item[id_key] for item in (*p1[key], *p2[key], *p3[key])]
                assert len(seen) == len(set(seen)) == total_count
    finally:
        store.close()
