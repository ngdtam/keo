import json

import pytest
from fastapi.testclient import TestClient

from keo.config import SpotdlSettings
from keo.cookies import ProbeResult
from keo.web import Services, create_app
from tests.fakes import TOKEN


@pytest.fixture
def config_file(tmp_path):
    path = tmp_path / "keo.toml"
    path.write_text('# keep this\nformat = "mp3"\nbitrate = "128k"\n', encoding="utf-8")
    return path


@pytest.fixture
def auth_file(tmp_path):
    path = tmp_path / "browser.json"
    path.write_text(
        '{"Cookie": "SID=do-not-show", "Authorization": "SAPISIDHASH present"}',
        encoding="utf-8",
    )
    return path


@pytest.fixture
def page(catalog, library, worker, spotdl, config_file, auth_file, cookies):
    spotdl.settings = SpotdlSettings()
    services = Services(
        token=TOKEN,
        catalog=catalog,
        library=library,
        worker=worker,
        spotdl=spotdl,
        cookies=cookies,
        run_later=lambda fn: fn(),
        config_path=config_file,
        ytm_auth=auth_file,
        data_dir=config_file.parent,
    )
    with TestClient(create_app(services)) as client:
        client.post("/api/auth/login", json={"token": TOKEN})
        yield client


def test_settings_api_requires_session(client):
    assert client.get("/api/settings").status_code == 401


def test_settings_api_names_a_missing_header_and_hides_its_value(page):
    response = page.get("/api/settings")
    assert response.status_code == 200
    data = response.json()
    assert any("x-goog-authuser" in g for g in data["gaps"])
    assert "SID=do-not-show" not in response.text
    assert data["cookie_line"] == "Cookie file missing"
    format_group = next(g for g in data["groups"] if g["title"] == "Format")
    choices = {c["value"]: c for c in format_group["choices"]}
    assert choices["opus"]["disabled"] is True
    assert choices["mp3"]["selected"] is True


def test_premium_tap_without_a_cookie_file_changes_nothing(page, config_file, spotdl):
    response = page.post("/api/settings", json={"name": "format", "value": "opus"})
    assert response.status_code == 400
    assert "cookie" in response.json()["detail"].lower()
    assert config_file.read_text(encoding="utf-8") == '# keep this\nformat = "mp3"\nbitrate = "128k"\n'
    assert spotdl.settings.format == "mp3"


def test_a_normal_tap_saves_the_line_and_the_next_download(page, config_file, spotdl):
    response = page.post("/api/settings", json={"name": "format", "value": "ogg"})
    assert response.status_code == 200
    assert response.json()["ok"] is True
    assert config_file.read_text(encoding="utf-8") == (
        '# keep this\nformat = "ogg"\nbitrate = "128k"\n'
    )
    assert spotdl.settings.format == "ogg"


def test_current_premium_choice_without_a_cookie_file_is_shown(page, spotdl):
    spotdl.settings = SpotdlSettings(format="opus")
    data = page.get("/api/settings").json()
    assert any("format is opus, which needs a cookie file" in w for w in data["warnings"])


def test_cookie_upload_writes_the_file_and_hides_the_bytes(page, config_file, spotdl, probe):
    probe.results.append(ProbeResult([{"format_id": "141"}], ""))
    response = page.post(
        "/api/settings/cookie",
        files={"cookie": ("cookies.txt", b"cookie-marker", "text/plain")},
    )
    assert response.status_code == 200
    stored = config_file.parent / "cookies.txt"
    assert stored.read_bytes() == b"cookie-marker"
    assert f"cookie_file = {json.dumps(str(stored))}" in config_file.read_text(encoding="utf-8")
    assert spotdl.settings.cookie_file == str(stored)
    res = page.get("/api/settings")
    assert "Premium" in res.json()["cookie_line"]
    assert "cookie-marker" not in res.text
    assert probe.calls == [str(stored)]


def test_empty_or_huge_cookie_upload_changes_nothing(page, config_file, probe):
    before = config_file.read_text(encoding="utf-8")
    empty = page.post("/api/settings/cookie", files={"cookie": ("cookies.txt", b"  \n", "text/plain")})
    assert empty.status_code == 400
    assert empty.json()["detail"] == "The file is empty."
    huge = page.post(
        "/api/settings/cookie",
        files={"cookie": ("cookies.txt", b"x" * 1048577, "text/plain")},
    )
    assert huge.status_code == 400
    assert huge.json()["detail"] == "The file is too large."
    assert config_file.read_text(encoding="utf-8") == before
    assert not (config_file.parent / "cookies.txt").exists()
    assert probe.calls == []


def test_opus_is_saved_when_the_cookie_file_exists(page, config_file, spotdl, tmp_path):
    cookies = tmp_path / "cookies.txt"
    cookies.write_text("cookies", encoding="utf-8")
    spotdl.settings = SpotdlSettings(cookie_file=str(cookies))
    response = page.post("/api/settings", json={"name": "format", "value": "opus"})
    assert response.status_code == 200
    assert 'format = "opus"' in config_file.read_text(encoding="utf-8")
    assert "# keep this" in config_file.read_text(encoding="utf-8")
    assert spotdl.settings.format == "opus"
    assert "Cookie file found" in page.get("/api/settings").json()["cookie_line"]


def test_check_cookie_without_a_file_does_not_probe(page, probe):
    response = page.post("/api/settings/cookie/check")
    assert response.status_code == 200
    assert page.get("/api/settings").json()["cookie_line"] == "Cookie file missing"
    assert probe.calls == []


def test_check_cookie_stores_a_free_verdict(page, config_file, spotdl, probe, tmp_path):
    path = tmp_path / "cookies.txt"
    path.write_text("a", encoding="utf-8")
    spotdl.settings = SpotdlSettings(cookie_file=str(path))
    probe.results.append(ProbeResult([{"format_id": "251"}], ""))
    response = page.post("/api/settings/cookie/check")
    assert response.status_code == 200
    assert "Account is not Premium" in page.get("/api/settings").json()["cookie_line"]
    assert probe.calls == [str(path)]


def test_a_failed_check_keeps_the_failed_line(page, spotdl, probe, tmp_path):
    path = tmp_path / "cookies.txt"
    path.write_text("a", encoding="utf-8")
    spotdl.settings = SpotdlSettings(format="opus", cookie_file=str(path))
    probe.results.append(ProbeResult(None, "timed out"))
    page.post("/api/settings/cookie/check")
    data = page.get("/api/settings").json()
    assert "Cookie check failed" in data["cookie_line"]
    assert not any("format is opus, which needs a cookie file" in w for w in data["warnings"])


def test_settings_saves_recycle_days(page, config_file):
    resp = page.post("/api/settings", json={"name": "recycle_days", "value": "30"})
    assert resp.status_code == 200
    assert "recycle_days = 30" in config_file.read_text(encoding="utf-8")
    assert page.app.state.services.recycle_days == 30
    assert page.get("/api/settings").json()["recycle_days"] == 30


def test_settings_integrations_saves_urls(page, config_file):
    resp = page.post(
        "/api/settings/integrations",
        json={
            "notify_url": "https://ntfy.sh/keo-alerts",
            "media_refresh_url": "http://localhost:4533/rest/startScan",
        },
    )
    assert resp.status_code == 200
    assert page.app.state.services.notify_url == "https://ntfy.sh/keo-alerts"
    assert page.app.state.services.media_refresh_url == "http://localhost:4533/rest/startScan"
    text = config_file.read_text(encoding="utf-8")
    assert "https://ntfy.sh/keo-alerts" in text
    assert "http://localhost:4533/rest/startScan" in text


def test_settings_shows_system_health_and_runs_backup(page, tmp_path):
    res = page.get("/api/settings")
    assert res.status_code == 200
    assert any("yt-dlp" in c[1] for c in res.json()["health_checks"])

    backup_res = page.post("/api/settings/backup")
    assert backup_res.status_code == 200
    backups = list((page.app.state.services.data_dir / "backups").iterdir())
    assert len(backups) == 1
    assert (backups[0] / "keo.db").is_file()


def test_settings_check_updates_renders_latest_versions(page, monkeypatch):
    monkeypatch.setattr(
        "keo.web.routes_settings.check_package_updates",
        lambda: {
            "yt-dlp": ("2026.10.21", "2026.11.10", True),
            "ytmusicapi": ("1.12.4", "1.12.4", False),
            "pymediainfo": ("7.0.1", "7.0.2", True),
        },
    )
    resp = page.post("/api/settings/check-updates")
    assert resp.status_code == 200
    body = resp.json()
    assert body["ok"] is True
    by_pkg = {item["package"]: item for item in body["updates"]}
    assert by_pkg["yt-dlp"] == {
        "package": "yt-dlp",
        "installed": "2026.10.21",
        "latest": "2026.11.10",
        "update_available": True,
    }
    updates = page.app.state.services.package_updates
    assert updates["yt-dlp"] == ("2026.10.21", "2026.11.10", True)
    assert updates["ytmusicapi"] == ("1.12.4", "1.12.4", False)
    assert updates["pymediainfo"] == ("7.0.1", "7.0.2", True)


def test_settings_shows_scheduled_tasks_and_runs_one(page, library):
    res = page.get("/api/settings")
    assert res.status_code == 200
    task_names = {t["name"] for t in res.json()["tasks"]}
    assert "housekeeping" in task_names
    assert "backup" in task_names

    run_res = page.post("/api/settings/tasks/housekeeping/run")
    assert run_res.status_code == 200
    tasks = {t.name: t for t in library.list_tasks()}
    assert tasks["housekeeping"].last_run is not None


def test_settings_runs_history_pull_task(page, library, monkeypatch):
    monkeypatch.setattr("keo.web.routes_settings.run_pull", lambda **kw: 1)
    run_res = page.post("/api/settings/tasks/history_pull/run")
    assert run_res.status_code == 200
    tasks = {t.name: t for t in library.list_tasks()}
    assert tasks["history_pull"].last_run is not None


def test_settings_runs_search_reindex_task(page, library):
    library.add_to_library("Sơn Tùng", "Lạc Trôi", album="m-tp")
    res = page.post("/api/settings/tasks/search_reindex/run")
    assert res.status_code == 200
    assert res.json() == {"ok": True, "task": "search_reindex"}
    tasks = {t.name: t for t in library.list_tasks()}
    assert tasks["search_reindex"].last_run is not None
    assert library.search_song_ids("lac") is not None


def test_settings_saves_charts_country(page, config_file):
    data = page.get("/api/settings").json()
    charts_group = next(g for g in data["groups"] if g["title"] == "Charts country")
    assert any(c["value"] == "VN" and c["selected"] is True for c in charts_group["choices"])
    resp = page.post("/api/settings", json={"name": "charts_country", "value": "US"})
    assert resp.status_code == 200
    assert 'charts_country = "US"' in config_file.read_text(encoding="utf-8")
    assert page.app.state.services.charts_country == "US"


def test_settings_saves_output_template(page, config_file):
    from keo.config import DEFAULT_OUTPUT_TEMPLATE

    data = page.get("/api/settings").json()
    assert data["output_template"] == DEFAULT_OUTPUT_TEMPLATE
    assert data["default_output_template"] == DEFAULT_OUTPUT_TEMPLATE

    custom = "{artists} - {title}.{output-ext}"
    resp = page.post("/api/settings", json={"name": "output_template", "value": custom})
    assert resp.status_code == 200
    assert f'output_template = "{custom}"' in config_file.read_text(encoding="utf-8")
    assert page.app.state.services.spotdl.settings.output_template == custom

    bad = page.post("/api/settings", json={"name": "output_template", "value": "../{title}.{output-ext}"})
    assert bad.status_code == 400
    assert page.app.state.services.spotdl.settings.output_template == custom


def test_cookie_upload_auto_connects_ytm_when_valid_and_keeps_dummy_compat(
    page, config_file, probe
):
    probe.results.append(ProbeResult([{"format_id": "141"}], ""))
    netscape = (
        ".youtube.com\tTRUE\t/\tTRUE\t2147483647\t__Secure-3PAPISID\tsapisid-val\n"
        ".youtube.com\tTRUE\t/\tTRUE\t2147483647\tSID\tsid-val\n"
    ).encode("utf-8")
    res = page.post(
        "/api/settings/cookie",
        files={"cookie": ("cookies.txt", netscape, "text/plain")},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["ok"] is True
    assert body["ytm_connected"] is True
    assert (config_file.parent / "browser.json").is_file()
    assert page.app.state.services.catalog.is_configured() is True

    probe.results.append(ProbeResult([{"format_id": "251"}], ""))
    dummy_res = page.post(
        "/api/settings/cookie",
        files={"cookie": ("cookies.txt", b"not-netscape-cookies", "text/plain")},
    )
    assert dummy_res.status_code == 200
    assert dummy_res.json()["ytm_connected"] is False

