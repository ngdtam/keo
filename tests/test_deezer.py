"""Tests for the Deezer Public API client."""

from __future__ import annotations

import urllib.error

import pytest

from keo.deezer import Deezer, DeezerError


def test_deezer_artist_release_groups_and_tracks():
    def fake_fetch(url: str):
        if "/search/artist?" in url:
            return {"data": [{"id": 12246, "name": "Taylor Swift"}]}
        if "/artist/12246/albums?" in url:
            return {
                "data": [
                    {
                        "id": 8299,
                        "title": "1989",
                        "record_type": "album",
                        "release_date": "2014-10-27",
                        "cover_medium": "https://cdn-images.dzcdn.net/images/cover/1989.jpg",
                    }
                ]
            }
        if "/album/8299" in url:
            return {
                "id": 8299,
                "title": "1989",
                "record_type": "album",
                "cover_medium": "https://cdn-images.dzcdn.net/images/cover/1989.jpg",
                "artist": {"name": "Taylor Swift"},
                "tracks": {
                    "data": [
                        {"id": 101, "title": "Welcome to New York", "artist": {"name": "Taylor Swift"}},
                        {"id": 102, "title": "Blank Space", "artist": {"name": "Taylor Swift"}},
                    ]
                },
            }
        raise AssertionError(f"Unexpected url: {url}")

    dz = Deezer(fetcher=fake_fetch)
    aid, name, groups = dz.artist_release_groups("Taylor Swift")
    assert aid == "12246"
    assert name == "Taylor Swift"
    assert len(groups) == 1
    assert groups[0].rg_id == "8299"
    assert groups[0].primary_type == "Album"

    tracks = dz.release_group_tracks("8299")
    assert [t.title for t in tracks] == ["Welcome to New York", "Blank Space"]
    assert [t.track_number for t in tracks] == [1, 2]
    assert tracks[0].track_count == 2

    tracks_with_stale = dz.release_group_tracks("8299", album_title="Stale Title")
    assert tracks_with_stale[0].album == "1989"


def test_deezer_search_and_error_wrapping():
    def fake_fetch(url: str):
        if "/search/album?" in url:
            return {"data": [{"id": 1, "title": "LINK", "record_type": "album", "artist": {"name": "Hoàng Thùy Linh"}, "cover_medium": "https://dz/link.jpg"}]}
        if "/search/track?" in url:
            return {"data": [{"id": 2, "title": "See Tình", "artist": {"name": "Hoàng Thùy Linh"}, "album": {"id": 1, "title": "LINK", "cover_medium": "https://dz/link.jpg"}}]}
        raise AssertionError(f"Unexpected url: {url}")

    dz = Deezer(fetcher=fake_fetch)
    assert dz.search_albums("") == []
    assert dz.search_tracks("  ") == []
    assert dz.search_albums("LINK")[0].title == "LINK"
    assert dz.search_tracks("See Tình")[0].album == "LINK"

    err_dz = Deezer(fetcher=lambda _u: {"error": {"type": "QuotaException", "message": "Quota limit"}})
    with pytest.raises(DeezerError, match="Quota limit"):
        err_dz.search_tracks("test")

    net_dz = Deezer(fetcher=lambda _u: (_ for _ in ()).throw(urllib.error.URLError("down")))
    with pytest.raises(DeezerError):
        net_dz.search_albums("test")


def test_deezer_rate_limits_bursts():
    import time

    times = []

    def fake_fetch(url):
        times.append(time.monotonic())
        return {"data": []}

    dz = Deezer(fetcher=fake_fetch, min_interval=0.04)
    for _ in range(3):
        dz.search_albums("test")
    assert len(times) == 3
    assert times[1] - times[0] >= 0.03
    assert times[2] - times[1] >= 0.03


def test_release_group_tracks_promotes_mistagged_multi_track_single():
    def fake_fetch(_url: str):
        return {
            "id": 675589651,
            "title": "Từng Ngày Như Mãi Mãi",
            "record_type": "single",
            "artist": {"name": "buitruonglinh"},
            "cover_medium": "https://dz/cover.jpg",
            "tracks": {"data": [{"id": i, "title": f"Track {i}", "track_position": i} for i in range(1, 8)]},
        }

    dz = Deezer(fetcher=fake_fetch)
    tracks = dz.release_group_tracks("675589651", album_type="Single")
    assert len(tracks) == 7
    assert all(t.album_type == "album" for t in tracks)


def test_deezer_captures_preview_urls_on_tracks():
    def fake_fetch(url: str):
        if "search/track" in url:
            return {
                "data": [
                    {
                        "id": 42,
                        "title": "Preview Song",
                        "preview": "https://cdn-preview.dz/42.mp3",
                        "artist": {"name": "A"},
                        "album": {"id": 9, "title": "Alb", "cover_medium": ""},
                    }
                ]
            }
        return {
            "id": 9,
            "title": "Alb",
            "artist": {"name": "A"},
            "tracks": {"data": [{"id": 42, "title": "Preview Song", "preview": "https://cdn-preview.dz/42.mp3"}]},
        }

    dz = Deezer(fetcher=fake_fetch)
    assert dz.search_tracks("Preview")[0].preview_url == "https://cdn-preview.dz/42.mp3"
    assert dz.release_group_tracks("9")[0].preview_url == "https://cdn-preview.dz/42.mp3"


def test_deezer_artist_picture_matches_and_filters_placeholders():
    def fake_fetch(url: str):
        assert "/search/artist?" in url
        if "q=Amee" in url:
            return {
                "data": [
                    {"id": 1, "name": "Other", "picture_medium": "https://cdn/other.jpg"},
                    {"id": 2, "name": "AMEE", "picture_medium": "https://cdn-images.dzcdn.net/images/artist/amee/250x250.jpg"},
                ]
            }
        if "q=Fallback" in url:
            return {
                "data": [
                    {"id": 3, "name": "Fallback", "picture_big": "https://cdn-images.dzcdn.net/images/artist/fb/500x500.jpg"},
                ]
            }
        if "q=Blank" in url:
            return {
                "data": [
                    {"id": 4, "name": "Blank", "picture_medium": "https://e-cdns-images.dzcdn.net/images/artist//250x250-000000-80-0-0.jpg"},
                ]
            }
        if "q=EmptyMd5" in url:
            return {
                "data": [
                    {"id": 6, "name": "EmptyMd5", "picture_medium": "https://e-cdns-images.dzcdn.net/images/artist/d41d8cd98f00b204e9800998ecf8427e/250x250-000000-80-0-0.jpg"},
                ]
            }
        if "q=ZeroHash" in url:
            return {
                "data": [
                    {"id": 7, "name": "ZeroHash", "picture_medium": "https://cdn-images.dzcdn.net/images/artist/00000000000000000000000000000000/250x250.jpg"},
                ]
            }
        return {"data": [{"id": 5, "name": "Unrelated Band", "picture_medium": "https://cdn/unrelated.jpg"}]}

    dz = Deezer(fetcher=fake_fetch)
    assert dz.artist_picture("Amee") == "https://cdn-images.dzcdn.net/images/artist/amee/250x250.jpg"
    assert dz.artist_picture("Fallback") == "https://cdn-images.dzcdn.net/images/artist/fb/500x500.jpg"
    assert dz.artist_picture("Blank") == ""
    assert dz.artist_picture("EmptyMd5") == ""
    assert dz.artist_picture("ZeroHash") == ""
    assert dz.artist_picture("NoMatch") == ""
    assert dz.artist_picture("   ") == ""
    assert dz.artist_picture("Unknown Artist") == ""


def test_deezer_search_artists_maps_fields_and_filters_placeholders():
    def fake_fetch(url: str):
        assert "/search/artist?" in url
        return {
            "data": [
                {
                    "id": 12246,
                    "name": "Taylor Swift",
                    "picture_medium": "https://cdn-images.dzcdn.net/images/artist/ts/250x250.jpg",
                    "nb_album": 42,
                    "nb_fan": 12000000,
                },
                {
                    "id": 99,
                    "name": "Blank Portrait",
                    "picture_medium": "https://e-cdns-images.dzcdn.net/images/artist//250x250.jpg",
                    "nb_album": "bad",
                    "nb_fan": None,
                },
                {
                    "id": 100,
                    "name": "EmptyMd5 Portrait",
                    "picture_medium": "https://e-cdns-images.dzcdn.net/images/artist/d41d8cd98f00b204e9800998ecf8427e/250x250-000000-80-0-0.jpg",
                    "nb_album": 1,
                    "nb_fan": 2,
                },
                {
                    "id": 101,
                    "name": "ZeroHash Portrait",
                    "picture_medium": "https://cdn-images.dzcdn.net/images/artist/00000000000000000000000000000000/250x250.jpg",
                    "nb_album": 1,
                    "nb_fan": 2,
                },
                {"id": 0, "name": "Missing Id"},
            ]
        }

    dz = Deezer(fetcher=fake_fetch)
    assert dz.search_artists("  ") == []
    results = dz.search_artists("Taylor")
    assert len(results) == 4
    assert results[0].artist_id == "12246"
    assert results[0].name == "Taylor Swift"
    assert results[0].picture_url == "https://cdn-images.dzcdn.net/images/artist/ts/250x250.jpg"
    assert results[0].nb_album == 42
    assert results[0].nb_fan == 12000000
    assert results[1].picture_url == ""
    assert results[1].nb_album == 0
    assert results[1].nb_fan == 0
    assert results[2].picture_url == ""
    assert results[3].picture_url == ""

    err_dz = Deezer(fetcher=lambda _u: {"error": {"message": "Quota limit"}})
    with pytest.raises(DeezerError, match="Quota limit"):
        err_dz.search_artists("Taylor")


def test_release_group_tracks_parses_year_and_genre():
    def fake_fetch(_url: str):
        return {
            "id": 999,
            "title": "BẬT NÓ LÊN",
            "record_type": "album",
            "release_date": "2024-06-25",
            "genres": {"data": [{"id": 132, "name": "Pop"}, {"id": 116, "name": "R&B"}]},
            "artist": {"name": "SOOBIN"},
            "cover_medium": "https://cdn/cover.jpg",
            "tracks": {
                "data": [
                    {
                        "id": 101,
                        "title": "Heyyy",
                        "artist": {"name": "SOOBIN"},
                        "track_position": 1,
                        "disk_number": 1,
                    }
                ]
            },
        }

    tracks = Deezer(fetcher=fake_fetch).release_group_tracks("999")
    assert len(tracks) == 1
    assert tracks[0].year == "2024"
    assert tracks[0].genre == "Pop"


def test_group_artists_ignores_cached_deezer_placeholder():
    from datetime import datetime, timezone
    from types import SimpleNamespace

    from keo.core.catalog_grouping import artist_group_key, group_artists, is_placeholder_artist_cover

    assert is_placeholder_artist_cover("") is True
    assert is_placeholder_artist_cover("https://e-cdns-images.dzcdn.net/images/artist/d41d8cd98f00b204e9800998ecf8427e/250x250-000000-80-0-0.jpg") is True
    assert is_placeholder_artist_cover("https://cdn-images.dzcdn.net/images/artist/00000000000000000000000000000000/250x250.jpg") is True
    assert is_placeholder_artist_cover("https://cdn-images.dzcdn.net/images/artist/realhash/250x250.jpg") is False

    row_no_cover = SimpleNamespace(
        kind="uuid",
        ident="u1",
        artist="Ghost Artist",
        album="",
        album_artist="",
        cover="",
        cover_url="",
        size=100,
        color="green",
    )
    row_with_local = SimpleNamespace(
        kind="uuid",
        ident="u2",
        artist="Local Fallback",
        album="",
        album_artist="",
        cover="/api/player/tracks/u2/cover",
        cover_url="",
        size=100,
        color="green",
    )
    now = datetime.now(timezone.utc).isoformat()
    artists, _ = group_artists(
        [row_no_cover, row_with_local],
        [],
        artist_covers={
            artist_group_key("Ghost Artist"): (
                "https://e-cdns-images.dzcdn.net/images/artist/d41d8cd98f00b204e9800998ecf8427e/250x250-000000-80-0-0.jpg",
                now,
            ),
            artist_group_key("Local Fallback"): (
                "https://e-cdns-images.dzcdn.net/images/artist//250x250.jpg",
                now,
            ),
        },
    )
    by_name = {a["artist"]: a for a in artists}
    assert by_name["Ghost Artist"]["cover"] == ""
    assert by_name["Ghost Artist"]["cover_cached"] is False
    assert by_name["Local Fallback"]["cover"] == "/api/player/tracks/u2/cover"
    assert by_name["Local Fallback"]["cover_cached"] is False

