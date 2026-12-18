---
title: Navidrome Web UI requires synced [mm:ss.xx] LRC timestamps in embedded audio tags
category: integration-issues
date: 2026-12-18
tags: [navidrome, lyrics, lrc, mutagen, mp4, uslt]
---

## Problem / Symptom
After downloading a track with a `.lrc` sidecar file (e.g., `ILLIT - Magnetic.lrc`) and/or embedding stripped plain-text lyrics into `©lyr` / `USLT` / `lyrics`, Navidrome's Web UI still displayed **"No lyrics"** during playback, even after a Full Scan.

## Root Cause
Inspecting `navidrome.db` (`media_file.lyrics`) and working tracks (`01 - MOIEM.m4a`) showed two behaviors:
1. Navidrome's default `LyricsPriority` checks **embedded audio tags** before `.lrc` sidecar files.
2. When plain-text (unstamped) lyrics are embedded in `©lyr`, Navidrome parses them into `media_file.lyrics` without `"synced": true`, and Navidrome's Web UI player only displays synced lyrics (`"synced": true`) or shows **"No lyrics"** when timestamps are missing.
3. Navidrome's Quick Scan (`fullScan=false`) skips folders whose directory `mtime` has not changed. Editing an existing `.m4a`/`.lrc` in-place via `mutagen` updates the file's `mtime` without updating the parent folder's `mtime`, causing Quick Scan to skip the updated file.

## Solution
- In `src/keo/youtube_dl.py` (`save_lyrics()`) and `src/keo/jobs.py` (`Worker._finalize_audio_file()`), when synced LRC text is available, write the `.lrc` sidecar **and** embed the full synced `[mm:ss.xx]` LRC text directly into the audio file (`©lyr` for MP4, `USLT` for MP3, `lyrics` for FLAC/Ogg/Opus).
- In `src/keo/youtube_dl.py` (`save_lyrics()`), call `os.utime(path.parent, None)` after any lyrics write or clear so Navidrome Quick Scan sees the directory `mtime` change.
- In `src/keo/web/routes_api.py`, trigger `trigger_media_refresh(services.media_refresh_url)` when saving or fetching lyrics.

## Prevention / Guardrail
- `tests/test_youtube_dl.py::test_lyrics_helpers_read_save_and_clear` and `tests/test_jobs.py::test_synced_lrc_download_also_embeds_plain_lyrics` assert that synced LRC content (preserving `[mm:ss.xx]` timestamps) is embedded into audio tags alongside `.lrc`.
