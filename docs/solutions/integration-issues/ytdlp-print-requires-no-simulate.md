---
title: yt-dlp --print after_move:filepath silently skips downloading without --no-simulate
date: 2026-12-05
category: integration-issues
module: YouTube Downloader
problem_type: integration_issue
component: service_layer
symptoms:
  - yt-dlp exited 0 and printed a filepath without actually writing any audio file to disk
  - Fallback or direct YouTube downloads appeared to run quickly with no output file
root_cause: integration_issue
resolution_type: code_fix
severity: high
tags: [yt-dlp, no-simulate, print, after-move, audio-download]
---

# yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`

## Problem
Passing `--print after_move:filepath` to `yt-dlp` so Kéo can capture the exact final output path implicitly enables `yt-dlp`'s `--simulate` mode, causing `yt-dlp` to skip downloading the audio file while still exiting `0`.

## Solution
Include `--no-simulate` explicitly before `--print after_move:filepath` in `build_yt_dlp_args()` (`src/keo/youtube_dl.py`):

```python
# src/keo/youtube_dl.py (build_yt_dlp_args)
args = [
    binary,
    "--no-progress",
    "--no-simulate",
    "--print", "after_move:filepath",
    ...
]
```

## Why This Works
In `yt-dlp`, `--print` sets `simulate = True` by default unless `--no-simulate` is passed. Adding `--no-simulate` restores actual download/extraction while still emitting the resolved `after_move:filepath` on stdout for `resolve_yt_dlp_output()`.

## Prevention
- Never use `--print` in `yt-dlp` argument builders without `--no-simulate` (and keep `Worker._process_youtube()` verifying the output file exists on disk).
