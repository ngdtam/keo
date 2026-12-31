import subprocess
import time

from keo.config import SpotdlSettings
from keo.cookies import MISSING_LINE
from keo.jobs import Worker


def submit(worker, **kwargs):
    return worker.submit("vid1", "Sơn Tùng M-TP", "Lạc Trôi", **kwargs)


def test_submit_records_mp3_as_not_premium(worker):
    job = submit(worker)
    assert (job.format, job.premium) == ("mp3", 0)


def test_tap_creates_one_job_and_a_second_tap_reuses_it(worker, library):
    first = submit(worker)
    second = submit(worker)
    assert first.status == "queued"
    assert second.id == first.id
    assert len(library.list_jobs()) == 1


def test_owned_song_is_not_queued(worker, library):
    library.mark_owned("vid1", "Sơn Tùng M-TP", "Lạc Trôi", None)
    assert submit(worker) is None
    assert library.list_jobs() == []


def test_finished_download_marks_the_song_owned(worker, library, fake_youtube_runner):
    job = submit(worker)
    assert worker.run_once()
    done = library.get_job(job.id)
    assert done.status == "succeeded"
    assert len(fake_youtube_runner.calls) == 1
    assert library.is_owned("vid1", "Sơn Tùng M-TP", "Lạc Trôi")


def test_ytdlp_failure_retries_once_then_marks_job_failed(library, spotdl, cookies, tmp_path):
    music = tmp_path / "music"
    music.mkdir()
    calls = []

    def fail_yt(args, **kwargs):
        calls.append(args)
        return subprocess.CompletedProcess(args, 1, stdout="", stderr="yt-dlp error")

    w = Worker(
        library, spotdl, music_dir=music, cookies=cookies,
        youtube_runner=fail_yt, retry_delay_seconds=0.0,
    )
    job = submit(w)
    # First failure schedules persistent SQLite retry
    assert w.run_once() is True
    first = library.get_job(job.id)
    assert first.status == "failed" and first.retry_count == 1

    # Second failure permanently fails the job
    assert w.run_once() is True
    final = library.get_job(job.id)
    assert final.status == "failed"
    assert "yt-dlp error" in final.error
    assert len(calls) == 2
    assert not library.is_owned("vid1", "Sơn Tùng M-TP", "Lạc Trôi")


def test_ytdlp_ok_without_audio_file_fails(library, spotdl, cookies, tmp_path):
    music = tmp_path / "music"
    music.mkdir()

    def empty_yt_runner(args, **kwargs):
        return subprocess.CompletedProcess(args, 0, stdout="", stderr="")

    w = Worker(library, spotdl, music_dir=music, cookies=cookies, youtube_runner=empty_yt_runner)
    job = submit(w)
    assert w.run_once() is True
    done = library.get_job(job.id)
    assert done.status == "failed"
    assert "without producing an audio file" in (done.error or "")
    assert library.get_song_by_identifier("video", "vid1") is None


def test_ytdlp_ok_without_audio_file_includes_filter_reason(library, spotdl, cookies, tmp_path):
    music = tmp_path / "music"
    music.mkdir()

    def filtered_yt_runner(args, **kwargs):
        return subprocess.CompletedProcess(
            args,
            0,
            stdout="[download] Some Long Video does not pass filter (duration <= 600), skipping ..\n",
            stderr="",
        )

    w = Worker(library, spotdl, music_dir=music, cookies=cookies, youtube_runner=filtered_yt_runner)
    job = submit(w)
    assert w.run_once() is True
    done = library.get_job(job.id)
    assert done.status == "failed"
    assert "without producing an audio file" in (done.error or "")
    assert "does not pass filter (duration <= 600)" in (done.error or "")


def test_retry_requeues_job_and_succeeds(library, spotdl, cookies):
    fail = [True]

    def runner(args, **kwargs):
        if fail[0]:
            return subprocess.CompletedProcess(args, 1, stdout="", stderr="temp error")
        return subprocess.CompletedProcess(args, 0, stdout="ok", stderr="")

    w = Worker(library, spotdl, cookies=cookies, youtube_runner=runner, retry_delay_seconds=3600.0)
    job = submit(w)
    w.run_once()
    fail[0] = False
    retried = w.retry(job.id)
    assert (retried.id, retried.status) == (job.id, "queued")
    w.run_once()
    assert library.get_job(job.id).status == "succeeded"


def test_crash_fails_the_job_instead_of_the_worker(library, spotdl, cookies):
    def crashing_runner(args, **kwargs):
        raise OSError("disk full")

    w = Worker(library, spotdl, cookies=cookies, youtube_runner=crashing_runner, retry_delay_seconds=0.0)
    job = submit(w)
    assert w.run_once()
    assert w.run_once()
    stored = library.get_job(job.id)
    assert stored.status == "failed"
    assert "disk full" in stored.error


def test_started_worker_runs_the_queue(worker, library):
    worker.start()
    try:
        job = submit(worker)
        deadline = time.monotonic() + 5
        while library.get_job(job.id).status != "succeeded" and time.monotonic() < deadline:
            time.sleep(0.05)
    finally:
        worker.stop()
    assert library.get_job(job.id).status == "succeeded"


def test_queue_error_does_not_kill_the_worker(worker, library, monkeypatch):
    monkeypatch.setattr("keo.jobs.IDLE_WAIT_SECONDS", 0.01)
    claims = []

    def claim_next():
        claims.append(1)
        if len(claims) == 1:
            raise RuntimeError("queue error")
        return None

    library.claim_next = claim_next
    worker.start()
    try:
        deadline = time.monotonic() + 2
        while len(claims) < 2 and time.monotonic() < deadline:
            time.sleep(0.05)
        assert len(claims) >= 2
        assert worker._thread.is_alive()
    finally:
        worker.stop()
    assert not worker._thread.is_alive()


def test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(worker, spotdl, tmp_path):
    path = tmp_path / "cookies.txt"
    path.write_text("a", encoding="utf-8")
    spotdl.settings = SpotdlSettings(format="mp3", bitrate="disable", cookie_file=str(path))
    job = submit(worker)
    assert (job.format, job.premium) == ("mp3", 1)


def test_a_premium_job_fails_before_download_when_the_cookie_is_missing(worker, library, spotdl, fake_youtube_runner):
    spotdl.settings = SpotdlSettings(format="opus")
    job = submit(worker)
    assert job.premium == 0
    assert worker.run_once()
    stored = library.get_job(job.id)
    assert (stored.status, stored.error) == ("failed", MISSING_LINE)
    assert fake_youtube_runner.calls == []


def test_youtube_source_job_downloads_via_youtube_and_marks_owned(library, spotdl, cookies, tmp_path):
    music = tmp_path / "music"
    music.mkdir()
    calls = []

    def fake_youtube_runner(args, **kwargs):
        calls.append(args)
        target = music / "Low G" / "Singles" / "An Thần.mp3"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"dummy audio")
        return subprocess.CompletedProcess(args, 0, stdout="Downloaded", stderr="")

    yt_worker = Worker(library, spotdl, music_dir=music, cookies=cookies, youtube_runner=fake_youtube_runner)
    library.add_review("vid_yt", "Low G", "An Thần", reason="no_metadata")
    job = yt_worker.submit("vid_yt", "Low G", "An Thần", source="youtube")
    assert job.source == "youtube"
    assert yt_worker.run_once()
    stored = library.get_job(job.id)
    assert stored.status == "succeeded"
    assert len(calls) == 1
    assert library.is_owned("vid_yt", "Low G", "An Thần")
    assert library.list_review() == []
    assert library.audio_path("vid_yt") == str(music / "Low G" / "Singles" / "An Thần.mp3")


def test_youtube_source_job_records_failure(library, spotdl, cookies, tmp_path):
    def failing_runner(args, **kwargs):
        return subprocess.CompletedProcess(args, 1, stdout="", stderr="yt-dlp error")

    yt_worker = Worker(
        library, spotdl, music_dir=tmp_path, cookies=cookies,
        youtube_runner=failing_runner, retry_delay_seconds=0.0,
    )
    job = yt_worker.submit("vid_yt_fail", "Artist", "Fail", source="youtube")
    assert yt_worker.run_once()
    assert yt_worker.run_once()
    stored = library.get_job(job.id)
    assert stored.status == "failed"
    assert "yt-dlp error" in stored.error
    assert not library.is_owned("vid_yt_fail", "Artist", "Fail")


def test_worker_fails_when_free_space_below_threshold(library, spotdl, cookies, fake_youtube_runner, tmp_path, monkeypatch):
    import shutil
    from collections import namedtuple

    Usage = namedtuple("Usage", "total used free")
    monkeypatch.setattr(shutil, "disk_usage", lambda p: Usage(1000, 990, 10 * 1024 * 1024))
    w = Worker(library, spotdl, music_dir=tmp_path, cookies=cookies, youtube_runner=fake_youtube_runner)
    job = w.submit("vid_space", "Artist", "Track")
    assert w.run_once()
    stored = library.get_job(job.id)
    assert stored.status == "failed"
    assert "free disk space" in stored.error.lower()
    assert fake_youtube_runner.calls == []


def test_worker_auto_retries_once_then_succeeds_on_second_attempt(library, spotdl, cookies, tmp_path):
    music = tmp_path / "music"
    music.mkdir()
    attempts = [0]

    def flaky_yt(args, **kwargs):
        attempts[0] += 1
        if attempts[0] == 1:
            return subprocess.CompletedProcess(args, 1, stdout="", stderr="Temporary network error")
        target = music / "Artist" / "Singles" / "Song.mp3"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"yt")
        return subprocess.CompletedProcess(args, 0, stdout="ok", stderr="")

    w = Worker(
        library, spotdl, music_dir=music, cookies=cookies,
        youtube_runner=flaky_yt, retry_delay_seconds=0.0,
    )
    job = w.submit("vid_r", "Artist", "Song")

    assert w.run_once()
    assert library.get_job(job.id).status == "failed"
    assert library.get_job(job.id).retry_count == 1

    assert w.run_once()
    assert library.get_job(job.id).status == "succeeded"
    assert attempts[0] == 2


def test_submit_allow_missing_queues_bookmarked_song_but_skips_owned_with_audio(library, spotdl, cookies):
    library.mark_owned("dz:rec1", "Artist", "Title", None)
    w = Worker(library, spotdl, cookies=cookies)

    assert w.submit("dz:rec1", "Artist", "Title") is None
    job = w.submit("dz:rec1", "Artist", "Title", allow_missing=True)
    assert job is not None
    assert job.video_id == "dz:rec1"

    library.mark_owned("dz:rec2", "Artist2", "Title2", None)
    library.set_audio_path("dz:rec2", "/music/Artist2 - Title2.mp3")
    assert w.submit("dz:rec2", "Artist2", "Title2", allow_missing=True) is None


def test_worker_run_once_on_bookmarked_track_preserves_metadata_and_sets_audio(library, spotdl, cookies, tmp_path, monkeypatch):
    music = tmp_path / "music"
    music.mkdir()
    library.add_to_library(
        "Artist A",
        "Bookmarked Song",
        album="Some Album",
        album_type="album",
        deezer_album_id="rg-1",
        video_id="dz:rec-bookmarked",
        cover_url="https://cover.example/rg-1.jpg",
    )

    def fake_yt(args, **kwargs):
        out = music / "Artist A - Bookmarked Song.mp3"
        out.write_bytes(b"audio-bytes")
        return subprocess.CompletedProcess(args, 0, stdout=f"{out}\n", stderr="")

    monkeypatch.setattr("keo.jobs.write_tags", lambda *a, **kw: None)
    monkeypatch.setattr("keo.jobs.embed_cover_art", lambda *a, **kw: True)
    w = Worker(library, spotdl, music_dir=music, cookies=cookies, youtube_runner=fake_yt)
    job = w.submit("dz:rec-bookmarked", "Artist A", "Bookmarked Song", allow_missing=True)
    assert job is not None
    assert w.run_once() is True

    songs = library.list_songs()
    assert len(songs) == 1
    song = songs[0]
    assert song.video_id == "dz:rec-bookmarked"
    assert song.audio_path == str(music / "Artist A - Bookmarked Song.mp3")
    assert song.deezer_album_id == "rg-1"
    assert song.cover_url == "https://cover.example/rg-1.jpg"


def test_worker_run_once_downloads_missing_track_that_already_has_spotify_id(library, spotdl, cookies, tmp_path, monkeypatch):
    music = tmp_path / "music"
    music.mkdir()
    song = library.add_to_library(
        "Artist A",
        "Redownload Song",
        album="Album X",
        deezer_album_id="rg-x",
        video_id="dz:rec-x",
    )
    library.mark_owned("dz:rec-x", "Artist A", "Redownload Song", "sp-x")
    assert library.get_song(song.id).audio_path is None

    def fake_yt(args, **kwargs):
        out = music / "Artist A - Redownload Song.mp3"
        out.write_bytes(b"audio-bytes")
        return subprocess.CompletedProcess(args, 0, stdout=f"{out}\n", stderr="")

    monkeypatch.setattr("keo.jobs.write_tags", lambda *a, **kw: None)
    w = Worker(library, spotdl, music_dir=music, cookies=cookies, youtube_runner=fake_yt)
    job = w.submit(
        "dz:rec-x",
        "Artist A",
        "Redownload Song",
        source="library",
        spotify_id="sp-x",
        allow_missing=True,
    )
    assert job is not None
    assert w.run_once() is True
    updated = library.get_song(song.id)
    assert updated.audio_path == str(music / "Artist A - Redownload Song.mp3")
    assert updated.deezer_album_id == "rg-x"


def test_youtube_fallback_writes_bookmarked_album_tags_and_uses_printed_path(
    library, spotdl, cookies, tmp_path, monkeypatch
):
    music = tmp_path / "music"
    music.mkdir()
    song = library.add_to_library(
        "Main Artist, Feat",
        "Deep Cut",
        album="Studio LP",
        video_id="yt123",
        track_number=7,
        disc_number=2,
    )
    library.set_song_scan_tags(song.id, album_artist="Main Artist")

    target_file = music / "custom_subdir" / "Main Artist, Feat - Deep Cut.mp3"
    written_tags = []

    def fake_runner(args, **kwargs):
        assert "--no-simulate" in args
        assert "--print" in args and "after_move:filepath" in args
        target_file.parent.mkdir(parents=True, exist_ok=True)
        target_file.write_bytes(b"mp3")
        return subprocess.CompletedProcess(args, 0, stdout=f"{target_file}\n", stderr="")

    monkeypatch.setattr(
        "keo.jobs.write_tags",
        lambda path, **kw: written_tags.append((path, kw)),
    )
    yt_worker = Worker(library, spotdl, music_dir=music, cookies=cookies, youtube_runner=fake_runner)
    job = yt_worker.submit("yt123", "Main Artist, Feat", "Deep Cut", source="youtube", allow_missing=True)
    assert job is not None
    assert yt_worker.run_once() is True
    assert written_tags == [
        (
            target_file,
            {
                "artist": "Main Artist, Feat",
                "title": "Deep Cut",
                "album": "Studio LP",
                "album_artist": "Main Artist",
                "track_number": 7,
                "disc_number": 2,
                "year": "",
                "genre": "",
            },
        )
    ]
    assert library.get_song(song.id).audio_path == str(target_file)


def test_youtube_fallback_writes_lrclib_lrc_when_enabled(
    library, spotdl, cookies, tmp_path, monkeypatch
):
    from dataclasses import replace

    music = tmp_path / "music"
    music.mkdir()
    spotdl.settings = replace(spotdl.settings, generate_lrc=True)
    song = library.add_to_library(
        "Đen",
        "Lối Nhỏ",
        album="Show Của Đen",
        video_id="ytlrc",
    )
    target_file = music / "Đen - Lối Nhỏ.mp3"

    def fake_runner(args, **kwargs):
        target_file.write_bytes(b"mp3")
        return subprocess.CompletedProcess(args, 0, stdout=f"{target_file}\n", stderr="")

    monkeypatch.setattr("keo.jobs.write_tags", lambda path, **kw: None)
    monkeypatch.setattr("keo.jobs.read_audio_duration", lambda path: 240.0)
    calls = []
    monkeypatch.setattr(
        "keo.jobs.fetch_lrclib_lyrics",
        lambda artist, title, *, album="", duration=None: (
            calls.append((artist, title, album, duration)) or ("[00:05.00] Lối nhỏ\n", "Lối nhỏ\n")
        ),
    )

    yt_worker = Worker(library, spotdl, music_dir=music, cookies=cookies, youtube_runner=fake_runner)
    job = yt_worker.submit("ytlrc", "Đen", "Lối Nhỏ", source="youtube", allow_missing=True)
    assert job is not None
    assert yt_worker.run_once() is True
    assert calls == [("Đen", "Lối Nhỏ", "Show Của Đen", 240.0)]
    assert target_file.with_suffix(".lrc").read_text(encoding="utf-8") == "[00:05.00] Lối nhỏ\n"
    assert library.get_song(song.id).audio_path == str(target_file)


def test_worker_youtube_source_respects_cookie_gate(library, spotdl, cookies, fake_youtube_runner, tmp_path):
    from keo.config import SpotdlSettings

    spotdl.settings = SpotdlSettings(format="opus")
    w = Worker(library, spotdl, music_dir=tmp_path, cookies=cookies, youtube_runner=fake_youtube_runner)
    job = w.submit("yt_blocked", "Artist", "Song", source="youtube")
    assert job is not None
    assert w.run_once() is True
    finished = library.get_job(job.id)
    assert finished is not None
    assert finished.status == "failed"
    assert fake_youtube_runner.calls == []


def test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not(
    library, spotdl, cookies, fake_youtube_runner, tmp_path
):
    w = Worker(
        library, spotdl, music_dir=tmp_path, cookies=cookies,
        youtube_runner=fake_youtube_runner, max_fallback_duration=600,
    )
    out_file = tmp_path / "Artist - Song.mp3"

    def ok_runner(args, **kwargs):
        out_file.write_bytes(b"mp3")
        return subprocess.CompletedProcess(args, 0, stdout=f"{out_file}\n", stderr="")

    w._youtube_runner = ok_runner
    # Automatic fallback (no Spotify candidate) gets --match-filter duration <= 600
    captured = []
    def spy_runner(args, **kwargs):
        captured.append(args)
        return ok_runner(args, **kwargs)
    w._youtube_runner = spy_runner

    w.submit("fb1", "Artist", "Song", source="manual")
    assert w.run_once() is True
    assert "--match-filter" in captured[0]
    assert "duration <= 600" in captured[0]
    assert library.list_events()[0].detail == "yt-dlp"

    # Direct YouTube download does not enforce fallback max_duration
    w.submit("yt1", "Artist", "Song 2", source="youtube")
    assert w.run_once() is True
    assert "--match-filter" not in captured[1]
    assert library.list_events()[0].detail == "youtube-direct"


def test_worker_persistent_retry_survives_restart_and_honors_job_format(
    library, spotdl, cookies, tmp_path
):
    music = tmp_path / "music"
    music.mkdir()
    spotdl.settings = SpotdlSettings(format="flac")

    def fail_yt(args, **kwargs):
        return subprocess.CompletedProcess(args, 1, stdout="", stderr="temporary glitch")

    w1 = Worker(library, spotdl, music_dir=music, cookies=cookies, youtube_runner=fail_yt, retry_delay_seconds=0.0)
    job = w1.submit("v_persist", "Artist", "Track")
    assert w1.run_once() is True
    after_first = library.get_job(job.id)
    assert after_first.status == "failed" and after_first.retry_count == 1

    # Fresh Worker simulates container restart: requeues from SQLite and honors job.format
    spotdl.use(SpotdlSettings(format="mp3"))
    seen_formats = []

    def ok_yt(args, **kwargs):
        seen_formats.append(args[args.index("--audio-format") + 1])
        out = music / "Artist - Track.flac"
        out.write_bytes(b"flac-bytes")
        return subprocess.CompletedProcess(args, 0, stdout=f"{out}\n", stderr="")

    w2 = Worker(library, spotdl, music_dir=music, cookies=cookies, youtube_runner=ok_yt, retry_delay_seconds=0.0)
    assert w2.run_once() is True
    assert library.get_job(job.id).status == "succeeded"
    assert seen_formats == ["flac"]
    assert (music / "Artist - Track.flac").is_file()


def test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success(
    library, spotdl, cookies, tmp_path
):
    now = [1000.0]
    music = tmp_path / "music"
    music.mkdir()

    def failing_yt(args, **kwargs):
        return subprocess.CompletedProcess(args, 1, stdout="", stderr="HTTP Error 429: Too Many Requests")

    w = Worker(
        library,
        spotdl,
        music_dir=music,
        cookies=cookies,
        youtube_runner=failing_yt,
        mono_clock=lambda: now[0],
    )
    j1 = w.submit("yt_429_1", "Artist", "One", source="youtube")
    j2 = w.submit("yt_429_2", "Artist", "Two", source="youtube")
    assert w.run_once() is True
    assert library.get_job(j1.id).status == "failed"
    assert w.backoff_status()["active"] is True
    assert w.run_once() is False

    now[0] += 61.0
    out_file = music / "Artist - Two.mp3"

    def ok_yt(args, **kwargs):
        out_file.write_bytes(b"mp3")
        return subprocess.CompletedProcess(args, 0, stdout=f"{out_file}\n", stderr="")

    w._youtube_runner = ok_yt
    assert w.run_once() is True
    assert library.get_job(j2.id).status == "succeeded"
    assert w.backoff_status()["active"] is False
    assert w.backoff_status()["failures"] == 0


def test_ytdlp_stamps_canonical_db_tags_before_refresh(
    library, spotdl, cookies, tmp_path, monkeypatch
):
    music = tmp_path / "music"
    music.mkdir()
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
    library.set_song_scan_tags(rg_song.id, album_artist="SOOBIN")

    call_order = []
    written = []

    monkeypatch.setattr(
        "keo.jobs.write_tags",
        lambda path, **kw: (call_order.append(("write_tags", path.name)), written.append((path.name, kw))),
    )
    monkeypatch.setattr(
        "keo.jobs.refresh_song_cache",
        lambda lib, kind, ident, path, **kw: call_order.append(("refresh", path.name)),
    )

    def ok_yt(args, **kwargs):
        out = music / "SOOBIN - Heyyy.m4a"
        out.write_bytes(b"m4a")
        return subprocess.CompletedProcess(args, 0, stdout=f"{out}\n", stderr="")

    w = Worker(library, spotdl, music_dir=music, cookies=cookies, youtube_runner=ok_yt)
    job = w.submit("dz:3630989632", "SOOBIN", "Heyyy", allow_missing=True)
    assert job is not None
    assert w.run_once() is True

    assert written == [
        (
            "SOOBIN - Heyyy.m4a",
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
    assert call_order == [
        ("write_tags", "SOOBIN - Heyyy.m4a"),
        ("refresh", "SOOBIN - Heyyy.m4a"),
    ]


def test_youtube_fallback_embeds_plain_lyrics_before_refresh_when_no_synced(
    library, spotdl, cookies, tmp_path, monkeypatch
):
    from dataclasses import replace

    music = tmp_path / "music"
    music.mkdir()
    spotdl.settings = replace(spotdl.settings, generate_lrc=True)
    library.add_to_library("Đen", "Bài Này Chill Phết", video_id="ytplain")
    target_file = music / "Đen - Bài Này Chill Phết.mp3"

    def fake_runner(args, **kwargs):
        target_file.write_bytes(b"mp3")
        return subprocess.CompletedProcess(args, 0, stdout=f"{target_file}\n", stderr="")

    events = []
    monkeypatch.setattr("keo.jobs.write_tags", lambda path, **kw: None)
    monkeypatch.setattr("keo.jobs.read_audio_duration", lambda path: 200.0)
    monkeypatch.setattr("keo.jobs.fetch_lrclib_lyrics", lambda *a, **kw: (None, "Plain line\n"))
    monkeypatch.setattr("keo.jobs.embed_lyrics", lambda path, text: events.append(("embed_lyrics", path, text)) or True)
    monkeypatch.setattr("keo.jobs.refresh_song_cache", lambda lib, kind, ident, path, **kw: events.append(("refresh", ident)))

    yt_worker = Worker(library, spotdl, music_dir=music, cookies=cookies, youtube_runner=fake_runner)
    job = yt_worker.submit("ytplain", "Đen", "Bài Này Chill Phết", source="youtube", allow_missing=True)
    assert job is not None
    assert yt_worker.run_once() is True
    assert not target_file.with_suffix(".lrc").exists()
    assert events == [("embed_lyrics", target_file, "Plain line\n"), ("refresh", "ytplain")]


def test_youtube_resolves_synthetic_id_via_catalog_and_falls_back_on_weak_or_error(
    library, spotdl, cookies, tmp_path, monkeypatch
):
    from keo.records import SongRow

    music = tmp_path / "music"
    music.mkdir()
    library.add_to_library(
        "SOOBIN",
        "Heyyy",
        album="BẬT NÓ LÊN",
        deezer_album_id="847776962",
        video_id="dz:3630989632",
        track_number=8,
    )
    library.add_to_library("Artist B", "Track B", video_id="dz:weak1")
    library.add_to_library("Artist C", "Track C", video_id="dz:err1")

    class FakeCatalog:
        def __init__(self):
            self.queries = []

        def is_configured(self):
            return True

        def search(self, query):
            self.queries.append(query)
            if "Heyyy" in query:
                return [
                    SongRow("wrong1", "Completely Different", ("Other",), None),
                    SongRow("yt_heyyy", "Heyyy", ("SOOBIN",), None),
                ]
            if "Track B" in query:
                return [SongRow("bad_vid", "Wrong Song", ("Someone Else",), None)]
            raise RuntimeError("ytm offline")

    captured_targets = []

    def fake_runner(args, **kwargs):
        captured_targets.append(args[-1])
        out = music / "out.mp3"
        out.write_bytes(b"mp3")
        return subprocess.CompletedProcess(args, 0, stdout=f"{out}\n", stderr="")

    monkeypatch.setattr("keo.jobs.write_tags", lambda path, **kw: None)
    monkeypatch.setattr("keo.jobs.refresh_song_cache", lambda *a, **kw: None)

    cat = FakeCatalog()
    w = Worker(library, spotdl, music_dir=music, cookies=cookies, catalog=cat, youtube_runner=fake_runner)

    w.submit("dz:3630989632", "SOOBIN", "Heyyy", source="youtube", allow_missing=True)
    w.submit("dz:weak1", "Artist B", "Track B", source="youtube", allow_missing=True)
    w.submit("dz:err1", "Artist C", "Track C", source="youtube", allow_missing=True)
    assert w.run_once() is True
    assert w.run_once() is True
    assert w.run_once() is True

    assert captured_targets == [
        "https://www.youtube.com/watch?v=yt_heyyy",
        "ytsearch1:Artist B - Track B",
        "ytsearch1:Artist C - Track C",
    ]
    # Original dz: row updated in-place without creating a duplicate row under yt_heyyy
    assert library.get_song_by_identifier("video", "dz:3630989632").audio_path is not None
    assert library.get_song_by_identifier("video", "yt_heyyy") is None


def test_youtube_embeds_cover_art_before_refresh_unless_skip_album_art(
    library, spotdl, cookies, tmp_path, monkeypatch
):
    from dataclasses import replace

    music = tmp_path / "music"
    music.mkdir()
    library.add_to_library(
        "SOOBIN",
        "giá như",
        album="BẬT NÓ LÊN",
        video_id="dz:cover1",
        cover_url="https://cdn.example/bnl.jpg",
    )
    library.add_to_library(
        "SOOBIN",
        "Luật Anh",
        album="BẬT NÓ LÊN",
        video_id="dz:cover2",
        cover_url="https://cdn.example/bnl2.jpg",
    )

    out_file = music / "track.mp3"
    seen_args = []

    def fake_runner(args, **kwargs):
        seen_args.append(args)
        out_file.write_bytes(b"mp3")
        return subprocess.CompletedProcess(args, 0, stdout=f"{out_file}\n", stderr="")

    order = []
    monkeypatch.setattr("keo.jobs.write_tags", lambda path, **kw: order.append("write_tags"))
    monkeypatch.setattr("keo.jobs.embed_cover_art", lambda path, url: order.append(("embed_cover", url)) or True)
    monkeypatch.setattr("keo.jobs.refresh_song_cache", lambda lib, kind, ident, path, **kw: order.append(("refresh", ident)))

    w = Worker(library, spotdl, music_dir=music, cookies=cookies, youtube_runner=fake_runner)
    w.submit("dz:cover1", "SOOBIN", "giá như", source="youtube", allow_missing=True)
    assert w.run_once() is True
    assert order == ["write_tags", ("embed_cover", "https://cdn.example/bnl.jpg"), ("refresh", "dz:cover1")]
    assert "--embed-thumbnail" in seen_args[0]

    order.clear()
    spotdl.settings = replace(spotdl.settings, skip_album_art=True)
    w.submit("dz:cover2", "SOOBIN", "Luật Anh", source="youtube", allow_missing=True)
    assert w.run_once() is True
    assert order == ["write_tags", ("refresh", "dz:cover2")]
    assert "--embed-thumbnail" not in seen_args[1]


def test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked(
    library, spotdl, cookies, tmp_path, monkeypatch
):
    from keo.deezer import DeezerTrack
    from keo.records import SongRow

    music = tmp_path / "music"
    music.mkdir()
    # Pre-bookmarked album track from Deezer
    bookmarked = library.add_to_library(
        "RPT MCK",
        "Tại Vì Sao",
        album="99%",
        album_type="album",
        deezer_album_id="rg_99pct",
        video_id="dz:rec_tvs",
        cover_url="https://cdn.example/99.jpg",
        track_number=9,
        disc_number=1,
    )

    class FakeDeezer:
        def search_tracks(self, query, limit=15):
            return [
                DeezerTrack("s1", "Tại Vì Sao", "RPT MCK", "Tại Vì Sao", "rg_single", "", 1, 0, "https://cdn.example/s.jpg"),
                DeezerTrack("rec_tvs", "Tại Vì Sao", "RPT MCK", "99%", "rg_99pct", "", 9, 0, "https://cdn.example/99.jpg"),
            ]

        def release_group_tracks(self, rg_id):
            assert rg_id == "rg_99pct"
            return [
                DeezerTrack("rec_tvs", "Tại Vì Sao", "RPT MCK", "99%", "rg_99pct", "album", 9, 16, "https://cdn.example/99.jpg", disc_number=1),
            ]

    class FakeCatalog:
        def is_configured(self):
            return True

        def search(self, query):
            return [
                SongRow("mv_wrong", "Tại Vì Sao (Live)", ("RPT MCK",), None),
                SongRow("ytm_tvs_audio", "Tại Vì Sao", ("RPT MCK",), "99%"),
            ]

    targets = []
    written = []
    embedded_covers = []

    def fake_runner(args, **kwargs):
        targets.append(args[-1])
        out = music / "RPT MCK - Tại Vì Sao.mp3"
        out.write_bytes(b"mp3")
        return subprocess.CompletedProcess(args, 0, stdout=f"{out}\n", stderr="")

    monkeypatch.setattr("keo.jobs.write_tags", lambda path, **kw: written.append((path.name, kw)))
    monkeypatch.setattr("keo.jobs.embed_cover_art", lambda path, url: embedded_covers.append((path.name, url)) or True)
    monkeypatch.setattr("keo.jobs.refresh_song_cache", lambda *a, **kw: None)

    w = Worker(
        library, spotdl, music_dir=music, cookies=cookies,
        catalog=FakeCatalog(), deezer=FakeDeezer(), youtube_runner=fake_runner,
    )
    library.add_review("mv_tvs", "MCK // Nger", "RPT MCK - TẠI VÌ SAO | Official Music Video", reason="pending")
    job = w.submit("mv_tvs", "MCK // Nger", "RPT MCK - TẠI VÌ SAO | Official Music Video", allow_missing=True)
    assert job is not None
    assert w.run_once() is True

    assert targets == ["https://www.youtube.com/watch?v=ytm_tvs_audio"]
    assert written == [
        (
            "RPT MCK - Tại Vì Sao.mp3",
            {
                "artist": "RPT MCK",
                "title": "Tại Vì Sao",
                "album": "99%",
                "album_artist": "",
                "track_number": 9,
                "disc_number": 1,
                "year": "",
                "genre": "",
            },
        )
    ]
    assert embedded_covers == [("RPT MCK - Tại Vì Sao.mp3", "https://cdn.example/99.jpg")]
    songs = library.list_songs()
    assert len(songs) == 1
    assert songs[0].id == bookmarked.id
    assert songs[0].audio_path == str(music / "RPT MCK - Tại Vì Sao.mp3")
    assert library.get_job(job.id).video_id == "dz:rec_tvs"
    assert library.list_review() == []


def test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match(
    library, spotdl, cookies, tmp_path, monkeypatch
):
    from keo.deezer import DeezerTrack

    music = tmp_path / "music"
    music.mkdir()

    class FakeDeezer:
        def search_tracks(self, query, limit=15):
            return [
                DeezerTrack("rec_my", "MỘNG YU", "AMEE, MCK", "MỘNGMEE", "rg_mm", "", 2, 0, "https://cdn.example/mm.jpg"),
            ]

        def release_group_tracks(self, rg_id):
            return [
                DeezerTrack("rec_my", "MỘNG YU", "AMEE, MCK", "MỘNGMEE", "rg_mm", "ep", 2, 4, "https://cdn.example/mm.jpg", disc_number=1),
            ]

    class FailingCatalog:
        def is_configured(self):
            return True

        def search(self, query):
            raise RuntimeError("ytm offline")

    targets = []

    def fake_runner(args, **kwargs):
        targets.append(args[-1])
        out = music / "AMEE, MCK - MỘNG YU.mp3"
        out.write_bytes(b"mp3")
        return subprocess.CompletedProcess(args, 0, stdout=f"{out}\n", stderr="")

    monkeypatch.setattr("keo.jobs.write_tags", lambda path, **kw: None)
    monkeypatch.setattr("keo.jobs.embed_cover_art", lambda path, url: True)
    monkeypatch.setattr("keo.jobs.refresh_song_cache", lambda *a, **kw: None)

    w = Worker(
        library, spotdl, music_dir=music, cookies=cookies,
        catalog=FailingCatalog(), deezer=FakeDeezer(), youtube_runner=fake_runner,
    )
    w.submit("09Mh7GgUFFA", "AMEE", "MỘNG YU - AMEE x MCK | Official Music Video (‘MỘNGMEE’ mini album)", allow_missing=True)
    assert w.run_once() is True

    assert targets == ["https://www.youtube.com/watch?v=09Mh7GgUFFA"]
    song = library.get_song_by_identifier("video", "09Mh7GgUFFA")
    assert song is not None
    assert song.album == "MỘNGMEE"
    assert song.album_type == "ep"
    assert song.deezer_album_id == "rg_mm"
    assert song.track_number == 2


def test_edition_flagged_and_direct_youtube_skip_ytm_swap_and_deezer_enrichment(
    library, spotdl, cookies, tmp_path, monkeypatch
):
    music = tmp_path / "music"
    music.mkdir()
    deezer_calls = []
    ytm_calls = []

    class SpyDeezer:
        def search_tracks(self, query, limit=15):
            deezer_calls.append(query)
            return []

    class SpyCatalog:
        def is_configured(self):
            return True

        def search(self, query):
            ytm_calls.append(query)
            return []

    targets = []

    def fake_runner(args, **kwargs):
        targets.append(args[-1])
        out = music / "out.mp3"
        out.write_bytes(b"mp3")
        return subprocess.CompletedProcess(args, 0, stdout=f"{out}\n", stderr="")

    monkeypatch.setattr("keo.jobs.write_tags", lambda path, **kw: None)
    monkeypatch.setattr("keo.jobs.refresh_song_cache", lambda *a, **kw: None)

    w = Worker(
        library, spotdl, music_dir=music, cookies=cookies,
        catalog=SpyCatalog(), deezer=SpyDeezer(), youtube_runner=fake_runner,
    )
    w.submit("vid_beat", "Dangrangto, puppy", "Wrong Times (Beat)")
    w.submit("vid_remix", "Prod Kirimi", "Em Iu - (Kirimi Remix)")
    w.submit("vid_direct", "AMEE", "MỘNG YU - AMEE x MCK | Official Music Video", source="youtube")
    assert w.run_once() is True
    assert w.run_once() is True
    assert w.run_once() is True

    assert deezer_calls == []
    assert ytm_calls == []
    assert targets == [
        "https://www.youtube.com/watch?v=vid_beat",
        "https://www.youtube.com/watch?v=vid_remix",
        "https://www.youtube.com/watch?v=vid_direct",
    ]


def test_match_deezer_track_falls_back_to_album_artist_for_compilation():
    from keo.deezer import DeezerTrack, match_deezer_track

    canonical = DeezerTrack(
        recording_id="1010146842",
        title="Nói Thương Nhau Thì Đừng Làm Trái Tim Em Đau",
        artist="Bich Phuong",
        album="Nói Thương Nhau Thì Đừng Làm Trái Tim Em Đau",
        rg_id="158517872",
        album_type="single",
        track_number=1,
        track_count=1,
        cover_url="https://cover.example/bp.jpg",
    )

    class StubDeezer:
        def search_tracks(self, query, limit=15):
            if query.startswith("Phúc Du"):
                return []
            return [canonical]

        def release_group_tracks(self, rg_id):
            return [canonical]

    hit = match_deezer_track(
        StubDeezer(),
        "Phúc Du",
        "NÓI THƯƠNG NHAU THÌ ĐỪNG LÀM TRÁI TIM EM ĐAU",
        album="THE BEST OF MUSIC - BÍCH PHƯƠNG",
    )
    assert hit is not None
    assert hit.artist == "Bich Phuong"
    assert hit.rg_id == "158517872"

    # Single-word title or unrelated album must not match via fallback
    assert match_deezer_track(StubDeezer(), "Phúc Du", "Đau", album="THE BEST OF MUSIC - BÍCH PHƯƠNG") is None
    assert (
        match_deezer_track(
            StubDeezer(),
            "Phúc Du",
            "NÓI THƯƠNG NHAU THÌ ĐỪNG LÀM TRÁI TIM EM ĐAU",
            album="Some Other Compilation",
        )
        is None
    )


def test_compilation_download_enriches_via_file_album_tag_and_syncs_canonical_metadata(
    library, spotdl, cookies, tmp_path, monkeypatch
):
    from types import SimpleNamespace
    from keo.deezer import DeezerTrack

    music = tmp_path / "music"
    music.mkdir()
    canonical = DeezerTrack(
        recording_id="1010146842",
        title="Nói Thương Nhau Thì Đừng Làm Trái Tim Em Đau",
        artist="Bich Phuong",
        album="Nói Thương Nhau Thì Đừng Làm Trái Tim Em Đau",
        rg_id="158517872",
        album_type="single",
        track_number=1,
        track_count=1,
        cover_url="https://cover.example/bp.jpg",
    )

    class StubDeezer:
        def search_tracks(self, query, limit=15):
            if query.startswith("Phúc Du"):
                return []
            return [canonical]

        def release_group_tracks(self, rg_id):
            return [canonical]

    def fake_runner(args, **kwargs):
        out = music / "out.m4a"
        out.write_bytes(b"m4a")
        return subprocess.CompletedProcess(args, 0, stdout=f"{out}\n", stderr="")

    tagged = []
    monkeypatch.setattr("keo.jobs._read_easy_tags", lambda path: SimpleNamespace(album="THE BEST OF MUSIC - BÍCH PHƯƠNG"))
    monkeypatch.setattr("keo.jobs.write_tags", lambda path, **kw: tagged.append(kw))
    monkeypatch.setattr("keo.jobs.refresh_song_cache", lambda *a, **kw: None)

    w = Worker(
        library, spotdl, music_dir=music, cookies=cookies,
        deezer=StubDeezer(), youtube_runner=fake_runner,
    )
    w.submit("eCT23Hsz3Ys", "Phúc Du", "NÓI THƯƠNG NHAU THÌ ĐỪNG LÀM TRÁI TIM EM ĐAU")
    assert w.run_once() is True

    songs = library.list_songs()
    assert len(songs) == 1
    assert songs[0].artist == "Bich Phuong"
    assert songs[0].title == "Nói Thương Nhau Thì Đừng Làm Trái Tim Em Đau"
    assert songs[0].deezer_album_id == "158517872"
    assert tagged and tagged[-1]["artist"] == "Bich Phuong"
    assert tagged[-1]["album"] == "Nói Thương Nhau Thì Đừng Làm Trái Tim Em Đau"


def test_worker_pause_resume_and_cancel_queued_job(library, spotdl, cookies, tmp_path):
    music = tmp_path / "music"
    music.mkdir()
    ran = []

    def ok_yt(args, **kwargs):
        ran.append(args[-1])
        out = music / "Artist - One.mp3"
        out.write_bytes(b"mp3")
        return subprocess.CompletedProcess(args, 0, stdout=f"{out}\n", stderr="")

    w = Worker(library, spotdl, music_dir=music, cookies=cookies, youtube_runner=ok_yt)
    job = w.submit("yt_pause_1", "Artist", "One", source="youtube")
    assert job is not None

    w.pause()
    assert w.is_paused() is True
    assert w.run_once() is False
    assert ran == []

    assert w.cancel(job.id) is True
    assert library.get_job(job.id) is None
    assert w.cancel(job.id) is False

    w.resume()
    assert w.is_paused() is False
    assert w.run_once() is False


def test_worker_cancel_running_job_skips_retry_and_failure_callback(
    library, spotdl, cookies, tmp_path
):
    music = tmp_path / "music"
    music.mkdir()
    failures = []
    w_holder: list[Worker] = []

    def cancelling_yt(args, **kwargs):
        running_job = next(j for j in library.list_jobs() if j.status == "running")
        assert w_holder[0].cancel(running_job.id) is True
        return subprocess.CompletedProcess(args, 1, stdout="", stderr="terminated")

    w = Worker(
        library,
        spotdl,
        music_dir=music,
        cookies=cookies,
        youtube_runner=cancelling_yt,
        on_failure=lambda j, err: failures.append((j.id, err)),
    )
    w_holder.append(w)
    job = w.submit("yt_cancel_run", "Artist", "Two", source="youtube")
    assert w.run_once() is True
    assert library.get_job(job.id) is None
    assert failures == []
    assert any(ev.kind == "cancelled" for ev in library.list_events())


def test_synced_lrc_download_also_embeds_plain_lyrics(
    library, spotdl, cookies, tmp_path, monkeypatch
):
    music = tmp_path / "music"
    music.mkdir()
    spotdl.settings = spotdl.settings.__class__(generate_lrc=True)

    embedded = []
    monkeypatch.setattr(
        "keo.jobs.fetch_lrclib_lyrics",
        lambda *a, **kw: ("[00:01.00] Baby\n", "Baby\n"),
    )
    monkeypatch.setattr(
        "keo.jobs.embed_lyrics",
        lambda path, text: embedded.append((path.name, text)) or True,
    )
    monkeypatch.setattr("keo.jobs.refresh_song_cache", lambda *a, **kw: None)

    def ok_yt(args, **kwargs):
        out = music / "ILLIT - Magnetic.m4a"
        out.write_bytes(b"m4a")
        return subprocess.CompletedProcess(args, 0, stdout=f"{out}\n", stderr="")

    w = Worker(library, spotdl, music_dir=music, cookies=cookies, youtube_runner=ok_yt)
    w.submit("yt_mag", "ILLIT", "Magnetic", source="youtube")
    assert w.run_once() is True
    assert (music / "ILLIT - Magnetic.lrc").read_text(encoding="utf-8") == "[00:01.00] Baby\n"
    assert embedded == [("ILLIT - Magnetic.m4a", "[00:01.00] Baby\n")]




