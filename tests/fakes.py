"""Test doubles for YouTube Music, Deezer, and download settings."""

from keo.catalog import CatalogError
from keo.config import SpotdlSettings
from keo.deezer import DeezerArtist, DeezerError, DeezerTrack, DeezerAlbum
from keo.records import MoodRef, PlaylistRef, SongRow

TOKEN = "test-token"
QUERY = "Sơn Tùng M-TP - Lạc Trôi"
SONG = SongRow("vid1", "Lạc Trôi", ("Sơn Tùng M-TP",), "Lạc Trôi")
SONG_JSON = {
    "video_id": "vid1",
    "title": "Lạc Trôi",
    "artists": ["Sơn Tùng M-TP"],
    "album": "Lạc Trôi",
    "thumbnail_url": None,
    "duration_seconds": None,
}


class FakeCatalog:
    def __init__(self, configured=True):
        self.songs = [SONG]
        self.history_items = []
        self.radio_calls = []
        self.charts_calls = []
        self.fail = False
        self.configured = configured

    def is_configured(self):
        return self.configured

    def use(self, ytm):
        self.configured = ytm is not None

    def _check(self):
        if self.fail:
            raise CatalogError("YouTube Music request failed: offline")

    def search(self, query):
        self._check()
        return self.songs

    def suggestions(self, query):
        self._check()
        return [f"{query} remix"]

    def charts(self, country="VN"):
        self._check()
        self.charts_calls.append(country)
        return [PlaylistRef("PLvn", "Top 100 Songs Vietnam")]

    def moods(self):
        self._check()
        return {"Moods & moments": [MoodRef("ggMchill", "Chill")]}

    def mood_playlists(self, params):
        self._check()
        return [PlaylistRef("PLchill", "Chill Vibes")]

    def playlist(self, playlist_id, *, limit=100):
        self._check()
        return "Top 100 Songs Vietnam", self.songs[:limit] if limit else self.songs

    def find_artist(self, query):
        self._check()
        return "UC3muIvzjhubNpJ4Pn_0kCQw", query

    def artist_releases(self, channel_id):
        self._check()
        return "Sơn Tùng M-TP", self.songs

    def radio(self, video_id):
        self._check()
        self.radio_calls.append(video_id)
        return self.songs

    def history(self):
        self._check()
        return self.history_items


class FakeSpotdl:
    def __init__(self):
        self.settings = SpotdlSettings()

    def use(self, settings):
        self.settings = settings


class FakeMusicBrainz:
    def __init__(self):
        self.artists: dict[str, tuple[str, str, list[DeezerAlbum]]] = {}
        self.artist_results: list[DeezerArtist] = []
        self.artist_pictures: dict[str, str] = {}
        self.release_tracks: dict[str, list[DeezerTrack]] = {}
        self.albums: list[DeezerAlbum] = []
        self.tracks: list[DeezerTrack] = []
        self.fail = False

    def _check(self):
        if self.fail:
            raise DeezerError("Deezer request failed: offline")

    def artist_release_groups(self, query: str, limit: int = 50) -> tuple[str | None, str, list[DeezerAlbum]]:
        self._check()
        key = query.strip().casefold()
        if key in self.artists:
            return self.artists[key]
        return None, "", []

    def artist_picture(self, query: str) -> str:
        self._check()
        return self.artist_pictures.get(query.strip().casefold(), "")

    def release_group_tracks(
        self,
        rg_id: str,
        *,
        album_title: str = "",
        artist_name: str = "",
        album_type: str = "",
    ) -> list[DeezerTrack]:
        self._check()
        return list(self.release_tracks.get(rg_id, []))

    def search_artists(self, query: str, limit: int = 6) -> list[DeezerArtist]:
        self._check()
        return list(self.artist_results)

    def search_albums(self, query: str, limit: int = 10) -> list[DeezerAlbum]:
        self._check()
        return list(self.albums)

    def search_tracks(self, query: str, limit: int = 20) -> list[DeezerTrack]:
        self._check()
        return list(self.tracks)
