"""Recycle bin operations under music/.recycle/."""

from __future__ import annotations

import os
import shutil
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from keo.library import AUDIO_EXT, Library, inside_music
from keo.scan import scan_file

RECYCLE_DIR = ".recycle"
_SCANNER_IGNORE_MARKERS: dict[str, str] = {
    ".ndignore": "",
    ".ignore": "",
    ".plexignore": "*\n",
}


def _ensure_ignore_markers(root: Path) -> None:
    """Keep Navidrome/Jellyfin/Plex from scanning trashed audio files."""
    for name, content in _SCANNER_IGNORE_MARKERS.items():
        marker = root / name
        if not marker.exists():
            try:
                marker.write_text(content, encoding="utf-8")
            except OSError:
                pass


@dataclass(frozen=True)
class RecycleItem:
    name: str
    size: int
    deleted_at: str


def recycle_root(music_dir: Path) -> Path:
    return music_dir / RECYCLE_DIR


def _safe_entry(music_dir: Path, filename: str) -> Path:
    if not filename or Path(filename).name != filename or filename in (".", ".."):
        raise ValueError("Invalid trash filename")
    root = recycle_root(music_dir).resolve()
    candidate = (root / filename).resolve()
    if root not in candidate.parents:
        raise ValueError("Path is outside the recycle bin")
    return candidate


def _unique_dest(directory: Path, name: str) -> Path:
    dest = directory / name
    if not dest.exists():
        return dest
    stem = dest.stem
    suffix = dest.suffix
    stamp = int(time.time())
    candidate = directory / f"{stem}.{stamp}{suffix}"
    counter = 1
    while candidate.exists():
        candidate = directory / f"{stem}.{stamp}_{counter}{suffix}"
        counter += 1
    return candidate


def move_to_recycle(
    music_dir: Path, audio_path: Path, *, library: Library | None = None
) -> Path:
    root = recycle_root(music_dir)
    root.mkdir(parents=True, exist_ok=True)
    _ensure_ignore_markers(root)
    try:
        rel_path = audio_path.resolve().relative_to(music_dir.resolve()).as_posix()
    except ValueError:
        rel_path = audio_path.name
    dest = _unique_dest(root, audio_path.name)
    shutil.move(str(audio_path), str(dest))
    os.utime(dest, None)
    lyrics = audio_path.with_suffix(".lrc")
    if lyrics.is_file():
        dest_lrc = dest.with_suffix(".lrc")
        shutil.move(str(lyrics), str(dest_lrc))
        os.utime(dest_lrc, None)
    if library is not None:
        try:
            size = dest.stat().st_size
        except OSError:
            size = 0
        deleted_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        library.record_recycle_entry(dest.name, rel_path, deleted_at, size)
    return dest


def list_recycle(music_dir: Path) -> list[RecycleItem]:
    root = recycle_root(music_dir)
    if not root.is_dir():
        return []
    entries: list[tuple[float, RecycleItem]] = []
    for path in root.iterdir():
        if not path.is_file() or path.suffix.lower() not in AUDIO_EXT:
            continue
        try:
            st = path.stat()
        except OSError:
            continue
        deleted_at = datetime.fromtimestamp(st.st_mtime, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
        entries.append((st.st_mtime, RecycleItem(name=path.name, size=st.st_size, deleted_at=deleted_at)))
    entries.sort(key=lambda item: item[0], reverse=True)
    return [item for _, item in entries]


def restore_from_recycle(music_dir: Path, filename: str, library: Library) -> Path:
    src = _safe_entry(music_dir, filename)
    if not src.is_file():
        raise FileNotFoundError(filename)
    orig_rel = library.pop_recycle_entry(filename)
    dest_dir = music_dir
    dest_name = src.name
    if orig_rel:
        candidate = music_dir / orig_rel
        if inside_music(music_dir, candidate):
            candidate.parent.mkdir(parents=True, exist_ok=True)
            dest_dir = candidate.parent
            dest_name = candidate.name
    dest = _unique_dest(dest_dir, dest_name)
    shutil.move(str(src), str(dest))
    lyrics = src.with_suffix(".lrc")
    if lyrics.is_file():
        shutil.move(str(lyrics), str(dest.with_suffix(".lrc")))
    scan_file(dest, library)
    return dest


def delete_from_recycle(
    music_dir: Path, filename: str, *, library: Library | None = None
) -> None:
    src = _safe_entry(music_dir, filename)
    if src.is_file():
        src.unlink()
    lyrics = src.with_suffix(".lrc")
    if lyrics.is_file():
        lyrics.unlink()
    if library is not None:
        library.delete_recycle_entries([filename])


def empty_recycle(music_dir: Path, *, library: Library | None = None) -> int:
    root = recycle_root(music_dir)
    if not root.is_dir():
        return 0
    removed = 0
    for path in list(root.iterdir()):
        if path.is_file() and path.name not in _SCANNER_IGNORE_MARKERS:
            if path.suffix.lower() in AUDIO_EXT:
                removed += 1
            path.unlink()
    if library is not None:
        library.delete_recycle_entries()
    return removed


def cleanup_recycle(
    music_dir: Path,
    days: int,
    *,
    now: float | None = None,
    library: Library | None = None,
) -> int:
    if days <= 0:
        return 0
    root = recycle_root(music_dir)
    if not root.is_dir():
        return 0
    cutoff = (time.time() if now is None else now) - days * 86400
    removed = 0
    removed_names: list[str] = []
    for path in list(root.iterdir()):
        if not path.is_file() or path.name in _SCANNER_IGNORE_MARKERS:
            continue
        try:
            if path.stat().st_mtime < cutoff:
                if path.suffix.lower() in AUDIO_EXT:
                    removed += 1
                    removed_names.append(path.name)
                path.unlink()
        except OSError:
            continue
    if library is not None and removed_names:
        library.delete_recycle_entries(removed_names)
    return removed

