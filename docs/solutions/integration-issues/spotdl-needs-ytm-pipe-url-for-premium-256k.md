---
title: spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
date: 2026-12-05
last_updated: 2026-12-10
category: integration-issues
module: Download Worker & spotDL
problem_type: integration_issue
component: service_layer
symptoms:
  - Downloaded tracks saved as 128 kbps AAC or Opus even when CookieGate reported YouTube Music Premium cookies as valid
  - Re-downloading a track picked a regular YouTube video instead of the known YouTube Music video_id
root_cause: integration_issue
resolution_type: code_fix
severity: high
tags: [spotdl, youtube-music, premium, bitrate, cookies]
---

# spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL

## Problem
When `Spotdl.download()` passed only the Spotify track URL to `spotdl`, `spotdl` ran its own YouTube search and frequently selected a regular YouTube upload capped at ~128 kbps (`format 140`/`251`), even though YouTube Music Premium cookies were configured and valid.

## Solution
Pass the known `video_id` into `Spotdl.download()` (`src/keo/spotdl_cmd.py`) and format the query using spotDL's `"<youtube_url>|<spotify_url>"` pipe syntax whenever a real YouTube `video_id` is available (skipping synthetic `mb:` / `dz:` IDs via `is_synthetic_id()`):

```python
# src/keo/spotdl_cmd.py (Spotdl.download)
has_yt = bool(video_id) and not is_synthetic_id(video_id)
query = f"https://music.youtube.com/watch?v={video_id}|{url}" if has_yt else url
```

## Why This Works
The `"YouTubeURL|SpotifyURL"` form pins `spotdl` to the exact YouTube Music track (`music.youtube.com/watch?v=<video_id>`) while still reading metadata and Spotify IDs from the Spotify URL, allowing Premium cookies to fetch 256 kbps `m4a`/`opus` streams (`141`/`774`).

## Prevention
- Always pass `video_id` alongside `spotify_url` when calling `Spotdl.download()`.
- Do not strip the `https://music.youtube.com/watch?v=...|` prefix for tracks that have a non-synthetic YouTube `video_id`.
