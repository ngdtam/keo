---
title: ytmusicapi get_history deduplicates plays per shelf and get_mood_playlists crashes on mixed genre shelves
date: 2026-12-05
category: integration-issues
module: YouTube Music Catalog & History
problem_type: integration_issue
component: service_layer
symptoms:
  - Scheduled or manual history pulls populated 0 items in /review despite playing tracks repeatedly on YouTube Music
  - Selecting certain mood or genre categories raised CatalogError wrapping KeyError on musicTwoRowItemRenderer or navigationEndpoint
root_cause: integration_issue
resolution_type: code_fix
severity: high
tags: [ytmusicapi, get-history, get-mood-playlists, review-queue, catalog]
---

# `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves

## Problem
Two `ytmusicapi` response assumptions broke Kéo's discovery flows:
1. `PLAYS_TO_QUALIFY = 3` in history pulls never qualified any track because `ytmusicapi.get_history()` lists each `video_id` at most once per shelf (`"Today"`, `"Yesterday"`), so play count per pull is always `1`. Additionally, timezone offsets or post-pull evening plays rolled tracks onto `"Yesterday"`.
2. `ytmusicapi.get_mood_playlists()` crashed on genre pages (such as `African`) that include `Songs` (`musicResponsiveListItemRenderer`), `Music videos` (missing `browseEndpoint`), or `Albums` (`MPREb_...`) alongside playlist shelves.

## Solution
1. **History threshold & shelf window (`src/keo/history.py`):** Keep `PLAYS_TO_QUALIFY = 1` and query `library.count_recent(pull_id)` across recent shelves (`"Today"`, `"Yesterday"`, `"This week"`) instead of counting repeated plays in `"Today"` alone.
2. **Strict mood playlist parsing (`src/keo/catalog.py`):** When `self._ytm` is a real `YTMusic` instance, `Catalog.mood_playlists()` calls `ytm._send_request("browse", {"browseId": "FEmusic_moods_and_genres_category", "params": params})` and filters via `_mood_playlists_from_browse()`, keeping only `musicTwoRowItemRenderer` entries whose `browseId` starts with `"VL"`.

## Prevention
- Never raise `PLAYS_TO_QUALIFY` above `1` against `ytmusicapi.get_history()`.
- Never pass heterogeneous YouTube Music browse responses through `ytmusicapi`'s playlist-only parser without filtering by renderer type and `"VL"` browse ID prefix.
