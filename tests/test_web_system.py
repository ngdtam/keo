from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from keo.cookies import CookieGate
from keo.jobs import Worker
from keo.library import Library
from keo.system import setup_file_logging
from keo.web import Services, create_app
from tests.fakes import FakeCatalog, FakeSpotdl


def _make_client(tmp_path):
    data_dir = tmp_path / "data"
    music_dir = tmp_path / "music"
    data_dir.mkdir()
    music_dir.mkdir()
    cfg = tmp_path / "keo.toml"
    cfg.write_text('format = "opus"\n', encoding="utf-8")
    setup_file_logging(data_dir)
    lib = Library(data_dir / "keo.db", data_dir / "archive.txt")
    spotdl = FakeSpotdl()
    cookies = CookieGate(probe=lambda _: None, clock=lambda: 0.0)
    worker = Worker(lib, spotdl, music_dir=music_dir, cookies=cookies)
    services = Services(
        token="test-token-1234567890",
        catalog=FakeCatalog([]),
        library=lib,
        worker=worker,
        spotdl=spotdl,
        cookies=cookies,
        run_later=lambda fn: fn(),
        config_path=cfg,
        data_dir=data_dir,
        music_dir=music_dir,
    )
    app = create_app(services, serve_ui=False)
    client = TestClient(app)
    headers = {"X-Api-Key": services.token}
    return client, headers, services


def test_system_diagnostics_and_check_updates(tmp_path):
    client, headers, _ = _make_client(tmp_path)
    res = client.get("/api/system/diagnostics", headers=headers)
    assert res.status_code == 200
    body = res.json()
    assert "health_issues" in body
    assert "disk_space" in body
    assert body["about"]["app"] == "Kéo"
    assert body["about"]["schema_version"] >= 25

    with patch("keo.web.routes_api._check_updates", return_value={"yt-dlp": ("1.0", "2.0", True)}), \
         patch("keo.web.routes_api.check_app_update", return_value=("0.4.0", "0.5.0", True, "https://example.com/r")):
        upd = client.post("/api/system/check-updates", headers=headers)
    assert upd.status_code == 200
    ub = upd.json()
    assert ub["app_update"]["update_available"] is True
    assert ub["updates"][0]["package"] == "yt-dlp"


def test_system_tasks_list_and_async_run(tmp_path):
    client, headers, _ = _make_client(tmp_path)
    res = client.get("/api/system/tasks", headers=headers)
    assert res.status_code == 200
    tasks = {t["name"]: t for t in res.json()["tasks"]}
    assert tasks["housekeeping"]["label"] == "Housekeeping"

    run_res = client.post("/api/system/tasks/housekeeping/run", headers=headers)
    assert run_res.status_code == 200
    assert run_res.json()["ok"] is True

    after = {t["name"]: t for t in client.get("/api/system/tasks", headers=headers).json()["tasks"]}
    assert after["housekeeping"]["last_run"] is not None
    assert after["housekeeping"]["last_duration_ms"] is not None
    assert after["housekeeping"]["next_run"] is not None

    assert client.post("/api/system/tasks/nope/run", headers=headers).status_code == 404


def test_system_backups_create_list_download_delete(tmp_path):
    client, headers, _ = _make_client(tmp_path)
    empty = client.get("/api/system/backups", headers=headers)
    assert empty.status_code == 200
    assert empty.json()["backups"] == []

    created = client.post("/api/system/backups", headers=headers)
    assert created.status_code == 200
    name = created.json()["backup"]
    assert name.endswith(".zip")

    dl = client.get(f"/api/system/backups/{name}/download", headers=headers)
    assert dl.status_code == 200
    assert dl.headers["content-type"] == "application/zip"
    assert len(dl.content) > 0

    bad = client.get("/api/system/backups/..%2Fkeo.db/download", headers=headers)
    assert bad.status_code in {400, 404}

    deleted = client.delete(f"/api/system/backups/{name}", headers=headers)
    assert deleted.status_code == 200
    assert client.get("/api/system/backups", headers=headers).json()["backups"] == []


def test_system_events_filter_paginate_and_clear(tmp_path):
    client, headers, services = _make_client(tmp_path)
    services.library.record_event("A - B", "downloaded", "yt-dlp", level="info", component="activity")
    services.library.record_event("Worker", "backoff", "429", level="warn", component="worker")
    services.library.record_event("Login", "rate_limited", "1.2.3.4", level="error", component="auth")

    res = client.get("/api/system/events?level=warn&component=worker&page=1&page_size=10", headers=headers)
    assert res.status_code == 200
    body = res.json()
    assert body["total"] == 1
    assert body["items"][0]["kind"] == "backoff"

    cleared = client.delete("/api/system/events", headers=headers)
    assert cleared.status_code == 200
    assert cleared.json()["cleared"] == 3


def test_system_logs_list_download_and_clear(tmp_path):
    client, headers, _ = _make_client(tmp_path)
    res = client.get("/api/system/logs", headers=headers)
    assert res.status_code == 200
    assert any(f["name"] == "keo.log" for f in res.json()["files"])

    dl = client.get("/api/system/logs/keo.log/download", headers=headers)
    assert dl.status_code == 200
    assert "text/plain" in dl.headers["content-type"]

    bad = client.get("/api/system/logs/..%2Fkeo.db/download", headers=headers)
    assert bad.status_code in {400, 404}

    cleared = client.delete("/api/system/logs", headers=headers)
    assert cleared.status_code == 200
    assert cleared.json()["cleared"] >= 1
