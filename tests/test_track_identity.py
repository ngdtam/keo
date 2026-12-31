"""Phase 2A tests: schema v26 track identity, tombstones, aliases, guard, and backup/restore."""

from __future__ import annotations

import sqlite3
import subprocess
import uuid
from pathlib import Path

from keo.core.catalog_reader import CatalogReader, derive_audio_rel_path, resolve_audio_path
from keo.jobs import Worker
from keo.library import LATEST_VERSION, Library
from keo.system import backup_catalog_db, restore_catalog_db


def _create_v25_db(db_path: Path) -> None:
    con = sqlite3.connect(db_path)
    con.executescript(
        """
        CREATE TABLE history_pulls (id INTEGER PRIMARY KEY, started_at TEXT NOT NULL, status TEXT NOT NULL, error TEXT);
        CREATE TABLE history_items (id INTEGER PRIMARY KEY, pull_id INTEGER NOT NULL, video_id TEXT NOT NULL, artist TEXT NOT NULL, title TEXT NOT NULL, played_label TEXT NOT NULL);
        CREATE TABLE songs (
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
            UNIQUE (artist_key, title_key, album_key)
        );
        CREATE VIRTUAL TABLE songs_fts USING fts5(artist, title, album, tokenize='unicode61 remove_diacritics 2');
        CREATE TABLE jobs (
            id INTEGER PRIMARY KEY, video_id TEXT NOT NULL, artist TEXT NOT NULL, title TEXT NOT NULL,
            spotify_url TEXT, spotify_id TEXT, status TEXT NOT NULL, source TEXT NOT NULL, error TEXT,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL, format TEXT, premium INTEGER,
            retry_count INTEGER NOT NULL DEFAULT 0, next_retry_at TEXT
        );
        CREATE TABLE recycle_entries (recycle_name TEXT PRIMARY KEY, original_rel_path TEXT NOT NULL, deleted_at TEXT NOT NULL, size INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE review (video_id TEXT PRIMARY KEY, heard_artist TEXT NOT NULL, heard_title TEXT NOT NULL, candidate_artist TEXT, candidate_title TEXT, spotify_url TEXT, spotify_id TEXT, reason TEXT NOT NULL, created_at TEXT NOT NULL, source_type TEXT, source_label TEXT, played_label TEXT, thumbnail_url TEXT, heard_album TEXT);
        CREATE TABLE dismissed (video_id TEXT PRIMARY KEY, artist TEXT NOT NULL DEFAULT '', title TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL);
        CREATE TABLE watched_playlists (playlist_id TEXT PRIMARY KEY, title TEXT NOT NULL, auto_queue INTEGER NOT NULL DEFAULT 0, last_synced_at TEXT, created_at TEXT NOT NULL);
        CREATE TABLE followed_artists (channel_id TEXT PRIMARY KEY, name TEXT NOT NULL, auto_queue INTEGER NOT NULL DEFAULT 0, last_synced_at TEXT, created_at TEXT NOT NULL);
        CREATE TABLE events (id INTEGER PRIMARY KEY, created_at TEXT NOT NULL, song TEXT NOT NULL, kind TEXT NOT NULL, detail TEXT NOT NULL DEFAULT '', level TEXT NOT NULL DEFAULT 'info', component TEXT NOT NULL DEFAULT 'activity');
        CREATE TABLE scheduled_tasks (name TEXT PRIMARY KEY, interval_hours INTEGER NOT NULL, last_run TEXT, last_duration_ms INTEGER, last_summary TEXT NOT NULL DEFAULT '');
        CREATE TABLE auth_user (id INTEGER PRIMARY KEY CHECK (id = 1), username TEXT NOT NULL, password_hash TEXT NOT NULL, salt TEXT NOT NULL, api_key TEXT NOT NULL, api_key_rotated INTEGER NOT NULL DEFAULT 0, session_secret TEXT NOT NULL DEFAULT '', updated_at TEXT NOT NULL);
        CREATE TABLE auth_sessions (token_hash TEXT PRIMARY KEY, created_at TEXT NOT NULL, expires_at TEXT NOT NULL, last_seen_at TEXT NOT NULL);
        CREATE TABLE artist_covers (artist_key TEXT PRIMARY KEY, artist_name TEXT NOT NULL, cover_url TEXT NOT NULL DEFAULT '', fetched_at TEXT NOT NULL);
        INSERT INTO songs (id, video_id, artist_key, title_key, spotify_id, artist, title, audio_path, album, album_key, file_state)
        VALUES
          (10, 'ytABC', 'son tung', 'lac troi', 'sp10', 'Sơn Tùng', 'Lạc Trôi', '/music/Son Tung/Single/01 - Lac Troi.m4a', 'Single', 'single', 'on_disk'),
          (20, 'dz:123456', 'amee', 'anh nha o dau the', NULL, 'AMEE', 'Anh Nhà Ở Đâu Thế', 'F:\\Projects\\music_project\\music\\AMEE\\dreAMEE\\01 - Anh Nha.m4a', 'dreAMEE', 'dreamee', 'on_disk'),
          (30, 'dz:999', 'den', 'loi nho', NULL, 'Đen', 'Lối Nhỏ', NULL, 'Single', 'single', 'bookmarked');
        PRAGMA user_version = 25;
        """
    )
    con.commit()
    con.close()


def test_migrate_v25_to_v26_backfill_and_idempotent(tmp_path):
    db_path = tmp_path / "keo.db"
    music_dir = Path("F:/Projects/music_project/music")
    _create_v25_db(db_path)

    lib = Library(db_path, music_dir=music_dir)
    assert lib.schema_version() == LATEST_VERSION == 26
    songs = {s.id: s for s in lib.list_songs()}
    assert set(songs) == {10, 20, 30}
    uuids = [s.track_uuid for s in songs.values()]
    assert len(set(uuids)) == 3
    for val in uuids:
        assert uuid.UUID(val).version == 4

    assert songs[10].audio_rel_path == "Son Tung/Single/01 - Lac Troi.m4a"
    assert songs[20].audio_rel_path == "AMEE/dreAMEE/01 - Anh Nha.m4a"
    assert songs[30].audio_rel_path is None

    ext_rows = set(
        lib._db.execute("SELECT provider, external_id, track_uuid FROM track_external_ids").fetchall()
    )
    ext_tuples = {(r[0], r[1], r[2]) for r in ext_rows}
    assert ("youtube", "ytABC", songs[10].track_uuid) in ext_tuples
    assert ("spotify", "sp10", songs[10].track_uuid) in ext_tuples
    assert ("deezer", "dz:123456", songs[20].track_uuid) in ext_tuples
    assert ("deezer", "dz:999", songs[30].track_uuid) in ext_tuples
    assert lib._db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    lib._db.close()

    # Re-opening runs _migrate idempotently without rotating UUIDs or duplicating rows
    lib2 = Library(db_path, music_dir=music_dir)
    songs2 = {s.id: s for s in lib2.list_songs()}
    assert {k: v.track_uuid for k, v in songs2.items()} == {k: v.track_uuid for k, v in songs.items()}
    assert lib2._db.execute("SELECT COUNT(*) FROM songs").fetchone()[0] == 3
    lib2._db.close()


def test_derive_and_resolve_audio_rel_path(tmp_path):
    music = tmp_path / "music"
    music.mkdir()
    sub = music / "Artist" / "Album"
    sub.mkdir(parents=True)
    audio = sub / "01 - Track.m4a"
    audio.write_bytes(b"abc")

    assert derive_audio_rel_path("/music/Artist/Album/01 - Track.m4a", music) == "Artist/Album/01 - Track.m4a"
    assert derive_audio_rel_path(str(audio), music) == "Artist/Album/01 - Track.m4a"
    assert derive_audio_rel_path("/music/../etc/passwd", music) is None
    assert resolve_audio_path(music, "Artist/Album/01 - Track.m4a", "/old/mount/01 - Track.m4a") == audio


def test_tombstone_hides_from_reads_allows_duplicate_alive_and_resurrects(tmp_path):
    db_path = tmp_path / "keo.db"
    music = tmp_path / "music"
    music.mkdir()
    audio = music / "Artist - Song.m4a"
    audio.write_bytes(b"audio")

    lib = Library(db_path, music_dir=music)
    song = lib.add_to_library("Artist", "Song", album="LP", video_id="vidTomb1")
    lib.set_audio_cache(
        song.id, audio_path=str(audio), mtime=1.0, size=5, card="AAC · 256 kbps", details=(), has_cover=False
    )
    orig_uuid = song.track_uuid
    assert orig_uuid
    assert lib.search_song_ids("Song") == {song.id}
    assert lib.has_audio_on_disk("vidTomb1", "Artist", "Song") is True

    # Tombstone via forget_video (no hard delete)
    lib.forget_video("vidTomb1")
    assert lib._db.execute("SELECT COUNT(*) FROM songs").fetchone()[0] == 1
    assert lib.list_songs() == []
    assert lib.get_song(song.id) is None
    assert lib.get_song_by_identifier("video", "vidTomb1") is None
    assert lib.search_song_ids("Song") == set()
    assert lib.has_audio_on_disk("vidTomb1", "Artist", "Song") is False

    reader = CatalogReader(db_path)
    try:
        assert reader.list_songs() == []
        assert reader.get_song_by_uuid(orig_uuid) is None
    finally:
        reader.close()

    # Partial unique indexes allow inserting a new alive row with the same video_id/key as a tombstone
    new_uuid = str(uuid.uuid4())
    lib._db.execute(
        "INSERT INTO songs (video_id, artist_key, title_key, album_key, artist, title, file_state, track_uuid)"
        " VALUES ('vidTomb1', 'artist', 'song', 'lp', 'Artist', 'Song', 'bookmarked', ?)",
        (new_uuid,),
    )
    lib._db.commit()
    lib.forget_video("vidTomb1")

    # Resurrecting via mark_owned/add_to_library preserves the canonical UUID
    tomb_row = lib._db.execute(
        "SELECT id, track_uuid FROM songs WHERE video_id = 'vidTomb1' ORDER BY id DESC LIMIT 1"
    ).fetchone()
    assert tomb_row is not None
    resurrected = lib.add_to_library("Artist", "Song", album="LP", video_id="vidTomb1")
    assert resurrected.track_uuid == orig_uuid
    assert resurrected.deleted_at is None
    lib._db.close()


def test_delete_scope_library_vs_file_and_api_exposes_track_uuid(logged_in, library, tmp_path):
    music = logged_in.app.state.services.music_dir
    audio = music / "DelArtist - DelSong.m4a"
    audio.write_bytes(b"m4a")
    song = library.add_to_library("DelArtist", "DelSong", album="Single", video_id="vidApi1")
    library.set_audio_cache(
        song.id, audio_path=str(audio), mtime=1.0, size=3, card="AAC · 256 kbps", details=(), has_cover=False
    )

    detail = logged_in.get("/api/library/video/vidApi1")
    assert detail.status_code == 200
    assert detail.json()["song"]["track_uuid"] == song.track_uuid

    # scope=file keeps alive row with file_state='missing'
    resp_file = logged_in.delete("/api/library/video/vidApi1?scope=file")
    assert resp_file.status_code == 200
    after_file = library.get_song_by_identifier("video", "vidApi1")
    assert after_file is not None
    assert after_file.deleted_at is None
    assert after_file.file_state == "missing"

    # scope=library tombstones without hard-deleting
    resp_lib = logged_in.delete("/api/library/video/vidApi1?scope=library")
    assert resp_lib.status_code == 200
    assert library.get_song_by_identifier("video", "vidApi1") is None
    assert library._db.execute("SELECT COUNT(*) FROM songs").fetchone()[0] == 1
    assert library._db.execute("SELECT deleted_at FROM songs WHERE id = ?", (song.id,)).fetchone()[0] is not None


def test_alias_chain_cycle_protection_and_merge_without_hard_delete(tmp_path):
    db_path = tmp_path / "keo.db"
    lib = Library(db_path)

    # Create unmatched local song + distinct existing video song, then merge via link_song
    local_song = lib.upsert_scanned_song("Local", "Track", str(tmp_path / "local.m4a"))
    canon_song = lib.add_to_library("Other", "Other Track", album="Canonical LP", video_id="vidCanon")
    assert canon_song.id != local_song.id
    total_before = lib._db.execute("SELECT COUNT(*) FROM songs").fetchone()[0]

    merged = lib.link_song(local_song.id, "vidCanon", "Local", "Track")
    assert merged is not None
    assert merged.track_uuid == canon_song.track_uuid
    assert lib._db.execute("SELECT COUNT(*) FROM songs").fetchone()[0] == total_before
    assert lib.resolve_track_uuid(local_song.track_uuid) == canon_song.track_uuid

    loser = lib._db.execute("SELECT deleted_at FROM songs WHERE id = ?", (local_song.id,)).fetchone()
    assert loser["deleted_at"] is not None

    # Resurrecting canonical via old alias works cleanly
    lib.forget_video("vidCanon")
    resurrected = lib.add_to_library("Local", "Track", video_id="vidCanon")
    assert resurrected.track_uuid == canon_song.track_uuid

    # Cycle protection in resolve_track_uuid
    lib._db.execute(
        "INSERT OR REPLACE INTO track_aliases (old_track_uuid, canonical_track_uuid, reason, created_at)"
        " VALUES ('u1', 'u2', 'test', '2026-12-31T00:00:00+00:00'),"
        "        ('u2', 'u1', 'test', '2026-12-31T00:00:00+00:00')"
    )
    lib._db.commit()
    assert lib.resolve_track_uuid("u1") in {"u1", "u2"}
    lib._db.close()


def test_worker_skips_duplicate_job_when_video_id_already_on_disk(tmp_path, spotdl, cookies):
    music = tmp_path / "music"
    music.mkdir()
    lib = Library(tmp_path / "keo.db", music_dir=music)
    calls = []

    def fake_runner(args, **kwargs):
        calls.append(args)
        out = music / "RUM - Kem Duyen.m4a"
        out.write_bytes(b"audio-bytes")
        return subprocess.CompletedProcess(args, 0, stdout=f"{out}\n", stderr="")

    worker = Worker(lib, spotdl, music_dir=music, cookies=cookies, youtube_runner=fake_runner)

    j1 = lib.enqueue("eVekNPIchNQ", "RUM", "Kém Duyên", source="review")
    assert worker.run_once() is True
    assert len(calls) == 1
    assert lib.get_job(j1.id).status == "succeeded"

    # Simulate second job for the exact same video_id queued directly
    j2 = lib.enqueue("eVekNPIchNQ", "Rum, NIT", "Kém Duyên", source="review")
    assert worker.run_once() is True
    assert len(calls) == 1
    assert lib.get_job(j2.id).status == "succeeded"
    assert lib.get_job(j2.id).error is None
    events = lib.list_events()
    assert any(e.kind == "skipped" and "already on disk" in e.detail for e in events)
    assert len(list(music.rglob("*.m4a"))) == 1
    lib._db.close()


def test_backup_and_restore_catalog_db(tmp_path):
    src_db = tmp_path / "src" / "keo.db"
    src_db.parent.mkdir()
    lib = Library(src_db)
    s1 = lib.add_to_library("Artist 1", "Song 1", video_id="v1")
    s2 = lib.add_to_library("Artist 2", "Song 2", video_id="dz:22")
    lib._db.close()

    info = backup_catalog_db(src_db, tmp_path / "backups")
    assert info["user_version"] == 26
    assert info["integrity"] == ["ok"]
    assert info["counts"]["songs"] == 2

    restored_path = tmp_path / "restored" / "keo.db"
    res = restore_catalog_db(info["path"], restored_path)
    assert res["user_version"] == 26
    assert res["integrity"] == ["ok"]
    assert res["counts"]["songs"] == 2

    restored = Library(restored_path)
    assert restored.get_song_by_uuid(s1.track_uuid).video_id == "v1"
    assert restored.get_song_by_uuid(s2.track_uuid).video_id == "dz:22"
    restored._db.close()
