---
title: SQLite FTS5 unicode61 needs remove_diacritics 2 plus Python đ/Đ folding for Vietnamese search
date: 2026-12-10
category: database-issues
module: Library Search & SQLite FTS5
problem_type: database_issue
component: database
symptoms:
  - "Searching 'Em oi cu vui' in /library matched only the ASCII-titled track and missed 'Em ơi cứ vui'"
  - "Searching 'Em ơi cứ vui' matched only the diacritic track and missed 'Em oi cu vui'"
  - "Searching 'dung lam' missed 'Đừng làm trái tim anh đau' even after enabling remove_diacritics 2"
root_cause: wrong_api
resolution_type: migration
severity: medium
tags: [sqlite, fts5, unicode61, vietnamese, diacritics, search, library]
related_components: [library, search]
---

# SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search

## Problem
In Kéo's `/library` search, `songs_fts` was created with default `tokenize='unicode61'`, and the Python substring fallback in `src/keo/web/routes_library.py` only applied `.casefold()`. Searching without diacritics (`"Em oi cu vui"`) failed to match Vietnamese tracks with stacked diacritics (`"Em ơi cứ vui"`), and searching `"dung lam"` failed to match `"Đừng làm..."`.

## Root Cause
Two Unicode / SQLite FTS5 behaviors interact on Vietnamese text:
1. SQLite FTS5's default `unicode61` tokenizer uses `remove_diacritics 1`, which only strips diacritics from single-diacritic Latin characters and **does not** strip Vietnamese stacked diacritics (horn + tone mark, e.g. `ơ`, `ư`, `ứ`, `ở`, `ệ`). Switching to `remove_diacritics 2` strips all combining marks from Latin characters so `"Em oi cu vui"` and `"Em ơi cứ vui"` match each other in FTS5.
2. Vietnamese `đ`/`Đ` (`U+0111`/`U+0110`) does **not** decompose in Unicode NFD, so neither SQLite FTS5 `remove_diacritics 2` nor `unicodedata.normalize("NFD", ...)` alone folds `đ`/`Đ` to `d`.

## Solution
1. Added `fold_diacritics()` in `src/keo/match.py` (NFD strip `Mn` combining marks → NFC to preserve precomposed Hangul/CJK → explicit `.replace("đ", "d").replace("Đ", "d").casefold()`):
   ```python
   def fold_diacritics(text: str) -> str:
       """Casefold text and strip diacritics, including Vietnamese đ/Đ."""
       stripped = "".join(
           ch for ch in unicodedata.normalize("NFD", text)
           if unicodedata.category(ch) != "Mn"
       )
       return unicodedata.normalize("NFC", stripped).replace("đ", "d").replace("Đ", "d").casefold()
   ```
2. Updated `songs_fts` in `src/keo/library.py` (`SCHEMA` and v19 → v20 migration in `Library._migrate()`) to use `tokenize='unicode61 remove_diacritics 2'`, dropping and rebuilding `songs_fts` from `songs`.
3. Updated `_library_page_data()` (inner `_matches_scope()`) in `src/keo/web/routes_library.py` to match folded queries and tokens against `fold_diacritics(f"{r.artist} {r.title} {r.album}")`.

Verified by:
- `test_migrate_v19_to_v20_rebuilds_fts_remove_diacritics_2` in `tests/test_library.py`
- `test_library_search_ignores_vietnamese_diacritics_and_d_stroke` in `tests/test_web_library.py`

## Prevention
- Whenever creating or rebuilding an FTS5 table for user-facing music search, specify `tokenize='unicode61 remove_diacritics 2'` rather than bare `tokenize='unicode61'`.
- Whenever doing Python-side search/filter matching over Vietnamese titles or artists, reuse `fold_diacritics()` from `src/keo/match.py` instead of `.casefold()` or NFD-only stripping so `đ`/`Đ` is always folded.

## Related
- [src/keo/match.py](../../../src/keo/match.py)
- [src/keo/library.py](../../../src/keo/library.py)
- [src/keo/web/routes_library.py](../../../src/keo/web/routes_library.py)
- [tests/test_library.py](../../../tests/test_library.py)
- [tests/test_web_library.py](../../../tests/test_web_library.py)
