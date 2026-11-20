from tests.fakes import SONG_JSON, TOKEN

BODY = {"video_id": "vid1", "title": "Lạc Trôi", "artists": ["Sơn Tùng M-TP"]}


def test_api_needs_the_token(client):
    assert client.get("/api/search", params={"q": "lac"}).status_code == 401
    wrong = {"Authorization": "Bearer wrong"}
    assert client.get("/api/search", params={"q": "lac"}, headers=wrong).status_code == 401
    assert client.post("/api/downloads", json=BODY).status_code == 401


def test_wrong_token_at_login_is_401(client):
    response = client.post("/api/auth/login", json={"token": "wrong"})
    assert response.status_code == 401
    assert "Invalid token" in response.json()["detail"]


def test_login_sets_a_30_day_session_cookie(client):
    response = client.post("/api/auth/login", json={"token": TOKEN})
    assert response.status_code == 200
    cookie = response.headers["set-cookie"]
    assert "keo_session=" in cookie
    assert "HttpOnly" in cookie
    assert "Max-Age=2592000" in cookie
    assert client.get("/api/search", params={"q": "lac"}).status_code == 200


def test_search_api_returns_songs(client, auth):
    response = client.get("/api/search", params={"q": "lac"}, headers=auth)
    assert response.json() == [SONG_JSON]


def test_suggestions_api(client, auth):
    response = client.get("/api/suggestions", params={"q": "lac"}, headers=auth)
    assert response.json() == ["lac remix"]


def test_download_api_queues_once(client, auth):
    first = client.post("/api/downloads", json=BODY, headers=auth).json()
    second = client.post("/api/downloads", json=BODY, headers=auth).json()
    assert first["owned"] is False
    assert first["job"]["status"] == "queued"
    assert first["job"]["source"] == "manual"
    assert second["job"]["id"] == first["job"]["id"]


def test_download_api_reports_an_owned_song(client, auth, library):
    library.mark_owned("vid1", "Sơn Tùng M-TP", "Lạc Trôi", "sp1")
    assert client.post("/api/downloads", json=BODY, headers=auth).json() == {
        "owned": True,
        "job": None,
    }


def test_youtube_music_failure_is_502(client, auth, catalog):
    catalog.fail = True
    response = client.get("/api/search", params={"q": "lac"}, headers=auth)
    assert response.status_code == 502
    assert "offline" in response.json()["detail"]


def test_search_musicbrainz_returns_albums_and_songs(client, auth, musicbrainz):
    from keo.musicbrainz import MBTrack, ReleaseGroup

    musicbrainz.albums = [
        ReleaseGroup(
            rg_id="rg_1989",
            title="1989",
            artist="Taylor Swift",
            primary_type="Album",
            first_release_date="2014-10-27",
            cover_url="https://coverartarchive.org/release-group/rg_1989/front-250",
        )
    ]
    musicbrainz.tracks = [
        MBTrack(
            recording_id="rec_1989",
            title="Shake It Off",
            artist="Taylor Swift",
            album="1989",
            rg_id="rg_1989",
            album_type="album",
            track_number=6,
            track_count=13,
            cover_url="https://coverartarchive.org/release-group/rg_1989/front-250",
        )
    ]

    res = client.get("/api/search", params={"q": "1989", "source": "musicbrainz"}, headers=auth)
    assert res.status_code == 200
    body = res.json()
    assert body["source"] == "musicbrainz"
    assert len(body["albums"]) == 1
    assert body["albums"][0]["rg_id"] == "rg_1989"
    assert body["albums"][0]["title"] == "1989"
    assert len(body["songs"]) == 1
    assert body["songs"][0]["recording_id"] == "rec_1989"
    assert body["songs"][0]["title"] == "Shake It Off"


def test_search_ytm_source_and_musicbrainz_fallback(client, auth, musicbrainz, catalog):
    expected_song = {**SONG_JSON, "in_library": False, "owned": False, "active": False}
    ytm_res = client.get("/api/search", params={"q": "lac", "source": "ytm"}, headers=auth)
    assert ytm_res.status_code == 200
    assert ytm_res.json() == {"source": "ytm", "songs": [expected_song], "albums": []}

    # When MusicBrainz has no match, fall back to YTM if configured
    musicbrainz.albums = []
    musicbrainz.tracks = []
    fb_res = client.get("/api/search", params={"q": "lac", "source": "musicbrainz"}, headers=auth)
    assert fb_res.status_code == 200
    assert fb_res.json()["source"] == "ytm"
    assert fb_res.json()["songs"] == [expected_song]
    assert fb_res.json()["albums"] == []


def test_search_annotates_library_and_owned_status(client, auth, musicbrainz, library):
    from keo.musicbrainz import MBTrack, ReleaseGroup

    musicbrainz.albums = [
        ReleaseGroup(
            rg_id="rg_1989",
            title="1989",
            artist="Taylor Swift",
            primary_type="Album",
            first_release_date="2014-10-27",
            cover_url="",
        )
    ]
    musicbrainz.tracks = [
        MBTrack(
            recording_id="rec_1989",
            title="Shake It Off",
            artist="Taylor Swift",
            album="1989",
            rg_id="rg_1989",
            album_type="album",
            track_number=6,
            track_count=13,
            cover_url="",
        )
    ]

    song = library.add_to_library(
        "Taylor Swift",
        "Shake It Off",
        album="1989",
        mb_release_group_id="rg_1989",
        video_id="mb:rec_1989",
    )
    res_bookmarked = client.get("/api/search", params={"q": "1989", "source": "musicbrainz"}, headers=auth).json()
    assert res_bookmarked["albums"][0]["in_library"] is True
    assert res_bookmarked["songs"][0]["in_library"] is True
    assert res_bookmarked["songs"][0]["owned"] is False

    library.set_song_audio_path(song.id, "/music/Taylor Swift - Shake It Off.mp3")
    res_owned = client.get("/api/search", params={"q": "1989", "source": "musicbrainz"}, headers=auth).json()
    assert res_owned["songs"][0]["in_library"] is True
    assert res_owned["songs"][0]["owned"] is True
