---
title: yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap
date: 2026-12-06
category: integration-issues
module: YouTube Downloader
problem_type: integration_issue
component: service_layer
symptoms:
  - Downloaded .m4a tracks saved as ~400-457 kbps AAC CBR at 48 kHz despite YouTube Premium capping native AAC at 256 kbps
  - File sizes were ~2x larger than native 256 kbps m4a streams and ignored SpotdlSettings.bitrate
root_cause: integration_issue
resolution_type: code_fix
severity: high
tags: [yt-dlp, ffmpeg, aac, m4a, bitrate, opus, youtube-premium]
---

# yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap

## Problem
Direct YouTube downloads via `yt-dlp` (`build_yt_dlp_args()` in `src/keo/youtube_dl.py` and `Worker._process_youtube()` in `src/keo/jobs.py`) produced ~400–457 kbps AAC `.m4a` files at 48 kHz instead of YouTube Premium's native 256 kbps AAC at 44.1 kHz, bloating file sizes (~2× larger) and causing unnecessary lossy-to-lossy transcoding. Additionally, targeting `www.youtube.com` instead of `music.youtube.com` when cookies are present caps streams at 128 kbps (`itag 140`/`251`) instead of exposing 256 kbps (`itag 141`/`774`).

## Symptoms
- `pymediainfo` and the Kéo UI reported `AAC · 453 kbps` (48.0 kHz, CBR, `writing_application: Lavf61.7.103`) on tracks downloaded from YouTube Music with `format = "m4a"` and `bitrate = "disable"` in `keo.toml`.
- Across the local library, 228 owned `.m4a` files were stored at 373–457 kbps instead of 256 kbps (or 128 kbps where YouTube only serves 128 kbps AAC).

## What Didn't Work
- Relying on `yt-dlp`'s default stream selection with `--extract-audio --audio-format m4a --audio-quality 0` and omitting `SpotdlSettings.bitrate`: `yt-dlp` ranks YouTube's 48 kHz Opus (`bestaudio`) above 128 kbps AAC and only grabs native `m4a` when `-f` prefers `ext=m4a`; otherwise FFmpeg re-encodes the Opus stream into AAC at maximum `-q:a 0` (~450+ kbps).

## Solution
1. Prefer native YouTube streams in `build_yt_dlp_args()` (`src/keo/youtube_dl.py`) when `audio_format` is `"m4a"` or `"opus"` so `yt-dlp` remuxes instead of transcoding:
   - `m4a`: `-f bestaudio[ext=m4a]/bestaudio`
   - `opus`: `-f bestaudio[acodec=opus]/bestaudio`
2. Accept `bitrate: str = "auto"` in `build_yt_dlp_args()` and `download_youtube_audio()` (`src/keo/youtube_dl.py`), forwarding `self._spotdl.settings.bitrate` from `Worker._process_youtube()` (`src/keo/jobs.py`). Map `""`, `"auto"`, and `"disable"` to `"256K"` when `audio_format == "m4a"` (capping fallback transcodes) and `"0"` otherwise, or pass explicit bitrates/levels directly to `--audio-quality`.

3. Target `https://music.youtube.com/watch?v=<video_id>` (not `www.youtube.com`) in `build_yt_dlp_args()` whenever `has_cookies` is `True` and `video_id` is not a synthetic ID, so `yt-dlp` receives YouTube Music Premium 256 kbps `m4a`/`opus` streams (`itag 141`/`774`) rather than 128 kbps (`itag 140`/`251`).

```python
# src/keo/youtube_dl.py (build_yt_dlp_args)
b = (bitrate or "").strip()
if b.lower() in ("", "auto", "disable"):
    audio_quality = "256K" if audio_format == "m4a" else "0"
else:
    audio_quality = b

if audio_format == "m4a":
    args.extend(["-f", "bestaudio[ext=m4a]/bestaudio"])
elif audio_format == "opus":
    args.extend(["-f", "bestaudio[acodec=opus]/bestaudio"])
```

## Why This Works
- YouTube Music Premium serves native 256 kbps AAC in an `m4a` container at 44.1 kHz (`itag 141`), and free YouTube serves 128 kbps AAC (`itag 140`).
- Passing `-f bestaudio[ext=m4a]/bestaudio` selects the native `m4a` stream directly so FFmpeg only remuxes/embeds metadata instead of decoding Opus (48 kHz) and re-encoding it with FFmpeg's native AAC encoder (`Lavf`) at ~453 kbps.
- Capping `--audio-quality` at `"256K"` for `m4a` prevents FFmpeg `-q:a 0` bloat if a track has no native `m4a` stream and falls back to transcoding.
- Re-downloading all 228 affected tracks in `music/` via the updated `download_youtube_audio()` reduced every file to native 256 kbps or 128 kbps AAC (44.1 kHz) and saved 1,054.86 MiB.

## Prevention
- Assert `-f` native stream selection and `--audio-quality` bitrate forwarding in `tests/test_youtube_dl.py` (`test_build_yt_dlp_args_prefers_native_m4a_and_honors_bitrate`).
- Never pass `--audio-quality 0` with `--audio-format m4a` without a native `-f` selector.

## Related Issues
- [yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`](ytdlp-print-requires-no-simulate.md)
