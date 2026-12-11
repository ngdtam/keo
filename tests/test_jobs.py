import time

from tests.fakes import QUERY, candidate

URL = "https://open.spotify.com/track/sp1"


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
    library.mark_owned("vid1", "Sơn Tùng M-TP", "Lạc Trôi", "sp1")
    assert submit(worker) is None
    assert library.list_jobs() == []


def test_finished_download_marks_the_song_owned(worker, library, spotdl):
    spotdl.candidates[QUERY] = candidate()
    job = submit(worker)
    assert worker.run_once()
    done = library.get_job(job.id)
    assert (done.status, done.spotify_url) == ("succeeded", URL)
    assert spotdl.lookups == [QUERY]
    assert spotdl.downloads == [URL]
    assert library.is_owned("vid1", "x", "y")


def test_weak_match_falls_back_to_youtube_download(worker, library, spotdl, fake_youtube_runner):
    spotdl.candidates[QUERY] = candidate(name="Different Song", artist="Other Artist")
    job = submit(worker)
    worker.run_once()
    assert library.get_job(job.id).status == "succeeded"
    assert len(fake_youtube_runner.calls) == 1
    assert library.is_owned("vid1", "Sơn Tùng M-TP", "Lạc Trôi")


def test_no_metadata_falls_back_to_youtube_download(worker, library, spotdl, fake_youtube_runner):
    job = submit(worker)
    worker.run_once()
    stored = library.get_job(job.id)
    assert stored.status == "succeeded"
    assert len(fake_youtube_runner.calls) == 1
    assert library.is_owned("vid1", "Sơn Tùng M-TP", "Lạc Trôi")


def test_youtube_fallback_failure_marks_job_failed(worker, library, spotdl):
    worker._youtube_runner = lambda args, **kwargs: subprocess.CompletedProcess(args, 1, stdout="", stderr="yt-dlp error")
    job = submit(worker)
    worker.run_once()
    stored = library.get_job(job.id)
    assert stored.status == "failed"
    assert "yt-dlp error" in stored.error
    assert not library.is_owned("vid1", "Sơn Tùng M-TP", "Lạc Trôi")


def test_song_already_in_the_archive_is_not_downloaded_again(worker, library, spotdl, tmp_path):
    spotdl.candidates[QUERY] = candidate()
    (tmp_path / "archive.txt").write_text(URL + "\n", encoding="utf-8")
    library.mark_owned("vid_existing", "Different Artist", "Different Title", "sp1")
    library.set_audio_path("sp1", "/music/Different Artist - Different Title.mp3")
    job = submit(worker)
    worker.run_once()
    assert library.get_job(job.id).status == "succeeded"
    assert spotdl.downloads == []
    assert library.is_owned("vid1", "", "")


def test_stale_archive_entry_without_audio_file_is_dropped_and_downloaded(
    library, spotdl, cookies, tmp_path
):
    from types import SimpleNamespace
    from keo.jobs import Worker

    music = tmp_path / "music"
    music.mkdir()
    (tmp_path / "archive.txt").write_text(URL + "\n", encoding="utf-8")
    song = library.add_to_library("Sơn Tùng M-TP", "Lạc Trôi", album="Single", video_id="vid1")
    library.mark_owned("vid1", "Sơn Tùng M-TP", "Lạc Trôi", "sp1")
    assert library.get_song(song.id).audio_path is None

    downloaded = []

    def fake_download(url, song_id, video_id=None):
        downloaded.append(url)
        assert "sp1" not in (tmp_path / "archive.txt").read_text(encoding="utf-8")
        (music / "Sơn Tùng M-TP - Lạc Trôi.mp3").write_bytes(b"mp3")
        return SimpleNamespace(ok=True, output="ok")

    spotdl.download = fake_download
    w = Worker(library, spotdl, music_dir=music, cookies=cookies)
    job = w.submit("vid1", "Sơn Tùng M-TP", "Lạc Trôi", spotify_id="sp1", allow_missing=True)
    assert job is not None
    assert w.run_once() is True
    assert downloaded == [URL]
    assert library.get_job(job.id).status == "succeeded"
    assert library.get_song(song.id).audio_path == str(music / "Sơn Tùng M-TP - Lạc Trôi.mp3")


def test_spotdl_ok_without_audio_file_falls_back_and_fails_if_still_missing(
    library, spotdl, cookies, tmp_path
):
    from types import SimpleNamespace
    from keo.jobs import Worker

    music = tmp_path / "music"
    music.mkdir()
    spotdl.candidates[QUERY] = candidate()
    spotdl.download = lambda url, song_id, video_id=None: SimpleNamespace(ok=True, output="skipped")

    def empty_yt_runner(args, **kwargs):
        return subprocess.CompletedProcess(args, 0, stdout="", stderr="")

    w = Worker(library, spotdl, music_dir=music, cookies=cookies, youtube_runner=empty_yt_runner)
    job = submit(w)
    assert w.run_once() is True
    done = library.get_job(job.id)
    assert done.status == "failed"
    assert "without producing an audio file" in (done.error or "")
    assert library.get_song_by_identifier("video", "vid1") is None


def test_retry_requeues_the_same_url(worker, library, spotdl):
    spotdl.candidates[QUERY] = candidate()
    spotdl.download_ok = False
    job = submit(worker)
    worker.run_once()
    spotdl.download_ok = True
    retried = worker.retry(job.id)
    assert (retried.id, retried.status, retried.spotify_url) == (job.id, "queued", URL)
    worker.run_once()
    assert spotdl.lookups == [QUERY]
    assert spotdl.downloads == [URL, URL]
    assert library.get_job(job.id).status == "succeeded"


def test_job_with_a_spotify_url_skips_the_lookup(worker, library, spotdl):
    job = submit(worker, source="history", spotify_url=URL, spotify_id="sp1")
    worker.run_once()
    assert spotdl.lookups == []
    assert library.get_job(job.id).status == "succeeded"


def test_crash_fails_the_job_instead_of_the_worker(worker, library, spotdl):
    spotdl.candidates[QUERY] = candidate()
    spotdl.download_error = OSError("disk full")
    job = submit(worker)
    assert worker.run_once()
    stored = library.get_job(job.id)
    assert stored.status == "failed"
    assert "disk full" in stored.error


def test_started_worker_runs_the_queue(worker, library, spotdl):
    spotdl.candidates[QUERY] = candidate()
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


from keo.config import SpotdlSettings
from keo.cookies import MISSING_LINE


def test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(worker, spotdl, tmp_path):
    path = tmp_path / "cookies.txt"
    path.write_text("a", encoding="utf-8")
    spotdl.settings = SpotdlSettings(format="mp3", bitrate="disable", cookie_file=str(path))
    job = submit(worker)
    assert (job.format, job.premium) == ("mp3", 1)


def test_a_premium_job_fails_before_lookup_when_the_cookie_is_missing(worker, library, spotdl):
    spotdl.settings = SpotdlSettings(format="opus")
    job = submit(worker)
    assert job.premium == 0
    assert worker.run_once()
    stored = library.get_job(job.id)
    assert (stored.status, stored.error) == ("failed", MISSING_LINE)
    assert spotdl.lookups == []
    assert spotdl.downloads == []


import subprocess
from keo.jobs import Worker


def test_youtube_source_job_downloads_via_youtube_and_marks_owned(library, spotdl, cookies, tmp_path):
    music = tmp_path / "music"
    music.mkdir()
    calls = []

    def fake_youtube_runner(args, **kwargs):
        calls.append(args)
        # Simulate creating an audio file in music
        (music / "Low G - An Thần.mp3").write_bytes(b"dummy audio")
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
    assert library.audio_path("vid_yt") == str(music / "Low G - An Thần.mp3")


def test_youtube_source_job_records_failure(library, spotdl, cookies, tmp_path):
    def failing_runner(args, **kwargs):
        return subprocess.CompletedProcess(args, 1, stdout="", stderr="yt-dlp error")

    yt_worker = Worker(library, spotdl, music_dir=tmp_path, cookies=cookies, youtube_runner=failing_runner)
    job = yt_worker.submit("vid_yt_fail", "Artist", "Fail", source="youtube")
    assert yt_worker.run_once()
    stored = library.get_job(job.id)
    assert stored.status == "failed"
    assert "yt-dlp error" in stored.error
    assert not library.is_owned("vid_yt_fail", "Artist", "Fail")


def test_worker_passes_video_id_to_spotdl_download(library, spotdl, cookies):
    spotdl.candidates["Sơn Tùng M-TP - Lạc Trôi"] = candidate()
    w = Worker(library, spotdl, cookies=cookies)
    w.submit("vid123", "Sơn Tùng M-TP", "Lạc Trôi")
    assert w.run_once()
    assert spotdl.download_video_ids == ["vid123"]


def test_worker_fails_when_free_space_below_threshold(library, spotdl, cookies, tmp_path, monkeypatch):
    import shutil
    from collections import namedtuple

    Usage = namedtuple("Usage", "total used free")
    monkeypatch.setattr(shutil, "disk_usage", lambda p: Usage(1000, 990, 10 * 1024 * 1024))
    w = Worker(library, spotdl, music_dir=tmp_path, cookies=cookies)
    job = w.submit("vid_space", "Artist", "Track")
    assert w.run_once()
    stored = library.get_job(job.id)
    assert stored.status == "failed"
    assert "free disk space" in stored.error.lower()
    assert spotdl.download_video_ids == []


def test_worker_auto_retries_once_then_falls_back_to_youtube(library, spotdl, cookies, tmp_path):
    spotdl.candidates["Artist - Song"] = candidate(name="Song", artist="Artist", song_id="sp_retry")
    spotdl.download_ok = False
    spotdl.download_output = "Temporary network error"
    music = tmp_path / "music"
    music.mkdir()
    yt_calls = []

    def fake_yt(args, **kwargs):
        yt_calls.append(args)
        (music / "Artist - Song.mp3").write_bytes(b"yt")
        return subprocess.CompletedProcess(args, 0, stdout="ok", stderr="")

    w = Worker(
        library, spotdl, music_dir=music, cookies=cookies,
        youtube_runner=fake_yt, retry_delay_seconds=0.0,
    )
    job = w.submit("vid_r", "Artist", "Song")

    # First run: spotDL fails, schedules auto-retry
    assert w.run_once()
    assert library.get_job(job.id).status == "failed"

    # Second run: auto-retry triggers, spotDL fails again -> falls back to yt-dlp and succeeds
    assert w.run_once()
    assert library.get_job(job.id).status == "succeeded"
    assert len(yt_calls) == 1


def test_worker_backoff_pauses_on_rate_limit_and_resets_on_success(library, spotdl, cookies):
    now = [1000.0]
    spotdl.candidates["A - One"] = candidate(name="One", artist="A", song_id="sp1")
    spotdl.candidates["A - Two"] = candidate(name="Two", artist="A", song_id="sp2")
    spotdl.download_ok = False
    spotdl.download_output = "HTTP Error 429: Too Many Requests"

    w = Worker(library, spotdl, cookies=cookies, mono_clock=lambda: now[0])
    j1 = w.submit("v1", "A", "One")
    j2 = w.submit("v2", "A", "Two")

    assert w.run_once()
    assert library.get_job(j1.id).status == "failed"
    status = w.backoff_status()
    assert status["active"] is True
    assert status["seconds_remaining"] == 60
    assert status["failures"] == 1

    # Paused: second job is NOT claimed yet
    assert w.run_once() is False
    assert library.get_job(j2.id).status == "queued"

    # Advance past 60s backoff and succeed -> backoff resets
    now[0] += 61.0
    spotdl.download_ok = True
    spotdl.download_output = "ok"
    assert w.run_once() is True
    assert library.get_job(j2.id).status == "succeeded"
    assert w.backoff_status()["active"] is False
    assert w.backoff_status()["failures"] == 0


def test_worker_derives_spotify_url_from_spotify_id_without_youtube_fallback(library, spotdl, cookies):
    yt_calls = []
    w = Worker(
        library,
        spotdl,
        cookies=cookies,
        youtube_runner=lambda *a, **kw: yt_calls.append(a),
    )
    job = w.submit("v_sp", "Artist A, Artist B", "Collab", spotify_id="sp123456")
    assert job is not None
    assert w.run_once() is True
    assert spotdl.lookups == []
    assert spotdl.downloads == ["https://open.spotify.com/track/sp123456"]
    assert yt_calls == []
    assert library.get_song_by_identifier("spotify", "sp123456") is not None


def test_submit_allow_missing_queues_bookmarked_song_but_skips_owned_with_audio(library, spotdl, cookies):
    library.mark_owned("mb:rec1", "Artist", "Title", None)
    w = Worker(library, spotdl, cookies=cookies)

    assert w.submit("mb:rec1", "Artist", "Title") is None
    job = w.submit("mb:rec1", "Artist", "Title", allow_missing=True)
    assert job is not None
    assert job.video_id == "mb:rec1"

    library.mark_owned("mb:rec2", "Artist2", "Title2", None)
    library.set_audio_path("mb:rec2", "/music/Artist2 - Title2.mp3")
    assert w.submit("mb:rec2", "Artist2", "Title2", allow_missing=True) is None


def test_worker_run_once_on_bookmarked_track_preserves_metadata_and_sets_audio(library, spotdl, cookies, tmp_path):
    from types import SimpleNamespace
    from keo.jobs import Worker

    music = tmp_path / "music"
    music.mkdir()
    library.add_to_library(
        "Artist A",
        "Bookmarked Song",
        album="Some Album",
        album_type="album",
        mb_release_group_id="rg-1",
        video_id="mb:rec-bookmarked",
        cover_url="https://cover.example/rg-1.jpg",
    )
    spotdl.candidates["Artist A - Bookmarked Song"] = candidate(
        song_id="sp-bm",
        name="Bookmarked Song",
        artist="Artist A",
    )

    def fake_download(url, song_id, video_id=None):
        (music / "Artist A - Bookmarked Song.opus").write_bytes(b"audio-bytes")
        return SimpleNamespace(ok=True, output="ok")

    spotdl.download = fake_download
    w = Worker(library, spotdl, music_dir=music, cookies=cookies)
    job = w.submit("mb:rec-bookmarked", "Artist A", "Bookmarked Song", allow_missing=True)
    assert job is not None
    assert w.run_once() is True

    songs = library.list_songs()
    assert len(songs) == 1
    song = songs[0]
    assert song.video_id == "mb:rec-bookmarked"
    assert song.spotify_id == "sp-bm"
    assert song.audio_path == str(music / "Artist A - Bookmarked Song.opus")
    assert song.mb_release_group_id == "rg-1"
    assert song.cover_url == "https://cover.example/rg-1.jpg"


def test_worker_run_once_downloads_missing_track_that_already_has_spotify_id(library, spotdl, cookies, tmp_path):
    from types import SimpleNamespace
    from keo.jobs import Worker

    music = tmp_path / "music"
    music.mkdir()
    song = library.add_to_library(
        "Artist A",
        "Redownload Song",
        album="Album X",
        mb_release_group_id="rg-x",
        video_id="mb:rec-x",
    )
    library.mark_owned("mb:rec-x", "Artist A", "Redownload Song", "sp-x")
    assert library.get_song(song.id).audio_path is None

    def fake_download(url, song_id, video_id=None):
        (music / "Artist A - Redownload Song.opus").write_bytes(b"audio-bytes")
        return SimpleNamespace(ok=True, output="ok")

    spotdl.download = fake_download
    w = Worker(library, spotdl, music_dir=music, cookies=cookies)
    job = w.submit(
        "mb:rec-x",
        "Artist A",
        "Redownload Song",
        source="library",
        spotify_id="sp-x",
        allow_missing=True,
    )
    assert job is not None
    assert w.run_once() is True
    updated = library.get_song(song.id)
    assert updated.audio_path == str(music / "Artist A - Redownload Song.opus")
    assert updated.mb_release_group_id == "rg-x"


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
    spotdl.settings = replace(spotdl.settings, generate_lrc=True, lyrics=("synced",))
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
        "keo.jobs.fetch_lrclib_lrc",
        lambda artist, title, *, album="", duration=None: (
            calls.append((artist, title, album, duration)) or "[00:05.00] Lối nhỏ\n"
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
    assert library.list_events()[0].detail == "youtube-fallback"

    # Direct YouTube download does not enforce fallback max_duration
    w.submit("yt1", "Artist", "Song 2", source="youtube")
    assert w.run_once() is True
    assert "--match-filter" not in captured[1]
    assert library.list_events()[0].detail == "youtube-direct"


def test_worker_persistent_retry_survives_restart_staging_and_format(
    library, spotdl, cookies, tmp_path
):
    from keo.config import SpotdlSettings
    from keo.spotdl_cmd import DownloadResult

    music = tmp_path / "music"
    music.mkdir()
    spotdl.settings = SpotdlSettings(format="flac")
    spotdl.candidates["Artist - Track"] = candidate(name="Track", artist="Artist", song_id="sp_stg")
    spotdl.download_ok = False
    spotdl.download_output = "temporary glitch"

    w1 = Worker(library, spotdl, music_dir=music, cookies=cookies, retry_delay_seconds=0.0)
    job = w1.submit("v_persist", "Artist", "Track")
    assert w1.run_once() is True
    after_first = library.get_job(job.id)
    assert after_first.status == "failed" and after_first.retry_count == 1
    assert not (music / ".tmp" / f"job_{job.id}").exists()

    # Fresh Worker simulates container restart: requeues from SQLite, honors job.format, moves from staging
    spotdl.use(SpotdlSettings(format="mp3"))

    def staged_download(url, spotify_id, *, video_id=None, output_dir=None, audio_format=None):
        spotdl.download_formats.append(audio_format)
        assert output_dir is not None
        (output_dir / "Artist - Track.flac").write_bytes(b"flac-bytes")
        (output_dir / "Artist - Track.lrc").write_bytes(b"[00:01.00] line\n")
        return DownloadResult(True, "ok")

    spotdl.download = staged_download
    w2 = Worker(library, spotdl, music_dir=music, cookies=cookies, retry_delay_seconds=0.0)
    assert w2.run_once() is True
    assert library.get_job(job.id).status == "succeeded"
    assert spotdl.download_formats[-1] == "flac"
    assert (music / "Artist - Track.flac").is_file()
    assert (music / "Artist - Track.lrc").is_file()
    assert not (music / ".tmp" / f"job_{job.id}").exists()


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



