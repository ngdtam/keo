import pytest

from keo.catalog import Catalog, CatalogError, _mood_playlists_from_browse
from keo.records import HistoryItem, MoodRef, PlaylistRef, SongRow

TRACK = {
    "videoId": "vid1",
    "title": "Lạc Trôi",
    "artists": [{"name": "Sơn Tùng M-TP", "id": "UC1"}],
    "album": {"name": "Lạc Trôi", "id": "MP1"},
}
NO_VIDEO = {"videoId": None, "title": "Gone", "artists": [], "album": None}
SONG = SongRow("vid1", "Lạc Trôi", ("Sơn Tùng M-TP",), "Lạc Trôi")


class FakeYTMusic:
    def __init__(self):
        self.calls = []

    def search(self, query, filter=None, limit=20):
        self.calls.append(("search", query, filter))
        return [TRACK, NO_VIDEO]

    def get_search_suggestions(self, query):
        return ["lac troi", "lac troi remix"]

    def get_charts(self, country="ZZ"):
        self.calls.append(("charts", country))
        return {
            "countries": {},
            "daily": [{"title": "Daily Top Songs Vietnam", "playlistId": "PLdaily"}],
            "weekly": [{"title": "Weekly Top Songs Vietnam", "playlistId": "PLweekly"}],
            "artists": [],
        }

    def get_mood_categories(self):
        return {"Moods & moments": [{"title": "Chill", "params": "ggMchill"}]}

    def get_mood_playlists(self, params):
        self.calls.append(("mood", params))
        return [{"title": "Chill Vibes", "playlistId": "PLchill"}]

    def get_playlist(self, playlistId, limit=100):
        self.calls.append(("playlist", playlistId))
        return {"title": "Top 100", "tracks": [TRACK, NO_VIDEO]}

    def get_watch_playlist(self, videoId=None, limit=25):
        self.calls.append(("radio", videoId))
        return {"tracks": [TRACK]}

    def get_history(self):
        return [
            {**TRACK, "played": "Today"},
            {**TRACK, "played": "Yesterday"},
            {**NO_VIDEO, "played": "Today"},
        ]


@pytest.fixture
def ytm():
    return FakeYTMusic()


def test_search_returns_songs_with_a_video(ytm):
    assert Catalog(ytm).search("lac troi") == [SONG]
    assert ytm.calls == [("search", "lac troi", "songs")]


def test_suggestions(ytm):
    assert Catalog(ytm).suggestions("lac") == ["lac troi", "lac troi remix"]


def test_charts_are_vietnam_playlists(ytm):
    assert Catalog(ytm).charts() == [
        PlaylistRef("PLdaily", "Daily Top Songs Vietnam"),
        PlaylistRef("PLweekly", "Weekly Top Songs Vietnam"),
    ]
    assert ytm.calls == [("charts", "VN")]


def test_charts_full_extracts_thumbnails_and_artists():
    class RichYTM:
        def get_charts(self, country="ZZ"):
            return {
                "daily": [
                    {
                        "title": "Top Songs",
                        "playlistId": "PLtop",
                        "thumbnails": [{"url": "https://img/sm.jpg"}, {"url": "https://img/lg.jpg"}],
                    }
                ],
                "artists": [
                    {
                        "title": "Sơn Tùng M-TP",
                        "browseId": "UC123",
                        "subscribers": "10.5M",
                        "rank": "1",
                        "trend": "up",
                        "thumbnails": [{"url": "https://img/artist.jpg"}],
                    }
                ],
            }

    from keo.records import ChartArtistRef

    playlists, artists = Catalog(RichYTM()).charts_full("VN")
    assert playlists == [PlaylistRef("PLtop", "Top Songs", thumbnail_url="https://img/lg.jpg")]
    assert artists == [
        ChartArtistRef(
            channel_id="UC123",
            name="Sơn Tùng M-TP",
            thumbnail_url="https://img/artist.jpg",
            subscribers="10.5M",
            rank="1",
            trend="up",
        )
    ]


def test_moods(ytm):
    assert Catalog(ytm).moods() == {"Moods & moments": [MoodRef("ggMchill", "Chill")]}


def test_mood_playlists(ytm):
    assert Catalog(ytm).mood_playlists("ggMchill") == [PlaylistRef("PLchill", "Chill Vibes")]


def test_playlist(ytm):
    assert Catalog(ytm).playlist("PLdaily") == ("Top 100", [SONG])


def test_radio(ytm):
    assert Catalog(ytm).radio("vid1") == [SONG]
    assert ytm.calls == [("radio", "vid1")]


def test_history_keeps_each_play_with_its_label(ytm):
    assert Catalog(ytm).history() == [
        HistoryItem("vid1", "Sơn Tùng M-TP", "Lạc Trôi", "Today", album="Lạc Trôi"),
        HistoryItem("vid1", "Sơn Tùng M-TP", "Lạc Trôi", "Yesterday", album="Lạc Trôi"),
    ]


def test_ytmusicapi_errors_become_catalog_errors():
    class Broken:
        def search(self, *args, **kwargs):
            raise ConnectionError("network down")

    with pytest.raises(CatalogError, match="network down"):
        Catalog(Broken()).search("x")


def test_mood_playlists_from_browse_extracts_thumbnail_and_subtitle():
    payload = {
        "contents": {
            "singleColumnBrowseResultsRenderer": {
                "tabs": [
                    {
                        "tabRenderer": {
                            "content": {
                                "sectionListRenderer": {
                                    "contents": [
                                        {
                                            "gridRenderer": {
                                                "items": [
                                                    {
                                                        "musicTwoRowItemRenderer": {
                                                            "title": {
                                                                "runs": [
                                                                    {
                                                                        "text": "Chill Hits",
                                                                        "navigationEndpoint": {
                                                                            "browseEndpoint": {
                                                                                "browseId": "VLPLchill1"
                                                                            }
                                                                        },
                                                                    }
                                                                ]
                                                            },
                                                            "subtitle": {
                                                                "runs": [
                                                                    {"text": "YouTube Music"},
                                                                    {"text": " · "},
                                                                    {"text": "50 songs"},
                                                                ]
                                                            },
                                                            "thumbnailRenderer": {
                                                                "musicThumbnailRenderer": {
                                                                    "thumbnail": {
                                                                        "thumbnails": [
                                                                            {"url": "https://img/chill.jpg"}
                                                                        ]
                                                                    }
                                                                }
                                                            },
                                                        }
                                                    }
                                                ]
                                            }
                                        }
                                    ]
                                }
                            }
                        }
                    }
                ]
            }
        }
    }
    assert _mood_playlists_from_browse(payload) == [
        PlaylistRef(
            "PLchill1",
            "Chill Hits",
            thumbnail_url="https://img/chill.jpg",
            subtitle="YouTube Music · 50 songs",
        )
    ]


def _two_row(title: str, browse_id: str | None) -> dict:
    run: dict = {"text": title}
    if browse_id is not None:
        run["navigationEndpoint"] = {"browseEndpoint": {"browseId": browse_id}}
    return {"musicTwoRowItemRenderer": {"title": {"runs": [run]}}}


def test_mood_playlists_from_browse_skips_non_playlist_sections():
    response = {
        "contents": {
            "singleColumnBrowseResultsRenderer": {
                "tabs": [
                    {
                        "tabRenderer": {
                            "content": {
                                "sectionListRenderer": {
                                    "contents": [
                                        {
                                            "musicCarouselShelfRenderer": {
                                                "contents": [{"musicResponsiveListItemRenderer": {}}]
                                            }
                                        },
                                        {
                                            "musicCarouselShelfRenderer": {
                                                "contents": [
                                                    _two_row("Hotlist", "VLRDCLAK123"),
                                                    _two_row("Music Video", None),
                                                    _two_row("Some Album", "MPREb_abc"),
                                                ]
                                            }
                                        },
                                        {
                                            "gridRenderer": {
                                                "items": [_two_row("Grid Mix", "VLPL456")]
                                            }
                                        },
                                    ]
                                }
                            }
                        }
                    }
                ]
            }
        }
    }
    assert _mood_playlists_from_browse(response) == [
        PlaylistRef("RDCLAK123", "Hotlist"),
        PlaylistRef("PL456", "Grid Mix"),
    ]


def test_unconfigured_catalog_raises_and_hot_reloads_with_use(ytm):
    catalog = Catalog(None)
    assert catalog.is_configured() is False

    calls = [
        lambda: catalog.search("lac troi"),
        lambda: catalog.suggestions("lac"),
        lambda: catalog.charts(),
        lambda: catalog.moods(),
        lambda: catalog.mood_playlists("ggMchill"),
        lambda: catalog.playlist("PLdaily"),
        lambda: catalog.find_artist("Son Tung"),
        lambda: catalog.artist_releases("UC1"),
        lambda: catalog.radio("vid1"),
        lambda: catalog.history(),
    ]
    for fn in calls:
        with pytest.raises(CatalogError, match="YouTube Music is not configured yet"):
            fn()

    catalog.use(ytm)
    assert catalog.is_configured() is True
    assert catalog.search("lac troi") == [SONG]


def test_history_preserves_multiple_artists():
    class MultiArtistYTMusic(FakeYTMusic):
        def get_history(self):
            return [
                {
                    "videoId": "vid_collab",
                    "title": "Collab Song",
                    "artists": [{"name": "Artist A", "id": "UCa"}, {"name": "Artist B", "id": "UCb"}],
                    "album": None,
                    "played": "Today",
                }
            ]

    assert Catalog(MultiArtistYTMusic()).history() == [
        HistoryItem("vid_collab", "Artist A, Artist B", "Collab Song", "Today")
    ]


def test_catalog_serializes_concurrent_calls():
    import threading
    import time

    active = 0
    max_active = 0
    guard = threading.Lock()

    class SlowYTMusic(FakeYTMusic):
        def search(self, query, filter=None, limit=20):
            nonlocal active, max_active
            with guard:
                active += 1
                max_active = max(max_active, active)
            time.sleep(0.03)
            with guard:
                active -= 1
            return []

    catalog = Catalog(SlowYTMusic())
    threads = [threading.Thread(target=catalog.search, args=(f"q{i}",)) for i in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert max_active == 1


def test_song_filters_ytmusic_view_counts_from_artists():
    from keo.catalog import _song

    song = _song(
        {
            "videoId": "vid1",
            "title": "LAVIAI (REMIX)",
            "artists": [
                {"name": "Wxrdie", "id": "UC123"},
                {"name": "30M views", "id": None},
                {"name": "542K views", "id": None},
                {"name": "The Views", "id": None},
            ],
        }
    )
    assert song is not None
    assert song.artists == ("Wxrdie", "The Views")

