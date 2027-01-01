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
