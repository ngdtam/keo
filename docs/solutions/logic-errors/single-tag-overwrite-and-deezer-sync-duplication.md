---
title: Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows
date: 2026-12-05
category: logic-errors
module: Library & Deezer Sync
problem_type: logic_error
component: service_layer
symptoms:
  - Album detail slideover showed both an owned On disk track and a duplicate Bookmarked copy for tracks previously downloaded from YouTube
  - A single-tagged download overwrote the album title and track_number, renaming the album to the single's name and colliding on track 1
  - Old succeeded jobs under a YouTube video_id appeared as duplicate ghost rows alongside the mb:-keyed song in /api/library
root_cause: logic_error
resolution_type: code_fix
severity: high
tags: [library, deezer, sqlite, metadata, deduplication, collect-rows]
---

# Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows

## Problem / Symptom

1. Tracks in an album (e.g. SOOBIN's *BẬT NÓ LÊN*, `rg_id=847776962`) appeared duplicated in the album detail slideover — showing both the owned `On disk` YouTube track and a `Bookmarked` copy — while the album title itself flipped to the name of a single (`Heyyy`) with two tracks sharing track `#1`.
2. Tracks queued earlier under a YouTube `video_id` (`0gGIxsbeotw`, `v-ZHNYOI_eI`) and later downloaded/bookmarked under a different `video_id` (`mb:3630989572`, `MblE3EBwwno`) appeared twice in `/api/library`.

## Root Cause

Two separate gaps caused duplicates:

1. **Release-group metadata drift + Deezer sync miss:**
   - `Library.set_audio_cache()` used `COALESCE(?, album)` and `COALESCE(?, track_number)`, letting embedded tags from a single-version download (`album="Heyyy"`, `track_number=1`) overwrite existing release-group metadata on the `songs` row while leaving `album_key` untouched.
   - `_group_albums()` in `src/keo/web/routes_library.py` sorted tracks by `(disc_number, track_number, title)` and picked `ordered_rows[0].album`, so the mistagged track `#1` renamed the whole release group in the UI.
   - `Deezer.release_group_tracks()` preferred the caller-supplied `album_title`, and `sync_album_from_deezer()` passed the UI's drifted album name when `rg_id` was present.
   - `Library.add_to_library()` matched by `video_id`, `(artist_key, title_key, album_key)`, or `(title_key, album)`, never by `mb_release_group_id` + `title_key`.
2. **Orphan `jobs` rows in `_collect_rows()`:**
   - `_collect_rows()` in `src/keo/web/routes_library.py` only joined `jobs` to `songs` by `spotify_id` or `video_id`, then emitted every remaining job group as its own library row. Any old `succeeded` job whose `video_id` differed from the `songs` row's `video_id` (with `spotify_id IS NULL`) appeared as a ghost duplicate.

## Solution

- **`Library.set_audio_cache()` (`src/keo/library.py`)**: Preserve existing `album`, `track_number`, and `disc_number` (`COALESCE(album, ?)`) when `mb_release_group_id` is set, matching `set_song_scan_tags()`.
- **`Library.add_to_library()` (`src/keo/library.py`)**: Deduplicate by `(mb_release_group_id, title_key)` with artist-token subset overlap before inserting.
- **`Deezer.release_group_tracks()` (`src/keo/deezer.py`) & `sync_album_from_deezer()` (`src/keo/web/routes_library.py`)**: Prefer Deezer's canonical album title when syncing by `rg_id`.
- **`_group_albums()` (`src/keo/web/routes_library.py`)**: Pick the majority non-empty `album` across the release group rather than `ordered_rows[0].album`.
- **`_collect_rows()` (`src/keo/web/routes_library.py`)**: Also match jobs to `songs` by normalized `(artist_key, title_key)` so historical jobs under another `video_id` merge into the existing song instead of creating ghost rows.
- **Schema v17 migration (`src/keo/library.py`)**: Deletes duplicate bookmarked (`audio_path IS NULL`) rows that share `(mb_release_group_id, title_key)` with an owned row, restores drifted `album`/`album_key` to the release group's majority title, and syncs `songs_fts`.

## Prevention / Guardrail

- Regression tests in `tests/test_library.py` (`test_set_audio_cache_preserves_release_group_album_and_track`, `test_add_to_library_deduplicates_by_release_group_even_with_drifted_album`, `test_migrate_v16_to_v17_deduplicates_and_restores_album`), `tests/test_deezer.py` (`test_deezer_artist_release_groups_and_tracks`), and `tests/test_web_library.py` (`test_sync_album_by_rg_id_prefers_deezer_title_and_avoids_dupes_on_drifted_album`, `test_collect_rows_merges_finished_job_under_different_video_id`).
