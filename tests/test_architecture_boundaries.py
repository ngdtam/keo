"""Architecture boundary, isolation, and KEO_MODE tests."""

from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from keo import main
from keo.config import ConfigError, load_settings
from keo.core.catalog_reader import CatalogReader
from keo.library import Library
from keo.player.app import create_player_app
from keo.player.services import PlayerServices

SRC_KEO = Path(__file__).resolve().parent.parent / "src" / "keo"

FORBIDDEN_IN_CORE_AND_PLAYER = frozenset({
    "cookies",
    "jobs",
    "youtube_dl",
    "catalog",
    "deezer",
    "history",
    "scan",
    "recycle",
    "replaygain",
    "notify",
    "library",
    "system",
    "routes_queue",
    "routes_search",
    "routes_browse",
    "routes_settings",
    "routes_library",
    "routes_api",
    "deps",
})

FORBIDDEN_IN_CORE = FORBIDDEN_IN_CORE_AND_PLAYER | {"player"}


def _imported_keo_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "keo" or alias.name.startswith("keo."):
                    found.add(alias.name)
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            if mod == "keo" or mod.startswith("keo."):
                found.add(mod)
                for alias in node.names:
                    found.add(f"{mod}.{alias.name}")
    return found


def _leaf_names(modules: set[str]) -> set[str]:
    leaves: set[str] = set()
    for mod in modules:
        parts = mod.split(".")
        leaves.update(parts[1:])
    return leaves


def _scan_dir(pkg_dir: Path, forbidden: frozenset[str]) -> list[str]:
    violations: list[str] = []
    for py_file in sorted(pkg_dir.rglob("*.py")):
        hits = _leaf_names(_imported_keo_modules(py_file)) & forbidden
        if hits:
            rel = py_file.relative_to(SRC_KEO.parent.parent).as_posix()
            violations.append(f"{rel} imports forbidden module(s): {', '.join(sorted(hits))}")
    return violations


def test_core_has_no_manager_or_player_imports():
    violations = _scan_dir(SRC_KEO / "core", FORBIDDEN_IN_CORE)
    assert violations == [], "\n".join(violations)


def test_player_has_no_manager_imports():
    violations = _scan_dir(SRC_KEO / "player", FORBIDDEN_IN_CORE_AND_PLAYER)
    assert violations == [], "\n".join(violations)


def test_player_mode_loads_no_manager_modules_in_subprocess(tmp_path):
    db_path = tmp_path / "data" / "keo.db"
    db_path.parent.mkdir(parents=True, exist_ok=True)
    lib = Library(db_path)
    lib.ensure_auth_user("secret-pass")

    music = tmp_path / "music"
    music.mkdir()
    player_db = tmp_path / "data" / "player.db"
    script = (
        "import sys\n"
        "from pathlib import Path\n"
        "from keo.core.catalog_reader import CatalogReader\n"
        "from keo.player.services import PlayerServices\n"
        "from keo.player.store import PlayerStore\n"
        "from keo.player.app import create_player_app\n"
        f"reader = CatalogReader(Path({str(db_path)!r}))\n"
        f"store = PlayerStore(Path({str(player_db)!r}))\n"
        f"services = PlayerServices(token='tok', catalog_reader=reader, music_dir=Path({str(music)!r}), player_store=store)\n"
        "app = create_player_app(services, serve_ui=False)\n"
        "store.close()\n"
        "reader.close()\n"
        "forbidden = {'keo.cookies', 'keo.jobs', 'keo.history', 'keo.catalog', "
        "'keo.youtube_dl', 'keo.library', 'keo.scan', 'keo.recycle', 'keo.web'}\n"
        "loaded = sorted(m for m in forbidden if m in sys.modules)\n"
        "assert not loaded, f'manager modules loaded in player mode: {loaded}'\n"
        "print('ISOLATION_OK')\n"
    )
    proc = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr or proc.stdout
    assert "ISOLATION_OK" in proc.stdout


def test_keo_mode_invalid_fails_clearly(tmp_path):
    music = tmp_path / "music"
    music.mkdir()
    with pytest.raises(ConfigError, match="KEO_MODE"):
        load_settings({"KEO_MUSIC_DIR": str(music), "KEO_MODE": "invalid"})


def test_build_app_exits_on_invalid_keo_mode(monkeypatch, tmp_path):
    music = tmp_path / "music"
    music.mkdir()
    monkeypatch.setenv("KEO_MUSIC_DIR", str(music))
    monkeypatch.setenv("KEO_MODE", "bogus")
    with pytest.raises(SystemExit, match="KEO_MODE"):
        main.build_app()


def test_player_mode_routes_auth_range_and_separate_cover_cache(tmp_path, monkeypatch):
    music = tmp_path / "music"
    music.mkdir()
    audio = music / "Artist - Track.m4a"
    audio.write_bytes(b"0123456789abcdef")

    data_dir = tmp_path / "data"
    data_dir.mkdir()
    db_path = data_dir / "keo.db"
    lib = Library(db_path)
    song = lib.upsert_scanned_song("Artist", "Track", str(audio))
    lib.set_audio_cache(
        song.id,
        audio_path=str(audio),
        mtime=100.0,
        size=16,
        card="AAC · 256 kbps",
        details=(),
        has_cover=True,
    )
    user = lib.ensure_auth_user("pw-123", default_api_key="player-api-key")

    monkeypatch.setenv("KEO_MODE", "player")
    monkeypatch.setenv("KEO_MUSIC_DIR", str(music))
    monkeypatch.setenv("KEO_DATA_DIR", str(data_dir))
    monkeypatch.setenv("KEO_CONFIG", str(tmp_path / "keo.toml"))
    monkeypatch.delenv("KEO_TOKEN", raising=False)
    monkeypatch.delenv("KEO_YTM_AUTH", raising=False)
    monkeypatch.setattr("keo.player.routes_media.cover_bytes", lambda _p: (b"\x89PNG\r\n\x1a\n", "image/png"))

    app = main.build_app()
    assert isinstance(app.state.services, PlayerServices)

    try:
        with TestClient(app) as client:
            assert client.get("/ping").status_code == 200

            # Manager endpoints must not exist in player mode
            for path in ("/api/jobs", "/api/settings", "/api/review", "/api/search"):
                assert client.get(path, headers={"X-Api-Key": user.api_key}).status_code == 404

            # Stream enforces auth and supports Range
            assert client.get(f"/api/library/song/{song.id}/stream").status_code == 401
            ranged = client.get(
                f"/api/library/song/{song.id}/stream",
                headers={"X-Api-Key": user.api_key, "Range": "bytes=0-3"},
            )
            assert ranged.status_code == 206
            assert ranged.content == b"0123"

            # Cover cache writes to player_covers, not manager data/covers
            cov = client.get(
                f"/api/library/song/{song.id}/cover",
                headers={"X-Api-Key": user.api_key},
            )
            assert cov.status_code == 200
            assert (data_dir / "player_covers").is_dir()
            assert any((data_dir / "player_covers").iterdir())
            assert not (data_dir / "covers").exists()
    finally:
        app.state.services.catalog_reader.close()


def test_catalog_reader_is_read_only(tmp_path):
    db_path = tmp_path / "keo.db"
    lib = Library(db_path)
    song = lib.upsert_scanned_song("A", "B", str(tmp_path / "b.m4a"))
    reader = CatalogReader(db_path)
    try:
        assert reader.get_song(song.id) is not None
        assert len(reader.list_songs()) == 1
        with pytest.raises(Exception):
            reader._db.execute("DELETE FROM songs")
    finally:
        reader.close()
