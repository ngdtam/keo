---
title: Architecture decisions and invariants from Kéo audit Waves 1 to 3
date: 2026-12-10
category: architecture-patterns
module: Backend, Worker, Auth & SPA Architecture
problem_type: architecture_pattern
component: service_layer
severity: medium
applies_when:
  - "Modifying SQLite schema, FTS5 search, quality upgrades, or DELETE/Recycle behavior"
  - "Changing download worker staging, retries, provider backoff, or subprocess lifecycle"
  - "Updating auth sessions, reverse-proxy trust, SSRF guards, or SSE live updates"
tags: [architecture, sqlite, fts5, worker, security, sse, streaming, quality-tiers]
related_components: [library, jobs, auth, settings, ui]
---

# Architecture decisions and invariants from Kéo audit Waves 1 to 3

## Context
Following a full codebase audit (`DEEP_AUDIT_BENCHMARK.md`) and external research evaluation across database/read performance, download worker reliability, self-hosted security hardening, and UX polish, three implementation waves upgraded Kéo from schema v16 to v19 without adding new Python dependencies. Several design constraints are non-obvious from reading code alone and deliberately reject heavier or unsafe patterns proposed in external research.

## Guidance

### 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18)
- **Do not strip Vietnamese diacritics in `normalize()` (`src/keo/match.py`).** `normalize()` backs persisted `UNIQUE(artist_key, title_key, album_key)` keys in `songs`; diacritic folding merges distinct Vietnamese titles. Rely on SQLite FTS5 `unicode61` in `songs_fts` for diacritic-insensitive search while keeping `normalize()` NFKC-exact.
- **Regular FTS5 table + triggers over `content='songs'`.** Keep `songs_fts` as a regular FTS5 table synced via `songs_fts_ai/ad/au` triggers created in `_ensure_indexes_and_triggers()`. Avoid `content='songs'` external-content FTS5, which corrupts easily when rows are updated out-of-band.
- **File state & safe deletes (`songs.file_state`).** `DELETE /api/library/{kind}/{ident}?scope=file` moves the file to the `.recycle` trash directory under `music_dir`, keeps the `songs` row with `file_state='missing'`, and lets `Library.is_owned()` ignore `'missing'` rows so re-downloads succeed without losing album bookmarks.
- **Ordinal quality upgrades (`_quality_tier()`).** `_is_upgradable()` (`src/keo/web/routes_library.py`) maps formats/bitrates onto an ordered tier scale (`100` lossless `flac`/`wav`/`alac` down to `40`) so `_upgrade_all()` upgrades scanned/jobless low-bitrate tracks without ever downgrading lossless files when target settings are Opus/MP3.
- **Zero-stat reads & cache hygiene.** `_collect_rows()` trusts cached rows (`file_state == 'on_disk'` with `audio_card`/`audio_details` present) without calling `Path.stat()` or `pymediainfo`; `Scan` uses `TAG_SCHEMA_VERSION = 1` fast-path; `audio_info.py` caps its LRU cache at `2048` entries; `housekeep()` prunes orphaned `data/covers/` files via `gc_covers()`.

### 2. Worker Staging, Retries & Process Lifecycle (Wave 2 — Schema v19)
- **Preserve `archive.txt` verification alongside per-job staging.** `Worker._process()` (`src/keo/jobs.py`) passes `output_dir = music/.tmp/job_<id>/` and `audio_format = job.format` to `Spotdl.download()` (when supported by its signature, preserving 3-arg monkeypatched test lambdas in `tests/test_jobs.py`), moves audio + `.lrc` via `_move_staged_audio()`, and removes `music/.tmp/job_<id>/` in `finally:` (plus `_sweep_tmp()` on `Worker.start()`). `list_audio()` skips `.recycle` and `.tmp`. Do not remove `archive.txt` tracking until live tests confirm `spotdl` skips cleanly without it.
- **Keep `status = 'failed'` on first failure for persistent retries.** `Library.schedule_retry()` records `retry_count = retry_count + 1` and microsecond-precision UTC `next_retry_at` while keeping `status = 'failed'` (not `'queued'`) on the first spotDL failure, preserving `test_jobs.py` assertions. `Worker.run_once()` calls `requeue_due_retries(now_iso)` (guarded against `jobs_one_active` unique index collisions).
- **Unified deterministic provider backoff.** Both spotDL and `_process_youtube()` call `_record_provider_error()` and `_reset_backoff()` using `BACKOFF_STEPS = (60, 300, 900, 3600)` without random jitter so `backoff_status()["seconds_remaining"]` stays deterministic for tests.
- **Process-group cleanup.** Real `spotdl` and `yt-dlp` invocations use `run_tracked_subprocess()` (`subprocess.Popen` with `start_new_session=True` on POSIX) so `Worker.stop()` calls `os.killpg(..., SIGTERM -> SIGKILL)` without waiting on `Spotdl._lock`. Note: Windows `runner` uses `proc.terminate()`/`proc.kill()`.
- **Unified synthetic IDs.** Always check non-YouTube catalog IDs with `is_synthetic_id()` (`mb:` and `dz:`) in `src/keo/match.py`.

### 3. Security Controls (Wave 2 — Schema v19)
- **Hybrid `auth_sessions` verification.** Browser logins/setup/credential updates mint random tokens persisted hashed (`SHA-256`) in SQLite `auth_sessions`, revoked immediately on `POST /api/auth/logout`, `update_credentials()`, and `reset_auth_password()`. `is_authorized()` keeps `session_value()` HMAC fallback only so existing unit tests building synthetic cookies directly stay compatible; removing that fallback is safe once unit tests migrate to `create_session()`.
- **Trusted proxy headers & dual-key login throttling.** `create_app()` installs Uvicorn's built-in `ProxyHeadersMiddleware` configured via `KEO_TRUSTED_PROXIES` (default `"127.0.0.1"`), and `_is_https()` checks trusted proxy status before trusting `X-Forwarded-Proto`. `POST /api/auth/login` uses a `2048`-entry `OrderedDict` enforcing `10`/60s per `(IP, username)` and `30`/60s per `IP` (blocking username spray without cross-locking distinct test users at 10 failures).
- **SSRF & CSRF boundaries.** `notify.py` blocks link-local/cloud metadata endpoints (`169.254.0.0/16`, `fe80::/10`, `fd00:ec2::254`, `metadata.google.internal`) while intentionally allowing loopback and RFC1918 LAN URLs for self-hosted media servers. `require_api` rejects cookie-authenticated mutations (`POST`/`PUT`/`PATCH`/`DELETE`) whose `Origin` host differs (`403`), and `disable_query_apikey` in `keo.toml` disables `?apikey=` when needed.

### 4. Real-Time & Playback UX (Wave 3)
- **Snapshot-diff SSE over in-memory pub/sub.** `GET /api/events` (`src/keo/web/routes_api.py`) diffs `_sse_snapshot()` every `2.0s` (with `20s` `: keepalive` and `once=True` for unit tests) instead of maintaining global subscriber queues that risk leaks. On the client (`ui/src/composables/useSidebarState.ts`), `disconnectEvents()` binds `beforeunload` and `pagehide` and runs before `POST /api/auth/logout` in `App.vue` to prevent Chromium aborted-SSE `console.error` failures during navigation or sign-out.
- **Range streaming & batch queue.** `GET /api/library/{kind}/{ident}/stream` serves `FileResponse` guarded by `inside_music(services.music_dir, path)`; `POST /api/downloads/batch` caps batches at `200` items; `charts_country` validates 2-letter ISO codes via `^[A-Z]{2}$` (`CHARTS_COUNTRIES = ("VN", "US", "GB", "JP", "KR", "ZZ")`).

## Why This Matters
Each trade-off preserves existing database keys, test contracts, single-process SQLite simplicity, and zero external broker dependencies while eliminating full-library disk walks, unrevocable sessions, bind-mount save failures, and fragile UI polling.

## When to Apply
- Whenever adding migrations after v19, editing `Worker._process()` fallback/retry flow, modifying `is_authorized()`, or changing SSE navigation/lifecycle hooks in `ui/src/`.

## Related
- [sqlite-schema-indexes-triggers-must-run-after-migrate.md](../database-issues/sqlite-schema-indexes-triggers-must-run-after-migrate.md)
- [atomic-write-single-file-docker-bind-mount.md](../runtime-errors/atomic-write-single-file-docker-bind-mount.md)
- [mv-title-cleaning-without-breaking-editions-or-db-keys.md](../logic-errors/mv-title-cleaning-without-breaking-editions-or-db-keys.md)
- [stale-archive-and-unverified-download-marked-succeeded.md](../logic-errors/stale-archive-and-unverified-download-marked-succeeded.md)
