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
    from keo.deezer import DeezerTrack, DeezerAlbum

    musicbrainz.albums = [
        DeezerAlbum(
            rg_id="rg_1989",
            title="1989",
            artist="Taylor Swift",
            primary_type="Album",
            first_release_date="2014-10-27",
            cover_url="https://coverartarchive.org/release-group/rg_1989/front-250",
        )
    ]
    musicbrainz.tracks = [
        DeezerTrack(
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

    res = client.get("/api/search", params={"q": "1989", "source": "deezer"}, headers=auth)
    assert res.status_code == 200
    body = res.json()
    assert body["source"] == "deezer"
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
    assert ytm_res.json() == {"source": "ytm", "songs": [expected_song], "albums": [], "artists": []}

    # When MusicBrainz has no match, fall back to YTM if configured
    musicbrainz.artist_results = []
    musicbrainz.albums = []
    musicbrainz.tracks = []
    fb_res = client.get("/api/search", params={"q": "lac", "source": "musicbrainz"}, headers=auth)
    assert fb_res.status_code == 200
    assert fb_res.json()["source"] == "ytm"
    assert fb_res.json()["songs"] == [expected_song]
    assert fb_res.json()["albums"] == []
    assert fb_res.json()["artists"] == []


def test_search_annotates_library_and_owned_status(client, auth, musicbrainz, library):
    from keo.deezer import DeezerTrack, DeezerAlbum

    musicbrainz.albums = [
        DeezerAlbum(
            rg_id="rg_1989",
            title="1989",
            artist="Taylor Swift",
            primary_type="Album",
            first_release_date="2014-10-27",
            cover_url="",
        )
    ]
    musicbrainz.tracks = [
        DeezerTrack(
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
        deezer_album_id="rg_1989",
        video_id="dz:rec_1989",
    )
    res_bookmarked = client.get("/api/search", params={"q": "1989", "source": "musicbrainz"}, headers=auth).json()
    assert res_bookmarked["albums"][0]["in_library"] is True
    assert res_bookmarked["songs"][0]["in_library"] is True
    assert res_bookmarked["songs"][0]["owned"] is False

    library.set_song_audio_path(song.id, "/music/Taylor Swift - Shake It Off.mp3")
    res_owned = client.get("/api/search", params={"q": "1989", "source": "musicbrainz"}, headers=auth).json()
    assert res_owned["songs"][0]["in_library"] is True
    assert res_owned["songs"][0]["owned"] is True


def test_search_matches_multi_artist_diacritics_and_bilingual_without_false_positives(
    client, auth, musicbrainz, library
):
    from keo.deezer import DeezerTrack, DeezerAlbum

    owned_rows = [
        ("3oRwmrm9br4", "TeuYungBoy, BIG WIND, DONAL", "ĐOÁ HOA", "ĐOÁ HOA", "/music/doa_hoa.m4a"),
        ("7u4g483WTzw", "Sơn Tùng M-TP", "Đừng Làm Trái Tim Anh Đau", "Đừng Làm Trái Tim Anh Đau", "/music/dlttad.m4a"),
        ("IPzouyj7FLA", "BLACKPINK", "뚜두뚜두(DDU-DU DDU-DU)", "Square Up", "/music/ddu.m4a"),
        ("rv1", "RAP VIỆT", "LƯỚT TRÊN CON SÓNG", "RAP VIỆT 2024", "/music/rv.m4a"),
    ]
    for vid, artist, title, album, path in owned_rows:
        s = library.add_to_library(artist, title, album=album, video_id=vid)
        library.set_song_audio_path(s.id, path)

    musicbrainz.albums = [
        DeezerAlbum("rg_st", "Đừng Làm Trái Tim Anh Đau", "Son Tung M-TP", "Single", "2024-06-08", ""),
        DeezerAlbum("rg_other", "ĐOÁ HOA", "Other Artist", "Single", "2024-01-01", ""),
    ]
    musicbrainz.tracks = [
        DeezerTrack("dz_dh", "ĐOÁ HOA", "TeuYungBoy", "ĐOÁ HOA", "rg_dh", "single", 1, 1, ""),
        DeezerTrack("dz_st", "Đừng Làm Trái Tim Anh Đau", "Son Tung M-TP", "Đừng Làm Trái Tim Anh Đau", "rg_st", "single", 1, 1, ""),
        DeezerTrack("dz_bp", "DDU-DU DDU-DU", "BLACKPINK", "SQUARE UP", "rg_bp", "ep", 1, 4, ""),
        # Negative controls: same title by different artist, remix by same artist, RAP VIỆT REMIX
        DeezerTrack("dz_other", "ĐOÁ HOA", "Other Artist", "Other Album", "rg_o", "single", 1, 1, ""),
        DeezerTrack("dz_remix", "ĐOÁ HOA (Remix)", "TeuYungBoy", "ĐOÁ HOA (Remix)", "rg_r", "single", 1, 1, ""),
        DeezerTrack("dz_rv_remix", "Lướt Trên Con Sóng", "RAP VIỆT REMIX", "RAP VIỆT REMIX", "rg_rv", "album", 1, 5, ""),
    ]

    body = client.get("/api/search", params={"q": "test", "source": "deezer"}, headers=auth).json()
    albums_by_rg = {a["rg_id"]: a for a in body["albums"]}
    assert albums_by_rg["rg_st"]["in_library"] is True
    assert albums_by_rg["rg_other"]["in_library"] is False

    by_rec = {s["recording_id"]: s for s in body["songs"]}
    for rec in ("dz_dh", "dz_st", "dz_bp"):
        assert by_rec[rec]["in_library"] is True
        assert by_rec[rec]["owned"] is True
    for rec in ("dz_other", "dz_remix", "dz_rv_remix"):
        assert by_rec[rec]["in_library"] is False
        assert by_rec[rec]["owned"] is False


def test_search_returns_annotated_artists_without_ytm_fallback(client, auth, musicbrainz, library):
    from keo.deezer import DeezerArtist

    library.add_to_library("Sơn Tùng M-TP, Onionn", "Chạy Ngay Đi", album="Chạy Ngay Đi", video_id="vid_st")
    musicbrainz.artist_results = [
        DeezerArtist("art_1", "Son Tung M-TP", "https://dz/st.jpg", nb_album=12, nb_fan=5000),
        DeezerArtist("art_2", "Other Artist", "", nb_album=3, nb_fan=100),
    ]
    musicbrainz.albums = []
    musicbrainz.tracks = []

    res = client.get("/api/search", params={"q": "Son Tung", "source": "deezer"}, headers=auth)
    assert res.status_code == 200
    body = res.json()
    assert body["source"] == "deezer"
    assert body["albums"] == []
    assert body["songs"] == []
    assert len(body["artists"]) == 2
    assert body["artists"][0]["name"] == "Son Tung M-TP"
    assert body["artists"][0]["in_library"] is True
    assert body["artists"][1]["name"] == "Other Artist"
    assert body["artists"][1]["in_library"] is False


def test_search_annotates_subsequence_titles_and_compilation_album_hints_without_false_positives(
    client, auth, musicbrainz, catalog, library
):
    from keo.deezer import DeezerTrack
    from keo.records import SongRow

    # Owned tracks in library
    library.upsert_scanned_song(
        "Bich Phuong",
        "Nói Thương Nhau Đừng Làm Trái Tim Em Đau",
        "/music/Bich Phuong/Dramatic/01 - Noi Thuong Nhau.m4a",
        album="Dramatic",
    )

    library.upsert_scanned_song(
        "Hương Tràm",
        "Em Gái Mưa Của Ngày Hôm Qua",
        "/music/Huong Tram/Em Gai Mua.m4a",
        album="Single",
    )

    library.upsert_scanned_song(
        "Whitney Houston",
        "I Will Always Love You",
        "/music/Whitney/Always.m4a",
        album="The Bodyguard",
    )

    library.upsert_scanned_song(
        "Pop Star",
        "Love You",
        "/music/Pop Star/Love You.m4a",
        album="Love You",
    )

    # Deezer search results: 2 positive matches + 5 negative cases
    musicbrainz.albums = []
    musicbrainz.artists = []
    musicbrainz.tracks = [
        DeezerTrack("dz_bp_single", "Nói Thương Nhau Thì Đừng Làm Trái Tim Em Đau", "Bich Phuong", "Nói Thương Nhau Thì Đừng Làm Trái Tim Em Đau", "rg1", "single", 1, 1, ""),
        DeezerTrack("dz_em_gai", "Em Gái Mưa Ngày Hôm Qua", "Hương Tràm", "Single", "rg2", "single", 1, 1, ""),
        DeezerTrack("dz_bp_remix", "Nói Thương Nhau Thì Đừng Làm Trái Tim Em Đau (Remix)", "Bich Phuong", "Remix", "rg3", "single", 1, 1, ""),
        DeezerTrack("dz_sequel", "I Will Always Love You Part 2", "Whitney Houston", "Sequel", "rg4", "single", 1, 1, ""),
        DeezerTrack("dz_short", "Love You More", "Pop Star", "Love You More", "rg5", "single", 1, 1, ""),
        DeezerTrack("dz_unrelated", "Giá Ngày Đầu Đừng Nói Thương Nhau", "Bich Phuong", "Other", "rg6", "single", 1, 1, ""),
        DeezerTrack("dz_other_artist", "Nói Thương Nhau Thì Đừng Làm Trái Tim Em Đau", "Other Singer", "Random Album", "rg7", "album", 1, 5, ""),
    ]

    dz_body = client.get("/api/search", params={"q": "test", "source": "deezer"}, headers=auth).json()
    by_rec = {s["recording_id"]: s for s in dz_body["songs"]}
    assert by_rec["dz_bp_single"]["owned"] is True
    assert by_rec["dz_bp_single"]["in_library"] is True
    assert by_rec["dz_em_gai"]["owned"] is True
    assert by_rec["dz_em_gai"]["in_library"] is True
    for neg in ("dz_bp_remix", "dz_sequel", "dz_short", "dz_unrelated", "dz_other_artist"):
        assert by_rec[neg]["owned"] is False
        assert by_rec[neg]["in_library"] is False

    # YouTube Music compilation result with miscredited artist + "THÌ" in title
    catalog.songs = [
        SongRow("eCT23Hsz3Ys", "NÓI THƯƠNG NHAU THÌ ĐỪNG LÀM TRÁI TIM EM ĐAU", ("Phúc Du",), "THE BEST OF MUSIC - BÍCH PHƯƠNG", "4:39"),
        SongRow("other_vid", "NÓI THƯƠNG NHAU THÌ ĐỪNG LÀM TRÁI TIM EM ĐAU (Live)", ("Phúc Du",), "THE BEST OF MUSIC - BÍCH PHƯƠNG", "4:45"),
    ]
    ytm_body = client.get("/api/search", params={"q": "noi thuong nhau", "source": "ytm"}, headers=auth).json()
    by_vid = {s["video_id"]: s for s in ytm_body["songs"]}
    assert by_vid["eCT23Hsz3Ys"]["owned"] is True
    assert by_vid["eCT23Hsz3Ys"]["in_library"] is True
    assert by_vid["other_vid"]["owned"] is False
    assert by_vid["other_vid"]["in_library"] is False
