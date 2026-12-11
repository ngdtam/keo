---
title: Deezer mistags full albums as single causing multi-track releases to route to Non-albums
date: 2026-12-07
last_updated: 2026-12-10
category: integration-issues
module: Deezer & Library Grouping
problem_type: integration_issue
component: service_layer
symptoms:
  - A 14-track album (buitruonglinh - Từng Ngày Như Mãi Mãi, Deezer ID 675589651) appeared in Non-albums instead of Albums
  - All 14 tracks shared the same album cover art and release group ID yet displayed "Single" in the Album column
root_cause: logic_error
resolution_type: code_fix
severity: medium
tags: [deezer, album_type, single, grouping, library]
---

# Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums

## Problem / Symptom

All 14 tracks of *Từng Ngày Như Mãi Mãi* by `buitruonglinh` (Deezer album `675589651`) were grouped into **Non-albums** and labeled **Single** in the Library table despite sharing `mb_release_group_id = '675589651'`, `album = 'Từng Ngày Như Mãi Mãi'`, `track_number` `1..14`, and identical cover art.

## Root Cause

1. Upstream Deezer API (`/album/675589651`) returns `nb_tracks: 14` with `record_type: "single"`.
2. `Deezer.release_group_tracks()` in `src/keo/deezer.py` copied `record_type` (or caller-supplied `album_type`) verbatim as `"single"`, and `add_library_album()` / `sync_album_from_deezer()` in `src/keo/web/routes_library.py` preferred the search result's `primary_type` (`"Single"`) over the fetched tracklist.
3. `_group_albums()` in `src/keo/web/routes_library.py` unconditionally skipped any group with `album_type == "single"`, regardless of track count.

## Solution

- **`src/keo/deezer.py` (`Deezer.release_group_tracks`):** When `resolved_type == "single"` and `total > 6`, promote `resolved_type` to `"album"`.
- **`src/keo/web/routes_library.py` (`_group_albums`):** Only exclude `album_type == "single"` when `len(group_rows) <= 6` (keeping 1–6 track singles and maxi-singles in **Non-albums**); promote larger groups to `"album"` so existing DB rows route to **Albums** without a migration.
- **`src/keo/web/routes_library.py` (`add_library_album`, `sync_album_from_deezer`):** Prefer `fetched[0].album_type` when available so the tracklist-verified type wins over search metadata.

## Prevention / Guardrail

- `tests/test_deezer.py` (`test_release_group_tracks_promotes_mistagged_multi_track_single`)
- `tests/test_web_library.py` (`test_group_albums_promotes_mistagged_single_with_more_than_six_tracks`)
- Existing maxi-single tests (`Two Track Single` = 2 tracks, `Maxi Single` = 4 tracks) remain in **Non-albums** via the `<= 6` threshold.
