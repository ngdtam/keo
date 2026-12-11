---
title: Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded
date: 2026-12-05
last_updated: 2026-12-10
category: logic-errors
module: Review & Download Queue
problem_type: logic_error
component: service_layer
symptoms:
  - Selecting all rows on /review and clicking Download selected showed "Queued 0 tracks"
  - Bookmarked songs (audio_path IS NULL under mb:... IDs) failed to queue from Review
  - Tracks already downloaded under mb:... IDs stayed stuck in Needs review forever
root_cause: logic_error
resolution_type: code_fix
severity: high
tags: [review-tab, allow-missing, is-owned, bookmarked-songs, bulk-download]
---

# Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded

## Problem
Clicking **Download** or **Download selected** on the Review tab (`/review`) returned `Queued 0 tracks` and left all 12 items in `Needs review`, even though none of them had active download jobs.

## Symptoms
- `POST /api/review/bulk-download` returned `{"ok": true, "queued": 0, "skipped": 12}` and the UI toast displayed `Queued 0 tracks`.
- Six Review rows matched bookmarked `songs` rows (`mb:...` `video_id` with `audio_path IS NULL`).
- Six Review rows matched `songs` rows that were already downloaded on disk under `mb:...` `video_id`s.

## What Didn't Work
- Checking only `library.active_job(video_id)` and `library.get_song_by_identifier("video", video_id)` showed `None` for every Review row, because the `songs` rows had been created via Deezer/album bookmarking under synthetic `mb:...` IDs rather than the YouTube Music `video_id`.

## Solution
1. Routed Review download actions (`api_review_download`, `api_review_download_youtube` in `src/keo/web/routes_queue.py`, and `api_review_bulk_download` in `src/keo/web/routes_api.py`) through a shared `_submit_review_download()` helper in `src/keo/web/routes_queue.py` that calls `Worker.submit(..., allow_missing=True)`; `_pick_review_candidate()` in `src/keo/web/routes_queue.py` calls `services.worker.submit(..., allow_missing=True)` directly.
2. When `Worker.submit(..., allow_missing=True)` returns `None` (meaning the track already has an audio file on disk), `_submit_review_download()` calls `library.dismiss(row.video_id)` to clear the stale `review` row, and `ReviewPage.vue` surfaces `skipped` counts (`Queued X tracks (Y already in library)`).
3. In `src/keo/history.py`, `run_pull()`, `sync_watched_playlists()`, and `sync_followed_artists()` now call `library.dismiss(...)` when `library.is_owned(...)` is `True` and a stale `review` row exists.

```python
# src/keo/web/routes_queue.py
def _submit_review_download(services, row, *, youtube_only: bool = False) -> Job | None:
    """Queue a review row (including bookmarked/missing tracks) or clear it if already on disk."""
    job = services.worker.submit(
        row.video_id,
        row.heard_artist,
        row.heard_title,
        source="youtube" if youtube_only else "review",
        spotify_url=None if youtube_only else row.spotify_url,
        spotify_id=None if youtube_only else row.spotify_id,
        allow_missing=True,
    )
    if job is None:
        services.library.dismiss(row.video_id)
    return job
```

## Why This Works
`Library.is_owned()` checks whether a non-missing `songs` row (`file_state != 'missing'`) exists by `video_id` or normalized `(artist_key, title_key)` regardless of whether `audio_path` is populated. Calling `Worker.submit()` with the default `allow_missing=False` therefore rejects bookmarked tracks (`audio_path IS NULL`) as "already owned" and returns `None`. Passing `allow_missing=True` lets `_is_owned_for_submit()` delegate to `self._library.has_audio_on_disk(...)`, so missing bookmarks queue for download while tracks genuinely on disk return `None` and are cleared from `review`.

## Prevention
- Any UI or API flow that queues downloads for tracks that may already be bookmarked in `songs` (such as Search, Album Detail, or Review) must pass `allow_missing=True` to `Worker.submit()`.
- Never treat `Worker.submit() is None` as a silent no-op in a triage queue; either clear the stale queue row or surface the skipped count to the user.
- Covered by `test_review_bulk_download_queues_bookmarked_and_clears_owned_with_audio` in `tests/test_web_queue.py` and `test_owned_song_is_skipped` in `tests/test_history.py`.
