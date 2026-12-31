import subprocess
from pathlib import Path

from keo.audio_info import AudioView
from keo.jobs import Worker

URL = "https://open.spotify.com/track/sp1"


def test_two_jobs_are_one_library_song(logged_in, library):
    library.enqueue("vid1", "Hà An Huy", "Như Một Người Rưng", source="manual", spotify_id="sp1", spotify_url=URL)
    library.enqueue("vid2", "OSAD", "Như Một Người Rưng", source="manual", spotify_id="sp1", spotify_url=URL)
    rows = logged_in.get("/api/library").json()["rows"]
    assert sum(1 for r in rows if r["title"] == "Như Một Người Rưng") == 1
    song = logged_in.get("/api/library/spotify/sp1").json()
    job_lines = "\n".join(j["line"] for j in song["jobs"])
    assert "Hà An Huy" in job_lines
    assert "OSAD" in job_lines


def test_job_without_spotify_has_api_detail(logged_in, library):
    library.enqueue("vid1", "Đen", "No Match", source="manual")
    res = logged_in.get("/api/library/video/vid1")
    assert res.status_code == 200
    assert res.json()["song"]["kind"] == "video"
    assert res.json()["song"]["ident"] == "vid1"


def test_missing_audio_path_does_not_guess_by_title(logged_in, library, tmp_path):
    library.mark_owned("vid1", "Artist A", "Intro", "sp1")
    job = library.enqueue("vid1", "Artist A", "Intro", source="manual", spotify_id="sp1", spotify_url=URL)
    library.claim_next()
    library.finish(job.id, ok=True)
    other = tmp_path / "music" / "Artist B - Intro.opus"
    other.write_bytes(b"other-artist-song")
    song = logged_in.get("/api/library/spotify/sp1").json()["song"]
    assert song["label"] == "Missing"
    assert library.audio_path("sp1") is None

    # Deleting the missing song must not move another artist's file to .recycle
    del_res = logged_in.delete("/api/library/spotify/sp1?scope=library")
    assert del_res.status_code == 200
    assert other.is_file()
    assert not (tmp_path / "music" / ".recycle" / "Artist B - Intro.opus").exists()


def test_two_title_matches_are_not_saved(logged_in, library, tmp_path):
    library.mark_owned("vid1", "A", "Same", "sp1")
    job = library.enqueue("vid1", "A", "Same", source="manual", spotify_id="sp1", spotify_url=URL)
    library.claim_next()
    library.finish(job.id, ok=True)
    (tmp_path / "music" / "A - Same.opus").write_bytes(b"a")
    (tmp_path / "music" / "B - Same.opus").write_bytes(b"b")
    song = logged_in.get("/api/library/spotify/sp1").json()["song"]
    assert song["label"] == "Missing"
    assert library.audio_path("sp1") is None


def test_queued_song_is_yellow_even_with_a_file(logged_in, library, tmp_path):
    library.mark_owned("vid1", "A", "Song", "sp1")
    audio = tmp_path / "music" / "A - Song.opus"
    audio.write_bytes(b"song")
    library.set_audio_path("sp1", str(audio))
    library.enqueue("vid1", "A", "Song", source="manual", spotify_id="sp1", spotify_url=URL)
    rows = logged_in.get("/api/library").json()["rows"]
    assert rows[0]["color"] == "yellow"
    assert rows[0]["label"] == "queued"


def test_delete_clears_the_file_and_the_lock(logged_in, library, worker, tmp_path):
    library.mark_owned("vid1", "A", "Song", "sp1")
    job = library.enqueue("vid1", "A", "Song", source="manual", spotify_id="sp1", spotify_url=URL)
    library.claim_next()
    library.finish(job.id, ok=True)
    audio = tmp_path / "music" / "A - Song.opus"
    audio.write_bytes(b"song")
    audio.with_suffix(".lrc").write_text("words", encoding="utf-8")
    library.set_audio_path("sp1", str(audio))
    response = logged_in.delete("/api/library/spotify/sp1")
    assert response.status_code == 200
    assert not audio.exists()
    assert not audio.with_suffix(".lrc").exists()
    assert library.get_job(1) is not None
    assert logged_in.get("/api/library").json()["rows"][0]["label"] == "Missing"
    assert worker.submit("vid1", "A", "Song", spotify_url=URL, spotify_id="sp1") is not None


def test_remove_file_scope_keeps_the_job(logged_in, library, tmp_path):
    library.mark_owned("vid1", "A", "Song", "sp1")
    job = library.enqueue("vid1", "A", "Song", source="manual", spotify_id="sp1", spotify_url=URL)
    library.claim_next()
    library.finish(job.id, ok=True)
    audio = tmp_path / "music" / "A - Song.opus"
    audio.write_bytes(b"song")
    library.set_audio_path("sp1", str(audio))
    response = logged_in.delete("/api/library/spotify/sp1?scope=file")
    assert response.status_code == 200
    assert not audio.exists()
    assert library.get_job(job.id) is not None
    assert logged_in.get("/api/library").json()["rows"][0]["label"] == "Missing"


def test_remove_from_library_drops_the_card(logged_in, library, tmp_path):
    library.mark_owned("vid1", "A", "Only This Title", "sp1")
    job = library.enqueue(
        "vid1", "A", "Only This Title", source="manual", spotify_id="sp1", spotify_url=URL,
    )
    library.claim_next()
    library.finish(job.id, ok=True)
    audio = tmp_path / "music" / "A - Only This Title.opus"
    audio.write_bytes(b"song")
    audio.with_suffix(".lrc").write_text("words", encoding="utf-8")
    library.set_audio_path("sp1", str(audio))
    other = library.enqueue("vid2", "B", "Other Song", source="manual", spotify_id="sp2", spotify_url=URL)
    response = logged_in.delete("/api/library/spotify/sp1?scope=library")
    assert response.status_code == 200
    assert not audio.exists()
    assert not audio.with_suffix(".lrc").exists()
    assert library.get_job(job.id) is None
    assert library.get_job(other.id) is not None
    titles = [r["title"] for r in logged_in.get("/api/library").json()["rows"]]
    assert "Only This Title" not in titles
    assert "Other Song" in titles


def test_remove_from_library_without_a_file(logged_in, library):
    library.mark_owned("vid1", "A", "Only This Title", "sp1")
    job = library.enqueue(
        "vid1", "A", "Only This Title", source="manual", spotify_id="sp1", spotify_url=URL,
    )
    library.claim_next()
    library.finish(job.id, ok=True)
    response = logged_in.delete("/api/library/spotify/sp1?scope=library")
    assert response.status_code == 200
    assert library.get_job(job.id) is None
    assert logged_in.get("/api/library").json()["rows"] == []


def test_remove_from_library_refuses_a_queued_job(logged_in, library, tmp_path):
    library.mark_owned("vid1", "A", "Song", "sp1")
    job = library.enqueue("vid1", "A", "Song", source="manual", spotify_id="sp1", spotify_url=URL)
    audio = tmp_path / "music" / "A - Song.opus"
    audio.write_bytes(b"song")
    library.set_audio_path("sp1", str(audio))
    library._archive_path.write_text(URL + "\n", encoding="utf-8")
    response = logged_in.delete("/api/library/spotify/sp1?scope=library")
    assert response.status_code == 409
    assert "This song is still downloading." in response.text
    assert audio.read_bytes() == b"song"
    assert URL in library._archive_path.read_text(encoding="utf-8")
    assert library.get_job(job.id).status == "queued"
    assert library.has_spotify("sp1")


def test_delete_refuses_a_path_outside_the_music_folder(logged_in, library, tmp_path):
    library.mark_owned("vid1", "A", "Song", "sp1")
    library.enqueue("vid1", "A", "Song", source="manual", spotify_id="sp1", spotify_url=URL)
    outside = tmp_path / "outside.opus"
    outside.write_bytes(b"keep")
    library.set_audio_path("sp1", str(outside))
    library._archive_path.write_text(URL + "\n", encoding="utf-8")
    response = logged_in.delete("/api/library/spotify/sp1")
    assert response.status_code == 400
    assert outside.read_bytes() == b"keep"
    assert URL in library._archive_path.read_text(encoding="utf-8")
    assert library.has_spotify("sp1")


def test_dashboard_links_a_failed_song(logged_in, library):
    job = library.enqueue("vid1", "Đen", "Broken", source="manual", spotify_id="sp9", spotify_url=URL)
    library.finish(job.id, ok=False, error="boom")
    attention = logged_in.get("/api/dashboard").json()["attention"]
    assert attention == [{"href": "/library/video/vid1", "artist": "Đen", "title": "Broken"}]


def test_download_stores_one_new_file(library, spotdl, tmp_path, cookies):
    music = tmp_path / "music"
    music.mkdir()

    def ok_yt(args, **kwargs):
        out = music / "A - Song.mp3"
        out.write_bytes(b"song")
        return subprocess.CompletedProcess(args, 0, stdout=f"{out}\n", stderr="")

    worker = Worker(library, spotdl, music, cookies=cookies, youtube_runner=ok_yt)
    worker.submit("vid1", "A", "Song")
    assert worker.run_once()
    assert library.audio_path("vid1") == str(music / "A - Song.mp3")


def _file(library, tmp_path):
    library.mark_owned("vid1", "A", "Song", "sp1")
    library.enqueue("vid1", "A", "Song", source="manual", spotify_id="sp1", spotify_url=URL)
    audio = tmp_path / "music" / "A - Song.opus"
    audio.write_bytes(b"song")
    library.set_audio_path("sp1", str(audio))


def test_card_and_song_show_probed_audio(logged_in, library, tmp_path, monkeypatch):
    _file(library, tmp_path)
    monkeypatch.setattr(
        "keo.web.routes_library.load",
        lambda path: AudioView(
            "Opus · 251 kbps",
            (
                ("Format", "Opus"),
                ("Bitrate", "251 kbps VBR"),
                ("Sample rate", "48 kHz"),
                ("Channels", "2 · Stereo"),
                ("Duration", "3:42"),
            ),
        ),
    )
    row = logged_in.get("/api/library").json()["rows"][0]
    assert row["quality"] == "Opus · 251 kbps"
    assert row["color"] == "yellow"
    song = logged_in.get("/api/library/spotify/sp1").json()["song"]
    details = dict(song["details"])
    for label in ("Format", "Bitrate", "Sample rate", "Channels", "Duration"):
        assert label in details
    assert details["Bitrate"] == "251 kbps VBR"
    assert "Bit depth" not in details


def test_song_page_shows_bit_depth_for_flac(logged_in, library, tmp_path, monkeypatch):
    _file(library, tmp_path)
    monkeypatch.setattr(
        "keo.web.routes_library.load",
        lambda path: AudioView("FLAC", (("Format", "FLAC"), ("Bit depth", "16 bit"))),
    )
    details = dict(logged_in.get("/api/library/spotify/sp1").json()["song"]["details"])
    assert details["Bit depth"] == "16 bit"


def test_missing_probe_leaves_the_labels_out(logged_in, library, tmp_path, monkeypatch):
    _file(library, tmp_path)
    monkeypatch.setattr("keo.web.routes_library.load", lambda path: None)
    assert logged_in.get("/api/library").json()["rows"][0]["quality"] == ""
    details = dict(logged_in.get("/api/library/spotify/sp1").json()["song"]["details"])
    assert "Sample rate" not in details
    assert "Bit depth" not in details


def test_download_stores_nothing_when_no_file_appears(library, spotdl, tmp_path, cookies):
    music = tmp_path / "music"
    music.mkdir()
    worker = Worker(
        library,
        spotdl,
        music,
        cookies=cookies,
        youtube_runner=lambda args, **kwargs: subprocess.CompletedProcess(args, 0, stdout="", stderr=""),
    )
    worker.submit("vid1", "A", "Song")
    assert worker.run_once()
    assert library.audio_path("vid1") is None


def test_red_spotify_card_has_a_download_button(logged_in, library):
    job = library.enqueue(
        "vid1", "A", "Song", source="manual", spotify_id="sp1", spotify_url=URL,
    )
    library.finish(job.id, ok=False, error="boom")
    row = logged_in.get("/api/library").json()["rows"][0]
    assert row["color"] == "red"
    assert row["kind"] == "spotify"


def test_red_video_card_has_a_download_button(logged_in, library):
    job = library.enqueue("vid1", "Đen", "No Match", source="manual")
    library.finish(job.id, ok=False, error="boom")
    row = logged_in.get("/api/library").json()["rows"][0]
    assert row["kind"] == "video"
    assert row["color"] == "red"


def test_green_card_has_no_download_button(logged_in, library, tmp_path):
    library.mark_owned("vid1", "A", "Song", "sp1")
    job = library.enqueue(
        "vid1", "A", "Song", source="manual", spotify_id="sp1", spotify_url=URL,
    )
    library.finish(job.id, ok=True)
    audio = tmp_path / "music" / "A - Song.opus"
    audio.write_bytes(b"song")
    library.set_audio_path("sp1", str(audio))
    row = logged_in.get("/api/library").json()["rows"][0]
    assert row["color"] == "green"


def test_yellow_card_has_no_download_button(logged_in, library, tmp_path):
    library.mark_owned("vid1", "A", "Song", "sp1")
    library.enqueue("vid1", "A", "Song", source="manual", spotify_id="sp1", spotify_url=URL)
    audio = tmp_path / "music" / "A - Song.opus"
    audio.write_bytes(b"song")
    library.set_audio_path("sp1", str(audio))
    row = logged_in.get("/api/library").json()["rows"][0]
    assert row["color"] == "yellow"


def test_download_retries_a_failed_job_and_clears_the_lock(client, auth, library):
    library.mark_owned("vid1", "A", "Song", "sp1")
    job = library.enqueue(
        "vid1", "A", "Song", source="manual", spotify_id="sp1", spotify_url=URL,
    )
    library.finish(job.id, ok=False, error="boom")
    response = client.post("/api/library/spotify/sp1/download", headers=auth)
    assert response.status_code == 200
    body = response.json()
    assert body["job"]["id"] == job.id
    assert body["job"]["status"] == "queued"
    assert len(library.list_jobs()) == 1
    assert library.has_spotify("sp1") is True
    assert library.get_song_by_identifier("spotify", "sp1").audio_path is None


def test_download_of_a_queued_song_returns_that_job(client, auth, library):
    library.mark_owned("vid1", "A", "Song", "sp1")
    job = library.enqueue(
        "vid1", "A", "Song", source="manual", spotify_id="sp1", spotify_url=URL,
    )
    library._archive_path.write_text(URL + "\n", encoding="utf-8")
    response = client.post("/api/library/spotify/sp1/download", headers=auth)
    assert response.status_code == 200
    assert response.json()["job"]["id"] == job.id
    assert len(library.list_jobs()) == 1
    assert library.has_spotify("sp1") is True
    assert library.is_owned_spotify("sp1") is True


def test_download_of_a_song_on_disk_is_409(client, auth, library, tmp_path):
    library.mark_owned("vid1", "A", "Song", "sp1")
    job = library.enqueue(
        "vid1", "A", "Song", source="manual", spotify_id="sp1", spotify_url=URL,
    )
    library.finish(job.id, ok=True)
    audio = tmp_path / "music" / "A - Song.opus"
    audio.write_bytes(b"song")
    library.set_audio_path("sp1", str(audio))
    response = client.post("/api/library/spotify/sp1/download", headers=auth)
    assert response.status_code == 409
    assert response.json()["detail"] == "The file is already on disk."
    assert len(library.list_jobs()) == 1
    assert library.get_job(job.id).status == "succeeded"


def test_download_queues_a_succeeded_song_whose_file_is_gone(client, auth, library):
    library.mark_owned("vid1", "A", "Song", "sp1")
    job = library.enqueue(
        "vid1", "A", "Song", source="manual", spotify_id="sp1", spotify_url=URL,
    )
    library.finish(job.id, ok=True)
    response = client.post("/api/library/spotify/sp1/download", headers=auth)
    assert response.status_code == 200
    body = response.json()["job"]
    assert body["id"] != job.id
    assert body["status"] == "queued"
    assert body["video_id"] == "vid1"
    assert body["spotify_id"] == "sp1"
    assert body["source"] == "library"
    assert library.has_spotify("sp1") is True
    assert library.get_song_by_identifier("spotify", "sp1").audio_path is None


def test_download_refuses_when_another_song_owns_the_title(client, auth, library, tmp_path):
    library.mark_owned("vid-other", "A", "Song", "sp-other")
    audio = tmp_path / "music" / "A - Song.opus"
    audio.write_bytes(b"song")
    library.set_audio_path("sp-other", str(audio))
    job = library.enqueue(
        "vid1", "A", "Song", source="manual", spotify_id="sp1", spotify_url=URL,
    )
    library.finish(job.id, ok=True)
    response = client.post("/api/library/spotify/sp1/download", headers=auth)
    assert response.status_code == 409
    assert response.json()["detail"] == "Already in the library."
    assert library.get_job(job.id).status == "succeeded"
    assert len(library.list_jobs()) == 1


def test_download_allows_bookmarked_song_in_different_album(client, auth, library, tmp_path):
    library.add_to_library(
        "RPT MCK", "Ai Mới Là Kẻ Xấu Xa", album="HVL", video_id="dz:hvl1"
    )
    audio = tmp_path / "music" / "RPT MCK" / "HVL" / "14 - Ai Mới Là Kẻ Xấu Xa.m4a"
    audio.parent.mkdir(parents=True, exist_ok=True)
    audio.write_bytes(b"song")
    library.set_audio_path("dz:hvl1", str(audio))

    library.add_to_library(
        "RPT MCK", "Ai Mới Là Kẻ Xấu Xa", album="99%", video_id="dz:99p1"
    )

    response = client.post("/api/library/video/dz:99p1/download", headers=auth)
    assert response.status_code == 200
    body = response.json()["job"]
    assert body["status"] == "queued"
    assert body["video_id"] == "dz:99p1"
    assert body["source"] == "library"


def test_unknown_library_song_is_404(client, auth):
    response = client.post("/api/library/spotify/missing/download", headers=auth)
    assert response.status_code == 404
    assert response.json()["detail"] == "Unknown song"


def test_video_download_retries_and_preserves_the_songs_row(client, auth, library):
    library.mark_owned("vid1", "Đen", "No Match", None)
    job = library.enqueue("vid1", "Đen", "No Match", source="manual")
    library.finish(job.id, ok=False, error="boom")
    response = client.post("/api/library/video/vid1/download", headers=auth)
    assert response.status_code == 200
    assert response.json()["job"]["id"] == job.id
    assert response.json()["job"]["status"] == "queued"
    assert library.is_owned("vid1", "Đen", "No Match") is True
    assert library.get_song_by_identifier("video", "vid1").audio_path is None


def test_old_jobs_table_can_queue_a_library_download(tmp_path):
    import sqlite3

    from keo.library import Library

    db = tmp_path / "keo.db"
    connection = sqlite3.connect(db)
    connection.execute(
        "CREATE TABLE jobs ("
        " id INTEGER PRIMARY KEY, video_id TEXT NOT NULL, artist TEXT NOT NULL,"
        " title TEXT NOT NULL, spotify_url TEXT, spotify_id TEXT,"
        " status TEXT NOT NULL CHECK (status IN ('queued', 'running', 'succeeded', 'failed')),"
        " source TEXT NOT NULL CHECK (source IN ('manual', 'history', 'review')),"
        " error TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL)"
    )
    connection.execute(
        "INSERT INTO jobs (video_id, artist, title, status, source, created_at, updated_at)"
        " VALUES ('vid-old', 'A', 'Kept', 'succeeded', 'manual', 't', 't')"
    )
    connection.commit()
    connection.close()
    library = Library(db, tmp_path / "archive.txt")
    job = library.enqueue(
        "vid1", "A", "Song", source="library", spotify_url=URL, spotify_id="sp1",
    )
    assert job.source == "library"
    kept = library.get_job(1)
    assert (kept.title, kept.status, kept.source) == ("Kept", "succeeded", "manual")


def test_song_page_shows_the_cover_and_no_download(logged_in, library, tmp_path, monkeypatch):
    library.mark_owned("vid1", "A", "Song", "sp1")
    job = library.enqueue(
        "vid1", "A", "Song", source="manual", spotify_id="sp1", spotify_url=URL,
    )
    library.finish(job.id, ok=True)
    audio = tmp_path / "music" / "A - Song.opus"
    audio.write_bytes(b"song")
    library.set_audio_path("sp1", str(audio))
    monkeypatch.setattr(
        "keo.web.routes_library.cover_bytes", lambda path: (b"img", "image/jpeg"),
    )
    song = logged_in.get("/api/library/spotify/sp1").json()["song"]
    assert song["cover"] == "/library/spotify/sp1/cover"
    assert song["color"] == "green"


def test_video_song_shows_cover_on_disk_and_no_download(logged_in, library, tmp_path, monkeypatch):
    library.mark_owned("vid_yt", "Đen", "Lối Nhỏ", None)
    job = library.enqueue("vid_yt", "Đen", "Lối Nhỏ", source="youtube")
    library.finish(job.id, ok=True)
    audio = tmp_path / "music" / "Đen - Lối Nhỏ.opus"
    audio.write_bytes(b"song")
    library.set_audio_path("vid_yt", str(audio))
    monkeypatch.setattr(
        "keo.web.routes_library.cover_bytes", lambda path: (b"img", "image/jpeg"),
    )
    row = logged_in.get("/api/library").json()["rows"][0]
    assert row["cover"] == "/library/video/vid_yt/cover"
    assert row["color"] == "green"

    song = logged_in.get("/api/library/video/vid_yt").json()["song"]
    assert song["cover"] == "/library/video/vid_yt/cover"
    assert song["label"] == "On disk"


def test_video_song_cover_serves_image_bytes(logged_in, library, tmp_path, monkeypatch):
    library.mark_owned("vid_yt", "Đen", "Lối Nhỏ", None)
    job = library.enqueue("vid_yt", "Đen", "Lối Nhỏ", source="youtube")
    library.finish(job.id, ok=True)
    audio = tmp_path / "music" / "Đen - Lối Nhỏ.opus"
    audio.write_bytes(b"song")
    library.set_audio_path("vid_yt", str(audio))
    monkeypatch.setattr(
        "keo.player.routes_media.cover_bytes", lambda path: (b"jpeg_data", "image/jpeg"),
    )
    resp = logged_in.get("/library/video/vid_yt/cover")
    assert resp.status_code == 200
    assert resp.content == b"jpeg_data"
    assert resp.headers["content-type"] == "image/jpeg"


def test_delete_video_song_scope_file(logged_in, library, tmp_path):
    library.mark_owned("vid_yt", "Đen", "Lối Nhỏ", None)
    job = library.enqueue("vid_yt", "Đen", "Lối Nhỏ", source="youtube")
    library.finish(job.id, ok=True)
    audio = tmp_path / "music" / "Đen - Lối Nhỏ.opus"
    audio.write_bytes(b"song")
    audio.with_suffix(".lrc").write_text("lyrics", encoding="utf-8")
    library.set_audio_path("vid_yt", str(audio))

    resp = logged_in.delete("/api/library/video/vid_yt?scope=file")
    assert resp.status_code == 200
    assert not audio.exists()
    assert not audio.with_suffix(".lrc").exists()
    assert library.get_job(job.id) is not None
    assert logged_in.get("/api/library").json()["rows"][0]["label"] == "Missing"


def test_delete_video_song_scope_library(logged_in, library, tmp_path):
    library.mark_owned("vid_yt", "Đen", "Lối Nhỏ", None)
    job = library.enqueue("vid_yt", "Đen", "Lối Nhỏ", source="youtube")
    library.finish(job.id, ok=True)
    audio = tmp_path / "music" / "Đen - Lối Nhỏ.opus"
    audio.write_bytes(b"song")
    audio.with_suffix(".lrc").write_text("lyrics", encoding="utf-8")
    library.set_audio_path("vid_yt", str(audio))

    resp = logged_in.delete("/api/library/video/vid_yt?scope=library")
    assert resp.status_code == 200
    assert not audio.exists()
    assert not audio.with_suffix(".lrc").exists()
    assert library.get_job(job.id) is None
    titles = [r["title"] for r in logged_in.get("/api/library").json()["rows"]]
    assert "Lối Nhỏ" not in titles


def test_library_shows_more_than_100_songs_and_deletes_oldest(logged_in, library):
    for i in range(105):
        library.mark_owned(f"vid{i}", f"Artist {i}", f"Title {i}", f"sp{i}")
        library.enqueue(f"vid{i}", f"Artist {i}", f"Title {i}", source="manual", spotify_id=f"sp{i}")
    titles = {r["title"] for r in logged_in.get("/api/library").json()["rows"]}
    assert "Title 0" in titles
    assert "Title 104" in titles
    resp = logged_in.delete("/api/library/spotify/sp0")
    assert resp.status_code == 200
    removed = library.get_song_by_identifier("spotify", "sp0")
    assert removed is not None
    assert removed.audio_path is None
    assert removed.file_state == "missing"


def test_library_uses_cached_metadata_without_opening_files(logged_in, library, tmp_path, monkeypatch):
    audio = tmp_path / "music" / "A - Cached.mp3"
    audio.write_bytes(b"mp3")
    song = library.upsert_scanned_song("A", "Cached", str(audio))
    library.set_audio_cache(
        song.id, audio_path=str(audio), mtime=audio.stat().st_mtime, size=3,
        card="MP3 · 320 kbps", details=(("Format", "MP3"),), has_cover=True,
    )
    monkeypatch.setattr(
        "keo.web.routes_library.load",
        lambda p: (_ for _ in ()).throw(AssertionError("should not read MediaInfo")),
    )
    monkeypatch.setattr(
        "keo.web.routes_library.cover_bytes",
        lambda p: (_ for _ in ()).throw(AssertionError("should not read cover")),
    )
    res = logged_in.get("/api/library")
    assert res.status_code == 200
    row = res.json()["rows"][0]
    assert row["quality"] == "MP3 · 320 kbps"
    assert row["cover"] == f"/library/song/{song.id}/cover"


def test_rescan_button_and_manual_song_page_and_delete(logged_in, library, tmp_path):
    audio = tmp_path / "music" / "Manual Artist - Manual Song.mp3"
    audio.write_bytes(b"mp3")
    resp = logged_in.post("/api/library/rescan")
    assert resp.status_code == 200
    rows = logged_in.get("/api/library").json()["rows"]
    assert rows[0]["title"] == "Manual Song"
    song = library.list_songs()[0]
    detail = logged_in.get(f"/api/library/song/{song.id}")
    assert detail.status_code == 200
    assert detail.json()["song"]["artist"] == "Manual Artist"
    delete = logged_in.delete(f"/api/library/song/{song.id}?scope=library")
    assert delete.status_code == 200
    assert not audio.exists()
    assert library.list_songs() == []


def test_delete_moves_to_recycle_and_trash_restore_delete_empty(logged_in, library, tmp_path):
    music = tmp_path / "music"
    audio = music / "Trash Artist - Trash Song.mp3"
    audio.write_bytes(b"mp3")
    audio.with_suffix(".lrc").write_text("words", encoding="utf-8")
    logged_in.post("/api/library/rescan")
    song = library.list_songs()[0]

    logged_in.delete(f"/api/library/song/{song.id}?scope=library")
    assert not audio.exists()
    assert (music / ".recycle" / "Trash Artist - Trash Song.mp3").is_file()
    assert (music / ".recycle" / "Trash Artist - Trash Song.lrc").is_file()

    trash = logged_in.get("/api/library/trash")
    assert trash.status_code == 200
    items = trash.json()["items"]
    assert len(items) == 1
    assert items[0]["name"] == "Trash Artist - Trash Song.mp3"
    assert "bytes" not in items[0]["size_label"]

    restore = logged_in.post(
        "/api/library/trash/restore",
        json={"name": "Trash Artist - Trash Song.mp3"},
    )
    assert restore.status_code == 200
    assert audio.is_file()
    assert audio.with_suffix(".lrc").is_file()
    assert len(library.list_songs()) == 1

    song2 = library.list_songs()[0]
    logged_in.delete(f"/api/library/song/{song2.id}?scope=library")
    perm = logged_in.delete("/api/library/trash/Trash%20Artist%20-%20Trash%20Song.mp3")
    assert perm.status_code == 200
    assert not (music / ".recycle" / "Trash Artist - Trash Song.mp3").exists()

    extra = music / "Extra - Song.mp3"
    extra.write_bytes(b"mp3")
    logged_in.post("/api/library/rescan")
    song3 = library.list_songs()[0]
    logged_in.delete(f"/api/library/song/{song3.id}?scope=library")
    empty = logged_in.delete("/api/library/trash")
    assert empty.status_code == 200
    assert logged_in.get("/api/library/trash").json()["items"] == []


def test_library_organize_route_moves_files_and_redirects(logged_in, library, spotdl, tmp_path):
    from dataclasses import replace

    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    audio = music / "Low G - An Thần.mp3"
    audio.write_bytes(b"mp3")
    audio.with_suffix(".lrc").write_text("[00:00] lyrics", encoding="utf-8")
    spotdl.settings = replace(spotdl.settings, output_template="{artist}/{title}.{output-ext}")

    logged_in.post("/api/library/rescan")
    res = logged_in.post("/api/library/organize")
    assert res.status_code == 200
    assert (music / "Low G" / "An Thần.mp3").is_file()
    assert (music / "Low G" / "An Thần.lrc").is_file()
    assert not audio.exists()


def test_library_missing_and_upgradable_filters_and_bulk_actions(logged_in, library, spotdl, probe, tmp_path):
    from dataclasses import replace
    from keo.cookies import ProbeResult

    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    cookie = tmp_path / "cookies.txt"
    cookie.write_text("# Netscape HTTP Cookie File\n", encoding="utf-8")
    probe.results.append(ProbeResult([{"format_id": "141"}], ""))
    spotdl.settings = replace(spotdl.settings, format="opus", bitrate="256k", cookie_file=str(cookie))

    # 1. Missing song (job succeeded, no file)
    library.mark_owned("v_miss", "A", "Missing Song", "sp_miss")
    j_miss = library.enqueue("v_miss", "A", "Missing Song", source="manual", spotify_id="sp_miss", spotify_url=URL)
    library.finish(j_miss.id, ok=True)

    # 2. Upgradable song (128 kbps mp3 on disk)
    low_file = music / "B - Low Quality.mp3"
    low_file.write_bytes(b"mp3")
    library.mark_owned("v_low", "B", "Low Quality", "sp_low")
    j_low = library.enqueue("v_low", "B", "Low Quality", source="manual", spotify_id="sp_low", spotify_url=URL)
    library.finish(j_low.id, ok=True)
    library.set_audio_path("sp_low", str(low_file))
    low_song = library.get_song_by_identifier("spotify", "sp_low")
    library.set_audio_cache(
        low_song.id, audio_path=str(low_file), mtime=1.0, size=3,
        card="MP3 · 128 kbps", details=(), has_cover=False,
    )

    # 3. Up-to-date song (256 kbps opus on disk)
    ok_file = music / "C - Good Quality.opus"
    ok_file.write_bytes(b"opus")
    library.mark_owned("v_ok", "C", "Good Quality", "sp_ok")
    j_ok = library.enqueue("v_ok", "C", "Good Quality", source="manual", spotify_id="sp_ok", spotify_url=URL)
    library.finish(j_ok.id, ok=True)
    library.set_audio_path("sp_ok", str(ok_file))
    ok_song = library.get_song_by_identifier("spotify", "sp_ok")
    library.set_audio_cache(
        ok_song.id, audio_path=str(ok_file), mtime=1.0, size=4,
        card="OPUS · 256 kbps", details=(), has_cover=False,
    )

    miss_page = logged_in.get("/api/library?filter=missing")
    assert miss_page.status_code == 200
    miss_titles = {r["title"] for r in miss_page.json()["rows"]}
    assert "Missing Song" in miss_titles
    assert "Low Quality" not in miss_titles
    assert "Good Quality" not in miss_titles

    upg_page = logged_in.get("/api/library?filter=upgradable")
    assert upg_page.status_code == 200
    upg_titles = {r["title"] for r in upg_page.json()["rows"]}
    assert "Low Quality" in upg_titles
    assert "Missing Song" not in upg_titles
    assert "Good Quality" not in upg_titles

    res_miss = logged_in.post("/api/library/redownload-missing")
    assert res_miss.status_code == 200
    assert library.active_job("v_miss") is not None

    res_upg = logged_in.post("/api/library/upgrade-all")
    assert res_upg.status_code == 200
    assert not low_file.exists()
    assert (music / ".recycle" / "B - Low Quality.mp3").is_file()
    assert library.active_job("v_low") is not None
    assert library.active_job("v_ok") is None


def test_redownload_missing_queues_bookmarked_songs(logged_in, library, spotdl, probe, tmp_path):
    from dataclasses import replace
    from keo.cookies import ProbeResult

    cookie = tmp_path / "cookies.txt"
    cookie.write_text("# Netscape HTTP Cookie File\n", encoding="utf-8")
    probe.results.append(ProbeResult([{"format_id": "141"}], ""))
    spotdl.settings = replace(spotdl.settings, format="opus", bitrate="256k", cookie_file=str(cookie))

    # Bookmarked-only song: audio_path=None, no prior jobs
    library.add_to_library(
        "Bookmarked Artist",
        "Bookmarked Track",
        album="Bookmarked Album",
        album_type="Album",
        deezer_album_id="rg_bm",
        cover_url="https://cover.example/bm.jpg",
    )

    # Prior-downloaded missing song: job succeeded, no file
    library.mark_owned("v_miss2", "A", "Missing Song", "sp_miss2")
    j_miss = library.enqueue("v_miss2", "A", "Missing Song", source="manual", spotify_id="sp_miss2", spotify_url=URL)
    library.finish(j_miss.id, ok=True)

    res = logged_in.post("/api/library/redownload-missing")
    assert res.status_code == 200
    assert library.active_job("v_miss2") is not None
    jobs = library.list_jobs()
    assert any(j.title == "Bookmarked Track" and j.status == "queued" for j in jobs)


def test_library_stats_search_and_sort(logged_in, library, tmp_path):
    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    for idx, (artist, title, ext, card) in enumerate(
        (
            ("Zed", "Beta", "opus", "OPUS · 256 kbps"),
            ("Alpha", "Gamma", "mp3", "MP3 · 320 kbps"),
        ),
        start=1,
    ):
        f = music / f"{artist} - {title}.{ext}"
        f.write_bytes(b"x" * (1024 * idx))
        library.mark_owned(f"v{idx}", artist, title, f"sp{idx}")
        song = library.get_song_by_identifier("spotify", f"sp{idx}")
        library.set_audio_cache(
            song.id, audio_path=str(f), mtime=1.0, size=1024 * idx,
            card=card, details=(), has_cover=False,
        )

    res = logged_in.get("/api/library?q=Alpha&sort=title")
    assert res.status_code == 200
    data = res.json()
    assert "2 on disk" in data["stats"]
    assert "bookmarked" not in data["stats"]
    assert "OPUS: 1" in data["stats"]
    assert "MP3: 1" in data["stats"]
    titles = [r["title"] for r in data["rows"]]
    assert "Gamma" in titles
    assert "Beta" not in titles


def test_library_stats_separates_states():
    from types import SimpleNamespace
    from keo.web.routes_library import _library_stats

    rows = [
        SimpleNamespace(color="green", size=2048, quality="OPUS · 256 kbps"),
        SimpleNamespace(color="blue", size=None, quality=""),
        SimpleNamespace(color="red", size=None, quality=""),
        SimpleNamespace(color="yellow", size=None, quality=""),
    ]
    stats = _library_stats(rows)
    assert stats == "1 on disk · 1 bookmarked · 1 missing · 1 queued · 2 KB · OPUS: 1"
    assert _library_stats([]) == "0 on disk · 0 KB"


def test_library_search_ignores_vietnamese_diacritics_and_d_stroke(logged_in, library):
    library.add_to_library("Artist A", "Em ơi cứ vui", video_id="v_vi_1")
    library.add_to_library("Artist B", "Em oi cu vui", video_id="v_vi_2")
    library.add_to_library("Sơn Tùng M-TP", "Đừng làm trái tim anh đau", video_id="v_vi_3")

    res_ascii = logged_in.get("/api/library?q=Em+oi+cu+vui")
    assert res_ascii.status_code == 200
    assert {r["title"] for r in res_ascii.json()["rows"]} == {"Em ơi cứ vui", "Em oi cu vui"}

    res_diacritic = logged_in.get("/api/library?q=Em+%C6%A1i+c%E1%BB%A9+vui")
    assert res_diacritic.status_code == 200
    assert {r["title"] for r in res_diacritic.json()["rows"]} == {"Em ơi cứ vui", "Em oi cu vui"}

    res_d_stroke = logged_in.get("/api/library?q=dung+lam")
    assert res_d_stroke.status_code == 200
    assert [r["title"] for r in res_d_stroke.json()["rows"]] == ["Đừng làm trái tim anh đau"]


def test_library_preview_rename_shows_planned_moves_without_moving(logged_in, library, tmp_path):
    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    src = music / "messy_name.mp3"
    src.write_bytes(b"audio")
    library.mark_owned("v_ren", "Son Tung", "Lac Troi", "sp_ren")
    song = library.get_song_by_identifier("spotify", "sp_ren")
    library.set_audio_cache(
        song.id, audio_path=str(src), mtime=1.0, size=5, card="MP3", details=(), has_cover=False
    )

    res = logged_in.get("/api/library/organize/preview")
    assert res.status_code == 200
    moves = res.json()["moves"]
    assert len(moves) == 1
    assert moves[0]["src"] == "messy_name.mp3"
    assert moves[0]["dst"] == str(Path("Son Tung") / "Singles" / "Lac Troi.mp3")
    assert src.is_file()


def test_library_bulk_redownload_and_delete(logged_in, library, tmp_path):
    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    f1 = music / "A - One.mp3"
    f2 = music / "B - Two.mp3"
    f1.write_bytes(b"1")
    f2.write_bytes(b"2")
    library.mark_owned("v1", "A", "One", "sp1")
    library.mark_owned("v2", "B", "Two", "sp2")
    s1 = library.get_song_by_identifier("spotify", "sp1")
    s2 = library.get_song_by_identifier("spotify", "sp2")
    library.set_audio_cache(s1.id, audio_path=str(f1), mtime=1.0, size=1, card="MP3", details=(), has_cover=False)
    library.set_audio_cache(s2.id, audio_path=str(f2), mtime=1.0, size=1, card="MP3", details=(), has_cover=False)

    res_del = logged_in.post(
        "/api/library/bulk",
        json={"action": "delete", "items": ["spotify:sp1"]},
    )
    assert res_del.status_code == 200
    assert not f1.exists()
    assert (music / ".recycle" / "A - One.mp3").is_file()
    assert library.get_song_by_identifier("spotify", "sp1") is None

    res_redl = logged_in.post(
        "/api/library/bulk",
        json={"action": "redownload", "items": ["spotify:sp2"]},
    )
    assert res_redl.status_code == 200
    assert library.active_job("v2") is not None


def test_library_unmatched_filter_and_link_song(logged_in, library, tmp_path):
    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    f = music / "unknown_track.mp3"
    f.write_bytes(b"audio")
    song = library.upsert_scanned_song("", "unknown_track", str(f))
    library.set_audio_cache(song.id, audio_path=str(f), mtime=1.0, size=5, card="MP3", details=(), has_cover=False)

    res = logged_in.get("/api/library?filter=unmatched")
    assert res.status_code == 200
    assert any(r["title"] == "unknown_track" for r in res.json()["rows"])

    link_res = logged_in.post(
        f"/api/library/song/{song.id}/link",
        json={"video_id": "ytm123", "artist": "Den", "title": "Bai Nay Chill Phet"},
    )
    assert link_res.status_code == 200
    linked = library.get_song_by_identifier("video", "ytm123")
    assert linked is not None
    assert linked.artist == "Den"
    assert linked.title == "Bai Nay Chill Phet"
    assert linked.audio_path == str(f)


def test_song_api_uses_human_size(logged_in, library, tmp_path, monkeypatch):
    _file(library, tmp_path)
    monkeypatch.setattr(
        "keo.web.routes_library.load",
        lambda path: AudioView("Opus · 251 kbps", (("Format", "Opus"), ("Bitrate", "251 kbps"))),
    )
    song = logged_in.get("/api/library/spotify/sp1").json()["song"]
    assert song["size_human"] == "0 KB"
    assert "bytes" not in song["size_human"]
    assert song["spotify_id"] == "sp1"
    assert song["video_id"] == "vid1"


def test_library_album_filters_artist_filter_and_ytm_checks(logged_in, library, catalog, tmp_path):
    from keo.records import SongRow

    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    f1 = music / "Artist A - Track 1.mp3"
    f1.write_bytes(b"a")
    f2 = music / "Artist A - Track 2.mp3"
    f2.write_bytes(b"b")
    f3 = music / "Artist B - Other.mp3"
    f3.write_bytes(b"c")

    s1 = library.upsert_scanned_song("Artist A", "Track 1", str(f1))
    library.set_audio_cache(s1.id, audio_path=str(f1), mtime=1.0, size=1, card="MP3", details=(), has_cover=False, album="Debut Album")
    s2 = library.upsert_scanned_song("Artist A", "Track 2", str(f2))
    library.set_audio_cache(s2.id, audio_path=str(f2), mtime=1.0, size=1, card="MP3", details=(), has_cover=False)
    s3 = library.upsert_scanned_song("Artist B", "Other", str(f3))
    library.set_audio_cache(s3.id, audio_path=str(f3), mtime=1.0, size=1, card="MP3", details=(), has_cover=False)

    all_data = logged_in.get("/api/library").json()
    assert all_data["in_album_count"] == 1
    assert all_data["no_album_count"] == 2

    in_alb = logged_in.get("/api/library?filter=in_album").json()
    assert [r["title"] for r in in_alb["rows"]] == ["Track 1"]

    no_alb = logged_in.get("/api/library?filter=no_album").json()
    assert {r["title"] for r in no_alb["rows"]} == {"Track 2", "Other"}

    by_artist = logged_in.get("/api/library?artist=Artist%20A").json()
    assert {r["title"] for r in by_artist["rows"]} == {"Track 1", "Track 2"}

    by_album_q = logged_in.get("/api/library?q=Debut").json()
    assert [r["title"] for r in by_album_q["rows"]] == ["Track 1"]

    # Artist check endpoint
    catalog.songs = [
        SongRow("vid1", "Track 1", ("Artist A",), "Debut Album"),
        SongRow("vid2", "Missing Hit", ("Artist A", "Guest"), None),
    ]
    res_art = logged_in.get("/api/library/artist-check?artist=Artist%20A")
    assert res_art.status_code == 200
    body = res_art.json()
    assert body["found"] is True
    assert body["owned_count"] == 1
    assert body["missing_count"] == 1
    assert body["tracks"][1]["in_album"] is False
    assert body["tracks"][1]["owned"] is False

    # Empty artist returns 400
    assert logged_in.get("/api/library/artist-check?artist=").status_code == 400

    # Check song album endpoint updates DB when found
    catalog.songs = [SongRow("vid_t2", "Track 2", ("Artist A",), "Second Album")]
    res_alb = logged_in.post(f"/api/library/song/{s2.id}/check-album")
    assert res_alb.status_code == 200
    assert res_alb.json() == {"found": True, "album": "Second Album", "video_id": "vid_t2"}
    assert library.get_song(s2.id).album == "Second Album"

    # Returns found=False when YTMusic has no album
    catalog.songs = [SongRow("vid_t3", "Other", ("Artist B",), None)]
    res_none = logged_in.post(f"/api/library/song/{s3.id}/check-album")
    assert res_none.status_code == 200
    assert res_none.json()["found"] is False


def test_library_groups_same_named_albums_by_different_artists(logged_in, library):
    for i in range(1, 5):
        library.add_to_library(
            "Queen", f"Queen Track {i}", album="Greatest Hits", album_type="album"
        )
        library.add_to_library(
            "Abba", f"Abba Track {i}", album="Greatest Hits", album_type="album"
        )

    res = logged_in.get("/api/library")
    assert res.status_code == 200
    albums = res.json()["albums"]
    assert len(albums) == 2
    artists = {a["artist"] for a in albums}
    assert artists == {"Queen", "Abba"}
    assert all(a["album"] == "Greatest Hits" for a in albums)
    assert all(a["track_count"] == 4 for a in albums)


def test_library_routes_singles_to_non_albums_and_full_albums_to_albums(logged_in, library):
    for i in range(1, 3):
        library.add_to_library(
            "Single Artist",
            f"Single Track {i}",
            album="Two Track Single",
            album_type="single",
            deezer_album_id="rg_single",
        )
    for i in range(1, 5):
        library.add_to_library(
            "Album Artist",
            f"Album Track {i}",
            album="Full Album",
            album_type="album",
            deezer_album_id="rg_album",
        )

    res = logged_in.get("/api/library")
    assert res.status_code == 200
    data = res.json()
    album_titles = [a["album"] for a in data["albums"]]
    assert album_titles == ["Full Album"]

    non_album_titles = {r["title"] for r in data["non_album_rows"]}
    assert non_album_titles == {"Single Track 1", "Single Track 2"}

    non_album_view = logged_in.get("/api/library?view=non-albums").json()
    assert {r["title"] for r in non_album_view["rows"]} == {"Single Track 1", "Single Track 2"}


def test_add_to_library_tracks_and_albums_without_queuing_jobs(logged_in, library, musicbrainz):
    from keo.deezer import DeezerTrack

    track_res = logged_in.post(
        "/api/library/tracks",
        json={
            "title": "Standalone Song",
            "artists": ["Artist One"],
            "album": "Single Release",
            "album_type": "single",
            "deezer_album_id": "rg_s1",
            "cover_url": "https://coverartarchive.org/release-group/rg_s1/front-250",
        },
    )
    assert track_res.status_code == 200
    assert track_res.json()["song"]["title"] == "Standalone Song"
    assert track_res.json()["song"]["audio_path"] is None

    musicbrainz.release_tracks["rg_1989"] = [
        DeezerTrack(
            recording_id=f"rec{i}",
            title=f"Track {i}",
            artist="Taylor Swift",
            album="1989",
            rg_id="rg_1989",
            album_type="album",
            track_number=i,
            track_count=4,
            cover_url="https://coverartarchive.org/release-group/rg_1989/front-250",
        )
        for i in range(1, 5)
    ]
    album_res = logged_in.post(
        "/api/library/albums",
        json={"rg_id": "rg_1989", "album": "1989", "artist": "Taylor Swift", "album_type": "album"},
    )
    assert album_res.status_code == 200
    body = album_res.json()
    assert body["added"] == 4
    assert body["album"] == "1989"
    assert len(body["tracks"]) == 4
    assert library.list_jobs() == []


def test_artist_check_musicbrainz_and_release_group_tracks(logged_in, library, musicbrainz):
    from keo.deezer import DeezerTrack, DeezerAlbum

    musicbrainz.artists["taylor swift"] = (
        "mbid_ts",
        "Taylor Swift",
        [
            DeezerAlbum(
                rg_id="rg_1989",
                title="1989",
                artist="Taylor Swift",
                primary_type="Album",
                first_release_date="2014-10-27",
                cover_url="https://coverartarchive.org/release-group/rg_1989/front-250",
            )
        ],
    )
    musicbrainz.release_tracks["rg_1989"] = [
        DeezerTrack(
            recording_id="rec1",
            title="Blank Space",
            artist="Taylor Swift",
            album="1989",
            rg_id="rg_1989",
            album_type="album",
            track_number=1,
            track_count=2,
            cover_url="https://coverartarchive.org/release-group/rg_1989/front-250",
        ),
        DeezerTrack(
            recording_id="rec2",
            title="Style",
            artist="Taylor Swift",
            album="1989",
            rg_id="rg_1989",
            album_type="album",
            track_number=2,
            track_count=2,
            cover_url="https://coverartarchive.org/release-group/rg_1989/front-250",
        ),
    ]
    bookmarked = library.add_to_library("Taylor Swift", "Blank Space", album="1989", deezer_album_id="rg_1989")
    library.enqueue("dz:rec2", "Taylor Swift", "Style", source="manual")

    art_res = logged_in.get("/api/library/artist-check?artist=Taylor%20Swift")
    assert art_res.status_code == 200
    art_data = art_res.json()
    assert art_data["found"] is True
    assert art_data["source"] == "deezer"
    assert art_data["artist"] == "Taylor Swift"
    assert len(art_data["release_groups"]) == 1
    assert art_data["release_groups"][0]["rg_id"] == "rg_1989"
    assert art_data["release_groups"][0]["in_library"] is True

    # Verify in_library matching by album name, single title, and non-match
    musicbrainz.artists["hieuthuhai"] = (
        "art_hth",
        "HIEUTHUHAI",
        [
            DeezerAlbum("rg_alb", "Ai Cũng Phải Bắt Đầu Từ Đâu Đó", "HIEUTHUHAI", "Album", "2023-10-16", ""),
            DeezerAlbum("rg_single", "Ngủ Một Mình", "HIEUTHUHAI", "Single", "2022-11-18", ""),
            DeezerAlbum("rg_missing", "Chưa Có Trong Thư Viện", "HIEUTHUHAI", "Single", "2024-01-01", ""),
        ],
    )
    library.add_to_library("HIEUTHUHAI", "Exit Sign", album="Ai Cũng Phải Bắt Đầu Từ Đâu Đó")
    library.add_to_library("HIEUTHUHAI, Negav", "Ngủ Một Mình", album=None)
    hth_res = logged_in.get("/api/library/artist-check?artist=HIEUTHUHAI")
    assert hth_res.status_code == 200
    by_rg = {rg["rg_id"]: rg["in_library"] for rg in hth_res.json()["release_groups"]}
    assert by_rg == {"rg_alb": True, "rg_single": True, "rg_missing": False}

    # Bookmarked-only track (audio_path=None) must report owned=False
    rg_res = logged_in.get("/api/library/release-group/rg_1989/tracks")
    assert rg_res.status_code == 200
    tracks = rg_res.json()["tracks"]
    assert len(tracks) == 2
    assert tracks[0]["title"] == "Blank Space"
    assert tracks[0]["owned"] is False
    assert tracks[0]["active"] is False
    assert tracks[1]["title"] == "Style"
    assert tracks[1]["owned"] is False
    assert tracks[1]["active"] is True

    # Once audio_path is set, owned becomes True
    library.set_audio_cache(
        bookmarked.id,
        audio_path="/music/Taylor Swift - Blank Space.opus",
        mtime=1.0,
        size=100,
        card="OPUS",
        details=(),
        has_cover=False,
    )
    rg_res_owned = logged_in.get("/api/library/release-group/rg_1989/tracks")
    assert rg_res_owned.status_code == 200
    assert rg_res_owned.json()["tracks"][0]["owned"] is True


def test_bookmark_track_and_album_assign_synthetic_dz_id_and_download_bookmarked_video(logged_in, library, musicbrainz):
    from keo.deezer import DeezerTrack, synthetic_dz_id

    # 1. Bookmarking a single track with recording_id stores dz:<recording_id>
    res = logged_in.post(
        "/api/library/tracks",
        json={
            "title": "Track One",
            "artist": "Artist One",
            "recording_id": "rec-track-1",
            "album": "Album One",
            "album_type": "album",
            "deezer_album_id": "rg-one",
            "cover_url": "https://cover.example/one.jpg",
        },
    )
    assert res.status_code == 200
    assert res.json()["song"]["video_id"] == "dz:rec-track-1"

    # 2. Bookmarking without recording_id stores deterministic synthetic_dz_id
    res2 = logged_in.post(
        "/api/library/tracks",
        json={"title": "Track Two", "artist": "Artist One"},
    )
    assert res2.status_code == 200
    assert res2.json()["song"]["video_id"] == synthetic_dz_id("Artist One", "Track Two")

    # 3. Downloading a bookmarked track by /api/library/video/{id}/download queues instead of 404
    dl = logged_in.post("/api/library/video/dz:rec-track-1/download")
    assert dl.status_code == 200
    assert dl.json()["job"]["video_id"] == "dz:rec-track-1"
    assert dl.json()["job"]["status"] == "queued"

    # 4. Bookmarking an album via rg_id assigns dz:<recording_id> to each fetched track
    musicbrainz.release_tracks["rg-two"] = [
        DeezerTrack(
            recording_id="rec-a1",
            title="Song A",
            artist="Artist Two",
            album="Album Two",
            rg_id="rg-two",
            album_type="album",
            track_number=1,
            track_count=1,
            cover_url="https://cover.example/two.jpg",
        )
    ]
    alb = logged_in.post(
        "/api/library/albums",
        json={"rg_id": "rg-two", "album": "Album Two", "artist": "Artist Two"},
    )
    assert alb.status_code == 200
    assert alb.json()["tracks"][0]["video_id"] == "dz:rec-a1"


def test_redownload_preserves_v10_album_metadata(logged_in, library, tmp_path):
    song = library.add_to_library(
        "Taylor Swift",
        "Style",
        album="1989",
        album_type="album",
        deezer_album_id="rg_1989",
        video_id="dz:rec-style",
        cover_url="https://cover.example/1989.jpg",
    )
    library.mark_owned("dz:rec-style", "Taylor Swift", "Style", "sp-style")
    audio = tmp_path / "music" / "Taylor Swift - Style.opus"
    audio.write_bytes(b"old-audio")
    library.set_audio_path("sp-style", str(audio))
    job = library.enqueue("dz:rec-style", "Taylor Swift", "Style", source="library", spotify_id="sp-style")
    library.finish(job.id, ok=True)

    # Bulk redownload (upgrade) moves file to recycle, clears audio_path, and preserves album metadata
    res = logged_in.post(
        "/api/library/bulk",
        json={"action": "redownload", "items": ["spotify:sp-style"]},
    )
    assert res.status_code == 200
    preserved = library.get_song(song.id)
    assert preserved is not None
    assert preserved.audio_path is None
    assert preserved.album == "1989"
    assert preserved.album_type == "album"
    assert preserved.deezer_album_id == "rg_1989"
    assert preserved.cover_url == "https://cover.example/1989.jpg"


def test_group_albums_groups_multi_artist_release_group_together(logged_in, library):
    for i, artist in enumerate(["Artist A", "Artist B", "Artist C", "Artist D"], start=1):
        library.add_to_library(
            artist,
            f"Track {i}",
            album="Various Compilation",
            album_type="album",
            deezer_album_id="rg-multi",
            video_id=f"dz:rec-multi-{i}",
            cover_url="https://cover.example/multi.jpg",
        )
    res = logged_in.get("/api/library")
    assert res.status_code == 200
    data = res.json()
    assert len(data["albums"]) == 1
    assert data["albums"][0]["deezer_album_id"] == "rg-multi"
    assert data["albums"][0]["track_count"] == 4
    assert data["non_album_count"] == 0


def test_artist_check_unconfigured_ytm_when_musicbrainz_misses(logged_in, client, musicbrainz):
    musicbrainz.artists["unknown artist"] = (None, "", [])

    class UnconfiguredCatalog:
        def is_configured(self):
            return False

        def find_artist(self, query):
            raise AssertionError("find_artist should not be called when catalog is unconfigured")

    client.app.state.services.catalog = UnconfiguredCatalog()
    res = logged_in.get("/api/library/artist-check?artist=Unknown%20Artist")
    assert res.status_code == 200
    body = res.json()
    assert body["found"] is False
    assert body["source"] == "ytm"
    assert body["release_groups"] == []
    assert body["tracks"] == []




def test_album_type_routing_bookmarked_badge_and_track_order(logged_in, library):
    # Partial album (2 tracks, album_type="album") stays in Albums, ordered by disc/track
    library.add_to_library(
        "Daft Punk",
        "Track Two",
        album="Tron EP",
        album_type="ep",
        deezer_album_id="rg-ep",
        video_id="dz:ep-2",
        track_number=2,
        disc_number=1,
    )
    library.add_to_library(
        "Daft Punk",
        "Track One",
        album="Tron EP",
        album_type="ep",
        deezer_album_id="rg-ep",
        video_id="dz:ep-1",
        track_number=1,
        disc_number=1,
    )
    # 4-track single (album_type="single") stays in Non-albums
    for i in range(1, 5):
        library.add_to_library(
            "Single Artist",
            f"Remix {i}",
            album="Maxi Single",
            album_type="single",
            deezer_album_id="rg-single",
            video_id=f"dz:s-{i}",
            track_number=i,
        )
    # Failed job row -> red "Missing", while bookmarked-only -> blue "Bookmarked"
    job = library.enqueue("dz:s-1", "Single Artist", "Remix 1", source="library")
    library.finish(job.id, ok=False, error="boom")

    res = logged_in.get("/api/library")
    assert res.status_code == 200
    data = res.json()
    assert len(data["albums"]) == 1
    assert data["albums"][0]["album"] == "Tron EP"
    assert [t["title"] for t in data["albums"][0]["tracks"]] == ["Track One", "Track Two"]
    assert data["albums"][0]["tracks"][0]["color"] == "blue"
    assert data["albums"][0]["tracks"][0]["label"] == "Bookmarked"

    non_album_by_title = {r["title"]: r for r in data["non_album_rows"]}
    assert "Remix 1" in non_album_by_title
    assert non_album_by_title["Remix 1"]["color"] == "red"
    assert non_album_by_title["Remix 1"]["label"] == "Missing"
    assert non_album_by_title["Remix 2"]["color"] == "blue"
    assert non_album_by_title["Remix 2"]["label"] == "Bookmarked"



def test_collect_rows_merges_mid_download_spotify_candidate_with_bookmarked_song(logged_in, library):
    library.add_to_library(
        "Hngle",
        "Tim Em",
        album="Tim Em",
        album_type="single",
        video_id="dz:dz-1",
    )
    job = library.enqueue("dz:dz-1", "Hngle", "Tim Em", source="manual")
    library.set_candidate(job.id, "https://open.spotify.com/track/sp-hngle", "sp-hngle")

    res = logged_in.get("/api/library")
    assert res.status_code == 200
    rows = res.json()["non_album_rows"]
    assert len(rows) == 1
    assert rows[0]["color"] == "yellow"
    assert rows[0]["label"] == "queued"
    assert rows[0]["album"] == "Tim Em"



def test_queued_and_running_jobs_not_counted_as_missing_and_detail_keeps_jobs(logged_in, library):
    library.add_to_library(
        "Hngle",
        "Tim Em",
        album="Tim Em",
        album_type="single",
        video_id="dz:dz-1",
    )
    job = library.enqueue("dz:dz-1", "Hngle", "Tim Em", source="library")
    library.set_candidate(job.id, "https://open.spotify.com/track/sp-hngle", "sp-hngle")

    lib_data = logged_in.get("/api/library").json()
    assert lib_data["missing_count"] == 0
    assert lib_data["non_album_rows"][0]["label"] == "queued"

    dash_data = logged_in.get("/api/dashboard").json()
    assert dash_data["missing_count"] == 0

    detail = logged_in.get("/api/library/video/dz:dz-1")
    assert detail.status_code == 200
    assert len(detail.json()["jobs"]) == 1
    assert detail.json()["song"]["label"] == "queued"


def test_group_albums_merges_local_tracks_into_bookmarked_release_group_and_keeps_small_local_eps(logged_in, library, tmp_path):
    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    f1 = music / "Dương Domic - Mất Kết Nối.m4a"
    f1.write_bytes(b"a")
    f2 = music / "Dương Domic - Tràn Bộ Nhớ.m4a"
    f2.write_bytes(b"b")

    # 2 local scanned files without deezer_album_id or album_type
    s1 = library.upsert_scanned_song("Dương Domic", "Mất Kết Nối", str(f1))
    library.set_audio_cache(s1.id, audio_path=str(f1), mtime=1.0, size=1, card="M4A", details=(), has_cover=False, album="Dữ Liệu Quý")
    s2 = library.upsert_scanned_song("Dương Domic", "Tràn Bộ Nhớ", str(f2))
    library.set_audio_cache(s2.id, audio_path=str(f2), mtime=1.0, size=1, card="M4A", details=(), has_cover=False, album="Dữ Liệu Quý")

    # 2 Deezer-bookmarked tracks on the same EP
    library.add_to_library(
        "Dương Domic",
        "Pin Dự Phòng",
        album="Dữ Liệu Quý",
        album_type="ep",
        deezer_album_id="971756071",
        video_id="dz:3991289901",
    )
    library.add_to_library(
        "Dương Domic",
        "Chập Chờn",
        album="Dữ Liệu Quý",
        album_type="ep",
        deezer_album_id="971756071",
        video_id="dz:3991289881",
    )

    # Plus a separate 2-track local EP without album_type or rg_id
    f3 = music / "Local Artist - Ep1.m4a"
    f3.write_bytes(b"c")
    f4 = music / "Local Artist - Ep2.m4a"
    f4.write_bytes(b"d")
    s3 = library.upsert_scanned_song("Local Artist", "Ep1", str(f3))
    library.set_audio_cache(s3.id, audio_path=str(f3), mtime=1.0, size=1, card="M4A", details=(), has_cover=False, album="Small EP")
    s4 = library.upsert_scanned_song("Local Artist", "Ep2", str(f4))
    library.set_audio_cache(s4.id, audio_path=str(f4), mtime=1.0, size=1, card="M4A", details=(), has_cover=False, album="Small EP")

    data = logged_in.get("/api/library").json()
    albums_by_name = {a["album"]: a for a in data["albums"]}
    assert "Dữ Liệu Quý" in albums_by_name
    ep = albums_by_name["Dữ Liệu Quý"]
    assert ep["track_count"] == 4
    assert ep["owned_count"] == 2
    assert ep["missing_count"] == 2
    assert "Small EP" in albums_by_name
    assert albums_by_name["Small EP"]["track_count"] == 2
    assert data["non_album_count"] == 0


def test_sync_album_from_deezer_matches_local_album_and_avoids_featured_artist_dupes(logged_in, library, musicbrainz, tmp_path):
    from keo.deezer import DeezerTrack, DeezerAlbum

    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    f1 = music / "SOOBIN - giá như.m4a"
    f1.write_bytes(b"a")
    f2 = music / "SOOBIN, tlinh - Ai Mà Biết Được (feat. tlinh).m4a"
    f2.write_bytes(b"b")

    s1 = library.upsert_scanned_song("SOOBIN", "giá như", str(f1))
    library.set_audio_cache(s1.id, audio_path=str(f1), mtime=1.0, size=1, card="M4A", details=(), has_cover=False, album="BẬT NÓ LÊN")
    s2 = library.upsert_scanned_song("SOOBIN, tlinh", "Ai Mà Biết Được (feat. tlinh)", str(f2))
    library.set_audio_cache(s2.id, audio_path=str(f2), mtime=1.0, size=1, card="M4A", details=(), has_cover=False, album="BẬT NÓ LÊN")

    musicbrainz.albums = [
        DeezerAlbum(
            rg_id="dz-bat-no-len",
            title="Bật Nó Lên",
            artist="SOOBIN",
            primary_type="album",
            first_release_date="2024-06-25",
            cover_url="https://cover.example/bnl.jpg",
        )
    ]
    musicbrainz.release_tracks["dz-bat-no-len"] = [
        DeezerTrack("t1", "Intro", "SOOBIN", "Bật Nó Lên", "dz-bat-no-len", "album", 1, 4, "https://cover.example/bnl.jpg"),
        DeezerTrack("t2", "giá như", "SOOBIN", "Bật Nó Lên", "dz-bat-no-len", "album", 2, 4, "https://cover.example/bnl.jpg"),
        DeezerTrack("t3", "Ai Mà Biết Được (feat. tlinh)", "SOOBIN", "Bật Nó Lên", "dz-bat-no-len", "album", 3, 4, "https://cover.example/bnl.jpg"),
        DeezerTrack("t4", "Bật Nó Lên", "SOOBIN", "Bật Nó Lên", "dz-bat-no-len", "album", 4, 4, "https://cover.example/bnl.jpg"),
    ]

    res = logged_in.post("/api/library/albums/sync", json={"album": "BẬT NÓ LÊN", "artist": "SOOBIN"})
    assert res.status_code == 200
    assert res.json() == {"found": True, "rg_id": "dz-bat-no-len", "album": "Bật Nó Lên", "added": 4}

    lib_data = logged_in.get("/api/library").json()
    assert len(lib_data["albums"]) == 1
    alb = lib_data["albums"][0]
    assert alb["track_count"] == 4
    assert alb["owned_count"] == 2
    assert alb["missing_count"] == 2
    assert [t["title"] for t in alb["tracks"]] == ["Intro", "giá như", "Ai Mà Biết Được (feat. tlinh)", "Bật Nó Lên"]

    miss_res = logged_in.post("/api/library/albums/sync", json={"album": "Does Not Exist", "artist": "Nobody"})
    assert miss_res.status_code == 200
    assert miss_res.json() == {"found": False, "rg_id": None, "album": "Does Not Exist", "added": 0}


def test_single_local_track_with_real_album_routes_to_albums_while_singles_stay_non_album(
    logged_in, library, tmp_path
):
    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    cases = [
        ("HIEUTHUHAI, marzuz", "Exit Sign", "Ai Cũng Phải Bắt Đầu Từ Đâu Đó"),
        ("JustaTee", "Forget About Her", "KOSMIK"),
        ("Dangrangto, DONAL", "MOIEM", "MOIEM"),
        ("Low G, Thắng", "An Thần (feat. Thắng)", "An Thần"),
        ("Artist X", "Loose Track", "Single"),
        ("Artist Y", "No Tag Track", ""),
    ]
    for idx, (artist, title, album) in enumerate(cases):
        f = music / f"track_{idx}.m4a"
        f.write_bytes(b"a")
        s = library.upsert_scanned_song(artist, title, str(f))
        library.set_audio_cache(
            s.id, audio_path=str(f), mtime=1.0, size=1, card="AAC", details=(), has_cover=False, album=album or None
        )

    data = logged_in.get("/api/library").json()
    assert {a["album"] for a in data["albums"]} == {"Ai Cũng Phải Bắt Đầu Từ Đâu Đó", "KOSMIK"}
    assert {r["title"] for r in data["non_album_rows"]} == {
        "MOIEM",
        "An Thần (feat. Thắng)",
        "Loose Track",
        "No Tag Track",
    }
    assert data["albums_count"] == 2
    assert data["non_album_count"] == 4


def test_cover_etag_304_and_local_cache(logged_in, library, tmp_path, monkeypatch):
    logged_in.app.state.services.data_dir = tmp_path / "data"
    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    audio = music / "Artist - Cover.mp3"
    audio.write_bytes(b"mp3")
    song = library.upsert_scanned_song("Artist", "Cover", str(audio))
    library.set_audio_cache(
        song.id, audio_path=str(audio), mtime=1234.5, size=3, card="MP3", details=(), has_cover=True
    )

    calls = 0

    def fake_cover(path):
        nonlocal calls
        calls += 1
        return b"\x89PNG\r\n\x1a\n", "image/png"

    monkeypatch.setattr("keo.player.routes_media.cover_bytes", fake_cover)

    first = logged_in.get(f"/api/library/song/{song.id}/cover")
    assert first.status_code == 200
    assert first.headers["cache-control"] == "private, max-age=86400"
    etag = first.headers["etag"]
    assert calls == 1

    # Second fetch hits local data/covers cache without re-reading /music
    second = logged_in.get(f"/api/library/song/{song.id}/cover")
    assert second.status_code == 200
    assert second.content == first.content
    assert calls == 1

    # Conditional request returns 304 Not Modified
    not_mod = logged_in.get(f"/api/library/song/{song.id}/cover", headers={"If-None-Match": etag})
    assert not_mod.status_code == 304


def test_album_grouping_uses_album_artist_and_trims_payload_with_fts(logged_in, library, tmp_path):
    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    for idx, (artist, title) in enumerate((("Main", "Track 1"), ("Main, Guest", "Track 2")), start=1):
        f = music / f"t{idx}.mp3"
        f.write_bytes(b"x")
        s = library.upsert_scanned_song(artist, title, str(f), album="Collab LP")
        library.set_audio_cache(
            s.id,
            audio_path=str(f),
            mtime=1.0,
            size=1,
            card="MP3",
            details=(),
            has_cover=False,
            album="Collab LP",
            album_artist="Main",
            track_number=idx,
            disc_number=1,
        )
    library.add_to_library("Sơn Tùng", "Lạc Trôi", album="Single")

    albums_view = logged_in.get("/api/library?view=albums").json()
    assert len(albums_view["albums"]) == 1
    assert albums_view["albums"][0]["track_count"] == 2
    assert albums_view["rows"] == []
    assert albums_view["non_album_rows"] == []

    non_album_view = logged_in.get("/api/library?view=non-albums&q=lac").json()
    assert non_album_view["albums"] == []
    assert [r["title"] for r in non_album_view["rows"]] == ["Lạc Trôi"]

    paged = logged_in.get("/api/library?view=all&limit=1&offset=1").json()
    assert len(paged["rows"]) == 1


def test_release_group_tracks_disc_number_and_json_library_actions(logged_in, library, musicbrainz, tmp_path):
    from keo.deezer import DeezerTrack

    musicbrainz.release_tracks["rg_disc"] = [
        DeezerTrack("r1", "Disc 2 Opener", "Artist", "Double LP", "rg_disc", "Album", 1, 2, "https://c/1.jpg", disc_number=2),
    ]
    rg_res = logged_in.get("/api/library/release-group/rg_disc/tracks")
    assert rg_res.status_code == 200
    assert rg_res.json()["tracks"][0]["disc_number"] == 2

    # JSON redownload-missing & link endpoints
    library.add_to_library("Bookmarked", "Song", video_id="dz:s1")
    miss = logged_in.post("/api/library/redownload-missing")
    assert miss.status_code == 200
    assert miss.json()["queued"] == 1

    f = tmp_path / "music" / "Unlinked - Song.mp3"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(b"audio")
    unlinked = library.upsert_scanned_song("Unlinked", "Song", str(f))
    linked = logged_in.post(
        f"/api/library/song/{unlinked.id}/link",
        json={"video_id": "yt_linked", "artist": "Linked", "title": "Song"},
    )
    assert linked.status_code == 200
    assert linked.json() == {"ok": True, "video_id": "yt_linked"}


def test_sync_album_by_rg_id_prefers_deezer_title_and_avoids_dupes_on_drifted_album(
    logged_in, library, musicbrainz, tmp_path
):
    from keo.deezer import DeezerTrack

    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    for idx, (artist, title, alb, trk, vid) in enumerate(
        (
            ("SOOBIN", "Heyyy", "Heyyy", 1, "dz:t1"),
            ("SOOBIN", "giá như", "BẬT NÓ LÊN", 5, "Kx4dmjbOaSU"),
            ("SOOBIN, tlinh", "Ai Mà Biết Được (feat. tlinh)", "BẬT NÓ LÊN", 6, "I6rzjkFVtqM"),
        ),
        start=1,
    ):
        f = music / f"s{idx}.m4a"
        f.write_bytes(b"a")
        s = library.add_to_library(
            artist, title, album=alb, album_type="album", deezer_album_id="847776962", video_id=vid, track_number=trk
        )
        library.set_audio_cache(s.id, audio_path=str(f), mtime=1.0, size=1, card="AAC", details=(), has_cover=False)

    musicbrainz.release_tracks["847776962"] = [
        DeezerTrack("t1", "Heyyy", "SOOBIN", "BẬT NÓ LÊN", "847776962", "album", 8, 9, ""),
        DeezerTrack("t5", "giá như", "SOOBIN", "BẬT NÓ LÊN", "847776962", "album", 5, 9, ""),
        DeezerTrack("t6", "Ai Mà Biết Được (feat. tlinh)", "SOOBIN", "BẬT NÓ LÊN", "847776962", "album", 6, 9, ""),
    ]

    res = logged_in.post(
        "/api/library/albums/sync",
        json={"rg_id": "847776962", "album": "Heyyy", "artist": "SOOBIN"},
    )
    assert res.status_code == 200
    assert res.json() == {"found": True, "rg_id": "847776962", "album": "BẬT NÓ LÊN", "added": 3}

    lib_data = logged_in.get("/api/library").json()
    assert len(lib_data["albums"]) == 1
    alb = lib_data["albums"][0]
    assert alb["album"] == "BẬT NÓ LÊN"
    assert alb["track_count"] == 3
    assert alb["owned_count"] == 3
    assert alb["missing_count"] == 0


def test_collect_rows_merges_finished_job_under_different_video_id(logged_in, library, tmp_path):
    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    audio = music / "SOOBIN - DANCING IN THE DARK.m4a"
    audio.write_bytes(b"a")

    song = library.add_to_library(
        "SOOBIN",
        "DANCING IN THE DARK",
        album="BẬT NÓ LÊN",
        album_type="album",
        deezer_album_id="847776962",
        video_id="dz:3630989572",
        track_number=2,
    )
    library.set_audio_cache(song.id, audio_path=str(audio), mtime=1.0, size=1, card="AAC", details=(), has_cover=False)

    old_job = library.enqueue("0gGIxsbeotw", "SOOBIN", "DANCING IN THE DARK", source="review")
    library.finish(old_job.id, ok=True)

    data = logged_in.get("/api/library?view=all").json()
    assert len(data["rows"]) == 1
    assert data["rows"][0]["ident"] == "dz:3630989572"
    assert data["non_album_rows"] == []


def test_group_albums_promotes_mistagged_single_with_more_than_six_tracks(logged_in, library):
    for i in range(1, 8):
        library.add_to_library(
            "buitruonglinh",
            f"Track {i}",
            album="Từng Ngày Như Mãi Mãi",
            album_type="single",
            deezer_album_id="675589651",
            video_id=f"dz:btl-{i}",
            track_number=i,
        )

    data = logged_in.get("/api/library").json()
    assert len(data["albums"]) == 1
    assert data["albums"][0]["album"] == "Từng Ngày Như Mãi Mãi"
    assert data["albums"][0]["album_type"] == "album"
    assert data["albums"][0]["track_count"] == 7
    assert data["non_album_rows"] == []


def test_nav_counts_and_quality_cutoff_and_jobless_upgrade(logged_in, library, spotdl, probe, tmp_path):
    from dataclasses import replace
    from keo.cookies import ProbeResult

    library.add_review("rev1", "Artist", "Title", reason="pending")
    library.enqueue("q1", "A", "Queued", source="manual")
    nav = logged_in.get("/api/nav-counts")
    assert nav.status_code == 200
    assert nav.json()["nav_review_count"] == 1
    assert nav.json()["nav_active_jobs_count"] == 1

    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    cookie = tmp_path / "cookies.txt"
    cookie.write_text("cookie", encoding="utf-8")
    probe.results.append(ProbeResult([{"format_id": "141"}], ""))
    spotdl.settings = replace(spotdl.settings, format="opus", bitrate="disable", cookie_file=str(cookie))

    flac = music / "Lossless - Track.flac"
    flac.write_bytes(b"flac")
    s_flac = library.upsert_scanned_song("Lossless", "Track", str(flac))
    library.set_audio_cache(
        s_flac.id, audio_path=str(flac), mtime=1.0, size=4,
        card="FLAC · 900 kbps", details=(), has_cover=False,
    )

    low_mp3 = music / "Scanned - Low.mp3"
    low_mp3.write_bytes(b"mp3")
    s_low = library.upsert_scanned_song("Scanned", "Low", str(low_mp3))
    library.set_audio_cache(
        s_low.id, audio_path=str(low_mp3), mtime=1.0, size=3,
        card="MP3 · 128 kbps", details=(), has_cover=False,
    )

    upg = logged_in.get("/api/library?filter=upgradable").json()["rows"]
    upg_titles = {r["title"] for r in upg}
    assert "Track" not in upg_titles
    assert "Low" in upg_titles

    res = logged_in.post("/api/library/upgrade-all")
    assert res.status_code == 200
    assert res.json()["queued"] == 1
    assert not low_mp3.exists()
    assert flac.is_file()


def test_delete_scope_file_keeps_song_row_as_missing_for_all_kinds(logged_in, library, tmp_path):
    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    local_audio = music / "Local - Unmatched.mp3"
    local_audio.write_bytes(b"mp3")
    s_local = library.upsert_scanned_song("Local", "Unmatched", str(local_audio))
    library.set_audio_cache(
        s_local.id, audio_path=str(local_audio), mtime=1.0, size=3,
        card="MP3 · 320 kbps", details=(), has_cover=False,
    )

    res = logged_in.delete(f"/api/library/song/{s_local.id}?scope=file")
    assert res.status_code == 200
    updated = library.get_song(s_local.id)
    assert updated is not None
    assert updated.audio_path is None
    assert updated.file_state == "missing"

    detail = logged_in.get(f"/api/library/song/{s_local.id}").json()["song"]
    assert detail["label"] == "Missing"
    assert detail["color"] == "red"


def test_sse_events_requires_auth(client):
    assert client.get("/api/events?once=true").status_code == 401


def test_library_stream_supports_byte_ranges_and_sse_events(logged_in, library, tmp_path):
    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    audio = music / "Stream - Track.mp3"
    audio.write_bytes(b"0123456789ABCDEF")
    song = library.upsert_scanned_song("Stream", "Track", str(audio))

    # Full + 206 Range request
    full = logged_in.get(f"/api/library/song/{song.id}/stream")
    assert full.status_code == 200
    assert full.content == b"0123456789ABCDEF"
    assert full.headers.get("accept-ranges") == "bytes"

    partial = logged_in.get(
        f"/api/library/song/{song.id}/stream",
        headers={"Range": "bytes=4-7"},
    )
    assert partial.status_code == 206
    assert partial.content == b"4567"

    # Path outside music_dir is refused
    outside = tmp_path / "secret.mp3"
    outside.write_bytes(b"secret")
    bad = library.upsert_scanned_song("Other", "Secret", str(outside))
    assert logged_in.get(f"/api/library/song/{bad.id}/stream").status_code == 404

    # SSE endpoint emits single snapshot when once=true
    library.add_review("rev_sse", "A", "T", reason="pending")
    library.enqueue("job_sse", "A", "T", source="manual")
    ev = logged_in.get("/api/events?once=true")
    assert ev.status_code == 200
    assert ev.headers["content-type"].startswith("text/event-stream")
    assert "event: state" in ev.text
    assert '"nav_review_count":1' in ev.text
    assert '"nav_active_jobs_count":1' in ev.text


def test_sync_album_from_deezer_stamps_tags_on_existing_files_and_skips_bookmarked(
    logged_in, library, musicbrainz, tmp_path, monkeypatch
):
    from keo.deezer import DeezerTrack

    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    f1 = music / "SOOBIN - Heyyy.m4a"
    f1.write_bytes(b"audio-bytes")

    s1 = library.add_to_library(
        "SOOBIN",
        "Heyyy",
        album="Heyyy",
        album_type="album",
        deezer_album_id="847776962",
        video_id="dz:t1",
        track_number=1,
        disc_number=1,
    )
    library.set_audio_cache(s1.id, audio_path=str(f1), mtime=1.0, size=11, card="AAC", details=(), has_cover=True)
    # Restore canonical album in DB (as v17 migration did) while file on disk still holds stale tags
    with library._lock, library._db:
        library._db.execute(
            "UPDATE songs SET album = ?, track_number = ?, album_artist = ? WHERE id = ?",
            ("BẬT NÓ LÊN", 8, "SOOBIN", s1.id),
        )

    musicbrainz.release_tracks["847776962"] = [
        DeezerTrack("t1", "Heyyy", "SOOBIN", "BẬT NÓ LÊN", "847776962", "album", 8, 9, ""),
        DeezerTrack("t2", "Luật Anh", "SOOBIN", "BẬT NÓ LÊN", "847776962", "album", 9, 9, ""),
    ]

    stamped = []
    refreshed = []

    def fake_write_tags(path, **kw):
        stamped.append((path, kw))
        path.write_bytes(b"audio-bytes-tagged")

    monkeypatch.setattr("keo.web.routes_library.write_tags", fake_write_tags)
    monkeypatch.setattr(
        "keo.web.routes_library.refresh_song_cache",
        lambda lib, kind, ident, path: refreshed.append((kind, ident, path)),
    )

    res = logged_in.post(
        "/api/library/albums/sync",
        json={"rg_id": "847776962", "album": "BẬT NÓ LÊN", "artist": "SOOBIN"},
    )
    assert res.status_code == 200
    assert res.json() == {"found": True, "rg_id": "847776962", "album": "BẬT NÓ LÊN", "added": 2}
    assert stamped == [
        (
            f1,
            {
                "artist": "SOOBIN",
                "title": "Heyyy",
                "album": "BẬT NÓ LÊN",
                "album_artist": "SOOBIN",
                "track_number": 8,
                "disc_number": 1,
                "year": "",
                "genre": "",
            },
        )
    ]
    assert refreshed == [("song", str(s1.id), f1)]


def test_library_filtered_counts_scope_to_artist_and_query(logged_in, library, tmp_path):
    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    f1 = music / "Artist A - Track 1.mp3"
    f1.write_bytes(b"a" * 1024)
    f2 = music / "Artist B - Track 2.mp3"
    f2.write_bytes(b"b" * 2048)

    # Artist A: 1 album (1 owned, 1 missing) + 1 non-album missing
    s1 = library.add_to_library(
        "Artist A", "Track 1", album="Debut", album_type="album", video_id="dz:a1"
    )
    library.set_audio_cache(
        s1.id, audio_path=str(f1), mtime=1.0, size=1024, card="MP3 · 320 kbps", details=(), has_cover=False, album="Debut"
    )
    library.add_to_library(
        "Artist A", "Track 1b", album="Debut", album_type="album", video_id="dz:a2"
    )
    library.add_to_library("Artist A", "Loose Single", video_id="dz:a3")

    # Artist B: 1 album (1 owned)
    s2 = library.add_to_library(
        "Artist B", "Track 2", album="Other LP", album_type="album", video_id="dz:b1"
    )
    library.set_audio_cache(
        s2.id, audio_path=str(f2), mtime=1.0, size=2048, card="AAC · 256 kbps", details=(), has_cover=False, album="Other LP"
    )

    by_artist = logged_in.get("/api/library?artist=Artist%20A").json()
    assert by_artist["total_count"] == 3
    assert by_artist["missing_count"] == 2
    assert by_artist["albums_count"] == 1
    assert by_artist["non_album_count"] == 1
    assert by_artist["artists_count"] == 1
    assert by_artist["scoped_size"] == 1024
    assert by_artist["scoped_size_human"] == "1 KB"
    assert "2 on disk" in by_artist["stats"]
    assert "2 bookmarked" in by_artist["stats"]

    # Filter pill selection keeps scope counts for Artist A so pills stay switchable
    by_artist_missing = logged_in.get("/api/library?artist=Artist%20A&filter=missing").json()
    assert by_artist_missing["total_count"] == 3
    assert by_artist_missing["missing_count"] == 2
    assert by_artist_missing["albums_count"] == 1
    assert by_artist_missing["non_album_count"] == 1

    # Query scopes counts to matching rows
    by_q = logged_in.get("/api/library?q=Debut").json()
    assert by_q["total_count"] == 2
    assert by_q["missing_count"] == 1
    assert by_q["albums_count"] == 1
    assert by_q["non_album_count"] == 0


def test_library_sort_order_and_completion_sort(logged_in, library, tmp_path):
    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    f_half = music / "Half.mp3"
    f_half.write_bytes(b"a" * 2048)
    f_full1 = music / "Full1.mp3"
    f_full1.write_bytes(b"b" * 1024)
    f_full2 = music / "Full2.mp3"
    f_full2.write_bytes(b"c" * 3072)

    # Zero: 0/3 (0%)
    for i in range(1, 4):
        library.add_to_library("Zeta", f"Z{i}", album="Zero Album", album_type="album", video_id=f"dz:z{i}")

    # Half: 1/2 (50%)
    sh = library.add_to_library("Mid", "M1", album="Half Album", album_type="album", video_id="dz:m1")
    library.set_audio_cache(sh.id, audio_path=str(f_half), mtime=1.0, size=2048, card="MP3", details=(), has_cover=False, album="Half Album")
    library.add_to_library("Mid", "M2", album="Half Album", album_type="album", video_id="dz:m2")

    # Full: 2/2 (100%)
    sf1 = library.add_to_library("Alpha", "A1", album="Full Album", album_type="album", video_id="dz:f1")
    library.set_audio_cache(sf1.id, audio_path=str(f_full1), mtime=1.0, size=1024, card="MP3", details=(), has_cover=False, album="Full Album")
    sf2 = library.add_to_library("Alpha", "A2", album="Full Album", album_type="album", video_id="dz:f2")
    library.set_audio_cache(sf2.id, audio_path=str(f_full2), mtime=1.0, size=3072, card="MP3", details=(), has_cover=False, album="Full Album")

    # Non-album tracks for row sort tests
    sn1 = library.add_to_library("Beta", "Small Song", video_id="dz:na1")
    library.set_audio_cache(sn1.id, audio_path=str(f_full1), mtime=1.0, size=1024, card="MP3", details=(), has_cover=False)
    sn2 = library.add_to_library("Gamma", "Big Song", video_id="dz:na2")
    library.set_audio_cache(sn2.id, audio_path=str(f_full2), mtime=1.0, size=3072, card="MP3", details=(), has_cover=False)
    library.add_to_library("Delta", "Missing Song", video_id="dz:na3")

    comp_asc = logged_in.get("/api/library?view=albums&sort=completion&order=asc").json()
    assert comp_asc["order"] == "asc"
    assert [a["album"] for a in comp_asc["albums"]] == ["Zero Album", "Half Album", "Full Album"]

    comp_desc = logged_in.get("/api/library?view=albums&sort=completion&order=desc").json()
    assert comp_desc["order"] == "desc"
    assert [a["album"] for a in comp_desc["albums"]] == ["Full Album", "Half Album", "Zero Album"]

    artist_desc = logged_in.get("/api/library?view=albums&sort=artist&order=desc").json()
    assert [a["artist"] for a in artist_desc["albums"]] == ["Zeta", "Mid", "Alpha"]

    title_desc = logged_in.get("/api/library?view=albums&sort=title&order=desc").json()
    assert [a["album"] for a in title_desc["albums"]] == ["Zero Album", "Half Album", "Full Album"]

    size_asc = logged_in.get("/api/library?view=non-albums&sort=size&order=asc").json()
    assert [r["title"] for r in size_asc["rows"]] == ["Missing Song", "Small Song", "Big Song"]

    # Default order is desc for size, asc for others; invalid order falls back to default
    size_default = logged_in.get("/api/library?view=non-albums&sort=size&order=bogus").json()
    assert size_default["order"] == "desc"
    assert [r["title"] for r in size_default["rows"]] == ["Big Song", "Small Song", "Missing Song"]

    na_comp = logged_in.get("/api/library?view=non-albums&sort=completion&order=asc").json()
    assert na_comp["rows"][0]["title"] == "Missing Song"


def test_library_artists_view_aggregates_and_trims_payload(logged_in, library, tmp_path):
    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    f1 = music / "Alpha1.mp3"
    f1.write_bytes(b"1" * 1500)
    f2 = music / "Alpha2.mp3"
    f2.write_bytes(b"2" * 2500)

    # Alpha album with featured artist on track 2 (album_artist='Alpha')
    s1 = library.add_to_library(
        "Alpha", "Intro", album="First LP", album_type="album", video_id="dz:al1", cover_url="https://img/alpha.jpg"
    )
    library.set_audio_cache(s1.id, audio_path=str(f1), mtime=1.0, size=1500, card="MP3", details=(), has_cover=False, album="First LP", album_artist="Alpha")
    library.add_to_library(
        "Alpha, Guest", "Collab", album="First LP", album_type="album", video_id="dz:al2"
    )
    # Alpha non-album track on disk
    s3 = library.add_to_library("Alpha", "Standalone", video_id="dz:al3")
    library.set_audio_cache(s3.id, audio_path=str(f2), mtime=1.0, size=2500, card="MP3", details=(), has_cover=False)

    # Beta missing single
    library.add_to_library("Beta", "Single", video_id="dz:be1")

    res = logged_in.get("/api/library?view=artists")
    assert res.status_code == 200
    body = res.json()
    assert body["rows"] == []
    assert body["non_album_rows"] == []
    assert body["albums"] == []
    assert body["artists_count"] == 2
    assert len(body["artists"]) == 2

    alpha = next(a for a in body["artists"] if a["artist"] == "Alpha")
    assert alpha["album_count"] == 1
    assert alpha["track_count"] == 3
    assert alpha["owned_count"] == 2
    assert alpha["missing_count"] == 1
    assert alpha["size"] == 4000
    assert alpha["cover"] == "https://img/alpha.jpg"

    beta = next(a for a in body["artists"] if a["artist"] == "Beta")
    assert beta["album_count"] == 0
    assert beta["track_count"] == 1
    assert beta["owned_count"] == 0
    assert beta["missing_count"] == 1
    assert beta["size"] == 0


def test_release_group_tracks_matches_multi_artist_owned_song(logged_in, library, musicbrainz):
    from keo.deezer import DeezerTrack

    owned = library.add_to_library(
        "TeuYungBoy, BIG WIND, DONAL",
        "ĐOÁ HOA",
        album="ĐOÁ HOA",
        video_id="3oRwmrm9br4",
    )
    library.set_song_audio_path(owned.id, "/music/TeuYungBoy, BIG WIND, DONAL - ĐOÁ HOA.m4a")

    musicbrainz.release_tracks["rg_dh"] = [
        DeezerTrack("rec_dh", "ĐOÁ HOA", "TeuYungBoy", "ĐOÁ HOA", "rg_dh", "single", 1, 1, ""),
    ]
    res = logged_in.get("/api/library/release-group/rg_dh/tracks")
    assert res.status_code == 200
    tracks = res.json()["tracks"]
    assert len(tracks) == 1
    assert tracks[0]["owned"] is True


def test_collect_rows_does_not_surface_orphan_mv_job_when_song_swapped_to_official_audio(
    logged_in, library, tmp_path
):
    music = tmp_path / "music"
    music.mkdir(parents=True, exist_ok=True)
    audio = music / "Amee - MỘNG YU.m4a"
    audio.write_bytes(b"m4a")

    song = library.add_to_library(
        "Amee",
        "MỘNG YU",
        album="MỘNGMEE",
        album_type="ep",
        deezer_album_id="621845591",
        video_id="iLVEfrRzPrk",
        track_number=1,
    )
    library.set_audio_cache(
        song.id,
        audio_path=str(audio),
        mtime=1.0,
        size=3,
        card="AAC",
        details=(),
        has_cover=False,
        album="MỘNGMEE",
        track_number=1,
    )
    job = library.enqueue(
        "09Mh7GgUFFA",
        "AMEE",
        "MỘNG YU - AMEE x MCK | Official Music Video (‘MỘNGMEE’ mini album)",
        source="review",
    )
    library.finish(job.id, ok=True)

    res = logged_in.get("/api/library?view=all")
    assert res.status_code == 200
    body = res.json()
    assert len(body["rows"]) == 1
    assert body["rows"][0]["video_id"] == "iLVEfrRzPrk"
    assert body["rows"][0]["label"] == "On disk"


def test_artist_covers_cache_resolve_fallback_and_stage_header(logged_in, library, musicbrainz):
    library.add_to_library(
        "Amee",
        "Mộng Yu",
        album="MỘNGMEE",
        cover_url="https://album.example/mongmee.jpg",
        video_id="vid_amee",
    )
    library.add_to_library(
        "Local Only",
        "Track 1",
        album="Local Album",
        cover_url="https://album.example/local.jpg",
        video_id="vid_local",
    )

    initial = logged_in.get("/api/library?view=artists").json()
    artists_by_name = {a["artist"]: a for a in initial["artists"]}
    assert artists_by_name["Amee"]["cover"] == "https://album.example/mongmee.jpg"
    assert artists_by_name["Amee"]["cover_cached"] is False
    assert artists_by_name["Local Only"]["cover"] == "https://album.example/local.jpg"
    assert artists_by_name["Local Only"]["cover_cached"] is False

    # DeezerError must not poison the cache
    musicbrainz.fail = True
    err_res = logged_in.post(
        "/api/library/artist-covers",
        json={"artists": [{"key": artists_by_name["Amee"]["key"], "artist": "Amee"}]},
    )
    assert err_res.status_code == 200
    assert err_res.json()["covers"] == {}
    after_err = logged_in.get("/api/library?view=artists").json()
    assert {a["artist"]: a for a in after_err["artists"]}["Amee"]["cover_cached"] is False

    # Positive hit + negative miss caching
    musicbrainz.fail = False
    musicbrainz.artist_pictures["amee"] = "https://cdn-images.dzcdn.net/images/artist/amee/250x250.jpg"
    calls = 0
    orig_picture = musicbrainz.artist_picture

    def counted_picture(q: str) -> str:
        nonlocal calls
        calls += 1
        return orig_picture(q)

    musicbrainz.artist_picture = counted_picture

    res = logged_in.post(
        "/api/library/artist-covers",
        json={
            "artists": [
                {"key": artists_by_name["Amee"]["key"], "artist": "Amee"},
                {"key": artists_by_name["Local Only"]["key"], "artist": "Local Only"},
            ]
        },
    )
    assert res.status_code == 200
    assert res.json()["covers"] == {
        artists_by_name["Amee"]["key"]: "https://cdn-images.dzcdn.net/images/artist/amee/250x250.jpg"
    }
    assert calls == 2

    # Second call should serve from SQLite cache without hitting Deezer
    res2 = logged_in.post(
        "/api/library/artist-covers",
        json={
            "artists": [
                {"key": artists_by_name["Amee"]["key"], "artist": "Amee"},
                {"key": artists_by_name["Local Only"]["key"], "artist": "Local Only"},
            ]
        },
    )
    assert res2.status_code == 200
    assert calls == 2

    cached_view = logged_in.get("/api/library?view=artists").json()
    by_name = {a["artist"]: a for a in cached_view["artists"]}
    assert by_name["Amee"]["cover"] == "https://cdn-images.dzcdn.net/images/artist/amee/250x250.jpg"
    assert by_name["Amee"]["cover_cached"] is True
    # Negative-cached artist keeps album cover fallback and marks cover_cached=True
    assert by_name["Local Only"]["cover"] == "https://album.example/local.jpg"
    assert by_name["Local Only"]["cover_cached"] is True

    # Stage header when filtering by ?artist=Amee
    stage = logged_in.get("/api/library?view=albums&artist=Amee").json()
    assert stage["artist_cover"] == "https://cdn-images.dzcdn.net/images/artist/amee/250x250.jpg"
    assert stage["artist_cover_cached"] is True


def test_api_library_duplicates_groups_formats_ranks_best_and_skips_editions(logged_in, library, tmp_path):
    music = tmp_path / "music"
    music.mkdir(exist_ok=True)
    f_mp3 = music / "SOOBIN - Heyyy.mp3"
    f_opus = music / "SOOBIN - Heyyy.opus"
    f_live = music / "SOOBIN - Heyyy (Live).mp3"
    f_mp3.write_bytes(b"a" * 1000)
    f_opus.write_bytes(b"b" * 2000)
    f_live.write_bytes(b"c" * 1000)

    s_mp3 = library.upsert_scanned_song("SOOBIN", "Heyyy", str(f_mp3), album="Singles")
    library.set_audio_cache(
        s_mp3.id,
        audio_path=str(f_mp3),
        mtime=1.0,
        size=1000,
        card="MP3 · 128 kbps",
        details=(("Format", "MP3"),),
        has_cover=False,
    )
    s_opus = library.add_to_library("SOOBIN", "Heyyy", album="BẬT NÓ LÊN", video_id="dz:111")
    library.set_audio_cache(
        s_opus.id,
        audio_path=str(f_opus),
        mtime=1.0,
        size=2000,
        card="Opus · 192 kbps",
        details=(("Format", "Opus"),),
        has_cover=True,
    )
    s_live = library.upsert_scanned_song("SOOBIN", "Heyyy (Live)", str(f_live), album="Live")
    library.set_audio_cache(
        s_live.id,
        audio_path=str(f_live),
        mtime=1.0,
        size=1000,
        card="MP3 · 128 kbps",
        details=(("Format", "MP3"),),
        has_cover=False,
    )
    # Bookmarked-only track without file on disk must not appear as a duplicate
    library.add_to_library("SOOBIN", "Heyyy", album="Deluxe", video_id="dz:222")

    res = logged_in.get("/api/library/duplicates")
    assert res.status_code == 200
    body = res.json()
    assert body["group_count"] == 1
    assert body["extra_count"] == 1
    group = body["groups"][0]
    assert group["count"] == 2
    assert group["items"][0]["ident"] == "dz:111"
    assert group["items"][0]["recommended"] is True
    assert group["items"][1]["recommended"] is False


def test_api_library_song_lyrics_get_save_and_fetch(logged_in, library, tmp_path, monkeypatch):
    music = tmp_path / "music"
    music.mkdir(exist_ok=True)
    audio = music / "ILLIT - Magnetic.m4a"
    audio.write_bytes(b"m4a")
    song = library.add_to_library("ILLIT", "Magnetic", album="SUPER REAL ME", video_id="yt_mag")
    library.set_audio_cache(
        song.id,
        audio_path=str(audio),
        mtime=1.0,
        size=3,
        card="AAC · 256 kbps",
        details=(("Format", "AAC"),),
        has_cover=False,
    )

    monkeypatch.setattr("keo.youtube_dl.embed_lyrics", lambda path, text: True)
    monkeypatch.setattr("keo.youtube_dl.clear_embedded_lyrics", lambda path: True)

    res_get = logged_in.get("/api/library/video/yt_mag")
    assert res_get.status_code == 200
    assert res_get.json()["lyrics"] == ""
    assert res_get.json()["lyrics_source"] == ""

    res_save = logged_in.post(
        "/api/library/video/yt_mag/lyrics",
        json={"text": "[00:00.57] Baby\n[00:02.14] Magnetic"},
    )
    assert res_save.status_code == 200
    assert res_save.json()["lyrics_source"] == "lrc"
    assert audio.with_suffix(".lrc").is_file()

    res_get2 = logged_in.get("/api/library/video/yt_mag")
    assert res_get2.json()["lyrics_source"] == "lrc"
    assert "[00:00.57] Baby" in res_get2.json()["lyrics"]

    monkeypatch.setattr(
        "keo.web.routes_api.fetch_lrclib_lyrics",
        lambda *a, **kw: ("[00:01.00] Fetched\n", "Fetched\n"),
    )
    res_fetch = logged_in.post("/api/library/video/yt_mag/lyrics/fetch")
    assert res_fetch.status_code == 200
    assert res_fetch.json()["found"] is True
    assert res_fetch.json()["lyrics_source"] == "lrc"
    assert "[00:01.00] Fetched" in res_fetch.json()["lyrics"]

    res_clear = logged_in.post("/api/library/video/yt_mag/lyrics", json={"text": ""})
    assert res_clear.status_code == 200
    assert res_clear.json()["lyrics"] == ""
    assert not audio.with_suffix(".lrc").exists()


