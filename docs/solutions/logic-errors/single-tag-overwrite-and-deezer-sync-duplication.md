---
title: Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows
date: 2026-12-05
last_updated: 2026-12-12
category: logic-errors
module: Library & Deezer Sync
problem_type: logic_error
component: service_layer
symptoms:
  - Album detail slideover showed both an owned On disk track and a duplicate Bookmarked copy for tracks previously downloaded from YouTube
  - A single-tagged download overwrote the album title and track_number, renaming the album to the single's name and colliding on track 1
  - Old succeeded jobs under a YouTube video_id appeared as duplicate ghost rows alongside the dz:-keyed song in /api/library
  - Swapping a music-video download to an official YouTube Music audio video_id left a duplicate Missing MV row in Non-albums when the succeeded job kept the old MV video_id and noisy MV title
root_cause: logic_error
resolution_type: code_fix
severity: high
tags: [library, deezer, sqlite, metadata, deduplication, collect-rows]
---

# Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows

## Problem / Symptom

1. Tracks in an album (e.g. SOOBIN's *BẬT NÓ LÊN*, `rg_id=847776962`) appeared duplicated in the album detail slideover — showing both the owned `On disk` YouTube track and a `Bookmarked` copy — while the album title itself flipped to the name of a single (`Heyyy`) with two tracks sharing track `#1`.
2. Tracks queued earlier under a YouTube `video_id` (`0gGIxsbeotw`, `v-ZHNYOI_eI`) and later downloaded/bookmarked under a different `video_id` (`dz:3630989572`, `MblE3EBwwno`; originally `mb:` before schema v22 migrated synthetic IDs to `dz:`) appeared twice in `/api/library`.

## Root Cause

Two separate gaps caused duplicates:

1. **Release-group metadata drift + Deezer sync miss:**
   - `Library.set_audio_cache()` used `COALESCE(?, album)` and `COALESCE(?, track_number)`, letting embedded tags from a single-version download (`album="Heyyy"`, `track_number=1`) overwrite existing release-group metadata on the `songs` row while leaving `album_key` untouched.
   - `_group_albums()` in `src/keo/web/routes_library.py` sorted tracks by `(disc_number, track_number, title)` and picked `ordered_rows[0].album`, so the mistagged track `#1` renamed the whole release group in the UI.
   - `Deezer.release_group_tracks()` preferred the caller-supplied `album_title`, and `sync_album_from_deezer()` passed the UI's drifted album name when `rg_id` was present.
   - `Library.add_to_library()` matched by `video_id`, `(artist_key, title_key, album_key)`, or `(title_key, album)`, never by `deezer_album_id` + `title_key`.
2. **Orphan `jobs` rows in `_collect_rows()`:**
   - `_collect_rows()` in `src/keo/web/routes_library.py` only joined `jobs` to `songs` by `spotify_id` or `video_id`, then emitted every remaining job group as its own library row. Any old `succeeded` job whose `video_id` differed from the `songs` row's `video_id` (with `spotify_id IS NULL`) appeared as a ghost duplicate.
   - Even after adding exact `(artist_key, title_key)` matching, swapping an MV download (`09Mh7GgUFFA` with an MV-suffixed title) to an official YouTube Music audio track (`iLVEfrRzPrk` with a clean Deezer title) left `jobs.video_id` on the MV ID with an uncleaned MV title, so exact `title_key` matching missed it and `_collect_rows()` still emitted a leftover `Missing` MV row in Non-albums.

## Solution

- **`Library.set_audio_cache()` (`src/keo/library.py`)**: Preserve existing `album`, `track_number`, and `disc_number` (`COALESCE(album, ?)`) when `deezer_album_id` is set, matching `set_song_scan_tags()`.
- **`Library.add_to_library()` (`src/keo/library.py`)**: Deduplicate by `(deezer_album_id, title_key)` with artist-token subset overlap before inserting.
- **`Deezer.release_group_tracks()` (`src/keo/deezer.py`) & `sync_album_from_deezer()` (`src/keo/web/routes_library.py`)**: Prefer Deezer's canonical album title when syncing by `rg_id`.
- **`_group_albums()` (`src/keo/web/routes_library.py`)**: Pick the majority non-empty `album` across the release group rather than `ordered_rows[0].album`.
- **`_collect_rows()` (`src/keo/web/routes_library.py`)**: Also match jobs to `songs` by normalized `(artist_key, title_key)` and by `(fold_diacritics(normalize(artist)), title_variant)` via `title_variants()` so historical MV jobs under another `video_id` attach to their clean `songs` row in O(N) instead of creating ghost `Missing` rows.
- **`Library.finish(..., video_id=...)` (`src/keo/library.py`) & `Worker._process_youtube()` (`src/keo/jobs.py`)**: Reconcile `jobs.video_id` to the final `songs.video_id` atomically when marking a swapped or enriched job `succeeded` (safe with the `jobs_one_active` partial unique index).
- **Schema v17 migration (`src/keo/library.py`)**: Deletes duplicate bookmarked (`audio_path IS NULL`) rows that share `(deezer_album_id, title_key)` (then `mb_release_group_id`, renamed in v22) with an owned row, restores drifted `album`/`album_key` to the release group's majority title, and syncs `songs_fts`.

## Prevention / Guardrail

- Any code path or repair script that swaps `songs.video_id` (for example, replacing an MV `video_id` with an official YouTube Music audio `video_id`) must also reconcile matching `jobs.video_id` rows.
- Regression tests in `tests/test_library.py` (`test_set_audio_cache_preserves_release_group_album_and_track`, `test_add_to_library_deduplicates_by_release_group_even_with_drifted_album`, `test_migrate_v16_to_v17_deduplicates_and_restores_album`), `tests/test_deezer.py` (`test_deezer_artist_release_groups_and_tracks`), `tests/test_jobs.py` (`test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked`), and `tests/test_web_library.py` (`test_sync_album_by_rg_id_prefers_deezer_title_and_avoids_dupes_on_drifted_album`, `test_collect_rows_merges_finished_job_under_different_video_id`, `test_collect_rows_does_not_surface_orphan_mv_job_when_song_swapped_to_official_audio`).
