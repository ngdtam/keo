import json
from pathlib import Path

import pytest

from keo.config import ConfigError, SpotdlSettings, load_settings

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture
def env(tmp_path):
    music = tmp_path / "music"
    music.mkdir()
    auth = tmp_path / "browser.json"
    auth.write_text(json.dumps({"cookie": "SID=x"}), encoding="utf-8")
    return {
        "KEO_TOKEN": "secret",
        "KEO_MUSIC_DIR": str(music),
        "KEO_DATA_DIR": str(tmp_path / "data"),
        "KEO_YTM_AUTH": str(auth),
        "KEO_CONFIG": str(tmp_path / "keo.toml"),
    }


def write_config(env, text):
    Path(env["KEO_CONFIG"]).write_text(text, encoding="utf-8")


def test_defaults_suit_a_regular_account(env):
    from keo.config import DEFAULT_OUTPUT_TEMPLATE

    settings = load_settings(env)
    assert settings.spotdl == SpotdlSettings()
    assert settings.spotdl.format == "mp3"
    assert settings.spotdl.bitrate == "128k"
    assert settings.spotdl.cookie_file == ""
    assert settings.spotdl.output_template == DEFAULT_OUTPUT_TEMPLATE
    assert settings.history_timezone == "Asia/Ho_Chi_Minh"
    assert settings.history_hour == 22
    assert settings.data_dir == Path(env["KEO_DATA_DIR"])


def test_example_file_matches_the_defaults(env):
    env["KEO_CONFIG"] = str(REPO / "keo.example.toml")
    settings = load_settings(env)
    assert settings.spotdl == SpotdlSettings()
    assert (settings.history_timezone, settings.history_hour) == ("Asia/Ho_Chi_Minh", 22)


def test_premium_settings_load(env, tmp_path):
    cookies = tmp_path / "cookies.txt"
    cookies.write_text("# Netscape HTTP Cookie File\n", encoding="utf-8")
    write_config(env, f'cookie_file = {json.dumps(str(cookies))}\nformat = "opus"\nbitrate = "disable"\n')
    spotdl = load_settings(env).spotdl
    assert (spotdl.cookie_file, spotdl.format, spotdl.bitrate) == (str(cookies), "opus", "disable")


@pytest.mark.parametrize("name", ["KEO_MUSIC_DIR"])
def test_missing_required_variable_is_named(env, name):
    del env[name]
    with pytest.raises(ConfigError, match=name):
        load_settings(env)


def test_missing_token_defaults_to_empty(env):
    del env["KEO_TOKEN"]
    assert load_settings(env).token == ""


def test_music_dir_must_exist(env, tmp_path):
    env["KEO_MUSIC_DIR"] = str(tmp_path / "nope")
    with pytest.raises(ConfigError, match="KEO_MUSIC_DIR"):
        load_settings(env)


def test_ytm_auth_file_must_exist(env, tmp_path):
    env["KEO_YTM_AUTH"] = str(tmp_path / "missing.json")
    assert load_settings(env).ytm_auth is None
    bad = tmp_path / "bad.json"
    bad.write_text("{", encoding="utf-8")
    env["KEO_YTM_AUTH"] = str(bad)
    with pytest.raises(ConfigError, match="KEO_YTM_AUTH"):
        load_settings(env)


def test_data_dir_browser_json_takes_precedence_over_ytm_auth(env, tmp_path):
    data_dir = Path(env["KEO_DATA_DIR"])
    data_dir.mkdir(parents=True, exist_ok=True)
    saved = data_dir / "browser.json"
    saved.write_text(json.dumps({"cookie": "SID=saved"}), encoding="utf-8")
    assert load_settings(env).ytm_auth == saved


def test_oauth_file_needs_client_credentials(env):
    Path(env["KEO_YTM_AUTH"]).write_text(
        json.dumps({"access_token": "a", "refresh_token": "r"}), encoding="utf-8"
    )
    with pytest.raises(ConfigError, match="KEO_YTM_CLIENT_ID"):
        load_settings(env)
    env["KEO_YTM_CLIENT_ID"] = "client"
    env["KEO_YTM_CLIENT_SECRET"] = "shh"
    settings = load_settings(env)
    assert (settings.ytm_client_id, settings.ytm_client_secret) == ("client", "shh")


def test_tz_overrides_the_file_and_rejects_an_unknown_zone(env):
    write_config(env, 'history_timezone = "Europe/Paris"\n')
    env["TZ"] = "Asia/Tokyo"
    assert load_settings(env).history_timezone == "Asia/Tokyo"
    env["TZ"] = "Mars/Base"
    with pytest.raises(ConfigError, match="TZ"):
        load_settings(env)


def test_file_timezone_is_ignored(env):
    write_config(env, 'history_timezone = "Mars/Base"\n')
    assert load_settings(env).history_timezone == "Asia/Ho_Chi_Minh"


@pytest.mark.parametrize(
    ("text", "setting"),
    [
        ('cookie_file = "/missing/cookies.txt"\n', "cookie_file"),
        ('formatt = "mp3"\n', "formatt"),
        ('format = "aac"\n', "format"),
        ('bitrate = "999k"\n', "bitrate"),
        ("history_hour = 24\n", "history_hour"),
        ('sponsor_block = "yes"\n', "sponsor_block"),
    ],
)
def test_bad_setting_is_named(env, text, setting):
    write_config(env, text)
    with pytest.raises(ConfigError, match=setting):
        load_settings(env)


def test_generate_lrc_loads_without_lyrics_setting_and_legacy_spotdl_keys_are_ignored(env):
    write_config(
        env,
        'generate_lrc = true\naudio = ["youtube-music"]\nlyrics = ["genius"]\n'
        'album_type = "single"\nid3_separator = "/"\nclient_id = "x"\npreload = false\n',
    )
    settings = load_settings(env)
    assert settings.spotdl.generate_lrc is True


def test_invalid_toml_is_rejected(env):
    write_config(env, "format = \n")
    with pytest.raises(ConfigError, match="keo.toml is invalid"):
        load_settings(env)


def test_recycle_days_default_and_validation(env):
    assert load_settings(env).recycle_days == 7
    write_config(env, "recycle_days = 14\n")
    assert load_settings(env).recycle_days == 14
    write_config(env, "recycle_days = -1\n")
    with pytest.raises(ConfigError, match="recycle_days"):
        load_settings(env)


def test_save_integrations_persists_notify_and_media_refresh_urls(env):
    from pathlib import Path
    from keo.config import save_integrations

    cfg = Path(env["KEO_CONFIG"])
    notify, refresh = save_integrations(
        cfg,
        "https://ntfy.sh/my-keo",
        "http://navidrome:4533/rest/startScan",
    )
    assert notify == "https://ntfy.sh/my-keo"
    assert refresh == "http://navidrome:4533/rest/startScan"
    loaded = load_settings(env)
    assert loaded.notify_url == "https://ntfy.sh/my-keo"
    assert loaded.media_refresh_url == "http://navidrome:4533/rest/startScan"

    with pytest.raises(ConfigError, match="http"):
        save_integrations(cfg, "ftp://bad", "")


def test_concurrent_config_writes_preserve_all_updates(env, tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from pathlib import Path
    from keo.config import save_choice, save_integrations, save_recycle_days

    cookies = tmp_path / "cookies.txt"
    cookies.write_text("# Netscape HTTP Cookie File\n", encoding="utf-8")
    base = SpotdlSettings(cookie_file=str(cookies))
    cfg = Path(env["KEO_CONFIG"])
    cfg.write_text(f'cookie_file = {json.dumps(str(cookies))}\nformat = "mp3"\nrecycle_days = 7\n', encoding="utf-8")

    def worker(idx: int) -> None:
        if idx % 3 == 0:
            save_choice(cfg, base, "format", "opus")
        elif idx % 3 == 1:
            save_recycle_days(cfg, "14")
        else:
            save_integrations(cfg, "https://ntfy.sh/keo", "http://navidrome:4533/rest/startScan")

    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(worker, range(18)))

    loaded = load_settings(env)
    assert loaded.spotdl.format == "opus"
    assert loaded.recycle_days == 14
    assert loaded.notify_url == "https://ntfy.sh/keo"
    assert loaded.media_refresh_url == "http://navidrome:4533/rest/startScan"


def test_charts_country_validation_and_persistence(env, tmp_path):
    from keo.config import save_charts_country

    cfg = Path(env["KEO_CONFIG"])
    assert save_charts_country(cfg, "jp") == "JP"
    assert load_settings(env).charts_country == "JP"

    cfg.write_text('charts_country = "INVALID"\n', encoding="utf-8")
    with pytest.raises(ConfigError, match="charts_country"):
        load_settings(env)


def test_output_template_validation_and_persistence(env):
    from keo.config import save_output_template

    cfg = Path(env["KEO_CONFIG"])
    updated = save_output_template(cfg, SpotdlSettings(), " {artists} - {title}.{output-ext} ")
    assert updated.output_template == "{artists} - {title}.{output-ext}"
    assert load_settings(env).spotdl.output_template == "{artists} - {title}.{output-ext}"

    for bad in ("", "   ", "/abs/{title}.{output-ext}", "../{title}.{output-ext}", "{artist}/{album}.{output-ext}"):
        with pytest.raises(ConfigError, match="output_template"):
            save_output_template(cfg, updated, bad)


def test_atomic_write_bytes_falls_back_in_place_for_single_file_bind_mounts(tmp_path, monkeypatch):
    import errno
    import os
    import tempfile
    from keo.config import atomic_write_bytes

    target = tmp_path / "keo.toml"
    target.write_bytes(b"old\n")

    def deny_tmp(*args, **kwargs):
        raise PermissionError(errno.EACCES, "Permission denied", str(tmp_path / ".keo.toml.x.tmp"))

    with monkeypatch.context() as m:
        m.setattr(tempfile, "NamedTemporaryFile", deny_tmp)
        atomic_write_bytes(target, b"after-eacces\n", mode=0o600)
    assert target.read_bytes() == b"after-eacces\n"

    def busy_replace(src, dst):
        raise OSError(errno.EBUSY, "Device or resource busy", str(src), None, str(dst))

    with monkeypatch.context() as m:
        m.setattr(os, "replace", busy_replace)
        atomic_write_bytes(target, b"after-ebusy\n", mode=0o600)
    assert target.read_bytes() == b"after-ebusy\n"
    assert [p.name for p in tmp_path.iterdir()] == ["keo.toml"]


def test_pyproject_declares_yt_dlp_default_extra_for_ejs():
    import tomllib

    data = tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))
    deps = data["project"]["dependencies"]
    assert any(dep.startswith("yt-dlp[default]") for dep in deps), (
        "pyproject.toml must declare yt-dlp[default] so yt-dlp-ejs is installed for Deno JS challenge solving"
    )


