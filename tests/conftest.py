import pytest
from fastapi.testclient import TestClient

from keo.cookies import CookieGate
from keo.jobs import Worker
from keo.library import Library
from keo.web import Services, create_app
from tests.fakes import TOKEN, FakeCatalog, FakeMusicBrainz, FakeSpotdl


class ScriptedProbe:
    def __init__(self):
        self.results = []
        self.calls = []

    def __call__(self, cookie_file):
        self.calls.append(cookie_file)
        if not self.results:
            raise AssertionError(f"unexpected probe of {cookie_file}")
        return self.results.pop(0)


@pytest.fixture
def library(tmp_path):
    return Library(tmp_path / "keo.db", tmp_path / "archive.txt")


@pytest.fixture
def spotdl():
    return FakeSpotdl()


@pytest.fixture
def probe():
    return ScriptedProbe()


@pytest.fixture
def cookies(probe):
    return CookieGate(probe=probe, clock=lambda: 0.0)


import subprocess

@pytest.fixture
def fake_youtube_runner():
    calls = []

    def runner(args, **kwargs):
        calls.append(args)
        return subprocess.CompletedProcess(args, 0, stdout="Downloaded", stderr="")

    runner.calls = calls
    return runner


@pytest.fixture
def worker(library, spotdl, cookies, fake_youtube_runner):
    return Worker(library, spotdl, cookies=cookies, youtube_runner=fake_youtube_runner)


@pytest.fixture
def catalog():
    return FakeCatalog()


@pytest.fixture
def musicbrainz():
    return FakeMusicBrainz()


@pytest.fixture
def client(catalog, musicbrainz, library, worker, spotdl, cookies, tmp_path):
    music = tmp_path / "music"
    music.mkdir(exist_ok=True)
    services = Services(
        token=TOKEN,
        catalog=catalog,
        library=library,
        worker=worker,
        spotdl=spotdl,
        cookies=cookies,
        musicbrainz=musicbrainz,
        deezer=musicbrainz,
        run_later=lambda fn: fn(),
        music_dir=music,
    )
    with TestClient(create_app(services)) as test_client:
        yield test_client


@pytest.fixture
def auth():
    return {"Authorization": f"Bearer {TOKEN}"}


@pytest.fixture
def logged_in(client):
    client.post("/api/auth/login", json={"token": TOKEN})
    return client
