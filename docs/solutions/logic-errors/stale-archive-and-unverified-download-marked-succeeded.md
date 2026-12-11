---
title: Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output
date: 2026-12-05
last_updated: 2026-12-10
category: logic-errors
module: Download Worker & Archive
problem_type: logic_error
component: service_layer
symptoms:
  - Download jobs showed status "succeeded" and recorded "downloaded" events in Activity while the album view still showed "0 of 1 on disk" and "Missing"
  - Re-queuing a missing track completed in ~4 seconds as "succeeded" without writing any audio file to music/
  - "Songs rows remained with audio_path = NULL while their spotify_id stayed in data/archive.txt"
root_cause: logic_error
resolution_type: code_fix
severity: high
tags: [download-worker, archive-txt, spotdl, yt-dlp, audio-path, phantom-success]
---

# Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output

## Problem
Manual and library download jobs finished with `status = 'succeeded'` and logged `"downloaded"` in `events`, yet no audio file appeared in `music/` and the album/library view continued to show `0 of 1 on disk` and `Missing`.

## Symptoms
- `jobs` rows completed in ~4 seconds with `status = 'succeeded'` and `error = NULL`.
- Matching `songs` rows in `data/keo.db` still had `audio_path = NULL`.
- All affected tracks' `spotify_id` values were already present in `data/archive.txt`, even though their audio files did not exist in `music/`.

## What Didn't Work
- Checking only `Spotdl.download()` return status (`proc.returncode == 0 and song_id in archive_ids(...)`) treated `spotdl --archive data/archive.txt` skipping an already-archived track as a successful download.
- `Library.is_owned_spotify(spotify_id)` returned `True` whenever `spotify_id` appeared in `data/archive.txt`, even when `songs` had no row or had `audio_path IS NULL`.

## Solution
1. **Verify disk presence before treating `is_owned_spotify()` as owned (`src/keo/jobs.py`)**: `Worker._process()` now checks that a matching `songs` row exists with `audio_path IS NOT NULL` (and `Path(existing_sp.audio_path).is_file()` when `music_dir` is configured). If not, it calls `self._library.drop_archive_track(spotify_id)` before running `spotdl` so stale `archive.txt` entries do not cause silent skips.
2. **Verify an audio file exists after `spotdl.download()` (`src/keo/jobs.py`)**: If `spotdl.download()` exits `0` with `music_dir` set, `Worker._process()` stages output in `music/.tmp/job_<id>/` and moves the audio (plus `.lrc`) via `_move_staged_audio(staging_dir, self._music)` (falling back to `list_audio(self._music) - before` for 3-arg test doubles without `output_dir`, or an existing file on disk at `existing_song.audio_path`). If no audio file is found (`resolved_path is None`), it drops `spotify_id` from `archive.txt` and falls back to `self._process_youtube(job, is_fallback=True)` instead of calling `finish(job.id, ok=True)`.
3. **Verify an audio file exists after `_process_youtube()` (`src/keo/jobs.py`)**: When `self._music is not None` and `resolve_yt_dlp_output()` (and `existing_song.audio_path`) finds no file on disk (`path is None`), `_process_youtube()` marks the job `failed` and records a `"failed"` event without calling `mark_owned()` or `finish(ok=True)`.

```python
# src/keo/jobs.py (Worker._process)
if spotify_id and self._library.is_owned_spotify(spotify_id):
    existing_sp = self._library.get_song_by_identifier("spotify", spotify_id)
    has_audio = existing_sp is not None and (
        existing_sp.audio_path is not None
        and (self._music is None or Path(existing_sp.audio_path).is_file())
    )
    if has_audio:
        self._library.mark_owned(job.video_id, job.artist, job.title, spotify_id)
        self._library.finish(job.id, ok=True)
        return
    self._library.drop_archive_track(spotify_id)
```

## Why This Works
`spotdl` exits `0` when it skips a track already listed in `--archive data/archive.txt`, and `Spotdl.download()` considers `returncode == 0` plus `song_id in archive_ids(...)` a success. Whenever `data/archive.txt` got out of sync with `music/` (for example, a file was deleted outside a library delete flow or a track was bookmarked with `audio_path = NULL`), both the pre-download `is_owned_spotify()` check and `spotdl` itself skipped downloading while `Worker._process()` still marked the job `succeeded`. Requiring a real file on disk (when `music_dir` is set) before skipping or finishing ensures stale archive entries are automatically pruned and missing outputs never report false success.

## Prevention
- Never treat `archive.txt` membership or subprocess exit code `0` alone as proof that an audio file exists in `music/`.
- Always verify `audio_path` / `Path.is_file()` before skipping a download as owned or marking a download job `succeeded`.
- Covered by `test_song_already_in_the_archive_is_not_downloaded_again`, `test_stale_archive_entry_without_audio_file_is_dropped_and_downloaded`, and `test_spotdl_ok_without_audio_file_falls_back_and_fails_if_still_missing` in `tests/test_jobs.py`.

## Related Issues
- [review-bulk-download-queued-zero-bookmarked-tracks.md](./review-bulk-download-queued-zero-bookmarked-tracks.md)
