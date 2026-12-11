---
title: Atomic temp-file writes fail on single-file Docker bind mounts (keo.toml)
date: 2026-12-10
last_updated: 2026-12-10
category: runtime-errors
module: Configuration & Docker Runtime
problem_type: runtime_error
component: infrastructure
symptoms:
  - "Saving settings in Docker fails with \"keo.toml could not be saved: [Errno 13] Permission denied: '/config/.keo.toml.<rand>.tmp'\""
  - "os.replace() onto a Linux single-file bind mount raises EBUSY (Errno 16)"
root_cause: config_error
resolution_type: code_fix
severity: high
tags: [docker, bind-mount, atomic-write, keo-toml, permissions, settings]
related_components: [config, settings]
---

# Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)

## Problem
Updating settings in the running Docker container (`POST /api/settings`, `save_choice()`, `save_cookie_file()`, `save_recycle_days()`, `save_charts_country()`, `save_integrations()`) failed with `[Errno 13] Permission denied: '/config/.keo.toml.<rand>.tmp'`, blocking all persistent UI configuration changes inside Docker.

## Symptoms
- Clicking any Settings button (such as **Charts country** or format toggles) returned HTTP 500 with `keo.toml could not be saved: [Errno 13] Permission denied: '/config/.keo.toml.*.tmp'`.
- Inside the running container, `id` showed `uid=501` (`${PUID}:${PGID}`) while `/config` was owned by `keo:keo` (`uid=1000`, `drwxr-xr-x`) and `/config/keo.toml` had host bind-mount permissions `-rwxrwxrwx`.

## What Didn't Work
- Unconditionally using `tempfile.NamedTemporaryFile(dir=path.parent, ...)` + `os.replace(tmp_path, path)` inside `atomic_write_bytes()` (`src/keo/config.py`):
  1. When `PUID != 1000`, `/config` is not writable by the container user (`EACCES`).
  2. Even when `PUID == 1000` (directory writable), Linux forbids `rename`/`os.replace` across the single-file Docker bind mount configured in `compose.yaml` (`KEO_CONFIG_PATH` mapped to `/config/keo.toml`) and raises `EBUSY`.

## Solution
Updated `atomic_write_bytes()` in `src/keo/config.py` to attempt the atomic temp-file + `fsync` + `os.replace` path first, and catch `OSError` when `exc.errno in (errno.EACCES, errno.EPERM, errno.EBUSY, errno.EXDEV)` on an existing file (`path.is_file()`), falling back to an in-place `fsync`'d write (`open(path, "wb")` + `flush()` + `os.fsync()`) while unlinking any partial temp file in `finally:`:

```python
# src/keo/config.py
except OSError as exc:
    if exc.errno not in (errno.EACCES, errno.EPERM, errno.EBUSY, errno.EXDEV) or not path.is_file():
        raise
    # Single-file Docker bind mounts disallow sibling temp creation or os.replace(EBUSY); overwrite in place.
    with open(path, "wb") as dst:
        dst.write(data)
        dst.flush()
        os.fsync(dst.fileno())
```

Verified with `test_atomic_write_bytes_falls_back_in_place_for_single_file_bind_mounts` in `tests/test_config.py` and live inside `music_project-keo-1` (`uid=501` writing `/config/keo.toml`).

## Why This Works
The host bind mount grants direct write permission on the mounted inode (`/config/keo.toml`) even when the container's parent `/config` directory belongs to the build-time `keo` user (`uid=1000`) or when the kernel mount table forbids unlinking/renaming the mount point itself (`EBUSY`). Regular directory paths (like `data/cookies.txt` or host `keo.toml` edits) still use the crash-atomic `os.replace` path.

## Prevention
- Whenever writing to a path that may be mounted as a single file in `compose.yaml` (`/config/keo.toml`), use `atomic_write_bytes()` rather than bare `NamedTemporaryFile` + `os.replace`.
- Trade-off to keep in mind: the in-place bind-mount fallback is `fsync`'d, not rename-atomic across an abrupt mid-write crash.

## Related Issues
- [compose.yaml](../../../compose.yaml)
- [src/keo/config.py](../../../src/keo/config.py)
