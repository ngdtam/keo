import pytest

from keo.records import HistoryItem
from keo.web.routes_queue import format_job_time

URL = "https://open.spotify.com/track/sp1"


def add_weak_row(library):
    library.add_review(
        "vid1", "Sơn Tùng M-TP", "Lạc Trôi",
        reason="weak_match", candidate_artist="Ai Đó", candidate_title="Một Bài Khác",
        spotify_url=URL, spotify_id="sp1",
    )


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("get", "/api/review"),
        ("get", "/api/jobs"),
        ("post", "/api/review/vid1/download"),
        ("post", "/api/jobs/1/retry"),
    ],
)
def test_queue_api_needs_the_token(client, method, path):
    assert getattr(client, method)(path).status_code == 401


def test_review_api_lists_rows(client, auth, library):
    add_weak_row(library)
    rows = client.get("/api/review", headers=auth).json()
    assert [(r["video_id"], r["reason"], r["spotify_url"]) for r in rows] == [
        ("vid1", "weak_match", URL)
    ]


def test_review_tap_downloads_the_stored_candidate_without_a_new_lookup(client, auth, library, spotdl):
    add_weak_row(library)
    response = client.post("/api/review/vid1/download", headers=auth)
    assert response.status_code == 200
    job = response.json()["job"]
    assert (job["source"], job["spotify_url"]) == ("review", URL)


def test_review_tap_without_spotify_url_enqueues_review_job(client, auth, library):
    library.add_review("vid1", "Sơn Tùng M-TP", "Lạc Trôi", reason="pending")
    response = client.post("/api/review/vid1/download", headers=auth)
    assert response.status_code == 200
    job = response.json()["job"]
    assert job["source"] == "review"
    assert job["video_id"] == "vid1"


def test_unknown_review_row_is_404(client, auth):
    assert client.post("/api/review/nope/download", headers=auth).status_code == 404


def test_jobs_api_lists_newest_first(client, auth, worker):
    worker.submit("vid1", "Sơn Tùng M-TP", "Lạc Trôi")
    worker.submit("vid2", "Đen", "Bài Này Chill Phết")
    jobs = client.get("/api/jobs", headers=auth).json()
    assert [job["video_id"] for job in jobs] == ["vid2", "vid1"]


def test_retry_a_failed_job(client, auth, worker, library):
    job = worker.submit("vid1", "Sơn Tùng M-TP", "Lạc Trôi")
    library.claim_next()
    library.finish(job.id, ok=False, error="boom")
    response = client.post(f"/api/jobs/{job.id}/retry", headers=auth)
    assert response.status_code == 200
    assert response.json()["job"]["status"] == "queued"


def test_retry_an_unknown_job_is_404(client, auth):
    assert client.post("/api/jobs/999/retry", headers=auth).status_code == 404


def test_job_time_uses_the_configured_zone():
    assert format_job_time("2026-11-07T15:00:00+00:00", "Asia/Ho_Chi_Minh") == "2026-11-07, 22:00"


def test_jobs_api_shows_a_new_pull(logged_in, library):
    job = library.enqueue("vid9", "Đen", "Pulled", source="manual", format="opus", premium=1)
    data = logged_in.get(f"/api/library/video/{job.video_id}").json()
    job_row = data["jobs"][0]
    job_line = job_row["line"]
    expected_time = format_job_time(job.updated_at, "Asia/Ho_Chi_Minh")
    assert expected_time in job_line
    assert "OPUS · Premium" in job_line
    assert ".opus" not in job_line
    assert job_row["source"] == "manual"
    assert job_row["time"] == expected_time
    assert job_row["format"] == "opus"
    assert job_row["premium"] is True


def test_jobs_api_hides_pull_facts_when_they_were_not_stored(logged_in, library):
    job = library.enqueue("vid8", "Đen", "Old Song", source="manual")
    data = logged_in.get(f"/api/library/video/{job.video_id}").json()
    job_line = data["jobs"][0]["line"]
    assert format_job_time(job.updated_at, "Asia/Ho_Chi_Minh") in job_line
    assert "Premium" not in job_line
    assert ".mp3" not in job_line


def test_review_and_jobs_apis(logged_in, library, worker):
    add_weak_row(library)
    worker.submit("vid2", "Đen", "Bài Này Chill Phết")
    review = logged_in.get("/api/review/full")
    assert review.status_code == 200
    assert review.json()["review"][0]["heard_title"] == "Lạc Trôi"
    jobs = logged_in.get("/jobs", follow_redirects=False)
    assert jobs.status_code == 303
    assert jobs.headers["location"] == "/library"
    lib_rows = logged_in.get("/api/library").json()["rows"]
    assert any(r["title"] == "Bài Này Chill Phết" for r in lib_rows)


from keo.config import SpotdlSettings
from keo.cookies import EXPIRED_LINE, FAILED_LINE, FREE_LINE, MISSING_LINE, ProbeResult

BODY = {"video_id": "vid1", "title": "Lạc Trôi", "artists": ["Sơn Tùng M-TP"]}


def _cookie(tmp_path):
    path = tmp_path / "cookies.txt"
    path.write_text("a", encoding="utf-8")
    return path


def test_a_missing_cookie_is_409(client, auth, library, spotdl, probe):
    spotdl.settings = SpotdlSettings(format="opus")
    response = client.post("/api/downloads", json=BODY, headers=auth)
    assert response.status_code == 409
    assert response.json()["detail"] == MISSING_LINE
    assert library.list_jobs() == []
    assert probe.calls == []


def test_an_expired_cookie_is_409_and_the_next_tap_does_not_probe(
    client, auth, library, spotdl, probe, tmp_path
):
    path = _cookie(tmp_path)
    spotdl.settings = SpotdlSettings(format="opus", cookie_file=str(path))
    probe.results.append(ProbeResult([{"format_id": "141"}], "cookies are no longer valid"))
    first = client.post("/api/downloads", json=BODY, headers=auth)
    second = client.post("/api/downloads", json=BODY, headers=auth)
    assert first.status_code == 409
    assert second.status_code == 409
    assert first.json()["detail"] == EXPIRED_LINE
    assert second.json()["detail"] == EXPIRED_LINE
    assert library.list_jobs() == []
    assert probe.calls == [str(path)]


def test_a_free_account_is_409(client, auth, library, spotdl, probe, tmp_path):
    path = _cookie(tmp_path)
    spotdl.settings = SpotdlSettings(format="m4a", cookie_file=str(path))
    probe.results.append(ProbeResult([{"format_id": "251"}], ""))
    response = client.post("/api/downloads", json=BODY, headers=auth)
    assert response.status_code == 409
    assert response.json()["detail"] == FREE_LINE
    assert library.list_jobs() == []
    assert probe.calls == [str(path)]


def test_an_unknown_probe_is_409(client, auth, library, spotdl, probe, tmp_path):
    path = _cookie(tmp_path)
    spotdl.settings = SpotdlSettings(format="opus", bitrate="disable", cookie_file=str(path))
    probe.results.append(ProbeResult(None, "timed out"))
    response = client.post("/api/downloads", json=BODY, headers=auth)
    assert response.status_code == 409
    assert response.json()["detail"] == FAILED_LINE
    assert library.list_jobs() == []
    assert probe.calls == [str(path)]


def test_a_free_download_queues_without_a_probe(client, auth, library, spotdl, probe, tmp_path):
    path = tmp_path / "cookies.txt"
    path.write_text("a", encoding="utf-8")
    spotdl.settings = SpotdlSettings(format="ogg", cookie_file=str(path))
    response = client.post("/api/downloads", json=BODY, headers=auth)
    assert response.status_code == 200
    assert response.json()["job"]["status"] == "queued"
    assert probe.calls == []
    assert len(library.list_jobs()) == 1


def test_review_download_refuses_before_it_queues(client, auth, library, spotdl):
    add_weak_row(library)
    spotdl.settings = SpotdlSettings(format="opus")
    response = client.post("/api/review/vid1/download", headers=auth)
    assert response.status_code == 409
    assert response.json()["detail"] == MISSING_LINE
    assert library.active_job("vid1") is None
    assert library.get_review("vid1") is not None


def test_library_and_job_retry_refuse_and_leave_the_failed_job(client, auth, library, spotdl):
    spotdl.settings = SpotdlSettings(format="opus")
    job = library.enqueue(
        "vid1", "A", "Song", source="manual", spotify_id="sp1", spotify_url=URL,
    )
    library.finish(job.id, ok=False, error="boom")
    library.mark_owned("vid1", "A", "Song", "sp1")
    spotify = client.post("/api/library/spotify/sp1/download", headers=auth)
    assert spotify.status_code == 409
    assert spotify.json()["detail"] == MISSING_LINE
    assert library.has_spotify("sp1")
    assert library.is_owned_spotify("sp1")
    assert library.get_job(job.id).status == "failed"
    video = library.enqueue("vid2", "Đen", "No Match", source="manual")
    library.finish(video.id, ok=False, error="boom")
    library.mark_owned("vid2", "Đen", "No Match", None)
    video_response = client.post("/api/library/video/vid2/download", headers=auth)
    assert video_response.status_code == 409
    assert video_response.json()["detail"] == MISSING_LINE
    assert library.is_owned("vid2", "Đen", "No Match")
    assert library.get_job(video.id).status == "failed"
    retry = client.post(f"/api/jobs/{job.id}/retry", headers=auth)
    assert retry.status_code == 409
    assert retry.json()["detail"] == MISSING_LINE
    assert library.get_job(job.id).status == "failed"
    assert library.get_job(video.id).status == "failed"


def test_history_pull_requires_token(client):
    assert client.post("/api/history/pull").status_code == 401


def test_history_status_requires_token(client):
    assert client.get("/api/history/status").status_code == 401


def test_history_status_returns_progress(client, auth):
    services = client.app.state.services
    services.history_progress.start_processing(10)
    services.history_progress.step()
    response = client.get("/api/history/status", headers=auth)
    assert response.status_code == 200
    data = response.json()
    assert data["active"] is True
    assert data["stage"] == "processing"
    assert data["current"] == 1
    assert data["total"] == 10
    assert data["percent"] == 10
    services.history_progress.finish()


def test_history_pull_triggers_background_pull(client, auth, catalog, library, worker, spotdl, caplog):
    import logging
    caplog.set_level(logging.INFO)
    catalog.history_items = [HistoryItem("vid1", "Sơn Tùng M-TP", "Lạc Trôi", "Today")]
    response = client.post("/api/history/pull", headers=auth)
    assert response.status_code == 202
    assert response.json() == {"status": "checking"}
    assert library.get_review("vid1") is not None
    assert "Manual history pull requested via API" in caplog.text
    tasks = {t.name: t for t in library.list_tasks()}
    assert tasks["history_pull"].last_run is not None

    services = client.app.state.services
    services.history_progress.start_fetching()
    try:
        dup = client.post("/api/history/pull", headers=auth)
        assert dup.status_code == 202
        assert dup.json() == {"status": "already_running"}
    finally:
        services.history_progress.finish()


def test_dismiss_review_requires_token(client):
    assert client.post("/api/review/vid1/dismiss").status_code == 401


def test_dismiss_review_removes_item(client, auth, library):
    library.add_review("vid1", "Artist", "Title", reason="weak_match")
    response = client.post("/api/review/vid1/dismiss", headers=auth)
    assert response.status_code == 200
    assert response.json() == {"status": "dismissed"}
    assert library.get_review("vid1") is None


def test_review_download_youtube_enqueues_job(client, auth, library):
    library.add_review("vid_yt1", "Artist", "Song", reason="no_metadata")
    res = client.post("/api/review/vid_yt1/download-youtube", headers=auth)
    assert res.status_code == 200
    data = res.json()
    assert data["owned"] is False
    assert data["job"]["source"] == "youtube"
    assert data["job"]["video_id"] == "vid_yt1"


def test_review_download_youtube_404_when_not_in_review(client, auth):
    res = client.post("/api/review/nonexistent/download-youtube", headers=auth)
    assert res.status_code == 404


def test_review_download_youtube_refuses_when_cookie_missing(client, auth, library, spotdl):
    library.add_review("vid_yt_cookie", "Artist", "Song", reason="pending")
    spotdl.settings = SpotdlSettings(format="opus")
    res = client.post("/api/review/vid_yt_cookie/download-youtube", headers=auth)
    assert res.status_code == 409
    assert res.json()["detail"] == MISSING_LINE
    assert library.active_job("vid_yt_cookie") is None


def test_review_dismiss_permanent_records_dismissed(client, auth, library):
    library.add_review("vid_perm", "Artist", "Song", reason="pending")
    res = client.post("/api/review/vid_perm/dismiss?permanent=1", headers=auth)
    assert res.status_code == 200
    assert library.get_review("vid_perm") is None
    assert library.is_dismissed("vid_perm")
    listed = client.get("/api/review/dismissed", headers=auth)
    assert listed.status_code == 200
    assert listed.json()[0]["video_id"] == "vid_perm"
    assert listed.json()[0]["artist"] == "Artist"
    assert listed.json()[0]["title"] == "Song"
    restored = client.delete("/api/review/dismissed/vid_perm", headers=auth)
    assert restored.status_code == 200
    assert not library.is_dismissed("vid_perm")


def test_review_bulk_download_and_dismiss(client, auth, library):
    library.add_review("b1", "Artist 1", "Song 1", reason="pending")
    library.add_review("b2", "Artist 2", "Song 2", reason="pending")
    dl = client.post(
        "/api/review/bulk-download",
        headers=auth,
        json={"video_ids": ["b1", "missing"], "youtube_only": True},
    )
    assert dl.status_code == 200
    assert dl.json() == {"ok": True, "queued": 1, "skipped": 1}
    assert library.active_job("b1").source == "youtube"

    dis = client.post(
        "/api/review/bulk-dismiss",
        headers=auth,
        json={"video_ids": ["b1", "b2"], "permanent": True},
    )
    assert dis.status_code == 200
    assert dis.json() == {"ok": True, "dismissed": 2}
    assert library.list_review() == []
    assert library.is_dismissed("b1")
    assert library.is_dismissed("b2")


def test_review_bulk_download_queues_bookmarked_and_clears_owned_with_audio(client, auth, library, tmp_path):
    # Bookmarked track (audio_path=None) under dz: ID should still queue from Review
    library.add_to_library("Shiki", "1000 Ánh Mắt", video_id="dz:1")
    library.add_review("yt_shiki", "Shiki", "1000 Ánh Mắt", reason="pending")

    # Track already on disk under dz: ID should be skipped and cleared from Review
    song_on_disk = library.add_to_library("Winno", "Muốn anh đau", video_id="dz:2")
    audio_file = tmp_path / "winno.m4a"
    audio_file.write_bytes(b"audio")
    library.set_song_audio_path(song_on_disk.id, str(audio_file))
    library.add_review("yt_winno", "Winno", "Muốn anh đau", reason="pending")

    dl = client.post(
        "/api/review/bulk-download",
        headers=auth,
        json={"video_ids": ["yt_shiki", "yt_winno"], "youtube_only": False},
    )
    assert dl.status_code == 200
    assert dl.json() == {"ok": True, "queued": 1, "skipped": 1}
    assert library.active_job("yt_shiki") is not None
    assert library.get_review("yt_winno") is None


def test_review_watch_sync_and_unwatch_playlist_routes(logged_in, library):
    watch = logged_in.post(
        "/api/review/playlists",
        json={"playlist_id": "https://music.youtube.com/playlist?list=PL123", "auto_queue": True},
    )
    assert watch.status_code == 200
    watched = library.list_watched_playlists()
    assert len(watched) == 1
    assert watched[0].playlist_id == "PL123"
    assert watched[0].auto_queue is True

    sync = logged_in.post("/api/review/playlists/sync")
    assert sync.status_code == 200
    assert sync.json()["added"] == 1
    assert library.active_job("vid1") is not None

    unwatch = logged_in.delete("/api/review/playlists/PL123")
    assert unwatch.status_code == 200
    assert library.list_watched_playlists() == []


def test_review_follow_sync_and_unfollow_artist_routes(logged_in, library):
    follow = logged_in.post(
        "/api/review/artists",
        json={"artist": "Son Tung M-TP"},
    )
    assert follow.status_code == 200
    followed = library.list_followed_artists()
    assert len(followed) == 1
    cid = followed[0].channel_id

    sync = logged_in.post("/api/review/artists/sync")
    assert sync.status_code == 200
    assert sync.json()["added"] == 1
    assert library.get_review("vid1") is not None

    unfollow = logged_in.delete(f"/api/review/artists/{cid}")
    assert unfollow.status_code == 200
    assert library.list_followed_artists() == []


def test_activity_api_lists_recorded_events(logged_in, library):
    library.record_event("Sơn Tùng M-TP - Lạc Trôi", "downloaded", "manual")
    res = logged_in.get("/api/activity")
    assert res.status_code == 200
    events = res.json()["history"]
    assert any(e["song"] == "Sơn Tùng M-TP - Lạc Trôi" and e["kind"] == "downloaded" for e in events)


def test_review_pick_match_lists_candidates_and_queues_chosen(logged_in, library, catalog):
    from keo.records import SongRow

    library.add_review("orig_vid", "Son Tung", "Lac Troi", reason="weak_match")
    catalog.songs = [
        SongRow("alt_vid_1", "Lac Troi (Official)", ("Son Tung M-TP",), "Single"),
        SongRow("alt_vid_2", "Lac Troi (Remix)", ("Son Tung M-TP",), "Remix"),
    ]

    candidates_res = logged_in.get("/api/review/orig_vid/candidates")
    assert candidates_res.status_code == 200
    cands = candidates_res.json()["candidates"]
    titles = [c["title"] for c in cands]
    assert "Lac Troi (Official)" in titles
    assert "Lac Troi (Remix)" in titles
    remix_cand = next(c for c in cands if c["video_id"] == "alt_vid_2")
    assert remix_cand["edition_flags"] == ["remix"]

    chosen = logged_in.post(
        "/api/review/orig_vid/pick",
        json={
            "chosen_video_id": "alt_vid_1",
            "artist": "Son Tung M-TP",
            "title": "Lac Troi (Official)",
        },
    )
    assert chosen.status_code == 200
    assert library.active_job("alt_vid_1") is not None
    assert library.get_review("orig_vid") is None
    assert library.is_dismissed("orig_vid") is True

    # Picking the same video_id does not permanently dismiss it
    library.add_review("same_vid", "Son Tung", "Lac Troi", reason="weak_match")
    same_chosen = logged_in.post(
        "/api/review/same_vid/pick",
        json={
            "chosen_video_id": "same_vid",
            "artist": "Son Tung M-TP",
            "title": "Lac Troi",
        },
    )
    assert same_chosen.status_code == 200
    assert library.is_dismissed("same_vid") is False

    # JSON API variant for SPA pick flow
    library.add_review("orig_vid_2", "Son Tung", "Lac Troi 2", reason="weak_match")
    api_chosen = logged_in.post(
        "/api/review/orig_vid_2/pick",
        json={
            "chosen_video_id": "alt_vid_2",
            "artist": "Son Tung M-TP",
            "title": "Lac Troi (Remix)",
        },
    )
    assert api_chosen.status_code == 200
    assert api_chosen.json()["job"]["video_id"] == "alt_vid_2"
    assert library.get_review("orig_vid_2") is None


def test_api_downloads_synthesizes_mb_video_id_from_recording_id(client, auth):
    res = client.post(
        "/api/downloads",
        headers=auth,
        json={"title": "Song", "artists": ["Artist"], "recording_id": "rec1"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["owned"] is False
    assert data["job"]["video_id"] == "dz:rec1"

    res2 = client.post(
        "/api/downloads",
        headers=auth,
        json={"title": "Other", "artists": ["Artist"]},
    )
    assert res2.status_code == 200
    assert res2.json()["job"]["video_id"].startswith("dz:")


def test_api_downloads_batch_queues_missing_skips_owned_and_caps_size(client, auth, library):
    library.mark_owned("v_owned", "Owned Artist", "Owned Title", "sp_owned")
    res = client.post(
        "/api/downloads/batch",
        headers=auth,
        json={
            "items": [
                {"video_id": "v_owned", "title": "Owned Title", "artists": ["Owned Artist"]},
                {"recording_id": "rec_a", "title": "Track A", "artists": ["Artist"], "allow_missing": True},
                {"video_id": "v_b", "title": "Track B", "artists": ["Artist"]},
            ]
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["owned"] == 1
    assert data["queued"] == 2
    assert [j["video_id"] for j in data["jobs"]] == ["dz:rec_a", "v_b"]

    too_many = client.post(
        "/api/downloads/batch",
        headers=auth,
        json={"items": [{"title": f"T{i}", "artists": ["A"]} for i in range(201)]},
    )
    assert too_many.status_code == 422


