"""Load Kéo settings from the environment and keo.toml.

This module reads files and nothing else. Startup calls load_settings once and
exits on ConfigError, so every message names the setting to fix.
"""

from __future__ import annotations

import errno
import json
import os
import re
import tempfile
import threading
import tomllib
from collections.abc import Mapping
from dataclasses import dataclass, fields, replace
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

FORMATS = ("mp3", "m4a", "opus", "ogg", "flac", "wav")
BITRATES = (
    "auto", "disable", "8k", "16k", "24k", "32k", "40k", "48k", "64k", "80k", "96k",
    "112k", "128k", "160k", "192k", "224k", "256k", "320k",
    *(str(level) for level in range(10)),
)
RESTRICT = ("", "strict", "ascii", "none")

_LEGACY_SPOTDL_KEYS = frozenset({
    "audio",
    "lyrics",
    "genius_access_token",
    "id3_separator",
    "search_query",
    "album_type",
    "only_verified_results",
    "dont_filter_results",
    "skip_explicit",
    "preload",
    "client_id",
    "client_secret",
})

DEFAULT_TIMEZONE = "Asia/Ho_Chi_Minh"
DEFAULT_MODE = "all"
MODES = ("all", "manager", "player")
DEFAULT_HOUR = 22
DEFAULT_RECYCLE_DAYS = 7
DEFAULT_MAX_FALLBACK_DURATION = 600
DEFAULT_PLAYLIST_SYNC_LIMIT = 200
DEFAULT_CHARTS_COUNTRY = "VN"
DEFAULT_OUTPUT_TEMPLATE = "{album-artist}/{album}/{track-number} - {title}.{output-ext}"
RECYCLE_DAYS = ("0", "3", "7", "14", "30", "90")
CHARTS_COUNTRIES = ("VN", "US", "GB", "JP", "KR", "ZZ")
CHARTS_COUNTRY_LABELS: dict[str, str] = {
    "VN": "Vietnam",
    "US": "United States",
    "GB": "United Kingdom",
    "JP": "Japan",
    "KR": "South Korea",
    "ZZ": "Global",
}


def charts_country_label(code: str) -> str:
    normalized = code.strip().upper()
    return CHARTS_COUNTRY_LABELS.get(normalized, normalized)


class ConfigError(Exception):
    """Kéo cannot start with these settings."""


@dataclass(frozen=True)
class SpotdlSettings:
    format: str = "mp3"
    bitrate: str = "128k"
    sponsor_block: bool = False
    ffmpeg_args: str = ""
    cookie_file: str = ""
    generate_lrc: bool = False
    skip_album_art: bool = False
    output_template: str = DEFAULT_OUTPUT_TEMPLATE
    restrict: str = ""
    max_filename_length: int = 0
    proxy: str = ""
    yt_dlp_args: str = ""
    max_retries: int = 3
    replay_gain: bool = False


DownloadSettings = SpotdlSettings


class DownloadConfig:
    """Thread-safe holder for live download settings updated from /settings."""

    def __init__(self, settings: SpotdlSettings) -> None:
        self._lock = threading.Lock()
        self._settings = settings

    @property
    def settings(self) -> SpotdlSettings:
        with self._lock:
            return self._settings

    def use(self, settings: SpotdlSettings) -> None:
        with self._lock:
            self._settings = settings


@dataclass(frozen=True)
class Settings:
    token: str
    music_dir: Path
    data_dir: Path
    ytm_auth: Path | None
    ytm_client_id: str
    ytm_client_secret: str
    spotdl: SpotdlSettings
    history_timezone: str
    history_hour: int
    config_path: Path
    recycle_days: int = DEFAULT_RECYCLE_DAYS
    notify_url: str = ""
    media_refresh_url: str = ""
    max_fallback_duration: int = DEFAULT_MAX_FALLBACK_DURATION
    playlist_sync_limit: int = DEFAULT_PLAYLIST_SYNC_LIMIT
    disable_query_apikey: bool = False
    charts_country: str = DEFAULT_CHARTS_COUNTRY
    mode: str = DEFAULT_MODE
    player_cache_dir: Path | None = None
    player_db_path: Path | None = None


_DEFAULT_SPOTDL = SpotdlSettings()
_SPOTDL_NAMES = tuple(field.name for field in fields(SpotdlSettings))
_ALLOWED = {
    *_SPOTDL_NAMES,
    "history_timezone",
    "history_hour",
    "recycle_days",
    "notify_url",
    "media_refresh_url",
    "max_fallback_duration",
    "playlist_sync_limit",
    "disable_query_apikey",
    "charts_country",
}


def load_settings(env: Mapping[str, str]) -> Settings:
    mode = (env.get("KEO_MODE") or "").strip().lower() or DEFAULT_MODE
    if mode not in MODES:
        shown = ", ".join(repr(m) for m in MODES)
        raise ConfigError(f"KEO_MODE must be one of {shown} (got {mode!r})")
    token = env.get("KEO_TOKEN", "").strip()
    music_dir = Path(_require(env, "KEO_MUSIC_DIR"))
    if not music_dir.is_dir():
        raise ConfigError(f"KEO_MUSIC_DIR is not a folder: {music_dir}")
    data_dir = Path(env.get("KEO_DATA_DIR", "/data"))
    player_cache_raw = env.get("KEO_PLAYER_CACHE_DIR", "").strip()
    player_cache_dir = Path(player_cache_raw) if player_cache_raw else data_dir / "player_covers"
    player_db_raw = env.get("KEO_PLAYER_DB", "").strip()
    player_db_path = Path(player_db_raw) if player_db_raw else data_dir / "player.db"
    saved_auth = data_dir / "browser.json"
    ytm_auth_raw = env.get("KEO_YTM_AUTH", "").strip()
    if mode == "player":
        ytm_auth: Path | None = None
        client_id = ""
        client_secret = ""
    else:
        if saved_auth.is_file():
            ytm_auth = saved_auth
        elif ytm_auth_raw and Path(ytm_auth_raw).is_file():
            ytm_auth = Path(ytm_auth_raw)
        else:
            ytm_auth = None
        client_id = env.get("KEO_YTM_CLIENT_ID", "").strip()
        client_secret = env.get("KEO_YTM_CLIENT_SECRET", "").strip()
        if ytm_auth is not None and _is_oauth(ytm_auth) and not (client_id and client_secret):
            raise ConfigError(
                "KEO_YTM_AUTH is an OAuth file, so KEO_YTM_CLIENT_ID and "
                "KEO_YTM_CLIENT_SECRET are required"
            )
    config_path = Path(env.get("KEO_CONFIG", "/config/keo.toml"))
    (
        spotdl,
        hour,
        recycle_days,
        notify_url,
        media_refresh_url,
        max_fallback_duration,
        playlist_sync_limit,
        disable_query_apikey,
        charts_country,
    ) = _load_file(config_path)
    return Settings(
        token=token,
        music_dir=music_dir,
        data_dir=data_dir,
        ytm_auth=ytm_auth,
        ytm_client_id=client_id,
        ytm_client_secret=client_secret,
        spotdl=spotdl,
        history_timezone=_zone(env.get("TZ", "")),
        history_hour=hour,
        config_path=config_path,
        recycle_days=recycle_days,
        notify_url=notify_url,
        media_refresh_url=media_refresh_url,
        max_fallback_duration=max_fallback_duration,
        playlist_sync_limit=playlist_sync_limit,
        disable_query_apikey=disable_query_apikey,
        charts_country=charts_country,
        mode=mode,
        player_cache_dir=player_cache_dir,
        player_db_path=player_db_path,
    )


def _require(env: Mapping[str, str], name: str) -> str:
    value = env.get(name, "").strip()
    if not value:
        raise ConfigError(f"{name} is not set")
    return value


def _is_oauth(path: Path) -> bool:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ConfigError(f"KEO_YTM_AUTH is not valid JSON: {exc}") from exc
    return isinstance(data, dict) and "refresh_token" in data


def _zone(value: str) -> str:
    name = value.strip() or DEFAULT_TIMEZONE
    try:
        ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ConfigError(f"TZ is not a known time zone: {name}") from exc
    return name


def _load_file(path: Path) -> tuple[SpotdlSettings, int, int, str, str, int, int, bool, str]:
    data: dict[str, Any] = {}
    if path.is_file():
        try:
            data = tomllib.loads(path.read_text(encoding="utf-8"))
        except tomllib.TOMLDecodeError as exc:
            raise ConfigError(f"keo.toml is invalid: {exc}") from exc
    unknown = sorted(set(data) - _ALLOWED - _LEGACY_SPOTDL_KEYS)
    if unknown:
        raise ConfigError(f"keo.toml has an unknown setting: {unknown[0]}")

    spotdl = replace(
        _DEFAULT_SPOTDL,
        **{
            name: _coerce(name, data[name], getattr(_DEFAULT_SPOTDL, name))
            for name in _SPOTDL_NAMES
            if name in data
        },
    )
    _check_spotdl(spotdl)

    hour = _coerce("history_hour", data.get("history_hour", DEFAULT_HOUR), DEFAULT_HOUR)
    if not 0 <= hour <= 23:
        raise ConfigError("keo.toml: history_hour must be between 0 and 23")
    recycle_days = _coerce("recycle_days", data.get("recycle_days", DEFAULT_RECYCLE_DAYS), DEFAULT_RECYCLE_DAYS)
    if recycle_days < 0:
        raise ConfigError("keo.toml: recycle_days must be 0 or greater")
    notify_url = _coerce("notify_url", data.get("notify_url", ""), "").strip()
    media_refresh_url = _coerce("media_refresh_url", data.get("media_refresh_url", ""), "").strip()
    max_fallback_duration = _coerce(
        "max_fallback_duration",
        data.get("max_fallback_duration", DEFAULT_MAX_FALLBACK_DURATION),
        DEFAULT_MAX_FALLBACK_DURATION,
    )
    if max_fallback_duration < 0:
        raise ConfigError("keo.toml: max_fallback_duration must be 0 or greater")
    playlist_sync_limit = _coerce(
        "playlist_sync_limit",
        data.get("playlist_sync_limit", DEFAULT_PLAYLIST_SYNC_LIMIT),
        DEFAULT_PLAYLIST_SYNC_LIMIT,
    )
    if playlist_sync_limit < 0:
        raise ConfigError("keo.toml: playlist_sync_limit must be 0 or greater")
    disable_query_apikey = _coerce(
        "disable_query_apikey",
        data.get("disable_query_apikey", False),
        False,
    )
    charts_country = _validate_charts_country(
        _coerce("charts_country", data.get("charts_country", DEFAULT_CHARTS_COUNTRY), DEFAULT_CHARTS_COUNTRY)
    )
    return (
        spotdl,
        hour,
        recycle_days,
        notify_url,
        media_refresh_url,
        max_fallback_duration,
        playlist_sync_limit,
        disable_query_apikey,
        charts_country,
    )


def _validate_charts_country(raw: str) -> str:
    code = raw.strip().upper()
    if not re.fullmatch(r"[A-Z]{2}", code):
        raise ConfigError("keo.toml: charts_country must be a 2-letter ISO code (e.g. VN, US, ZZ)")
    return code


def _validate_output_template(raw: str) -> str:
    value = raw.strip()
    if not value:
        raise ConfigError("keo.toml: output_template must not be empty")
    if any(ch in value for ch in ("\x00", "\n", "\r")):
        raise ConfigError("keo.toml: output_template contains invalid control characters")
    if value.startswith(("/", "\\")):
        raise ConfigError("keo.toml: output_template must be a relative path")
    if any(part.strip() == ".." for part in value.replace("\\", "/").split("/")):
        raise ConfigError("keo.toml: output_template must not contain '..'")
    if "{title}" not in value:
        raise ConfigError("keo.toml: output_template must include {title}")
    return value


def _coerce(name: str, value: Any, default: Any) -> Any:
    if isinstance(default, bool):
        if not isinstance(value, bool):
            raise ConfigError(f"keo.toml: {name} must be true or false")
        return value
    if isinstance(default, int):
        if isinstance(value, bool) or not isinstance(value, int):
            raise ConfigError(f"keo.toml: {name} must be a whole number")
        return value
    if isinstance(default, tuple):
        if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
            raise ConfigError(f"keo.toml: {name} must be a list of strings")
        return tuple(value)
    if not isinstance(value, str):
        raise ConfigError(f"keo.toml: {name} must be a string")
    return value


def _check_spotdl(settings: SpotdlSettings) -> None:
    _one_of("format", settings.format, FORMATS)
    _one_of("bitrate", settings.bitrate, BITRATES)
    _one_of("restrict", settings.restrict, RESTRICT)
    if settings.cookie_file and not Path(settings.cookie_file).is_file():
        raise ConfigError(f"keo.toml: cookie_file not found: {settings.cookie_file}")
    if settings.max_retries < 0:
        raise ConfigError("keo.toml: max_retries must be 0 or more")
    if settings.max_filename_length < 0:
        raise ConfigError("keo.toml: max_filename_length must be 0 or more")
    _validate_output_template(settings.output_template)


def _one_of(name: str, value: str, choices: tuple[str, ...]) -> None:
    if value not in choices:
        shown = ", ".join(repr(choice) for choice in choices)
        raise ConfigError(f"keo.toml: {name} must be one of {shown}")


_BROWSER_FIELDS = ("cookie", "x-goog-authuser", "authorization")
_OAUTH_FIELDS = ("access_token", "refresh_token", "token_type")
_ENUMS = {
    "format": FORMATS,
    "bitrate": BITRATES,
    "restrict": RESTRICT,
}
_FLAGS = (
    "sponsor_block",
    "generate_lrc",
    "skip_album_art",
    "replay_gain",
)
_PREMIUM = {"format": frozenset({"m4a", "opus"}), "bitrate": frozenset({"disable"})}
BUTTONS = tuple(_ENUMS) + _FLAGS


def auth_gaps(path: Path, client_id: str = "", client_secret: str = "") -> tuple[str, ...]:
    """Names of the auth fields that are missing. No network call."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ConfigError(f"KEO_YTM_AUTH could not be read: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError("KEO_YTM_AUTH must be a JSON object")
    if "refresh_token" in data:
        gaps = _blank(data, _OAUTH_FIELDS)
        if not client_id.strip():
            gaps.append("KEO_YTM_CLIENT_ID")
        if not client_secret.strip():
            gaps.append("KEO_YTM_CLIENT_SECRET")
        return tuple(gaps)
    headers = {str(key).lower(): value for key, value in data.items()}
    return tuple(_blank(headers, _BROWSER_FIELDS))


def cookie_ready(settings: SpotdlSettings) -> bool:
    return bool(settings.cookie_file) and Path(settings.cookie_file).is_file()


def is_premium(name: str, value: str) -> bool:
    return name in _PREMIUM and value in _PREMIUM[name]


def apply_choice(settings: SpotdlSettings, name: str, value: str) -> SpotdlSettings:
    """Return settings with one button changed. Raise ConfigError and keep the old ones."""
    if name not in BUTTONS:
        raise ConfigError(f"keo.toml: {name} is not a Settings button")
    if is_premium(name, value) and not cookie_ready(settings):
        raise ConfigError(f"keo.toml: {name} {value} needs a cookie file that exists")
    if name in _ENUMS:
        _one_of(name, value, _ENUMS[name])
        return replace(settings, **{name: value})
    if value not in ("true", "false"):
        raise ConfigError(f"keo.toml: {name} must be true or false")
    return replace(settings, **{name: value == "true"})


_CONFIG_LOCK = threading.Lock()


def atomic_write_bytes(path: Path, data: bytes, *, mode: int | None = None) -> None:
    """Write bytes atomically via temp file + fsync + os.replace, with in-place fallback for bind mounts."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as tmp:
            tmp_path = Path(tmp.name)
            tmp.write(data)
            tmp.flush()
            os.fsync(tmp.fileno())
        if mode is not None and os.name != "nt":
            os.chmod(tmp_path, mode)
        os.replace(tmp_path, path)
        tmp_path = None
    except OSError as exc:
        if exc.errno not in (errno.EACCES, errno.EPERM, errno.EBUSY, errno.EXDEV) or not path.is_file():
            raise
        # Single-file Docker bind mounts disallow sibling temp creation or os.replace(EBUSY); overwrite in place.
        with open(path, "wb") as dst:
            dst.write(data)
            dst.flush()
            os.fsync(dst.fileno())
    finally:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)


def save_cookie_file(path: Path, settings: SpotdlSettings, cookie_path: Path) -> SpotdlSettings:
    updated = replace(settings, cookie_file=str(cookie_path))
    with _CONFIG_LOCK:
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        content = _replace_assignment(text, "cookie_file", _render("cookie_file", updated.cookie_file))
        atomic_write_bytes(path, content.encode("utf-8"), mode=0o600)
    return updated


def save_choice(path: Path, settings: SpotdlSettings, name: str, value: str) -> SpotdlSettings:
    updated = apply_choice(settings, name, value)
    with _CONFIG_LOCK:
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        content = _replace_assignment(text, name, _render(name, getattr(updated, name)))
        atomic_write_bytes(path, content.encode("utf-8"), mode=0o600)
    return updated


def save_recycle_days(path: Path, value: str) -> int:
    if value not in RECYCLE_DAYS:
        raise ConfigError(f"keo.toml: recycle_days must be one of {', '.join(RECYCLE_DAYS)}")
    days = int(value)
    with _CONFIG_LOCK:
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        content = _replace_assignment(text, "recycle_days", _render("recycle_days", days))
        atomic_write_bytes(path, content.encode("utf-8"), mode=0o600)
    return days


def save_charts_country(path: Path, value: str) -> str:
    code = _validate_charts_country(value)
    with _CONFIG_LOCK:
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        content = _replace_assignment(text, "charts_country", _render("charts_country", code))
        atomic_write_bytes(path, content.encode("utf-8"), mode=0o600)
    return code


def save_output_template(path: Path, settings: SpotdlSettings, value: str) -> SpotdlSettings:
    cleaned = _validate_output_template(value)
    updated = replace(settings, output_template=cleaned)
    with _CONFIG_LOCK:
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        content = _replace_assignment(text, "output_template", _render("output_template", cleaned))
        atomic_write_bytes(path, content.encode("utf-8"), mode=0o600)
    return updated


def save_integrations(path: Path, notify_url: str, media_refresh_url: str) -> tuple[str, str]:
    notify = notify_url.strip()
    refresh = media_refresh_url.strip()
    for name, val in (("notify_url", notify), ("media_refresh_url", refresh)):
        if val and not val.startswith(("http://", "https://")):
            raise ConfigError(f"keo.toml: {name} must start with http:// or https://")
    with _CONFIG_LOCK:
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        text = _replace_assignment(text, "notify_url", _render("notify_url", notify))
        text = _replace_assignment(text, "media_refresh_url", _render("media_refresh_url", refresh))
        atomic_write_bytes(path, text.encode("utf-8"), mode=0o600)
    return notify, refresh


def _blank(data: Mapping[str, Any], names: tuple[str, ...]) -> list[str]:
    return [
        name for name in names if not (isinstance(data.get(name), str) and data[name].strip())
    ]


def _render(name: str, value: Any) -> str:
    if isinstance(value, bool):
        return f"{name} = {'true' if value else 'false'}"
    if isinstance(value, tuple):
        items = ", ".join(json.dumps(item) for item in value)
        return f"{name} = [{items}]"
    return f"{name} = {json.dumps(value)}"


def _replace_assignment(text: str, name: str, rendered: str) -> str:
    # shortcut: a trailing comment on the edited line is dropped, upgrade when a line has one.
    pattern = re.compile(rf"^[ \t]*{re.escape(name)}[ \t]*=")
    lines = text.splitlines(keepends=True)
    for index, line in enumerate(lines):
        if pattern.match(line):
            newline = "\r\n" if line.endswith("\r\n") else "\n"
            lines[index] = rendered + newline
            return "".join(lines)
    if text and not text.endswith(("\n", "\r\n")):
        text += "\n"
    return text + rendered + "\n"
