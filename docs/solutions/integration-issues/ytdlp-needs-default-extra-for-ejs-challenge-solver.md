---
title: "yt-dlp requires the [default] extra for yt-dlp-ejs JS challenge solving in Docker"
date: 2026-12-11
last_updated: 2026-12-11
category: integration-issues
module: Packaging & CookieGate
problem_type: integration_issue
component: packaging
symptoms:
  - live_probe() in src/keo/cookies.py failed with "Cookie check failed" and "Remote components challenge solver script (deno) ... were skipped"
  - yt-dlp logged "Signature solving failed" and "Only images are available for download" inside the container even though Deno was installed
root_cause: dependency_omission
resolution_type: config_fix
severity: high
tags: [yt-dlp, yt-dlp-ejs, deno, cookies, docker, pyproject]
---

# `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker

## Problem / Symptom

After removing `spotdl` from `pyproject.toml` and replacing it with `"yt-dlp>=2025.1"`, live `live_probe()` (`src/keo/cookies.py`) and YouTube downloads inside the Docker container failed with:

```
[youtube] [jsc] Remote components challenge solver script (deno) and NPM package (deno) were skipped.
[youtube] fJ9rUzIMcZQ: Signature solving failed: Some formats may be missing.
Only images are available for download.
```

## Root Cause

`spotdl` previously pulled `yt-dlp-ejs` transitively. Plain `"yt-dlp>=2025.1"` on PyPI omits `yt-dlp-ejs`, so even with `/usr/local/bin/deno` present in the container image, `yt-dlp` had no local EJS challenge solver scripts and skipped remote downloads by default.

## Solution

Specify `"yt-dlp[default]>=2025.1"` in `pyproject.toml` so `yt-dlp-ejs` is installed alongside `yt-dlp`.

## Prevention / Guardrail

- Enforced by `test_pyproject_declares_yt_dlp_default_extra_for_ejs` in `tests/test_config.py` (`pyproject.toml` must declare `yt-dlp[default]`, never bare `yt-dlp`).
- Verify `POST /api/settings/cookie/check` and a real download inside the rebuilt Docker container whenever changing `pyproject.toml` or `Dockerfile`.
