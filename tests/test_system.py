import sqlite3
import logging
import zipfile
from datetime import date, datetime, timezone
from types import SimpleNamespace

import pytest

from keo.cookies import CookieGate
from keo.jobs import Worker
from keo.library import Library
from keo.records import HistoryItem
from keo.system import (
    about_info,
    backup_data,
    backup_zip,
    check_app_update,
    check_package_updates,
    clear_log_files,
    delete_backup,
    disk_space_info,
    last_backup_date,
    list_backups,
    list_log_files,
    resolve_backup_entry,
    resolve_log_file,
    run_health_checks,
    run_health_checks_structured,
    setup_file_logging,
)
from tests.fakes import FakeCatalog, FakeSpotdl


def test_backup_data_copies_db_config_and_rotates(tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    lib = Library(data_dir / "keo.db")
    lib.mark_owned("v1", "Artist", "Song", "sp1")
    cfg = tmp_path / "keo.toml"
    cfg.write_text('format = "opus"\n', encoding="utf-8")

    for day in (1, 2, 3, 4, 5):
        out = backup_data(data_dir, cfg, keep=4, today=date(2026, 11, day))
        assert (out / "keo.db").is_file()
        assert (out / "keo.toml").is_file()

    backups = sorted((data_dir / "backups").iterdir())
    assert [b.name for b in backups] == ["2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05"]
    assert last_backup_date(data_dir) == date(2026, 11, 5)
    con = sqlite3.connect(backups[-1] / "keo.db")
    assert con.execute("SELECT COUNT(*) FROM songs").fetchone()[0] == 1
    con.close()


def test_run_health_checks_reports_music_tools_and_pull(tmp_path):
    data_dir = tmp_path / "data"
    music_dir = tmp_path / "music"
    data_dir.mkdir()
    music_dir.mkdir()
    lib = Library(data_dir / "keo.db", data_dir / "archive.txt")
    lib.record_pull("2026-11-13T00:00:00+00:00", "ok", None, [HistoryItem("v1", "A", "B", "Today")])
    spotdl = FakeSpotdl()
    cookies = CookieGate(probe=lambda _: None, clock=lambda: 0.0)
    worker = Worker(lib, spotdl, music_dir=music_dir, cookies=cookies)
    services = SimpleNamespace(
        ytm_auth=None,
        ytm_client_id="",
        ytm_client_secret="",
        spotdl=spotdl,
        cookies=cookies,
        music_dir=music_dir,
        data_dir=data_dir,
        library=lib,
        worker=worker,
    )
    checks = run_health_checks(services)
    text = "\n".join(msg for _, msg in checks)
    assert "Music folder" in text
    assert "spotdl" not in text.lower()
    assert "yt-dlp" in text.lower()
    assert "ytmusicapi" in text.lower()
    assert "mediainfo" in text.lower()
    assert "Last history pull" in text


def test_check_package_updates_compares_pypi_versions():
    versions = {
        "yt-dlp": "2026.10.21",
        "ytmusicapi": "1.12.4",
        "pymediainfo": "7.0.1",
    }
    latest = {
        "yt-dlp": "2026.11.01",
        "ytmusicapi": "1.12.4",
        "pymediainfo": "7.0.2",
    }
    result = check_package_updates(
        version_getter=lambda name: versions[name],
        latest_getter=lambda name: latest[name],
    )
    assert result["yt-dlp"] == ("2026.10.21", "2026.11.01", True)
    assert result["ytmusicapi"] == ("1.12.4", "1.12.4", False)
    assert result["pymediainfo"] == ("7.0.1", "7.0.2", True)



def test_backup_zip_list_delete_and_traversal_guard(tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    lib = Library(data_dir / "keo.db")
    lib.mark_owned("v1", "Artist", "Song", "sp1")
    cfg = tmp_path / "keo.toml"
    cfg.write_text('format = "opus"\n', encoding="utf-8")

    # Legacy folder backup + new zip backup coexist
    backup_data(data_dir, cfg, today=date(2026, 12, 1))
    z1 = backup_zip(
        data_dir,
        cfg,
        keep=10,
        trigger="manual",
        now=datetime(2026, 12, 19, 10, 0, 0, tzinfo=timezone.utc),
    )
    assert z1.is_file()
    with zipfile.ZipFile(z1) as zf:
        assert "keo.db" in zf.namelist()
        assert "keo.toml" in zf.namelist()

    backups = list_backups(data_dir)
    assert [b["kind"] for b in backups] == ["zip", "folder"]
    assert backups[0]["name"] == z1.name
    assert backups[0]["trigger"] == "manual"
    assert last_backup_date(data_dir) == date(2026, 12, 19)

    with pytest.raises(ValueError):
        resolve_backup_entry(data_dir, "../keo.db")
    with pytest.raises(ValueError):
        resolve_backup_entry(data_dir, "sub/file.zip")

    assert delete_backup(data_dir, z1.name) is True
    assert not z1.exists()


def test_structured_health_disk_space_and_about(tmp_path):
    data_dir = tmp_path / "data"
    music_dir = tmp_path / "music"
    data_dir.mkdir()
    music_dir.mkdir()
    lib = Library(data_dir / "keo.db", data_dir / "archive.txt")
    spotdl = FakeSpotdl()
    cookies = CookieGate(probe=lambda _: None, clock=lambda: 0.0)
    worker = Worker(lib, spotdl, music_dir=music_dir, cookies=cookies)
    services = SimpleNamespace(
        ytm_auth=None,
        ytm_client_id="",
        ytm_client_secret="",
        spotdl=spotdl,
        cookies=cookies,
        music_dir=music_dir,
        data_dir=data_dir,
        library=lib,
        worker=worker,
        started_at=0.0,
        package_updates={},
        app_update=None,
    )
    issues = run_health_checks_structured(services)
    keys = {i["key"] for i in issues}
    assert "ytm_auth" in keys
    assert all(i["level"] in {"warn", "error"} for i in issues)

    disks = disk_space_info(services)
    assert len(disks) >= 1
    assert disks[0]["total_bytes"] > 0

    about = about_info(services)
    assert about["app"] == "Kéo"
    assert about["schema_version"] == lib.schema_version()
    assert len(about["packages"]) == 3


def test_check_app_update_with_and_without_repo():
    assert check_app_update(repo="", version_getter=lambda _: "0.4.0") == ("0.4.0", None, False, None)
    assert check_app_update(
        repo="owner/keo",
        version_getter=lambda _: "0.4.0",
        release_getter=lambda _: ("0.5.0", "https://github.com/owner/keo/releases/tag/v0.5.0"),
    ) == ("0.4.0", "0.5.0", True, "https://github.com/owner/keo/releases/tag/v0.5.0")


def test_rotating_logs_list_resolve_and_clear(tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    log_path = setup_file_logging(data_dir)
    logger = logging.getLogger("keo.test_logs")
    logger.info("hello log file")
    for h in logging.getLogger().handlers:
        h.flush()

    rotated = data_dir / "logs" / "keo.log.1"
    rotated.write_text("old log\n", encoding="utf-8")

    files = list_log_files(data_dir)
    assert [f["name"] for f in files] == ["keo.log", "keo.log.1"]
    assert resolve_log_file(data_dir, "keo.log") == log_path.resolve()

    with pytest.raises(ValueError):
        resolve_log_file(data_dir, "../keo.db")
    with pytest.raises(FileNotFoundError):
        resolve_log_file(data_dir, "other.txt")

    cleared = clear_log_files(data_dir)
    assert cleared == 2
    assert log_path.exists()
    assert log_path.read_text(encoding="utf-8") == ""
    assert not rotated.exists()
