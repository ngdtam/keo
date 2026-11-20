from __future__ import annotations

import io
import json
import threading
import urllib.error
import urllib.request

import pytest

from keo.musicbrainz import MBTrack, MusicBrainz, MusicBrainzError, ReleaseGroup


def test_artist_release_groups_and_rate_limit():
    calls = []
    sleeps = []
    now = [10.0]

    def fake_clock():
        return now[0]

    def fake_sleep(sec):
        sleeps.append(sec)
        now[0] += sec

    def fake_fetch(url, headers):
        calls.append((url, headers["User-Agent"], headers["Accept"]))
        if "/ws/2/artist?" in url:
            return {"artists": [{"id": "a1", "name": "Taylor Swift"}]}
        if "/ws/2/release-group?" in url:
            return {
                "release-groups": [
                    {"id": "rg1", "title": "1989", "primary-type": "Album", "first-release-date": "2014-10-27"}
                ]
            }
        raise AssertionError(f"Unexpected url: {url}")

    mb = MusicBrainz(fetcher=fake_fetch, sleep=fake_sleep, clock=fake_clock)
    mbid, name, groups = mb.artist_release_groups("Taylor Swift")
    assert mbid == "a1"
    assert name == "Taylor Swift"
    assert len(groups) == 1
    assert groups[0] == ReleaseGroup(
        rg_id="rg1",
        title="1989",
        artist="Taylor Swift",
        primary_type="Album",
        first_release_date="2014-10-27",
        cover_url="https://coverartarchive.org/release-group/rg1/front-250",
    )
    assert len(sleeps) == 1 and sleeps[0] >= 1.05
    assert calls[0][1] == "keo/0.1.0 (https://github.com/ngdtam/keo)"
    assert calls[0][2] == "application/json"


def test_artist_release_groups_not_found_and_blank_query():
    called = []

    def fake_fetch(url, _headers):
        called.append(url)
        return {"artists": []}

    mb = MusicBrainz(fetcher=fake_fetch, sleep=lambda _: None)
    assert mb.artist_release_groups("   ") == (None, "", [])
    assert called == []

    assert mb.artist_release_groups("No Such Artist") == (None, "", [])
    assert len(called) == 1


def test_release_group_tracks_extracts_ordered_tracks():
    def fake_fetch(url, _headers):
        return {
            "releases": [
                {
                    "id": "rel1",
                    "media": [
                        {
                            "tracks": [
                                {
                                    "number": "1",
                                    "title": "Welcome to New York",
                                    "recording": {"id": "rec1", "title": "Welcome to New York"},
                                    "artist-credit": [{"name": "Taylor Swift", "joinphrase": ""}],
                                },
                                {
                                    "number": "2",
                                    "title": "Blank Space",
                                    "recording": {"id": "rec2", "title": "Blank Space"},
                                    "artist-credit": [{"name": "Taylor Swift", "joinphrase": ""}],
                                },
                            ]
                        }
                    ],
                }
            ]
        }

    mb = MusicBrainz(fetcher=fake_fetch, sleep=lambda _: None)
    tracks = mb.release_group_tracks("rg1", album_title="1989", artist_name="Taylor Swift", album_type="album")
    assert [t.title for t in tracks] == ["Welcome to New York", "Blank Space"]
    assert tracks[0] == MBTrack(
        recording_id="rec1",
        title="Welcome to New York",
        artist="Taylor Swift",
        album="1989",
        rg_id="rg1",
        album_type="album",
        track_number=1,
        track_count=2,
        cover_url="https://coverartarchive.org/release-group/rg1/front-250",
    )
    assert tracks[1].track_number == 2
    assert tracks[1].track_count == 2


def test_release_group_tracks_prefers_official_release_with_media_and_handles_multi_disc():
    def fake_fetch(_url, _headers):
        return {
            "releases": [
                {"id": "rel-empty", "status": "Official", "media": []},
                {
                    "id": "rel-bootleg",
                    "status": "Bootleg",
                    "media": [
                        {"tracks": [{"number": "1", "recording": {"id": "rec-b", "title": "Bootleg"}}]}
                    ],
                },
                {
                    "id": "rel-official",
                    "title": "The Album",
                    "status": "Official",
                    "media": [
                        {
                            "tracks": [
                                {
                                    "number": "A1",
                                    "title": "Side A",
                                    "recording": {"id": "rec1", "title": "Side A"},
                                    "artist-credit": [
                                        {"name": "Artist A", "joinphrase": " feat. "},
                                        {"name": "Artist B", "joinphrase": ""},
                                    ],
                                }
                            ]
                        },
                        {
                            "tracks": [
                                {
                                    "position": 2,
                                    "number": "B1",
                                    "title": "Side B",
                                    "recording": {"id": "rec2", "title": "Side B"},
                                }
                            ]
                        },
                    ],
                },
            ]
        }

    mb = MusicBrainz(fetcher=fake_fetch, sleep=lambda _: None)
    tracks = mb.release_group_tracks("rg9", artist_name="Fallback Artist")
    assert [t.recording_id for t in tracks] == ["rec1", "rec2"]
    assert tracks[0].artist == "Artist A feat. Artist B"
    assert tracks[0].track_number == 1
    assert tracks[0].track_count == 2
    assert tracks[0].album == "The Album"
    assert tracks[1].artist == "Fallback Artist"
    assert tracks[1].track_number == 2


def test_search_albums_and_search_tracks():
    def fake_fetch(url, _headers):
        if "/ws/2/release-group?" in url:
            return {
                "release-groups": [
                    {
                        "id": "rg1",
                        "title": "1989",
                        "primary-type": "Album",
                        "first-release-date": "2014-10-27",
                        "artist-credit": [{"name": "Taylor Swift", "joinphrase": ""}],
                    }
                ]
            }
        if "/ws/2/recording?" in url:
            return {
                "recordings": [
                    {
                        "id": "rec1",
                        "title": "Blank Space",
                        "artist-credit": [{"name": "Taylor Swift", "joinphrase": ""}],
                        "releases": [
                            {
                                "id": "rel-comp",
                                "title": "Now Hits",
                                "status": "Official",
                                "release-group": {
                                    "id": "rg-comp",
                                    "primary-type": "Album",
                                    "secondary-types": ["Compilation"],
                                },
                            },
                            {
                                "id": "rel-1989",
                                "title": "1989",
                                "status": "Official",
                                "release-group": {"id": "rg1", "primary-type": "Album"},
                                "media": [{"track-count": 13, "track": [{"number": "2", "position": 2}]}],
                            },
                        ],
                    },
                    {
                        "id": "rec2",
                        "title": "Loose Demo",
                        "artist-credit": [{"name": "Taylor Swift", "joinphrase": ""}],
                        "releases": [],
                    },
                ]
            }
        raise AssertionError(f"Unexpected url: {url}")

    mb = MusicBrainz(fetcher=fake_fetch, sleep=lambda _: None)
    assert mb.search_albums("") == []
    assert mb.search_tracks("  ") == []

    albums = mb.search_albums("1989", limit=5)
    assert albums == [
        ReleaseGroup(
            rg_id="rg1",
            title="1989",
            artist="Taylor Swift",
            primary_type="Album",
            first_release_date="2014-10-27",
            cover_url="https://coverartarchive.org/release-group/rg1/front-250",
        )
    ]

    tracks = mb.search_tracks("Blank Space", limit=10)
    assert len(tracks) == 2
    assert tracks[0] == MBTrack(
        recording_id="rec1",
        title="Blank Space",
        artist="Taylor Swift",
        album="1989",
        rg_id="rg1",
        album_type="album",
        track_number=2,
        track_count=13,
        cover_url="https://coverartarchive.org/release-group/rg1/front-250",
    )
    assert tracks[1].rg_id == ""
    assert tracks[1].cover_url == ""
    assert tracks[1].album == ""


def test_rate_limiter_skips_sleep_when_elapsed():
    now = [100.0]
    sleeps = []

    def fake_clock():
        return now[0]

    def fake_sleep(sec):
        sleeps.append(sec)
        now[0] += sec

    def fake_fetch(_url, _headers):
        return {"release-groups": []}

    mb = MusicBrainz(fetcher=fake_fetch, sleep=fake_sleep, clock=fake_clock)
    mb.search_albums("first")
    assert sleeps == []

    now[0] += 2.0
    mb.search_albums("second")
    assert sleeps == []

    now[0] += 0.25
    mb.search_albums("third")
    assert len(sleeps) == 1
    assert sleeps[0] == pytest.approx(0.80, abs=1e-6)


def test_rate_limiter_serializes_concurrent_calls():
    now = [10.0]
    timestamps = []
    in_flight = [0]
    max_concurrent = [0]
    state_lock = threading.Lock()

    def fake_clock():
        with state_lock:
            return now[0]

    def fake_sleep(sec):
        with state_lock:
            now[0] += sec

    def fake_fetch(_url, _headers):
        with state_lock:
            in_flight[0] += 1
            max_concurrent[0] = max(max_concurrent[0], in_flight[0])
            timestamps.append(now[0])
            in_flight[0] -= 1
        return {"release-groups": []}

    mb = MusicBrainz(fetcher=fake_fetch, sleep=fake_sleep, clock=fake_clock)
    threads = [threading.Thread(target=mb.search_albums, args=(f"q{i}",)) for i in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert max_concurrent[0] == 1
    assert len(timestamps) == 4
    deltas = [b - a for a, b in zip(timestamps, timestamps[1:])]
    assert all(d >= 1.05 - 1e-9 for d in deltas)


def test_release_group_tracks_empty_cases():
    called = []

    def fake_fetch(url, _headers):
        called.append(url)
        return {"releases": [{"id": "rel1", "media": []}]}

    mb = MusicBrainz(fetcher=fake_fetch, sleep=lambda _: None)
    assert mb.release_group_tracks("") == []
    assert called == []
    assert mb.release_group_tracks("rg-empty") == []
    assert len(called) == 1


@pytest.mark.parametrize(
    "exc",
    [
        urllib.error.URLError("dns failure"),
        urllib.error.HTTPError("https://musicbrainz.org/ws/2/artist", 503, "Service Unavailable", {}, None),
        TimeoutError("timed out"),
        json.JSONDecodeError("bad json", "{", 1),
    ],
)
def test_http_and_network_errors_wrap_as_musicbrainz_error(exc):
    def failing_fetch(_url, _headers):
        raise exc

    mb = MusicBrainz(fetcher=failing_fetch, sleep=lambda _: None)
    with pytest.raises(MusicBrainzError):
        mb.search_albums("1989")


def test_default_fetcher_uses_urlopen(monkeypatch):
    seen = {}

    class FakeResponse:
        def __init__(self, payload: bytes):
            self._buf = io.BytesIO(payload)

        def read(self) -> bytes:
            return self._buf.read()

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    def fake_urlopen(req, timeout=None):
        seen["url"] = req.full_url
        seen["headers"] = dict(req.header_items())
        seen["timeout"] = timeout
        return FakeResponse(json.dumps({"release-groups": []}).encode("utf-8"))

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    mb = MusicBrainz(sleep=lambda _: None)
    assert mb.search_albums("1989") == []
    assert "musicbrainz.org/ws/2/release-group?" in seen["url"]
    assert seen["headers"]["User-agent"] == "keo/0.1.0 (https://github.com/ngdtam/keo)"
    assert seen["headers"]["Accept"] == "application/json"
    assert seen["timeout"] == 15



def test_retries_on_503_and_respects_retry_after():
    attempts = [0]
    sleeps = []
    now = [10.0]

    def fake_clock():
        return now[0]

    def fake_sleep(sec):
        sleeps.append(sec)
        now[0] += sec

    def fake_fetch(_url, _headers):
        attempts[0] += 1
        if attempts[0] < 3:
            raise urllib.error.HTTPError(
                "https://musicbrainz.org/ws/2/release-group",
                503,
                "Service Temporarily Unavailable",
                {"Retry-After": "2"},  # type: ignore[arg-type]
                None,
            )
        return {"release-groups": [{"id": "rg1", "title": "1989", "primary-type": "Album"}]}

    mb = MusicBrainz(fetcher=fake_fetch, sleep=fake_sleep, clock=fake_clock)
    albums = mb.search_albums("1989")
    assert attempts[0] == 3
    assert len(albums) == 1
    assert albums[0].title == "1989"
    assert sum(sleeps) >= 4.0
