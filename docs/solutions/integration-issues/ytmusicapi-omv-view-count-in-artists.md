---
title: ytmusicapi injects OMV/UGC view counts into item artists
date: 2026-12-09
category: integration-issues
module: YouTube Music Catalog
problem_type: integration_issue
component: service_layer
symptoms:
  - "Review queue rows from YouTube Music history displayed view counts in heard_artist (e.g. \"Wxrdie, 30M views\")"
  - "Catalog search queries and is_close() comparisons included \"30M views\" as part of the artist string"
  - "YouTube fallback ID3 tags and LRCLIB lyrics lookups received polluted artist strings"
root_cause: integration_issue
resolution_type: code_fix
severity: medium
tags:
  - ytmusicapi
  - get-history
  - catalog
  - artist-parsing
  - review-queue
related_components:
  - review-queue
  - worker
---

# `ytmusicapi` injects OMV/UGC view counts into item `artists`

## Problem
For music videos (`MUSIC_VIDEO_TYPE_OMV` and `MUSIC_VIDEO_TYPE_UGC`) returned by `ytmusicapi.YTMusic.get_history()`, `ytmusicapi`'s playlist-item parser places the video's view count into `item["artists"]` as a fake artist entry (`{"name": "30M views", "id": None}`) while `item["views"]` remains `None`.

## Symptoms
- Review items ingested from `Catalog.history()` showed view counts appended to `heard_artist` (e.g. `Wxrdie, 30M views`).
- `Worker._process_youtube()` / `_resolve_youtube_video_id()` (`src/keo/jobs.py`) passed the polluted `job.artist` to `Catalog.search()`, `is_close(...)`, and `match_deezer_track()`, weakening match accuracy.
- On download finalization (`Worker._finalize_audio_file()`), `write_tags()` and `fetch_lrclib_lyrics()` received `"<artist>, 30M views"`.
- `Library.is_owned()` (`src/keo/library.py`) normalized `artist_key` with `"30M views"` included, preventing `(artist_key, title_key)` deduplication against clean owned tracks.

## What Didn't Work
- Checking `item.get("views")` was insufficient because `ytmusicapi` left `views` as `None` on these `get_history()` items and placed the formatted view-count text inside `artists` instead.

## Solution
Filter out view-count entries in `_song()` (`src/keo/catalog.py`) when `id` is `None` and `name` matches a formatted view count (`_VIEW_COUNT_RE`):

```python
# ytmusicapi puts OMV/UGC view counts ("30M views") in artists with id=None
_VIEW_COUNT_RE = re.compile(r"^\d[\d.,]*\s*[KMB]?\s+views?$", re.IGNORECASE)
```

In `_song(item)`:
```python
artists = tuple(
    a["name"]
    for a in item.get("artists") or []
    if a.get("name") and not (a.get("id") is None and _VIEW_COUNT_RE.match(a["name"].strip()))
)
```

Covered by `test_song_filters_ytmusic_view_counts_from_artists()` in `tests/test_catalog.py`, which verifies `"30M views"` and `"542K views"` (`id=None`) are stripped while real artists (including `"The Views"` with `id=None`) are preserved.

## Why This Works
YouTube Music renders view counts in the subtitle flex column of OMV/UGC items without a channel browse ID (`id=None`), whereas real linked artists carry a YouTube channel ID (`UC...`). Requiring both `id is None` and a numeric `<count>[K|M|B] view(s)` pattern avoids false positives on artist names containing the word "views".

## Prevention
- Whenever parsing `ytmusicapi` track items in `src/keo/catalog.py`, treat `item["artists"]` as untrusted UI subtitle chips that can contain non-artist metadata when `id is None`.
- Keep `_song()` as the single normalization chokepoint for `ytmusicapi` track items (`search`, `playlist`, `artist_releases`, `radio`, `history`).
- Related: [ytmusicapi-history-shelf-dedup-and-mood-mixed-shelves.md](ytmusicapi-history-shelf-dedup-and-mood-mixed-shelves.md) for other `ytmusicapi` response quirks.
