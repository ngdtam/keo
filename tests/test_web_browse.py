import pytest

from tests.fakes import SONG_JSON

API_PATHS = [
    "/api/charts",
    "/api/moods",
    "/api/moods/ggMchill",
    "/api/playlists/PLvn",
    "/api/songs/vid1/radio",
]


@pytest.mark.parametrize("path", API_PATHS)
def test_browse_api_needs_the_token(client, path):
    assert client.get(path).status_code == 401


def test_charts_api_lists_vietnam_playlists(client, auth, catalog):
    assert client.get("/api/charts", headers=auth).json() == {
        "country": "VN",
        "label": "Vietnam",
        "playlists": [
            {
                "playlist_id": "PLvn",
                "title": "Top 100 Songs Vietnam",
                "thumbnail_url": None,
                "subtitle": "",
            }
        ],
        "artists": [],
    }
    client.app.state.services.charts_country = "ZZ"
    assert client.get("/api/charts", headers=auth).json() == {
        "country": "ZZ",
        "label": "Global",
        "playlists": [
            {
                "playlist_id": "PLvn",
                "title": "Top 100 Songs Vietnam",
                "thumbnail_url": None,
                "subtitle": "",
            }
        ],
        "artists": [],
    }
    client.app.state.services.charts_country = "US"
    assert client.get("/api/charts", headers=auth).json()["label"] == "United States"
    assert catalog.charts_calls == ["VN", "ZZ", "US"]


def test_moods_api(client, auth):
    assert client.get("/api/moods", headers=auth).json() == {
        "Moods & moments": [{"params": "ggMchill", "title": "Chill"}]
    }


def test_mood_playlists_api(client, auth):
    assert client.get("/api/moods/ggMchill", headers=auth).json() == [
        {
            "playlist_id": "PLchill",
            "title": "Chill Vibes",
            "thumbnail_url": None,
            "subtitle": "",
        }
    ]


def test_playlist_api(client, auth):
    assert client.get("/api/playlists/PLvn", headers=auth).json() == {
        "title": "Top 100 Songs Vietnam",
        "songs": [{**SONG_JSON, "in_library": False, "owned": False, "active": False}],
    }


def test_radio_api(client, auth, catalog):
    assert client.get("/api/songs/vid1/radio", headers=auth).json() == [
        {**SONG_JSON, "in_library": False, "owned": False, "active": False}
    ]
    assert catalog.radio_calls == ["vid1"]


def test_radio_and_playlist_annotate_library_ownership_and_active_jobs(client, auth, catalog, library, tmp_path):
    from keo.records import SongRow

    catalog.songs = [
        SongRow("vid_owned", "Tràn Bộ Nhớ", ("Dương Domic",), "Dữ Liệu Quý"),
        SongRow("vid_bookmarked", "Lạc Trôi", ("Sơn Tùng M-TP",), "Lạc Trôi"),
        SongRow("vid_queued", "Queued Song", ("Artist",), "Album"),
    ]
    audio_file = tmp_path / "tran_bo_nho.mp3"
    audio_file.write_bytes(b"audio")
    owned = library.add_to_library("Dương Domic", "Tràn Bộ Nhớ", video_id="vid_owned")
    library.set_song_audio_path(owned.id, str(audio_file))
    library.add_to_library("Sơn Tùng M-TP", "Lạc Trôi", video_id="vid_bookmarked")
    library.enqueue("vid_queued", "Artist", "Queued Song", source="manual")

    radio_items = client.get("/api/songs/vid_owned/radio", headers=auth).json()
    assert [(r["video_id"], r["in_library"], r["owned"], r["active"]) for r in radio_items] == [
        ("vid_owned", True, True, False),
        ("vid_bookmarked", True, False, False),
        ("vid_queued", False, False, True),
    ]

    playlist_items = client.get("/api/playlists/PLvn", headers=auth).json()["songs"]
    assert [(r["video_id"], r["in_library"], r["owned"], r["active"]) for r in playlist_items] == [
        ("vid_owned", True, True, False),
        ("vid_bookmarked", True, False, False),
        ("vid_queued", False, False, True),
    ]


def test_radio_api_resolves_mb_synthetic_id(client, auth, catalog, library):
    song = library.add_to_library("Hngle", "Tim Em", video_id="dz:4082608471")
    library.mark_owned(song.video_id, "Hngle", "Tim Em", "sp-hngle")
    res = client.get("/api/songs/dz:4082608471/radio", headers=auth)
    assert res.status_code == 200
    assert res.json() == [{**SONG_JSON, "in_library": False, "owned": False, "active": False}]
    assert catalog.radio_calls == ["vid1"]
