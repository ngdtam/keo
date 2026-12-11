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
    assert client.get("/api/charts", headers=auth).json() == [
        {"playlist_id": "PLvn", "title": "Top 100 Songs Vietnam"}
    ]
    client.app.state.services.charts_country = "US"
    client.get("/api/charts", headers=auth)
    assert catalog.charts_calls == ["VN", "US"]


def test_moods_api(client, auth):
    assert client.get("/api/moods", headers=auth).json() == {
        "Moods & moments": [{"params": "ggMchill", "title": "Chill"}]
    }


def test_mood_playlists_api(client, auth):
    assert client.get("/api/moods/ggMchill", headers=auth).json() == [
        {"playlist_id": "PLchill", "title": "Chill Vibes"}
    ]


def test_playlist_api(client, auth):
    assert client.get("/api/playlists/PLvn", headers=auth).json() == {
        "title": "Top 100 Songs Vietnam",
        "songs": [SONG_JSON],
    }


def test_radio_api(client, auth, catalog):
    assert client.get("/api/songs/vid1/radio", headers=auth).json() == [SONG_JSON]
    assert catalog.radio_calls == ["vid1"]



def test_radio_api_resolves_mb_synthetic_id(client, auth, catalog, library):
    song = library.add_to_library("Hngle", "Tim Em", video_id="mb:4082608471")
    library.mark_owned(song.video_id, "Hngle", "Tim Em", "sp-hngle")
    res = client.get("/api/songs/mb:4082608471/radio", headers=auth)
    assert res.status_code == 200
    assert res.json() == [SONG_JSON]
    assert catalog.radio_calls == ["vid1"]
