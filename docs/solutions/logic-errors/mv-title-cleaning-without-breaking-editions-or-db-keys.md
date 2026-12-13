---
title: Cleaning YouTube MV titles for matching without altering songs.title_key or edition tags
date: 2026-12-09
category: logic-errors
module: Track Matching & Ownership
problem_type: logic_error
component: service_layer
symptoms:
  - "YouTube Music MV titles with \"| OFFICIAL MUSIC VIDEO\", \"(Official Music Video)\", or \"Artist - Title\" prefixes failed to match clean owned songs in Library.is_owned()"
  - "Catalog search queries and Pick match sent noisy MV suffixes, and is_close() rejected clean track candidates"
root_cause: logic_error
resolution_type: code_fix
severity: medium
tags:
  - matching
  - normalize
  - clean-title
  - is-owned
  - is-close
  - youtube-mv
related_components:
  - library
  - worker
  - review-queue
---

# Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags

## Problem
YouTube Music music-video entries frequently include channel/video suffixes (`| OFFICIAL MUSIC VIDEO`, `| @channel ...`, `(‘MỘNGMEE’ mini album)`) and redundant `"Artist1 x Artist2 - Title"` prefixes. Because `Library.is_owned()`, `is_close()`, and catalog search queries compared raw `normalize(title)`, MV tracks failed to deduplicate against clean owned tracks and failed candidate matching.

## Symptoms
- `Library.is_owned()` (`src/keo/library.py`) missed owned songs when queried with a YouTube MV title for the same song.
- `Worker._resolve_youtube_video_id()` (`src/keo/jobs.py`) and `is_close()` (`src/keo/match.py`) rejected clean candidates because `normalize(heard.title) != normalize(candidate.title)`.
- `_review_candidates()` (`src/keo/web/routes_queue.py`) sent noisy MV titles to **Pick match** searches.

## What Didn't Work
- **Modifying `normalize()` directly:** `normalize()` is used to compute persisted `songs.title_key` values in SQLite. Changing `normalize()` would cause incoming lookups to drift from existing `songs.title_key` rows unless paired with a schema/data migration.
- **Blindly stripping all `(...)` or splitting on `" - "`:** Stripping all parentheticals would erase `_EDITION_PATTERNS` (`remix`, `live`, `acoustic`, etc.), and splitting on `" - "` unconditionally would mangle real titles like `"Em Iu - (Kirimi Remix)"`.

## Solution
Added `clean_title(title: str, artist: str = "") -> str` in `src/keo/match.py` while leaving `normalize()` untouched:

1. Strip trailing `| ...` pipe segments (`_MV_PIPE_TAIL`).
2. Strip bracketed video/audio noise (`official (music )?video`, `lyrics?\s+video`, `official audio`, `visualizer`, `mini album`, `mv`) via `_MV_BRACKET_NOISE`, preserving `_EDITION_PATTERNS` (`live`, `remix`, `cover`, `karaoke`, `instrumental`, `acoustic`, `beat`, `bootleg`, `mashup`, `lofi`, `lo-fi`, `phiên bản`, `sped up`, `nightcore`, `slowed`, `1 hour`, `10 hours`).
3. Split on `_DASH_SPLIT` (`-`, `–`, `—`) and strip either `"Artist - Title"` prefixes or `"Title - Artist"` suffixes only when `artist` is non-empty and `_side_matches_artist()` confirms the segment matches `artist`.

Applied `clean_title()` at read/match/query boundaries only:
- `is_close()` in `src/keo/match.py`
- `Library.is_owned()` in `src/keo/library.py`
- `Worker._resolve_youtube_video_id()` (`Catalog.search()`) in `src/keo/jobs.py` and `match_deezer_track()` in `src/keo/deezer.py`
- `_review_candidates()` in `src/keo/web/routes_queue.py`

Covered by `test_clean_title_strips_mv_noise_and_artist_prefix()` and `test_is_close_matches_mv_title_against_clean_spotify_title()` in `tests/test_match.py`, plus `test_is_owned_matches_mv_title_against_clean_song()` in `tests/test_library.py`.

## Why This Works
Owned `songs` rows in `keo.db` come from Spotify/ID3 metadata and already hold clean `title_key` values, so cleaning incoming YouTube MV titles at query/comparison time matches existing rows without a DB migration, while `_artists_close()` and `_EDITION_PATTERNS` prevent false merges on remixes or hyphenated titles.

## Prevention
- Keep `normalize()` stable for persisted `songs.artist_key` / `songs.title_key` indexing; put transient YouTube title cleanup in `clean_title()`.
- Never strip all parentheticals or all `" - "` prefixes — always preserve `_EDITION_PATTERNS` and verify artist overlap before dropping a `" - "` prefix.
- Related: [ytmusicapi-omv-view-count-in-artists.md](../integration-issues/ytmusicapi-omv-view-count-in-artists.md).
