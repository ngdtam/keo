"""Scan the music folder to sync SQLite songs and cached audio metadata."""

from __future__ import annotations

import logging
import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from keo.audio_info import AudioView, cover_bytes, cover_from_audio, load as load_audio_info
from keo.library import Library, Song, inside_music, list_audio
from keo.youtube_dl import format_output_template

log = logging.getLogger(__name__)
TAG_SCHEMA_VERSION = 2


@dataclass(frozen=True)
class ScanResult:
    added: int
    updated: int
    missing: int


@dataclass(frozen=True)
class EasyTags:
    artist: str = ""
    title: str = ""
    album: str | None = None
    album_artist: str | None = None
    track_number: int | None = None
    disc_number: int | None = None
    year: str | None = None
    genre: str | None = None


def _parse_int_pair(raw: object) -> int | None:
    if raw is None:
        return None
    text = str(raw).strip().split("/", 1)[0].strip()
    if not text:
        return None
    try:
        val = int(text)
    except ValueError:
        return None
    return val if val > 0 else None


def _first_tag(tags, *keys: str) -> str:
    for key in keys:
        vals = tags.get(key) or []
        if vals:
            text = str(vals[0]).strip()
            if text:
                return text
    return ""


def _read_easy_tags(path: Path) -> EasyTags:
    """Read normalized embedded text tags in a single mutagen pass."""
    try:
        from mutagen import File
    except ImportError:
        return EasyTags()
    try:
        audio = File(path, easy=True)
        tags = getattr(audio, "tags", None)
        if audio and tags:
            artists = tags.get("artist") or []
            artist = ", ".join(a for a in (str(x).strip() for x in artists) if a)
            title = _first_tag(tags, "title")
            album = _first_tag(tags, "album") or None
            album_artist = _first_tag(tags, "albumartist", "album artist") or None
            track_number = _parse_int_pair(_first_tag(tags, "tracknumber"))
            disc_number = _parse_int_pair(_first_tag(tags, "discnumber"))
            raw_date = _first_tag(tags, "date", "year")
            year = raw_date[:4] if len(raw_date) >= 4 and raw_date[:4].isdigit() else None
            genre = _first_tag(tags, "genre") or None
            return EasyTags(
                artist=artist,
                title=title,
                album=album,
                album_artist=album_artist,
                track_number=track_number,
                disc_number=disc_number,
                year=year,
                genre=genre,
            )
    except Exception:
        pass
    return EasyTags()


def _read_embedded_tags(path: Path) -> tuple[str, str]:
    """Read (artist, title) from embedded audio tags, returning empty strings if absent."""
    tags = _read_easy_tags(path)
    return tags.artist, tags.title


def read_album_tag(path: Path) -> str | None:
    """Read the embedded album tag from an audio file, if present."""
    return _read_easy_tags(path).album


_SPOTIFY_URL_RE = re.compile(r"open\.spotify\.com/track/([A-Za-z0-9]+)")


def _spotify_id_from_audio(audio) -> str | None:
    tags = getattr(audio, "tags", None)
    if not tags:
        return None
    for key in ("WOAS", "woas", "purl", "url", "website"):
        val = tags.get(key)
        if val is None:
            continue
        text = str(getattr(val, "url", val))
        match = _SPOTIFY_URL_RE.search(text)
        if match:
            return match.group(1)
    return None


def _read_raw_meta(path: Path, *, need_cover: bool) -> tuple[str | None, bool | None]:
    """Read Spotify ID (and optionally embedded cover presence) in one mutagen.File() open."""
    try:
        from mutagen import File
    except ImportError:
        return None, (False if need_cover else None)
    try:
        audio = File(path)
    except Exception:
        return None, (False if need_cover else None)
    sp_id = _spotify_id_from_audio(audio)
    has_cov = (cover_from_audio(audio) is not None) if need_cover else None
    return sp_id, has_cov


def read_spotify_id_tag(path: Path) -> str | None:
    """Recover a Spotify track ID from embedded WOAS / URL tags if present."""
    sp_id, _ = _read_raw_meta(path, need_cover=False)
    return sp_id


def _fallback_artist_title(path: Path, easy: EasyTags) -> tuple[str, str]:
    if easy.title:
        return easy.artist, easy.title
    stem = path.stem
    if " - " in stem:
        artist, title = stem.split(" - ", 1)
        return artist.strip(), title.strip()
    return "", stem.strip()


def read_tags(path: Path) -> tuple[str, str]:
    """Read (artist, title) from audio tags, falling back to 'Artist - Title' filename."""
    return _fallback_artist_title(path, _read_easy_tags(path))


def _has_cover(path: Path) -> bool:
    return cover_bytes(path) is not None


def _sync_spotify_tags(library: Library, song: object, path: Path, easy: EasyTags | None = None) -> None:
    if not getattr(song, "spotify_id", None) or getattr(song, "deezer_album_id", None):
        return
    if easy is None:
        easy = _read_easy_tags(path)
    if easy.artist or easy.title:
        library.sync_song_metadata(
            song.id,
            artist=easy.artist or None,
            title=easy.title or None,
        )


def _cache_song(
    library: Library,
    song_id: int,
    path: Path,
    stat_result,
    audio_loader: Callable[[Path], AudioView | None],
    cover_checker: Callable[[Path], bool],
    *,
    easy: EasyTags | None = None,
    has_cover: bool | None = None,
) -> None:
    if easy is None:
        easy = _read_easy_tags(path)
    view = audio_loader(path)
    resolved_cover = has_cover if has_cover is not None else bool(cover_checker(path))
    library.set_audio_cache(
        song_id,
        audio_path=str(path),
        mtime=stat_result.st_mtime,
        size=stat_result.st_size,
        card=view.card if view else None,
        details=view.rows if view else (),
        has_cover=resolved_cover,
        album=easy.album,
        album_artist=easy.album_artist,
        track_number=easy.track_number,
        disc_number=easy.disc_number,
        year=easy.year,
        genre=easy.genre,
        tag_schema_version=TAG_SCHEMA_VERSION,
    )


def scan_file(
    path: Path,
    library: Library,
    *,
    stat_result=None,
    existing_ids: set[int] | None = None,
    by_path: dict[str, Song] | None = None,
    audio_loader: Callable[[Path], AudioView | None] = load_audio_info,
    cover_checker: Callable[[Path], bool] = _has_cover,
) -> tuple[bool, bool]:
    """Index or refresh one audio file in ``library``. Returns ``(added, updated)``."""
    try:
        st = stat_result if stat_result is not None else path.stat()
    except OSError:
        return (False, False)

    path_str = str(path)
    if by_path is None or existing_ids is None:
        all_songs = library.list_songs()
        if by_path is None:
            by_path = {s.audio_path: s for s in all_songs if s.audio_path}
        if existing_ids is None:
            existing_ids = {s.id for s in all_songs}

    current = by_path.get(path_str)
    if current is not None and current.audio_mtime == st.st_mtime and current.has_cover is not None:
        needs_tags = current.tag_schema_version < TAG_SCHEMA_VERSION or current.album is None
        if needs_tags:
            easy = _read_easy_tags(path)
            library.set_song_scan_tags(
                current.id,
                album=easy.album,
                album_artist=easy.album_artist,
                track_number=easy.track_number,
                disc_number=easy.disc_number,
                year=easy.year,
                genre=easy.genre,
                tag_schema_version=TAG_SCHEMA_VERSION,
            )
            _sync_spotify_tags(library, current, path, easy=easy)
        return (False, False)

    easy = _read_easy_tags(path)
    artist, title = _fallback_artist_title(path, easy)
    song = library.upsert_scanned_song(artist, title, path_str, album=easy.album or "")
    raw_cover: bool | None = None
    if cover_checker is _has_cover:
        _, raw_cover = _read_raw_meta(path, need_cover=True)
    is_new = song.id not in existing_ids
    existing_ids.add(song.id)
    _cache_song(
        library, song.id, path, st, audio_loader, cover_checker,
        easy=easy, has_cover=raw_cover,
    )
    _sync_spotify_tags(library, song, path, easy=easy)
    return (is_new, not is_new)


def scan(
    music_dir: Path,
    library: Library,
    *,
    audio_loader: Callable[[Path], AudioView | None] = load_audio_info,
    cover_checker: Callable[[Path], bool] = _has_cover,
) -> ScanResult:
    if not music_dir.is_dir():
        return ScanResult(0, 0, 0)

    files: dict[str, tuple[Path, object]] = {}
    for path in list_audio(music_dir):
        try:
            files[str(path)] = (path, path.stat())
        except OSError:
            continue

    tracked_count = library.count_tracked_audio()
    if not files and tracked_count >= 5:
        log.warning(
            "Music folder %s has no audio files while library tracks %d files; skipping scan to avoid wiping paths on an unmounted share",
            music_dir,
            tracked_count,
        )
        return ScanResult(added=0, updated=0, missing=0)

    missing = library.clear_missing_audio(set(files))
    songs = library.list_songs()
    by_path = {s.audio_path: s for s in songs if s.audio_path}
    existing_ids = {s.id for s in songs}

    added = 0
    updated = 0
    for path, st in files.values():
        was_added, was_updated = scan_file(
            path,
            library,
            stat_result=st,
            existing_ids=existing_ids,
            by_path=by_path,
            audio_loader=audio_loader,
            cover_checker=cover_checker,
        )
        if was_added:
            added += 1
        elif was_updated:
            updated += 1
    return ScanResult(added=added, updated=updated, missing=missing)


def refresh_song_cache(
    library: Library,
    kind: str,
    identifier: str,
    path: Path,
    *,
    audio_loader: Callable[[Path], AudioView | None] = load_audio_info,
    cover_checker: Callable[[Path], bool] = _has_cover,
) -> None:
    song = library.get_song_by_identifier(kind, identifier)
    if song is None:
        return
    try:
        st = path.stat()
    except OSError:
        return
    easy = _read_easy_tags(path)
    _cache_song(library, song.id, path, st, audio_loader, cover_checker, easy=easy)
    _sync_spotify_tags(library, song, path, easy=easy)


def plan_organize(
    music_dir: Path,
    library: Library,
    output_template: str,
    *,
    max_length: int = 0,
) -> list[tuple[object, Path, Path]]:
    """Return planned (song, src, target) renames without touching disk."""
    if not music_dir.is_dir():
        return []
    planned: list[tuple[object, Path, Path]] = []
    for song in library.list_songs():
        if not song.audio_path or not song.artist or not song.title:
            continue
        src = Path(song.audio_path)
        if not src.is_file() or not inside_music(music_dir, src):
            continue
        easy = _read_easy_tags(src)
        rel = format_output_template(
            output_template,
            easy.artist or song.artist,
            easy.title or song.title,
            album=easy.album or song.album or "",
            album_artist=easy.album_artist or song.album_artist or "",
            track_number=easy.track_number or song.track_number,
            disc_number=easy.disc_number or song.disc_number,
            max_length=max_length,
        ).removesuffix(".%(ext)s")
        target = music_dir / f"{rel}{src.suffix}"
        if target == src or not inside_music(music_dir, target) or target.exists():
            continue
        planned.append((song, src, target))
    return planned


def organize_library(
    music_dir: Path,
    library: Library,
    output_template: str,
    *,
    max_length: int = 0,
) -> int:
    """Rename and move library audio files (plus .lrc sidecars) to match output_template."""
    moved = 0
    for song, src, target in plan_organize(
        music_dir, library, output_template, max_length=max_length
    ):
        if target.exists():
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        src.replace(target)
        lrc = src.with_suffix(".lrc")
        lrc_target = target.with_suffix(".lrc")
        if lrc.is_file() and not lrc_target.exists():
            lrc.replace(lrc_target)
        library.set_song_audio_path(song.id, str(target))
        parent = src.parent
        while parent != music_dir and parent.is_dir():
            try:
                parent.rmdir()
            except OSError:
                break
            parent = parent.parent
        moved += 1
    return moved

