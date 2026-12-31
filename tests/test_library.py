import sqlite3

from keo.library import Library
from keo.records import HistoryItem

URL = "https://open.spotify.com/track/sp1"


def test_owned_by_video_id(library):
    library.mark_owned("vid1", "Sơn Tùng M-TP", "Lạc Trôi", "sp1")
    assert library.is_owned("vid1", "Someone", "Else")


def test_owned_by_normalized_name(library):
    library.mark_owned("vid1", "Sơn Tùng M-TP", "Lạc Trôi", "sp1")
    assert library.is_owned("vid2", "SƠN TÙNG M-TP", "Lạc Trôi (feat. Triple D)")
    assert not library.is_owned("vid3", "Sơn Tùng M-TP", "Chúng Ta Của Hiện Tại")


def test_owned_by_job_linked_to_spotify_song(library):
    library.mark_owned("vid_sp", "Artist", "Title", "sp1")
    job = library.enqueue("vid_job", "Artist", "Title", source="manual", spotify_id="sp1")
    assert library.is_owned("vid_job", "Different", "Other")


def test_owned_by_artist_overlap(library):
    library.mark_owned("vid1", "Osad, Hà An Huy", "Như Một Người Rưng", "sp1")
    assert library.is_owned("vid_new1", "OSAD", "Như Một Người Rưng")
    assert library.is_owned("vid_new2", "Hà An Huy", "Như Một Người Rưng")
    assert not library.is_owned("vid_new3", "Trúc Nhân", "Như Một Người Rưng")


def test_owned_by_audio_path_filename_artist(library):
    library.mark_owned("vid1", "Hà An Huy", "Như Một Người Rưng", "sp1")
    library.set_audio_path("sp1", "/music/Osad, Hà An Huy - Như Một Người Rưng.opus")
    assert library.is_owned("vid_new", "OSAD", "Như Một Người Rưng")


def test_same_title_different_artist_not_owned(library):
    library.mark_owned("vid1", "Adele", "Hello", "sp_adele")
    assert not library.is_owned("vid_lionel", "Lionel Richie", "Hello")


def test_owned_by_spotify_id_in_songs(library):
    library.mark_owned("vid1", "A", "B", "sp1")
    assert library.is_owned_spotify("sp1")
    assert not library.is_owned_spotify("sp2")


def test_mark_owned_clears_the_review_row(library):
    library.add_review("vid1", "A", "B", reason="no_metadata")
    library.mark_owned("vid1", "A", "B", "sp1")
    assert library.get_review("vid1") is None


def test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(library):
    first = library.enqueue("vid1", "A", "B", source="manual", format="opus", premium=1)
    second = library.enqueue("vid1", "A", "B", source="manual", format="mp3", premium=0)
    assert (first.format, first.premium) == ("opus", 1)
    assert (second.format, second.premium) == ("opus", 1)


def test_old_database_leaves_pull_facts_null(tmp_path):
    import sqlite3

    db = tmp_path / "keo.db"
    connection = sqlite3.connect(db)
    connection.execute(
        "CREATE TABLE jobs (id INTEGER PRIMARY KEY, video_id TEXT, artist TEXT, title TEXT,"
        " spotify_url TEXT, spotify_id TEXT, status TEXT, source TEXT, error TEXT,"
        " created_at TEXT, updated_at TEXT)"
    )
    connection.execute(
        "INSERT INTO jobs (video_id, artist, title, status, source, created_at, updated_at)"
        " VALUES ('vid1', 'A', 'Old', 'queued', 'manual', '2026-11-07T15:00:00+00:00',"
        " '2026-11-07T15:00:00+00:00')"
    )
    connection.commit()
    connection.close()
    job = Library(db, tmp_path / "archive.txt").get_job(1)
    assert (job.format, job.premium) == (None, None)


def test_enqueue_reuses_the_active_job(library):
    first = library.enqueue("vid1", "A", "B", source="manual")
    second = library.enqueue("vid1", "A", "B", source="history")
    assert first.status == "queued"
    assert second.id == first.id
    assert [job.id for job in library.list_jobs()] == [first.id]


def test_enqueue_after_finish_creates_a_new_job(library):
    first = library.enqueue("vid1", "A", "B", source="manual")
    library.finish(first.id, ok=False, error="boom")
    second = library.enqueue("vid1", "A", "B", source="manual")
    assert second.id != first.id
    assert [job.id for job in library.list_jobs()] == [second.id, first.id]


def test_claim_next_takes_the_oldest_queued_job(library):
    older = library.enqueue("vid1", "A", "B", source="manual")
    newer = library.enqueue("vid2", "C", "D", source="manual")
    claimed = library.claim_next()
    assert (claimed.id, claimed.status) == (older.id, "running")
    assert library.claim_next().id == newer.id
    assert library.claim_next() is None


def test_finish_records_the_outcome(library):
    job = library.enqueue("vid1", "A", "B", source="manual")
    library.claim_next()
    library.set_candidate(job.id, URL, "sp1")
    library.finish(job.id, ok=False, error="spotDL said no")
    stored = library.get_job(job.id)
    assert (stored.status, stored.error, stored.spotify_url, stored.spotify_id) == (
        "failed", "spotDL said no", URL, "sp1"
    )
    assert not library.is_owned("vid1", "A", "B")


def test_retry_requeues_a_failed_job(library):
    job = library.enqueue("vid1", "A", "B", source="manual", spotify_url=URL, spotify_id="sp1")
    library.claim_next()
    library.finish(job.id, ok=False, error="boom")
    retried = library.retry(job.id)
    assert (retried.id, retried.status, retried.error, retried.spotify_url) == (
        job.id, "queued", None, URL
    )
    assert library.retry(999) is None


def test_requeue_running_after_a_restart(library):
    job = library.enqueue("vid1", "A", "B", source="manual")
    library.claim_next()
    library.requeue_running()
    assert library.get_job(job.id).status == "queued"


def test_add_review_keeps_or_replaces(library):
    library.add_review("vid1", "A", "B", reason="no_metadata")
    weak = dict(
        reason="weak_match", candidate_artist="A2", candidate_title="B2",
        spotify_url=URL, spotify_id="sp1",
    )
    library.add_review("vid1", "A", "B", **weak)
    assert library.get_review("vid1").reason == "no_metadata"
    library.add_review("vid1", "A", "B", replace=True, **weak)
    row = library.get_review("vid1")
    assert (row.reason, row.candidate_title, row.spotify_url) == ("weak_match", "B2", URL)
    assert [row.video_id for row in library.list_review()] == ["vid1"]


def test_count_today_counts_only_today(library):
    items = [HistoryItem("vid1", "A", "B", "Today")] * 3 + [
        HistoryItem("vid2", "C", "D", "Today"),
        HistoryItem("vid2", "C", "D", "Yesterday"),
    ]
    pull_id = library.record_pull("2026-11-07T23:00:00+07:00", "ok", None, items)
    counts = {count.video_id: count.plays for count in library.count_recent(pull_id, labels=("Today",))}
    assert counts == {"vid1": 3, "vid2": 1}
    assert library.has_ok_pull_on("2026-11-07")
    assert not library.has_ok_pull_on("2026-11-08")


def test_count_recent_counts_today_yesterday_and_this_week(library):
    items = [
        HistoryItem("vid1", "A", "B", "Today"),
        HistoryItem("vid2", "C", "D", "Yesterday"),
        HistoryItem("vid3", "E", "F", "This week"),
        HistoryItem("vid4", "G", "H", "Last week"),
        HistoryItem("vid5", "I", "J", "May 2025"),
    ]
    pull_id = library.record_pull("2026-11-07T23:00:00+07:00", "ok", None, items)
    counts = {count.video_id: count.plays for count in library.count_recent(pull_id)}
    assert counts == {"vid1": 1, "vid2": 1, "vid3": 1}
    assert "vid4" not in counts
    assert "vid5" not in counts


def test_failed_pull_is_not_an_ok_pull(library):
    library.record_pull("2026-11-07T23:00:00+07:00", "failed", "offline", [])
    assert not library.has_ok_pull_on("2026-11-07")


def test_dismiss_removes_from_review_and_does_not_blacklist(library):
    library.add_review("vid1", "Artist", "Title", reason="weak_match")
    assert library.get_review("vid1") is not None
    assert not library.is_dismissed("vid1")

    library.dismiss("vid1")
    assert library.get_review("vid1") is None
    assert not library.is_dismissed("vid1")


def test_add_review_supports_close_match_reason_and_migrates_old_table(tmp_path):
    import sqlite3

    db = tmp_path / "keo.db"
    conn = sqlite3.connect(db)
    conn.execute(
        "CREATE TABLE review (video_id TEXT PRIMARY KEY, heard_artist TEXT NOT NULL,"
        " heard_title TEXT NOT NULL, candidate_artist TEXT, candidate_title TEXT,"
        " spotify_url TEXT, spotify_id TEXT,"
        " reason TEXT NOT NULL CHECK (reason IN ('weak_match', 'no_metadata')),"
        " created_at TEXT NOT NULL)"
    )
    conn.execute(
        "INSERT INTO review VALUES ('vid1', 'A', 'B', NULL, NULL, NULL, NULL, 'no_metadata', '2026-11-10T00:00:00+00:00')"
    )
    conn.commit()
    conn.close()

    library = Library(db, tmp_path / "archive.txt")
    assert library.get_review("vid1").reason == "no_metadata"
    library.add_review(
        "vid2", "Artist", "Title",
        reason="close_match", candidate_artist="Artist", candidate_title="Title",
        spotify_url="https://open.spotify.com/track/sp2", spotify_id="sp2",
    )
    row = library.get_review("vid2")
    assert row.reason == "close_match"
    assert row.candidate_title == "Title"


def test_add_review_supports_pending_reason(library):
    library.add_review("vid_pending", "Artist", "Title", reason="pending")
    row = library.get_review("vid_pending")
    assert row is not None
    assert row.reason == "pending"


def test_jobs_supports_youtube_source_and_migrates_old_table(tmp_path):
    db = tmp_path / "legacy.db"
    conn = sqlite3.connect(db)
    conn.execute(
        "CREATE TABLE jobs ("
        " id INTEGER PRIMARY KEY, video_id TEXT NOT NULL, artist TEXT NOT NULL, title TEXT NOT NULL,"
        " spotify_url TEXT, spotify_id TEXT,"
        " status TEXT NOT NULL CHECK (status IN ('queued', 'running', 'succeeded', 'failed')),"
        " source TEXT NOT NULL CHECK (source IN ('manual', 'history', 'review', 'library')),"
        " error TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL)"
    )
    conn.execute(
        "INSERT INTO jobs VALUES (1, 'v1', 'A', 'B', NULL, NULL, 'queued', 'manual', NULL, '2026-11-10T00:00:00', '2026-11-10T00:00:00')"
    )
    conn.commit()
    conn.close()

    library = Library(db, tmp_path / "archive.txt")
    job = library.enqueue("v2", "A2", "B2", source="youtube")
    assert job.source == "youtube"
    assert library.get_job(1).source == "manual"


def test_fresh_db_sets_user_version_and_columns(tmp_path):
    from keo.library import LATEST_VERSION

    db_path = tmp_path / "fresh.db"
    Library(db_path, tmp_path / "archive.txt")
    con = sqlite3.connect(db_path)
    version = con.execute("PRAGMA user_version").fetchone()[0]
    cols = {row[1] for row in con.execute("PRAGMA table_info(songs)")}
    assert version == LATEST_VERSION
    assert {
        "audio_mtime", "audio_size", "audio_card", "audio_details", "has_cover",
        "album", "deezer_album_id", "cover_url", "album_type",
    } <= cols


def test_migrates_v0_db_preserving_rows(tmp_path):
    db_path = tmp_path / "old.db"
    con = sqlite3.connect(db_path)
    con.executescript(
        """
        CREATE TABLE songs (
            id INTEGER PRIMARY KEY, video_id TEXT UNIQUE, artist_key TEXT NOT NULL,
            title_key TEXT NOT NULL, spotify_id TEXT UNIQUE, artist TEXT NOT NULL,
            title TEXT NOT NULL, UNIQUE (artist_key, title_key)
        );
        INSERT INTO songs (video_id, artist_key, title_key, spotify_id, artist, title)
        VALUES ('v1', 'a', 'b', 'sp1', 'A', 'B');
        """
    )
    con.close()
    lib = Library(db_path, tmp_path / "archive.txt")
    songs = lib.list_songs()
    assert len(songs) == 1
    assert songs[0].spotify_id == "sp1"
    from keo.library import LATEST_VERSION

    assert sqlite3.connect(db_path).execute("PRAGMA user_version").fetchone()[0] == LATEST_VERSION


def test_scanned_song_cache_and_missing_cleanup(library):
    song = library.upsert_scanned_song("Artist", "Track", "/music/Artist - Track.mp3")
    library.set_audio_cache(
        song.id,
        audio_path="/music/Artist - Track.mp3",
        mtime=123.5,
        size=456,
        card="MP3 · 320 kbps",
        details=(("Format", "MPEG Audio"),),
        has_cover=True,
    )
    loaded = library.get_song(song.id)
    assert loaded is not None
    assert loaded.audio_card == "MP3 · 320 kbps"
    assert loaded.audio_details == (("Format", "MPEG Audio"),)
    assert loaded.has_cover is True
    assert library.clear_missing_audio(set()) == 1
    cleared = library.get_song(song.id)
    assert cleared is not None
    assert cleared.audio_path is None
    assert cleared.audio_card is None


def test_housekeep_trims_old_history_and_finished_jobs(library):
    from datetime import datetime, timezone
    library.record_pull("2026-09-01T00:00:00+00:00", "ok", None, [HistoryItem("v1", "A", "B", "Today")])
    library.record_pull("2026-11-10T00:00:00+00:00", "ok", None, [HistoryItem("v2", "A", "C", "Today")])
    for i in range(4):
        job = library.enqueue(f"v{i}", "A", f"T{i}", source="manual")
        if i < 3:
            library.finish(job.id, ok=True)

    pulls_deleted, jobs_deleted = library.housekeep(
        keep_days=30, keep_jobs=1, now=datetime(2026, 11, 12, tzinfo=timezone.utc)
    )
    assert pulls_deleted == 1
    assert jobs_deleted == 2
    assert len(library.list_jobs()) == 2  # 1 kept finished + 1 still queued


def test_record_and_list_events(library):
    library.record_event("Low G - An Thần", "downloaded", "manual")
    library.record_event("Đen - Lối Nhỏ", "deleted", "library")
    events = library.list_events()
    assert len(events) == 2
    assert events[0].song == "Đen - Lối Nhỏ"
    assert events[0].kind == "deleted"
    assert events[0].detail == "library"
    assert events[1].song == "Low G - An Thần"
    assert events[1].kind == "downloaded"


def test_migrates_v9_db_to_v10_preserving_rows(tmp_path):
    db_path = tmp_path / "v9.db"
    con = sqlite3.connect(db_path)
    con.executescript(
        """
        CREATE TABLE songs (
            id INTEGER PRIMARY KEY, video_id TEXT UNIQUE, artist_key TEXT NOT NULL,
            title_key TEXT NOT NULL, spotify_id TEXT UNIQUE, artist TEXT NOT NULL,
            title TEXT NOT NULL, audio_path TEXT, audio_mtime REAL, audio_size INTEGER,
            audio_card TEXT, audio_details TEXT, has_cover INTEGER, album TEXT,
            UNIQUE (artist_key, title_key)
        );
        INSERT INTO songs (video_id, artist_key, title_key, spotify_id, artist, title, album)
        VALUES ('v1', 'a', 'b', 'sp1', 'A', 'B', 'Old Album');
        PRAGMA user_version = 9;
        """
    )
    con.close()
    lib = Library(db_path, tmp_path / "archive.txt")
    songs = lib.list_songs()
    assert len(songs) == 1
    assert songs[0].album == "Old Album"
    assert songs[0].deezer_album_id is None
    assert songs[0].cover_url is None
    assert songs[0].album_type is None
    assert songs[0].track_number is None
    assert songs[0].disc_number is None
    from keo.library import LATEST_VERSION

    assert sqlite3.connect(db_path).execute("PRAGMA user_version").fetchone()[0] == LATEST_VERSION


def test_add_to_library_inserts_and_deduplicates(library):
    first = library.add_to_library(
        "Taylor Swift",
        "Blank Space",
        album="1989",
    )
    assert first.audio_path is None
    assert first.album == "1989"
    assert first.album_type is None
    assert first.deezer_album_id is None
    assert first.cover_url is None

    # Set an audio_path to verify calling add_to_library again does not clear it
    library.set_audio_cache(
        first.id,
        audio_path="/music/Taylor Swift - Blank Space.mp3",
        mtime=1.0,
        size=100,
        card="MP3",
        details=(),
        has_cover=False,
    )

    second = library.add_to_library(
        "taylor swift",
        "blank space",
        album="1989",
        album_type="Album",
        deezer_album_id="rg1",
        video_id="v123",
        cover_url="https://cover.example/1.jpg",
    )
    songs = library.list_songs()
    assert len(songs) == 1
    assert second.id == first.id
    assert second.audio_path == "/music/Taylor Swift - Blank Space.mp3"
    assert second.album == "1989"
    assert second.album_type == "Album"
    assert second.deezer_album_id == "rg1"
    assert second.video_id == "v123"
    assert second.cover_url == "https://cover.example/1.jpg"

    deluxe = library.add_to_library(
        "Taylor Swift",
        "Blank Space",
        album="1989 (Deluxe)",
        album_type="Album",
    )
    assert deluxe.id != first.id
    assert len(library.list_songs()) == 2


def test_artists_overlap_avoids_false_positives(library):
    for vid, artist, title, sp in (
        ("v1", "Alex Warren", "Carry You Home", "sp1"),
        ("v2", "Mariah Carey", "Fantasy", "sp2"),
        ("v3", "Fred again..", "Delilah", "sp3"),
        ("v4", "DC Talk", "Jesus Freak", "sp4"),
    ):
        library.mark_owned(vid, artist, title, sp)

    assert not library.is_owned("v_new1", "Warren Zeiders", "Carry You Home")
    assert not library.is_owned("v_new2", "Max", "Fantasy")
    assert not library.is_owned("v_new3", "Ed", "Delilah")
    assert not library.is_owned("v_new4", "AC/DC", "Jesus Freak")


def test_mark_owned_updates_bookmarked_song_in_place(library):
    library.add_to_library(
        "Artist",
        "Title",
        album="1989",
        album_type="Album",
        deezer_album_id="rg1",
        cover_url="https://cover.example/1.jpg",
    )
    library.mark_owned("dz:rec1", "Artist", "Title", "sp123")
    songs = library.list_songs()
    assert len(songs) == 1
    song = songs[0]
    assert song.spotify_id == "sp123"
    assert song.video_id == "dz:rec1"
    assert song.album == "1989"
    assert song.album_type == "Album"
    assert song.deezer_album_id == "rg1"
    assert song.cover_url == "https://cover.example/1.jpg"


def test_mark_owned_matches_by_video_id_when_artist_differs(library):
    library.add_to_library(
        "Artist A",
        "Track 1",
        album="Compilation",
        album_type="album",
        deezer_album_id="rg-comp",
        video_id="dz:rec-1",
        cover_url="https://cover.example/comp.jpg",
    )
    library.mark_owned("dz:rec-1", "Artist A feat. Artist B", "Track 1", "sp-rec-1")
    songs = library.list_songs()
    assert len(songs) == 1
    song = songs[0]
    assert song.video_id == "dz:rec-1"
    assert song.spotify_id == "sp-rec-1"
    assert song.deezer_album_id == "rg-comp"
    assert song.cover_url == "https://cover.example/comp.jpg"


def test_migrate_v13_to_v15_adds_dismissed_and_review_columns(tmp_path):
    import sqlite3

    db = tmp_path / "legacy.db"
    conn = sqlite3.connect(db)
    conn.execute(
        "CREATE TABLE review (video_id TEXT PRIMARY KEY, heard_artist TEXT NOT NULL,"
        " heard_title TEXT NOT NULL, candidate_artist TEXT, candidate_title TEXT,"
        " spotify_url TEXT, spotify_id TEXT,"
        " reason TEXT NOT NULL CHECK (reason IN ('pending', 'close_match', 'weak_match', 'no_metadata')),"
        " created_at TEXT NOT NULL)"
    )
    conn.execute("CREATE TABLE dismissed (video_id TEXT PRIMARY KEY, created_at TEXT NOT NULL)")
    conn.execute("INSERT INTO dismissed VALUES ('old_vid', '2026-11-01T00:00:00+00:00')")
    conn.execute("PRAGMA user_version = 13")
    conn.commit()
    conn.close()

    lib = Library(db, tmp_path / "archive.txt")
    assert lib.list_dismissed()[0].video_id == "old_vid"
    lib.add_review(
        "new_vid", "Artist", "Title", reason="pending",
        source_type="playlist", source_label="Liked Music", thumbnail_url="https://img/1.jpg",
    )
    row = lib.get_review("new_vid")
    assert row is not None
    assert (row.source_type, row.source_label, row.thumbnail_url) == (
        "playlist", "Liked Music", "https://img/1.jpg"
    )


def test_migrate_v15_to_v16_adds_followed_artists_auto_queue(tmp_path):
    import sqlite3

    db = tmp_path / "v15.db"
    conn = sqlite3.connect(db)
    conn.execute(
        "CREATE TABLE followed_artists (channel_id TEXT PRIMARY KEY, name TEXT NOT NULL,"
        " last_synced_at TEXT, created_at TEXT NOT NULL)"
    )
    conn.execute("INSERT INTO followed_artists VALUES ('UC1', 'Artist', NULL, '2026-11-01T00:00:00+00:00')")
    conn.execute("PRAGMA user_version = 15")
    conn.commit()
    conn.close()

    lib = Library(db, tmp_path / "archive.txt")
    artists = lib.list_followed_artists()
    assert len(artists) == 1
    assert artists[0].auto_queue is False
    lib.follow_artist("UC2", "Artist 2", auto_queue=True)
    assert {a.channel_id: a.auto_queue for a in lib.list_followed_artists()}["UC2"] is True


def test_set_audio_cache_preserves_release_group_album_and_track(library):
    rg_song = library.add_to_library(
        "SOOBIN",
        "Heyyy",
        album="BẬT NÓ LÊN",
        album_type="album",
        deezer_album_id="847776962",
        video_id="dz:3630989632",
        track_number=8,
        disc_number=1,
    )
    library.set_audio_cache(
        rg_song.id,
        audio_path="/music/SOOBIN - Heyyy.m4a",
        mtime=1.0,
        size=100,
        card="AAC",
        details=(),
        has_cover=True,
        album="Heyyy",
        album_artist="SOOBIN",
        track_number=1,
        disc_number=2,
    )
    loaded = library.get_song(rg_song.id)
    assert loaded is not None
    assert loaded.album == "BẬT NÓ LÊN"
    assert loaded.album_artist == "SOOBIN"
    assert loaded.track_number == 8
    assert loaded.disc_number == 1

    # Existing release-group album_artist is preserved even when disk tags disagree,
    # while non-RG songs still accept updated album_artist.
    library.set_audio_cache(
        rg_song.id,
        audio_path="/music/SOOBIN - Heyyy.m4a",
        mtime=2.0,
        size=100,
        card="AAC",
        details=(),
        has_cover=True,
        album="Heyyy",
        album_artist="Wrong Artist",
        track_number=1,
        disc_number=2,
    )
    loaded_again = library.get_song(rg_song.id)
    assert loaded_again is not None
    assert loaded_again.album_artist == "SOOBIN"
    assert loaded_again.album == "BẬT NÓ LÊN"

    local_song = library.upsert_scanned_song("Local", "Track", "/music/Local - Track.mp3")
    library.set_audio_cache(
        local_song.id,
        audio_path="/music/Local - Track.mp3",
        mtime=1.0,
        size=100,
        card="MP3",
        details=(),
        has_cover=False,
        album="Scanned LP",
        track_number=3,
        disc_number=1,
    )
    local_loaded = library.get_song(local_song.id)
    assert local_loaded is not None
    assert local_loaded.album == "Scanned LP"
    assert local_loaded.track_number == 3


def test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(library):
    owned = library.add_to_library(
        "SOOBIN, tlinh",
        "Ai Mà Biết Được (feat. tlinh)",
        album="BẬT NÓ LÊN",
        album_type="album",
        deezer_album_id="847776962",
        video_id="I6rzjkFVtqM",
        track_number=6,
    )
    library.set_audio_cache(
        owned.id,
        audio_path="/music/SOOBIN, tlinh - Ai Mà Biết Được.m4a",
        mtime=1.0,
        size=100,
        card="AAC",
        details=(),
        has_cover=True,
    )

    synced = library.add_to_library(
        "SOOBIN",
        "Ai Mà Biết Được (feat. tlinh)",
        album="Heyyy",
        album_type="album",
        deezer_album_id="847776962",
        video_id="dz:3630989612",
        track_number=6,
    )
    assert synced.id == owned.id
    assert len(library.list_songs()) == 1


def test_migrate_v16_to_v17_deduplicates_and_restores_album(tmp_path):
    from keo.library import LATEST_VERSION, SCHEMA

    db = tmp_path / "v16.db"
    conn = sqlite3.connect(db)
    conn.executescript(SCHEMA)
    conn.execute(
        "INSERT INTO songs (id, video_id, artist_key, title_key, album_key, artist, title, album, deezer_album_id, track_number, audio_path, track_uuid)"
        " VALUES (1, 'yt1', 'soobin', 'giá như', 'bật nó lên', 'SOOBIN', 'giá như', 'BẬT NÓ LÊN', 'rg847', 5, '/music/1.m4a', 'u-v16-1')"
    )
    conn.execute(
        "INSERT INTO songs (id, video_id, artist_key, title_key, album_key, artist, title, album, deezer_album_id, track_number, audio_path, track_uuid)"
        " VALUES (2, 'dz:82', 'soobin', 'heyyy', 'bật nó lên', 'SOOBIN', 'Heyyy', 'Heyyy', 'rg847', 1, '/music/2.m4a', 'u-v16-2')"
    )
    conn.execute(
        "INSERT INTO songs (id, video_id, artist_key, title_key, album_key, artist, title, album, deezer_album_id, track_number, audio_path, track_uuid)"
        " VALUES (3, 'dz:77', 'soobin', 'intro', 'bật nó lên', 'SOOBIN', 'Intro', 'BẬT NÓ LÊN', 'rg847', 1, '/music/3.m4a', 'u-v16-3')"
    )
    conn.execute(
        "INSERT INTO songs (id, video_id, artist_key, title_key, album_key, artist, title, album, deezer_album_id, track_number, audio_path, track_uuid)"
        " VALUES (4, 'dz:428', 'soobin', 'giá như', 'heyyy', 'SOOBIN', 'giá như', 'Heyyy', 'rg847', 5, NULL, 'u-v16-4')"
    )
    conn.execute(
        "INSERT INTO songs_fts(rowid, artist, title, album) VALUES"
        " (1, 'SOOBIN', 'giá như', 'BẬT NÓ LÊN'),"
        " (2, 'SOOBIN', 'Heyyy', 'Heyyy'),"
        " (3, 'SOOBIN', 'Intro', 'BẬT NÓ LÊN'),"
        " (4, 'SOOBIN', 'giá như', 'Heyyy')"
    )
    conn.execute("PRAGMA user_version = 16")
    conn.commit()
    conn.close()

    lib = Library(db, tmp_path / "archive.txt")
    assert sqlite3.connect(db).execute("PRAGMA user_version").fetchone()[0] == LATEST_VERSION
    songs = {s.id: s for s in lib.list_songs()}
    assert set(songs) == {1, 2, 3}
    assert songs[2].album == "BẬT NÓ LÊN"
    assert 2 in (lib.search_song_ids("bật nó lên") or set())
    assert 4 not in (lib.search_song_ids("heyyy") or set())


def test_is_owned_matches_mv_title_against_clean_song(tmp_path):
    lib = Library(tmp_path / "keo.db", tmp_path / "archive.txt")
    lib.mark_owned("clean_vid", "MIN", "Vì Yêu Cứ Đâm Đầu", "sp_min")
    assert lib.is_owned("mv_vid", "MIN", "MIN x ĐEN VÂU - Vì Yêu Cứ Đâm Đầu | OFFICIAL MUSIC VIDEO")
    assert not lib.is_owned("remix_vid", "MIN", "Vì Yêu Cứ Đâm Đầu (Remix)")


def test_migrate_v17_to_v18_backfills_file_state_indexes_and_fts_triggers(tmp_path):
    import hashlib
    from keo.library import LATEST_VERSION

    db = tmp_path / "v17.db"
    conn = sqlite3.connect(db)
    conn.executescript(
        """
        CREATE TABLE songs (
            id INTEGER PRIMARY KEY, video_id TEXT UNIQUE, artist_key TEXT NOT NULL,
            title_key TEXT NOT NULL, spotify_id TEXT UNIQUE, artist TEXT NOT NULL,
            title TEXT NOT NULL, audio_path TEXT, audio_mtime REAL, audio_size INTEGER,
            audio_card TEXT, audio_details TEXT, has_cover INTEGER,
            album TEXT, album_key TEXT NOT NULL DEFAULT '', album_artist TEXT,
            mb_release_group_id TEXT, cover_url TEXT, album_type TEXT,
            track_number INTEGER, disc_number INTEGER,
            UNIQUE (artist_key, title_key, album_key)
        );
        CREATE VIRTUAL TABLE songs_fts USING fts5(artist, title, album, tokenize='unicode61');
        CREATE TABLE jobs (
            id INTEGER PRIMARY KEY, video_id TEXT NOT NULL, artist TEXT NOT NULL,
            title TEXT NOT NULL, spotify_url TEXT, spotify_id TEXT,
            status TEXT NOT NULL, source TEXT NOT NULL, error TEXT,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL, format TEXT, premium INTEGER
        );
        CREATE TABLE history_pulls (id INTEGER PRIMARY KEY, started_at TEXT NOT NULL, status TEXT NOT NULL, error TEXT);
        CREATE TABLE history_items (id INTEGER PRIMARY KEY, pull_id INTEGER NOT NULL, video_id TEXT NOT NULL, artist TEXT NOT NULL, title TEXT NOT NULL, played_label TEXT NOT NULL);
        INSERT INTO songs (id, video_id, artist_key, title_key, album_key, artist, title, audio_path)
            VALUES (1, 'v_disk', 'a', 'on disk', '', 'A', 'On Disk', '/music/a.opus'),
                   (2, 'v_miss', 'b', 'missing', '', 'B', 'Missing', NULL),
                   (3, 'v_book', 'c', 'bookmarked', '', 'C', 'Bookmarked', NULL);
        INSERT INTO jobs (video_id, artist, title, status, source, created_at, updated_at)
            VALUES ('v_miss', 'B', 'Missing', 'failed', 'manual', '2026-01-01', '2026-01-01');
        PRAGMA user_version = 17;
        """
    )
    conn.close()

    lib = Library(db, tmp_path / "archive.txt")
    assert lib.get_song(1).file_state == "on_disk"
    assert lib.get_song(2).file_state == "missing"
    assert lib.get_song(3).file_state == "bookmarked"
    assert lib.count_tracked_audio() == 1
    assert lib.has_audio_on_disk("v_disk", "A", "On Disk") is True
    assert lib.has_audio_on_disk("v_miss", "B", "Missing") is False

    # FTS5 triggers keep songs_fts in sync even on direct SQL writes
    with lib._db:
        lib._db.execute(
            "INSERT INTO songs (video_id, artist_key, title_key, album_key, artist, title, album, track_uuid)"
            " VALUES ('v_trig', 'd', 'trigger song', '', 'D', 'Trigger Song', 'TrigAlbum', 'u-v17-trig')"
        )
    assert lib.search_song_ids("TrigAlbum")
    with lib._db:
        lib._db.execute("UPDATE songs SET album = 'RenamedAlbum' WHERE video_id = 'v_trig'")
    assert lib.search_song_ids("RenamedAlbum")
    assert not lib.search_song_ids("TrigAlbum")

    # gc_covers keeps referenced covers and prunes orphans
    covers = tmp_path / "covers"
    covers.mkdir()
    lib.set_audio_cache(1, audio_path="/music/a.opus", mtime=12.345, size=10, card="OPUS", details=(), has_cover=True)
    keep_key = hashlib.sha1(b"/music/a.opus:12345").hexdigest()
    (covers / f"{keep_key}.jpg").write_bytes(b"keep")
    (covers / "deadbeef.jpg").write_bytes(b"stale")
    assert lib.gc_covers(covers) == 1
    assert (covers / f"{keep_key}.jpg").is_file()
    assert not (covers / "deadbeef.jpg").exists()

    ro = sqlite3.connect(db)
    assert ro.execute("PRAGMA user_version").fetchone()[0] == LATEST_VERSION
    assert ro.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='recycle_entries'").fetchone()
    assert ro.execute("SELECT 1 FROM sqlite_master WHERE type='index' AND name='idx_songs_title_key'").fetchone()
    ro.close()


def test_migrate_v18_to_v19_sessions_retries_and_list_audio_ignores_tmp(tmp_path):
    db = tmp_path / "legacy18.db"
    conn = sqlite3.connect(db)
    conn.executescript(
        """
        CREATE TABLE history_pulls (id INTEGER PRIMARY KEY, started_at TEXT NOT NULL, status TEXT NOT NULL, error TEXT);
        CREATE TABLE history_items (id INTEGER PRIMARY KEY, pull_id INTEGER NOT NULL, video_id TEXT NOT NULL, artist TEXT NOT NULL, title TEXT NOT NULL, played_label TEXT NOT NULL);
        CREATE TABLE songs (
            id INTEGER PRIMARY KEY, video_id TEXT UNIQUE, artist_key TEXT NOT NULL,
            title_key TEXT NOT NULL, spotify_id TEXT UNIQUE, artist TEXT NOT NULL,
            title TEXT NOT NULL, audio_path TEXT, audio_mtime REAL, audio_size INTEGER,
            audio_card TEXT, audio_details TEXT, has_cover INTEGER, album TEXT,
            album_key TEXT NOT NULL DEFAULT '', album_artist TEXT, mb_release_group_id TEXT,
            cover_url TEXT, album_type TEXT, track_number INTEGER, disc_number INTEGER,
            file_state TEXT NOT NULL DEFAULT 'bookmarked', tag_schema_version INTEGER NOT NULL DEFAULT 0,
            UNIQUE (artist_key, title_key, album_key)
        );
        CREATE VIRTUAL TABLE songs_fts USING fts5(artist, title, album, tokenize='unicode61');
        CREATE TABLE jobs (
            id INTEGER PRIMARY KEY, video_id TEXT NOT NULL, artist TEXT NOT NULL,
            title TEXT NOT NULL, spotify_url TEXT, spotify_id TEXT,
            status TEXT NOT NULL, source TEXT NOT NULL, error TEXT,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL, format TEXT, premium INTEGER
        );
        CREATE TABLE recycle_entries (recycle_name TEXT PRIMARY KEY, original_rel_path TEXT NOT NULL, deleted_at TEXT NOT NULL, size INTEGER NOT NULL DEFAULT 0);
        INSERT INTO jobs (video_id, artist, title, status, source, created_at, updated_at)
            VALUES ('v1', 'A', 'T', 'queued', 'manual', '2026-01-01', '2026-01-01');
        PRAGMA user_version = 18;
        """
    )
    conn.close()

    lib = Library(db, tmp_path / "archive.txt")
    job = lib.get_job(1)
    assert job is not None and job.retry_count == 0 and job.next_retry_at is None

    # Persistent retry scheduling + due requeue
    lib.schedule_retry(1, "2026-01-01T00:01:00+00:00", "net err")
    assert lib.get_job(1).retry_count == 1
    assert lib.requeue_due_retries("2026-01-01T00:00:30+00:00") == 0
    assert lib.requeue_due_retries("2026-01-01T00:01:00+00:00") == 1
    assert lib.get_job(1).status == "queued"

    # Server-side sessions lifecycle + credential update revocation
    lib.create_initial_user("admin", "secret")
    tok1 = lib.create_session(3600)
    tok2 = lib.create_session(3600)
    assert lib.verify_session(tok1) is True
    lib.delete_session(tok1)
    assert lib.verify_session(tok1) is False
    assert lib.verify_session(tok2) is True
    lib.update_credentials("admin", "new-secret")
    assert lib.verify_session(tok2) is False

    # list_audio excludes .tmp staging files
    from keo.library import list_audio
    music = tmp_path / "music"
    (music / ".tmp" / "job_1").mkdir(parents=True)
    (music / ".tmp" / "job_1" / "staged.mp3").write_bytes(b"tmp")
    (music / "real.mp3").write_bytes(b"real")
    assert list_audio(music) == {music / "real.mp3"}


def test_migrate_v19_to_v20_rebuilds_fts_remove_diacritics_2(tmp_path):
    from keo.library import LATEST_VERSION

    db = tmp_path / "legacy19.db"
    conn = sqlite3.connect(db)
    conn.executescript(
        """
        CREATE TABLE history_pulls (id INTEGER PRIMARY KEY, started_at TEXT NOT NULL, status TEXT NOT NULL, error TEXT);
        CREATE TABLE history_items (id INTEGER PRIMARY KEY, pull_id INTEGER NOT NULL, video_id TEXT NOT NULL, artist TEXT NOT NULL, title TEXT NOT NULL, played_label TEXT NOT NULL);
        CREATE TABLE songs (
            id INTEGER PRIMARY KEY, video_id TEXT UNIQUE, artist_key TEXT NOT NULL,
            title_key TEXT NOT NULL, spotify_id TEXT UNIQUE, artist TEXT NOT NULL,
            title TEXT NOT NULL, audio_path TEXT, audio_mtime REAL, audio_size INTEGER,
            audio_card TEXT, audio_details TEXT, has_cover INTEGER, album TEXT,
            album_key TEXT NOT NULL DEFAULT '', album_artist TEXT, mb_release_group_id TEXT,
            cover_url TEXT, album_type TEXT, track_number INTEGER, disc_number INTEGER,
            file_state TEXT NOT NULL DEFAULT 'bookmarked', tag_schema_version INTEGER NOT NULL DEFAULT 0,
            UNIQUE (artist_key, title_key, album_key)
        );
        CREATE VIRTUAL TABLE songs_fts USING fts5(artist, title, album, tokenize='unicode61');
        CREATE TABLE jobs (
            id INTEGER PRIMARY KEY, video_id TEXT NOT NULL, artist TEXT NOT NULL,
            title TEXT NOT NULL, spotify_url TEXT, spotify_id TEXT,
            status TEXT NOT NULL, source TEXT NOT NULL, error TEXT,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL, format TEXT, premium INTEGER,
            retry_count INTEGER NOT NULL DEFAULT 0, next_retry_at TEXT
        );
        CREATE TABLE recycle_entries (recycle_name TEXT PRIMARY KEY, original_rel_path TEXT NOT NULL, deleted_at TEXT NOT NULL, size INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE review (
            video_id TEXT PRIMARY KEY, heard_artist TEXT NOT NULL, heard_title TEXT NOT NULL,
            candidate_artist TEXT, candidate_title TEXT, spotify_url TEXT, spotify_id TEXT,
            reason TEXT NOT NULL, created_at TEXT NOT NULL, source_type TEXT, source_label TEXT,
            played_label TEXT, thumbnail_url TEXT
        );
        CREATE TABLE dismissed (video_id TEXT PRIMARY KEY, artist TEXT NOT NULL DEFAULT '', title TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL);
        CREATE TABLE watched_playlists (playlist_id TEXT PRIMARY KEY, title TEXT NOT NULL, auto_queue INTEGER NOT NULL DEFAULT 0, last_synced_at TEXT, created_at TEXT NOT NULL);
        CREATE TABLE followed_artists (channel_id TEXT PRIMARY KEY, name TEXT NOT NULL, auto_queue INTEGER NOT NULL DEFAULT 0, last_synced_at TEXT, created_at TEXT NOT NULL);
        CREATE TABLE events (id INTEGER PRIMARY KEY, created_at TEXT NOT NULL, song TEXT NOT NULL, kind TEXT NOT NULL, detail TEXT NOT NULL DEFAULT '');
        CREATE TABLE scheduled_tasks (name TEXT PRIMARY KEY, interval_hours INTEGER NOT NULL, last_run TEXT);
        CREATE TABLE auth_user (id INTEGER PRIMARY KEY CHECK (id = 1), username TEXT NOT NULL, password_hash TEXT NOT NULL, salt TEXT NOT NULL, api_key TEXT NOT NULL, api_key_rotated INTEGER NOT NULL DEFAULT 0, session_secret TEXT NOT NULL DEFAULT '', updated_at TEXT NOT NULL);
        CREATE TABLE auth_sessions (token_hash TEXT PRIMARY KEY, created_at TEXT NOT NULL, expires_at TEXT NOT NULL, last_seen_at TEXT NOT NULL);
        INSERT INTO songs (id, video_id, artist_key, title_key, artist, title, album)
            VALUES (1, 'v1', 'a', 'em oi cu vui 1', 'Artist A', 'Em ơi cứ vui', ''),
                   (2, 'v2', 'b', 'em oi cu vui 2', 'Artist B', 'Em oi cu vui', '');
        INSERT INTO songs_fts(rowid, artist, title, album)
            SELECT id, artist, title, COALESCE(album, '') FROM songs;
        PRAGMA user_version = 19;
        """
    )
    conn.close()

    lib = Library(db, tmp_path / "archive.txt")
    assert sqlite3.connect(db).execute("PRAGMA user_version").fetchone()[0] == LATEST_VERSION
    assert lib.search_song_ids("Em oi cu vui") == {1, 2}
    assert lib.search_song_ids("Em ơi cứ vui") == {1, 2}


def test_is_owned_matches_diacritics_bilingual_and_stage_names(library):
    library.mark_owned("v1", "Sơn Tùng M-TP", "Âm Thầm Bên Em", "sp1")
    library.mark_owned("v2", "BLACKPINK", "뚜두뚜두(DDU-DU DDU-DU)", "sp2")
    library.mark_owned("v3", "SOOBIN", "Anh Đã Quen Với Cô Đơn", "sp3")

    assert library.is_owned("dz:1", "Son Tung M-TP", "Âm Thầm Bên Em")
    assert library.is_owned("dz:2", "BLACKPINK", "DDU-DU DDU-DU")
    assert library.is_owned("dz:3", "Soobin Hoàng Sơn", "Anh Đã Quen Với Cô Đơn")

    assert not library.is_owned("dz:4", "Son Tung M-TP", "Âm Thầm Bên Em (Remix)")
    assert not library.is_owned("dz:5", "Other Artist", "DDU-DU DDU-DU")


def test_add_to_library_deduplicates_deezer_single_onto_owned_album_track(library):
    owned = library.add_to_library(
        "Sơn Tùng M-TP",
        "Âm Thầm Bên Em",
        album="m-tp M-TP",
        video_id="yt_atbe",
    )
    library.set_song_audio_path(owned.id, "/music/Sơn Tùng M-TP - Âm Thầm Bên Em.m4a")

    deduped = library.add_to_library(
        "Son Tung M-TP",
        "Âm Thầm Bên Em",
        album="Âm Thầm Bên Em",
        album_type="single",
        video_id="dz:2468310955",
    )
    assert deduped.id == owned.id
    assert len(library.list_songs()) == 1


def test_migrate_v20_to_v21_creates_artist_covers_and_upserts(tmp_path):
    from keo.library import LATEST_VERSION

    db = tmp_path / "legacy20.db"
    conn = sqlite3.connect(db)
    conn.executescript(
        """
        CREATE TABLE history_pulls (id INTEGER PRIMARY KEY, started_at TEXT NOT NULL, status TEXT NOT NULL, error TEXT);
        CREATE TABLE history_items (id INTEGER PRIMARY KEY, pull_id INTEGER NOT NULL, video_id TEXT NOT NULL, artist TEXT NOT NULL, title TEXT NOT NULL, played_label TEXT NOT NULL);
        CREATE TABLE songs (
            id INTEGER PRIMARY KEY, video_id TEXT UNIQUE, artist_key TEXT NOT NULL,
            title_key TEXT NOT NULL, spotify_id TEXT UNIQUE, artist TEXT NOT NULL,
            title TEXT NOT NULL, audio_path TEXT, audio_mtime REAL, audio_size INTEGER,
            audio_card TEXT, audio_details TEXT, has_cover INTEGER, album TEXT,
            album_key TEXT NOT NULL DEFAULT '', album_artist TEXT, mb_release_group_id TEXT,
            cover_url TEXT, album_type TEXT, track_number INTEGER, disc_number INTEGER,
            file_state TEXT NOT NULL DEFAULT 'bookmarked', tag_schema_version INTEGER NOT NULL DEFAULT 0,
            UNIQUE (artist_key, title_key, album_key)
        );
        CREATE VIRTUAL TABLE songs_fts USING fts5(artist, title, album, tokenize='unicode61 remove_diacritics 2');
        CREATE TABLE jobs (
            id INTEGER PRIMARY KEY, video_id TEXT NOT NULL, artist TEXT NOT NULL,
            title TEXT NOT NULL, spotify_url TEXT, spotify_id TEXT,
            status TEXT NOT NULL, source TEXT NOT NULL, error TEXT,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL, format TEXT, premium INTEGER,
            retry_count INTEGER NOT NULL DEFAULT 0, next_retry_at TEXT
        );
        CREATE TABLE recycle_entries (recycle_name TEXT PRIMARY KEY, original_rel_path TEXT NOT NULL, deleted_at TEXT NOT NULL, size INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE review (
            video_id TEXT PRIMARY KEY, heard_artist TEXT NOT NULL, heard_title TEXT NOT NULL,
            candidate_artist TEXT, candidate_title TEXT, spotify_url TEXT, spotify_id TEXT,
            reason TEXT NOT NULL, created_at TEXT NOT NULL, source_type TEXT, source_label TEXT,
            played_label TEXT, thumbnail_url TEXT
        );
        CREATE TABLE dismissed (video_id TEXT PRIMARY KEY, artist TEXT NOT NULL DEFAULT '', title TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL);
        CREATE TABLE watched_playlists (playlist_id TEXT PRIMARY KEY, title TEXT NOT NULL, auto_queue INTEGER NOT NULL DEFAULT 0, last_synced_at TEXT, created_at TEXT NOT NULL);
        CREATE TABLE followed_artists (channel_id TEXT PRIMARY KEY, name TEXT NOT NULL, auto_queue INTEGER NOT NULL DEFAULT 0, last_synced_at TEXT, created_at TEXT NOT NULL);
        CREATE TABLE events (id INTEGER PRIMARY KEY, created_at TEXT NOT NULL, song TEXT NOT NULL, kind TEXT NOT NULL, detail TEXT NOT NULL DEFAULT '');
        CREATE TABLE scheduled_tasks (name TEXT PRIMARY KEY, interval_hours INTEGER NOT NULL, last_run TEXT);
        CREATE TABLE auth_user (id INTEGER PRIMARY KEY CHECK (id = 1), username TEXT NOT NULL, password_hash TEXT NOT NULL, salt TEXT NOT NULL, api_key TEXT NOT NULL, api_key_rotated INTEGER NOT NULL DEFAULT 0, session_secret TEXT NOT NULL DEFAULT '', updated_at TEXT NOT NULL);
        CREATE TABLE auth_sessions (token_hash TEXT PRIMARY KEY, created_at TEXT NOT NULL, expires_at TEXT NOT NULL, last_seen_at TEXT NOT NULL);
        INSERT INTO songs (id, video_id, artist_key, title_key, artist, title, album)
            VALUES (1, 'v1', 'amee', 'mong yu', 'Amee', 'Mộng Yu', 'MỘNGMEE');
        PRAGMA user_version = 20;
        """
    )
    conn.close()

    lib = Library(db, tmp_path / "archive.txt")
    assert sqlite3.connect(db).execute("PRAGMA user_version").fetchone()[0] == LATEST_VERSION
    assert len(lib.list_songs()) == 1
    assert lib.get_artist_covers() == {}

    lib.set_artist_cover("amee", "Amee", "https://cdn-images.dzcdn.net/images/artist/abc/250x250.jpg")
    covers = lib.get_artist_covers()
    assert "amee" in covers
    assert covers["amee"][0] == "https://cdn-images.dzcdn.net/images/artist/abc/250x250.jpg"
    assert covers["amee"][1]

    lib.set_artist_cover("amee", "AMEE", "https://cdn-images.dzcdn.net/images/artist/xyz/250x250.jpg")
    assert lib.get_artist_covers()["amee"][0] == "https://cdn-images.dzcdn.net/images/artist/xyz/250x250.jpg"


def test_add_to_library_merges_subtitle_variant_album_and_replaces_bookmark(tmp_path):
    lib = Library(tmp_path / "lib.db", tmp_path / "archive.txt")
    owned = lib.upsert_scanned_song(
        "Wren Evans (ft. itsnk)",
        "Phóng Đổ Tim Em",
        "/music/Wren Evans (ft. itsnk)/Loi Choi/Phóng Đổ Tim Em.m4a",
        album="Loi Choi",
    )
    with lib._db:
        lib._db.execute("UPDATE songs SET video_id = 'tSZOXnZzJEM' WHERE id = ?", (owned.id,))

    merged = lib.add_to_library(
        "Wren Evans",
        "Phóng Đổ Tim Em",
        album="LOI CHOI: The Neo Pop Punk",
        album_type="album",
        deezer_album_id="524085362",
        video_id="dz:2586071822",
        track_number=1,
        disc_number=1,
    )
    songs = lib.list_songs()
    assert len(songs) == 1
    assert merged.id == owned.id
    assert merged.video_id == "tSZOXnZzJEM"
    assert merged.audio_path == "/music/Wren Evans (ft. itsnk)/Loi Choi/Phóng Đổ Tim Em.m4a"
    assert merged.album == "LOI CHOI: The Neo Pop Punk"
    assert merged.deezer_album_id == "524085362"
    assert merged.track_number == 1

    # Reverse order: bookmark exists first, then sync/add finds unlinked on-disk track
    lib2 = Library(tmp_path / "lib2.db", tmp_path / "archive2.txt")
    lib2.add_to_library(
        "Wren Evans",
        "Phóng Đổ Tim Em",
        album="LOI CHOI: The Neo Pop Punk",
        album_type="album",
        deezer_album_id="524085362",
        video_id="dz:2586071822",
        track_number=1,
        disc_number=1,
    )
    owned2 = lib2.upsert_scanned_song(
        "Wren Evans (ft. itsnk)",
        "Phóng Đổ Tim Em",
        "/music/a.m4a",
        album="Loi Choi",
    )
    with lib2._db:
        lib2._db.execute("UPDATE songs SET video_id = 'tSZOXnZzJEM' WHERE id = ?", (owned2.id,))
    merged2 = lib2.add_to_library(
        "Wren Evans",
        "Phóng Đổ Tim Em",
        album="LOI CHOI: The Neo Pop Punk",
        album_type="album",
        deezer_album_id="524085362",
        video_id="dz:2586071822",
        track_number=1,
        disc_number=1,
    )
    assert len(lib2.list_songs()) == 1
    assert merged2.id == owned2.id
    assert merged2.video_id == "tSZOXnZzJEM"
    assert merged2.audio_path == "/music/a.m4a"
    assert merged2.album == "LOI CHOI: The Neo Pop Punk"
    assert merged2.deezer_album_id == "524085362"


def test_migrate_v21_to_v22_renames_mb_to_deezer_and_merges_split_albums(tmp_path):
    from keo.library import LATEST_VERSION

    db = tmp_path / "legacy21.db"
    conn = sqlite3.connect(db)
    conn.executescript(
        """
        CREATE TABLE history_pulls (id INTEGER PRIMARY KEY, started_at TEXT NOT NULL, status TEXT NOT NULL, error TEXT);
        CREATE TABLE history_items (id INTEGER PRIMARY KEY, pull_id INTEGER NOT NULL, video_id TEXT NOT NULL, artist TEXT NOT NULL, title TEXT NOT NULL, played_label TEXT NOT NULL);
        CREATE TABLE songs (
            id INTEGER PRIMARY KEY, video_id TEXT UNIQUE, artist_key TEXT NOT NULL,
            title_key TEXT NOT NULL, spotify_id TEXT UNIQUE, artist TEXT NOT NULL,
            title TEXT NOT NULL, audio_path TEXT, audio_mtime REAL, audio_size INTEGER,
            audio_card TEXT, audio_details TEXT, has_cover INTEGER, album TEXT,
            album_key TEXT NOT NULL DEFAULT '', album_artist TEXT, mb_release_group_id TEXT,
            cover_url TEXT, album_type TEXT, track_number INTEGER, disc_number INTEGER,
            file_state TEXT NOT NULL DEFAULT 'bookmarked', tag_schema_version INTEGER NOT NULL DEFAULT 0,
            UNIQUE (artist_key, title_key, album_key)
        );
        CREATE VIRTUAL TABLE songs_fts USING fts5(artist, title, album, tokenize='unicode61 remove_diacritics 2');
        CREATE TABLE jobs (
            id INTEGER PRIMARY KEY, video_id TEXT NOT NULL, artist TEXT NOT NULL,
            title TEXT NOT NULL, spotify_url TEXT, spotify_id TEXT,
            status TEXT NOT NULL, source TEXT NOT NULL, error TEXT,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL, format TEXT, premium INTEGER,
            retry_count INTEGER NOT NULL DEFAULT 0, next_retry_at TEXT
        );
        CREATE TABLE recycle_entries (recycle_name TEXT PRIMARY KEY, original_rel_path TEXT NOT NULL, deleted_at TEXT NOT NULL, size INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE review (
            video_id TEXT PRIMARY KEY, heard_artist TEXT NOT NULL, heard_title TEXT NOT NULL,
            candidate_artist TEXT, candidate_title TEXT, spotify_url TEXT, spotify_id TEXT,
            reason TEXT NOT NULL, created_at TEXT NOT NULL, source_type TEXT, source_label TEXT,
            played_label TEXT, thumbnail_url TEXT
        );
        CREATE TABLE dismissed (video_id TEXT PRIMARY KEY, artist TEXT NOT NULL DEFAULT '', title TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL);
        CREATE TABLE watched_playlists (playlist_id TEXT PRIMARY KEY, title TEXT NOT NULL, auto_queue INTEGER NOT NULL DEFAULT 0, last_synced_at TEXT, created_at TEXT NOT NULL);
        CREATE TABLE followed_artists (channel_id TEXT PRIMARY KEY, name TEXT NOT NULL, auto_queue INTEGER NOT NULL DEFAULT 0, last_synced_at TEXT, created_at TEXT NOT NULL);
        CREATE TABLE events (id INTEGER PRIMARY KEY, created_at TEXT NOT NULL, song TEXT NOT NULL, kind TEXT NOT NULL, detail TEXT NOT NULL DEFAULT '');
        CREATE TABLE scheduled_tasks (name TEXT PRIMARY KEY, interval_hours INTEGER NOT NULL, last_run TEXT);
        CREATE TABLE auth_user (id INTEGER PRIMARY KEY CHECK (id = 1), username TEXT NOT NULL, password_hash TEXT NOT NULL, salt TEXT NOT NULL, api_key TEXT NOT NULL, api_key_rotated INTEGER NOT NULL DEFAULT 0, session_secret TEXT NOT NULL DEFAULT '', updated_at TEXT NOT NULL);
        CREATE TABLE auth_sessions (token_hash TEXT PRIMARY KEY, created_at TEXT NOT NULL, expires_at TEXT NOT NULL, last_seen_at TEXT NOT NULL);
        CREATE TABLE artist_covers (artist_key TEXT PRIMARY KEY, artist_name TEXT NOT NULL, cover_url TEXT NOT NULL DEFAULT '', fetched_at TEXT NOT NULL);
        INSERT INTO songs (id, video_id, artist_key, title_key, artist, title, album, album_key, mb_release_group_id, album_type, track_number, disc_number, file_state, audio_path)
            VALUES
            (190, 'tSZOXnZzJEM', 'wren evans (ft. itsnk)', 'phóng đổ tim em', 'Wren Evans (ft. itsnk)', 'Phóng Đổ Tim Em', 'Loi Choi', 'loi choi', NULL, NULL, NULL, NULL, 'on_disk', '/music/Wren Evans (ft. itsnk)/Loi Choi/Phóng Đổ Tim Em.m4a'),
            (513, 'mb:2586071822', 'wren evans', 'phóng đổ tim em', 'Wren Evans', 'Phóng Đổ Tim Em', 'LOI CHOI: The Neo Pop Punk', 'loi choi the neo pop punk', '524085362', 'album', 1, 1, 'bookmarked', NULL),
            (514, 'mb:2586071832', 'wren evans', 'call me', 'Wren Evans', 'Call Me', 'LOI CHOI: The Neo Pop Punk', 'loi choi the neo pop punk', '524085362', 'album', 2, 1, 'bookmarked', NULL);
        INSERT INTO jobs (id, video_id, artist, title, status, source, created_at, updated_at)
            VALUES (1, 'mb:2586071832', 'Wren Evans', 'Call Me', 'queued', 'library', '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z');
        PRAGMA user_version = 21;
        """
    )
    conn.close()

    lib = Library(db, tmp_path / "archive.txt")
    check = sqlite3.connect(db)
    assert check.execute("PRAGMA user_version").fetchone()[0] == LATEST_VERSION
    assert LATEST_VERSION >= 22
    cols = {r[1] for r in check.execute("PRAGMA table_info(songs)").fetchall()}
    assert "deezer_album_id" in cols
    assert "mb_release_group_id" not in cols
    assert check.execute("SELECT COUNT(*) FROM songs WHERE video_id LIKE 'mb:%'").fetchone()[0] == 0
    assert check.execute("SELECT COUNT(*) FROM jobs WHERE video_id LIKE 'mb:%'").fetchone()[0] == 0
    assert check.execute("SELECT video_id FROM jobs WHERE id = 1").fetchone()[0] == "dz:2586071832"

    songs = lib.list_songs()
    assert len(songs) == 2
    by_vid = {s.video_id: s for s in songs}
    assert "tSZOXnZzJEM" in by_vid
    assert "dz:2586071832" in by_vid
    merged = by_vid["tSZOXnZzJEM"]
    assert merged.file_state == "on_disk"
    assert merged.album == "LOI CHOI: The Neo Pop Punk"
    assert merged.deezer_album_id == "524085362"
    assert merged.track_number == 1
    check.close()


def test_is_owned_matches_subsequence_title_and_compilation_album_hint(tmp_path):
    lib = Library(tmp_path / "lib.db", tmp_path / "archive.txt")
    lib.add_to_library(
        "Bich Phuong",
        "Nói Thương Nhau Đừng Làm Trái Tim Em Đau",
        album="Dramatic",
        video_id="dz:589612292",
    )
    assert lib.is_owned(
        "eCT23Hsz3Ys",
        "Phúc Du",
        "NÓI THƯƠNG NHAU THÌ ĐỪNG LÀM TRÁI TIM EM ĐAU",
        album="THE BEST OF MUSIC - BÍCH PHƯƠNG",
    )
    # Without matching artist or album hint, different artist must not match
    assert not lib.is_owned(
        "eCT23Hsz3Ys",
        "Phúc Du",
        "NÓI THƯƠNG NHAU THÌ ĐỪNG LÀM TRÁI TIM EM ĐAU",
    )
    # Remix edition must not match studio track even with album hint
    assert not lib.is_owned(
        "eCT23Hsz3Ys",
        "Phúc Du",
        "NÓI THƯƠNG NHAU THÌ ĐỪNG LÀM TRÁI TIM EM ĐAU (Remix)",
        album="THE BEST OF MUSIC - BÍCH PHƯƠNG",
    )


def test_add_to_library_and_mark_owned_prune_matching_review_rows(tmp_path):
    lib = Library(tmp_path / "lib.db", tmp_path / "archive.txt")
    lib.add_review(
        "eCT23Hsz3Ys",
        "Phúc Du",
        "NÓI THƯƠNG NHAU THÌ ĐỪNG LÀM TRÁI TIM EM ĐAU",
        reason="pending",
        heard_album="THE BEST OF MUSIC - BÍCH PHƯƠNG",
    )
    lib.add_review(
        "other_vid",
        "TWICE",
        "CHEER UP",
        reason="pending",
        heard_album="PAGE TWO",
    )
    lib.add_to_library(
        "Bich Phuong",
        "Nói Thương Nhau Đừng Làm Trái Tim Em Đau",
        album="Dramatic",
        video_id="dz:589612292",
    )
    assert lib.get_review("eCT23Hsz3Ys") is None
    assert lib.get_review("other_vid") is not None

    lib.mark_owned("dz:999", "TWICE", "CHEER UP", None)
    assert lib.get_review("other_vid") is None


def test_migrate_v22_to_v23_adds_heard_album_preserving_review_rows(tmp_path):
    from keo.library import LATEST_VERSION

    db = tmp_path / "legacy22.db"
    lib = Library(db, tmp_path / "archive.txt")
    with lib._db:
        lib._db.execute("DROP TABLE review")
        lib._db.execute(
            """
            CREATE TABLE review (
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
                thumbnail_url TEXT
            )
            """
        )
        lib._db.execute(
            "INSERT INTO review (video_id, heard_artist, heard_title, reason, created_at)"
            " VALUES ('v1', 'Phúc Du', 'NÓI THƯƠNG NHAU THÌ ĐỪNG LÀM TRÁI TIM EM ĐAU', 'pending', '2026-01-01T00:00:00Z')"
        )
        lib._db.execute("PRAGMA user_version = 22")
    lib._db.close()

    migrated = Library(db, tmp_path / "archive.txt")
    row = migrated.get_review("v1")
    assert row is not None
    assert row.heard_artist == "Phúc Du"
    assert row.heard_album is None
    assert migrated._db.execute("PRAGMA user_version").fetchone()[0] == LATEST_VERSION
    migrated._db.close()


def test_migrate_from_v23_adds_year_and_genre_preserving_songs(tmp_path):
    from keo.library import LATEST_VERSION

    db = tmp_path / "keo.db"
    lib = Library(db, tmp_path / "archive.txt")
    song = lib.add_to_library("SOOBIN", "Heyyy", album="BẬT NÓ LÊN", video_id="v_y1")
    with lib._db:
        # Simulate a v23 database before year/genre existed by checking migration idempotency
        lib._db.execute("PRAGMA user_version = 23")
    lib._db.close()

    migrated = Library(db, tmp_path / "archive.txt")
    assert migrated._db.execute("PRAGMA user_version").fetchone()[0] == LATEST_VERSION
    loaded = migrated.get_song(song.id)
    assert loaded is not None
    assert loaded.year is None
    assert loaded.genre is None

    updated = migrated.add_to_library(
        "SOOBIN", "Heyyy", album="BẬT NÓ LÊN", video_id="v_y1", year="2024", genre="Pop"
    )
    assert updated.year == "2024"
    assert updated.genre == "Pop"
    migrated._db.close()


def test_migrate_v24_to_v25_preserves_events_and_tasks(tmp_path):
    from keo.library import LATEST_VERSION

    db = tmp_path / "keo.db"
    lib = Library(db, tmp_path / "archive.txt")
    with lib._db:
        lib._db.execute("DROP TABLE events")
        lib._db.execute(
            "CREATE TABLE events ("
            " id INTEGER PRIMARY KEY,"
            " created_at TEXT NOT NULL,"
            " song TEXT NOT NULL,"
            " kind TEXT NOT NULL,"
            " detail TEXT NOT NULL DEFAULT ''"
            ")"
        )
        lib._db.execute(
            "INSERT INTO events (created_at, song, kind, detail)"
            " VALUES ('2026-12-01T00:00:00+00:00', 'A - B', 'downloaded', 'yt-dlp')"
        )
        lib._db.execute("DROP TABLE scheduled_tasks")
        lib._db.execute(
            "CREATE TABLE scheduled_tasks ("
            " name TEXT PRIMARY KEY,"
            " interval_hours INTEGER NOT NULL,"
            " last_run TEXT"
            ")"
        )
        lib._db.execute(
            "INSERT INTO scheduled_tasks (name, interval_hours, last_run)"
            " VALUES ('housekeeping', 24, '2026-12-01T00:00:00+00:00')"
        )
        lib._db.execute("PRAGMA user_version = 24")
    lib._db.close()

    migrated = Library(db, tmp_path / "archive.txt")
    assert migrated.schema_version() == LATEST_VERSION
    events, total = migrated.query_events()
    assert total == 1
    assert events[0].song == "A - B"
    assert events[0].level == "info"
    assert events[0].component == "activity"

    tasks = {t.name: t for t in migrated.list_tasks()}
    assert tasks["housekeeping"].last_run == "2026-12-01T00:00:00+00:00"
    assert tasks["housekeeping"].last_duration_ms is None
    assert tasks["housekeeping"].last_summary == ""

    migrated.record_event("Worker", "backoff", "rate limit", level="warn", component="worker")
    migrated.record_event("Login", "rate_limited", "127.0.0.1", level="error", component="auth")
    filtered, ftotal = migrated.query_events(level="warn", component="worker")
    assert ftotal == 1
    assert filtered[0].kind == "backoff"

    page1, ptotal = migrated.query_events(limit=2, offset=0)
    page2, _ = migrated.query_events(limit=2, offset=2)
    assert ptotal == 3
    assert len(page1) == 2
    assert len(page2) == 1

    cleared = migrated.clear_events()
    assert cleared == 3
    assert migrated.query_events()[1] == 0
    migrated._db.close()


def test_daily_download_stats_empty_and_populated(library):
    empty = library.daily_download_stats(days=14)
    assert len(empty) == 14
    today_str = library._db.execute("SELECT date('now', 'localtime')").fetchone()[0]
    assert empty[-1]["date"] == today_str
    assert all(p["downloaded"] == 0 and p["failed"] == 0 for p in empty)

    library.record_event("A - One", "downloaded", "yt-dlp")
    library.record_event("A - Two", "downloaded", "yt-dlp")
    library.record_event("A - Fail", "failed", "boom")
    library.record_event("A - Queued", "queued", "manual")

    populated = library.daily_download_stats(days=14)
    assert populated[-1] == {"date": today_str, "downloaded": 2, "failed": 1}
    assert sum(p["downloaded"] for p in populated) == 2
    assert sum(p["failed"] for p in populated) == 1


def test_format_breakdown_empty_and_populated(library):
    assert library.format_breakdown() == []

    tracks = [
        ("v1", "A", "One", "/music/a1.opus", "Opus · 160 kbps", 1000),
        ("v2", "A", "Two", "/music/a2.opus", "Opus · 160 kbps", 2000),
        ("v3", "A", "Three", "/music/a3.m4a", "AAC · 256 kbps", 3000),
        ("v4", "A", "Four", "/music/a4.flac", "FLAC · 900 kbps", 5000),
        ("v5", "A", "Five", "/music/a5.mp3", "MP3 · 320 kbps", 4000),
    ]
    for vid, artist, title, path, card, size in tracks:
        library.mark_owned(vid, artist, title, None)
        song = library.get_song_by_identifier("video", vid)
        library.set_audio_cache(
            song.id,
            audio_path=path,
            mtime=1.0,
            size=size,
            card=card,
            details=(),
            has_cover=False,
        )

    # Bookmarked row (no audio_path) and missing row must be excluded
    library.add_to_library("A", "Bookmarked", video_id="v6")
    library.mark_owned("v7", "A", "Missing", None)
    missing = library.get_song_by_identifier("video", "v7")
    library.set_song_audio_path(missing.id, None, file_state="missing")

    breakdown = library.format_breakdown()
    assert [b["label"] for b in breakdown] == ["Opus", "FLAC", "M4A", "Other"]
    by_label = {b["label"]: b for b in breakdown}
    assert by_label["Opus"] == {"label": "Opus", "count": 2, "bytes": 3000, "percent": 40}
    assert by_label["M4A"] == {"label": "M4A", "count": 1, "bytes": 3000, "percent": 20}
    assert by_label["FLAC"] == {"label": "FLAC", "count": 1, "bytes": 5000, "percent": 20}
    assert by_label["Other"] == {"label": "Other", "count": 1, "bytes": 4000, "percent": 20}


def test_has_audio_on_disk_is_album_scoped_for_existing_rows(library):
    library.add_to_library("RPT MCK", "Ai Mới Là Kẻ Xấu Xa", album="HVL", video_id="dz:hvl1")
    library.set_audio_path("dz:hvl1", "/music/RPT MCK/HVL/14 - Ai Mới Là Kẻ Xấu Xa.m4a")
    library.add_to_library("RPT MCK", "Ai Mới Là Kẻ Xấu Xa", album="99%", video_id="dz:99p1")

    assert library.has_audio_on_disk("dz:99p1", "RPT MCK", "Ai Mới Là Kẻ Xấu Xa") is False
    assert library.has_audio_on_disk("dz:hvl1", "RPT MCK", "Ai Mới Là Kẻ Xấu Xa") is True
    # Unknown video_id (e.g. Review/Search) keeps artist+title dedup.
    assert library.has_audio_on_disk("new_vid", "RPT MCK", "Ai Mới Là Kẻ Xấu Xa") is True

    library.set_audio_path("dz:99p1", "/music/RPT MCK/99%/13 - Ai Mới Là Kẻ Xấu Xa.m4a")
    assert library.has_audio_on_disk("dz:99p1", "RPT MCK", "Ai Mới Là Kẻ Xấu Xa") is True




