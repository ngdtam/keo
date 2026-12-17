---
title: "Unifying Deezer search, tracklist, and ownership matching across multi-artist, diacritic, and bilingual metadata"
date: 2026-12-11
last_updated: 2026-12-17
category: logic-errors
module: "Track Matching & Ownership"
problem_type: logic_error
component: service_layer
symptoms:
  - "Owned multi-artist songs (e.g., TeuYungBoy, BIG WIND, DONAL — ĐOÁ HOA) showed Add and Download buttons in Deezer search and album tracklists instead of Owned"
  - "Deezer stripped Vietnamese diacritics in artist names (Son Tung M-TP vs Sơn Tùng M-TP), breaking search annotation, album matching, and Library.is_owned()"
  - "Bilingual K-pop titles (뚜두뚜두(DDU-DU DDU-DU) vs DDU-DU DDU-DU) and trailing native artist aliases (Wonder Girls (원더걸스)) missed matching"
  - "Library.add_to_library() risked creating duplicate rows when bookmarking a single release for an already-owned album track"
root_cause: logic_error
resolution_type: code_fix
severity: medium
tags:
  - deezer
  - matching
  - search
  - library
  - diacritics
  - bilingual
  - multi-artist
related_components:
  - library
  - search
  - web-api
---

# Unifying Deezer search, tracklist, and ownership matching across multi-artist, diacritic, and bilingual metadata

## Problem

Songs already on disk in `songs` rendered **Add** and **Download** buttons in Deezer search (`GlobalSearchModal.vue` / `SearchPage.vue`) and the album detail slideover instead of **Owned**, and `Library.is_owned()` missed Vietnamese diacritic and bilingual metadata variants (risking duplicate re-downloads).

## Root Cause

A live Deezer API audit across all 465 rows in `data/keo.db` (422 tracks found on Deezer; 313 matched before vs. 417 matched after, 0 false positives) uncovered five matching gaps:

1. **Exact `(artist_key, title_key)` lookup in web routes (`src/keo/web/deps.py`, `src/keo/web/routes_library.py`):** `annotate_songs()` and `release_group_tracks_route()` required exact `(artist_key, title_key)` equality, failing whenever Deezer `/search/track` returned only the primary artist (`TeuYungBoy`) while the library stored all credited artists (`TeuYungBoy, BIG WIND, DONAL`) under a YouTube `video_id`.
2. **No diacritic folding in artist matching (`src/keo/library.py`, `src/keo/web/routes_search.py`):** Deezer strips Vietnamese diacritics from artist names (`Son Tung M-TP` vs `Sơn Tùng M-TP`), breaking both search/album annotation and `Library.is_owned()`.
3. **Bilingual mixed-script K-pop titles:** Library/YTM titles combine Hangul and English (`뚜두뚜두(DDU-DU DDU-DU)`, `LOVE SCENARIO (사랑을 했다)`, `벌써 12시 Gotta Go`) while Deezer returns English-only (`DDU-DU DDU-DU`, `LOVE SCENARIO`, `Gotta Go`).
4. **Trailing native/group artist parentheticals and stage names:** `Wonder Girls (원더걸스)` vs `Wonder Girls`, `SOOBIN` vs `Soobin Hoàng Sơn`.
5. **Title noise & Vietnamese tone placement:** `(with ...)`, `(Theme Song From "...")`, Vietnamese `oá`/`óa` tone placement (`ĐOÁ HOA` vs `ĐÓA HOA`), and stale uncleaned `title_key` values in legacy rows.

## Solution

- **Shared matching helpers in `src/keo/match.py`:**
  - Added `artist_tokens()` and `artists_overlap()`: splits multi-artist credits, strips trailing parenthetical aliases (`_ARTIST_PAREN_TAIL`) without breaking leading parens like `(S)TRONG`, folds diacritics + `đ`/`Đ`, and allows edition-guarded whole-word stage-name containment (`min_len >= 4`, guarded by `edition_flags()` so `RAP VIỆT` never matches `RAP VIỆT REMIX`).
  - Added `title_variants()`: leaves `normalize()` and `clean_title()` unchanged for DB key compatibility, folds diacritics, strips `(with ...)` and OST/soundtrack parentheticals, and extracts Latin-only keys from mixed-script titles only when `len >= 4`, non-edition words remain, and `edition_flags()` match before/after extraction.
- **Library ownership & bookmarking (`src/keo/library.py`):**
  - Reused `artists_overlap()` and added a `title_variants()` fallback in `Library.is_owned()` (checking `artist`, `album_artist`, and filename).
  - Added a `title_variants()` + `artists_overlap()` fallback in `Library.add_to_library()` that deduplicates single releases (`album_type == "single"` or `want_album in want_variants`) onto owned tracks while preserving distinct album editions (`"1989"` vs `"1989 (Deluxe)"`).
- **Unified web annotation (`src/keo/web/deps.py`, `src/keo/web/routes_library.py`, `src/keo/web/routes_search.py`):**
  - Updated `annotate_songs()` to index by `title_variants()` + `fold_diacritics(title_key)` and match via `artists_overlap()` (including `album_artist`), replaced the duplicate matcher in `release_group_tracks_route()` with `annotate_songs()`, and upgraded album matching in `_annotate_search_results()`.
  - Updated `check_artist_releases()` (`GET /api/library/artist-check`) to annotate Deezer `release_groups` with `in_library` (matching `deezer_album_id`, normalized album title + `artists_overlap()`, and song title + `artists_overlap()` for singles whose `album` tag is blank) so `LibraryPage.vue` renders `In library` / `Owned` badges instead of `Add album`/`Add EP`/`Add single`.
  - **Follow-up (2026-12-12, schema v22):**
    - Added `albums_match()` in `src/keo/match.py` (base-title subtitle matching, e.g. `Loi Choi` ↔ `LOI CHOI: The Neo Pop Punk`) used by `Library.add_to_library()`, `sync_album_from_deezer()`, and the v22 migration `_merge_unlinked_album_tracks()`.
    - Added compilation/"Best Of" album-hint fallback to `match_deezer_track(..., album=...)` and post-download `_read_easy_tags()` enrichment + `sync_song_metadata()` in `Worker._process_youtube()`.
    - Added `titles_subsequence_match()` (`>= 4` words, identical `edition_flags()`, `<= 2` non-sequel/non-numeric extra tokens in order) and compilation `album` artist-hint fallback (`_item_matches_song_artist()`) in `annotate_songs()`.
  - **Follow-up (2026-12-17, schema v23 — Search vs Review/History parity):**
    - A previously fixed search-box case (`Phúc Du` — `NÓI THƯƠNG NHAU THÌ ĐỪNG LÀM TRÁI TIM EM ĐAU` on `THE BEST OF MUSIC - BÍCH PHƯƠNG` matching library `Bich Phuong` — `Nói Thương Nhau Đừng Làm Trái Tim Em Đau`) showed `Owned` in Search while staying in `Needs review` because `HistoryItem` / `Catalog.history()` dropped `song.album`, `Library.is_owned()` lacked both `titles_subsequence_match()` and the compilation `album` artist-hint fallback, and `mark_owned()` / `add_to_library()` only deleted `review` rows by exact `video_id`.
    - Extracted shared `artist_matches_song()` into `src/keo/match.py` and routed both `annotate_songs()` (`src/keo/web/deps.py`) and `Library.is_owned(..., album="")` (`src/keo/library.py`) through it alongside `titles_subsequence_match()`.
    - Preserved `album` on `HistoryItem` (`src/keo/records.py`, `src/keo/catalog.py`) and `review.heard_album` (schema v23), forwarded `album` into `is_owned()` / `add_review()` across `run_pull()`, `sync_watched_playlists()`, `sync_followed_artists()` (`src/keo/history.py`), and `check_artist_releases()` (`src/keo/web/routes_library.py`), and added `_prune_matching_review()` on `add_to_library()` / `mark_owned()` so adding or downloading a track via another source (e.g. Deezer `dz:` ID) clears its matching YTM review row immediately.

## Prevention / Guardrail

- Keep all song-vs-library matching routed through the shared `keo.match` helpers (`artist_matches_song()`, `artists_overlap()`, `title_variants()`, `titles_subsequence_match()`) in both `annotate_songs()` and `Library.is_owned()` — never add a matching rule to only one of them — and always forward `album` from catalog/history rows into `is_owned()`.
- Keep all Deezer release-group endpoints (`_annotate_search_results()` and `check_artist_releases()`) annotating `in_library` consistently.
- Regression tests in `tests/test_match.py`, `tests/test_library.py`, `tests/test_history.py`, `tests/test_catalog.py`, `tests/test_web_search.py`, and `tests/test_web_library.py` verify positive cases (diacritics, bilingual, multi-artist, compilation album + subsequence, immediate review pruning, v22→v23 migration) alongside negative controls (remixes, live editions, different artists, `RAP VIỆT REMIX`, distinct deluxe editions).
