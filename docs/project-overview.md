# Kéo (`music_project`) — Complete Project Overview

> Generated from the `/graphify` knowledge graph ([graph.json](../graphify-out/graph.json), [GRAPH_REPORT.md](../graphify-out/GRAPH_REPORT.md), [graph.html](../graphify-out/graph.html)) on **2026-12-05**.
> Corpus: **98 files** (~75,516 words: 93 code files, 5 docs) → **1,878 nodes**, **4,961 edges**, **73 communities**, **0 import cycles**.

---

## 1. Executive Overview & Tech Stack

**Kéo** (`keo` v0.1.0) is a self-hosted music discovery, library management, and automated downloading web application. It discovers tracks via **YouTube Music** (`ytmusicapi`) and **Deezer Public API**, tracks your YouTube Music listening history, watched playlists, and followed artists, and downloads audio files locally using **spotDL** with an automatic **yt-dlp** native YouTube fallback and **LRCLIB** synced lyrics fetching.

| Layer | Technology |
|---|---|
| **Backend** | Python `>=3.11,<3.16`, FastAPI `>=0.115,<1`, Uvicorn, Pydantic, `python-multipart` |
| **Database** | SQLite (single connection, WAL mode, schema v16) + FTS5 (`unicode61`) full-text index |
| **Catalogs & Metadata** | `ytmusicapi`, Deezer Public API (zero-auth), `pymediainfo` (`libmediainfo`), `mutagen`, LRCLIB |
| **Downloaders** | `spotdl>=4.6,<5` (primary, Spotify metadata + YouTube audio) + `yt-dlp` (native fallback/direct) |
| **Frontend SPA** | Vue 3 (`^3.5.0`), Vue Router (`^4.5.0`), Nuxt UI v4 (`@nuxt/ui@^4.0.0`), Tailwind CSS v4, Lucide icons, Vite + TypeScript, compiled into `src/keo/web/ui_dist/` |
| **Testing** | `pytest` + `httpx`/`TestClient` (unit & API tests in `tests/`), Playwright (`e2e/smoke.spec.ts`, `e2e/ui-polish.spec.ts`) |
| **Deployment & CI** | Docker (`Dockerfile`, `compose.yaml`, `compose.dev.yaml`), GitHub Actions (`.github/workflows/ci.yml`, `publish.yml`) |
| **CLI Entrypoint** | `keo-reset-password` (`keo.reset_password:main`) |

---

## 2. System Architecture

```mermaid
flowchart LR
    subgraph Client["Frontend SPA (ui/src/)"]
        UI["Vue 3 + Nuxt UI v4\n(11 Pages, 3 Shared Components)"]
    end

    subgraph Web["FastAPI Web Layer (src/keo/web/)"]
        Auth["auth.py & deps.py\n(3-Way API Key + HMAC Cookie)"]
        Routes["routes_api / library / queue\nbrowse / search / settings"]
    end

    subgraph Core["Core Services (src/keo/)"]
        Lib[("Library\n(SQLite WAL + FTS5)")]
        Worker["Worker Thread\n(jobs.py)"]
        Sched["Scheduler Thread\n(history.py)"]
        Gate["CookieGate\n(cookies.py)"]
        Scan["Scanner & Organizer\n(scan.py, audio_info.py)"]
        Recycle["Recycle Bin\n(recycle.py)"]
        Sys["System & Notify\n(system.py, notify.py)"]
    end

    subgraph External["External APIs & Binaries"]
        YTM["YouTube Music\n(ytmusicapi)"]
        DZ["Deezer Public API"]
        Spot["spotDL CLI"]
        YTDLP["yt-dlp + Mutagen\n+ LRCLIB"]
        Hooks["Webhooks / Navidrome\nJellyfin / Plex"]
    end

    UI <-->|"JSON / Form HTTP"| Auth --> Routes
    Routes <--> Lib
    Routes --> Worker
    Routes --> YTM
    Routes --> DZ
    Routes --> Scan
    Routes --> Recycle
    Routes --> Sys
    Sched -->|"Daily / 60s tick"| YTM
    Sched --> Lib
    Sched --> Worker
    Sched --> Scan
    Sched --> Recycle
    Sched --> Sys
    Worker --> Gate
    Worker -->|"Primary"| Spot
    Worker -->|"Fallback / Direct"| YTDLP
    Worker --> Lib
    Worker -->|"on_success / on_failure"| Hooks
```

---

## 3. Knowledge Graph Structural Insights

### Top 10 God Nodes (Most Connected Abstractions)
| Rank | Node | Edges | Role |
|---:|---|---:|---|
| 1 | `Library` ([src/keo/library.py](../src/keo/library.py)) | 133 | Central SQLite persistence hub bridging 28+ communities (betweenness `0.069`) |
| 2 | `SpotdlSettings` ([src/keo/config.py](../src/keo/config.py)) | 83 | Immutable download/audio configuration passed across CLI, worker, cookie gate, and settings UI |
| 3 | `get_services()` ([src/keo/web/deps.py](../src/keo/web/deps.py)) | 82 | FastAPI dependency-injection container providing `Library`, `Worker`, `Catalog`, `Deezer`, `CookieGate`, `Settings` |
| 4 | `Worker` ([src/keo/jobs.py](../src/keo/jobs.py)) | 49 | Single-thread download orchestrator with fallback and provider backoff |
| 5 | `Catalog` ([src/keo/catalog.py](../src/keo/catalog.py)) | 47 | Thread-safe `ytmusicapi` wrapper with hot-reload (`use()`) |
| 6 | `apiPostJson()` ([ui/src/api.ts](../ui/src/api.ts)) | 45 | Primary frontend mutation transport |
| 7 | `ConfigError` ([src/keo/config.py](../src/keo/config.py)) | 42 | Validation exception shared across config loading and settings API |
| 8 | `run_pull()` ([src/keo/history.py](../src/keo/history.py)) | 30 | Listening history pull & review-queue ingestion pipeline |
| 9 | `Job` ([src/keo/library.py](../src/keo/library.py)) | 29 | Download job record dataclass |
| 10 | `Spotdl` ([src/keo/spotdl_cmd.py](../src/keo/spotdl_cmd.py)) | 28 | Subprocess runner for `spotdl` lookup and download |

### Hyperedges (Cross-Cutting Pipelines)
1. **Download Pipeline & Fallback Flow**: `Worker` (`jobs.py`) + `CookieGate` (`cookies.py`) + `match.py` + `spotdl_cmd.py` + `youtube_dl.py`.
2. **Daily Scheduled Maintenance & Sync Pipeline**: `Scheduler` (`history.py`) + `scan.py` + `recycle.py` + `system.py` + `catalog.py`.

### Surprising Connections
- `test_first_run_setup_api_and_ytm_hot_reload()` --uses--> `Catalog` [INFERRED] (`tests/test_first_run_setup.py` → `src/keo/catalog.py`)
- `test_setup_remember_false_omits_max_age()` --uses--> `Catalog` [INFERRED] (`tests/test_first_run_setup.py` → `src/keo/catalog.py`)
- `test_setup_spa_redirects()` --uses--> `Catalog` [INFERRED] (`tests/test_first_run_setup.py` → `src/keo/catalog.py`)
- `test_ytm_oauth_requires_client_credentials_and_unconfigured_search_returns_502()` --uses--> `Catalog` [INFERRED] (`tests/test_first_run_setup.py` → `src/keo/catalog.py`)
- `test_current_premium_choice_without_a_cookie_file_is_shown()` --uses--> `SpotdlSettings` [INFERRED] (`tests/test_web_settings.py` → `src/keo/config.py`)

### Architecture Health & Open Questions
- **Import Cycles**: None detected (`0`).
- **Low-Cohesion Frontend Pages**: `LibraryPage.vue` (cohesion `0.0249`, 99 nodes) and `ReviewPage.vue` (cohesion `0.04`, 51 nodes) are the largest single-file UI modules and natural candidates if future splitting into composables/subcomponents is desired.
- **Graph Diagnostics**: 301 dangling-endpoint edges (external/builtin references), 1 self-loop, 196 collapsed (directed) / 199 collapsed (undirected) edges (primarily repeated YAML keys in `.github/workflows/`), and a minor tree-sitter syntax warning at line 12 of `ui/src/components/SongList.vue`.
- **Suggested Questions from Graph**:
  - Why does `Library` connect `Library SQLite & FTS Internals` across 28 other communities (betweenness `0.069`)?
  - Are the 39 inferred relationships involving `Library` (e.g., with `is_due()` and `run_pull()`) accurate?
  - Should `Library Page UI` (cohesion `0.0249`) or `Audio Metadata & Disk Scan` (cohesion `0.0548`) be split into smaller, more focused modules?
  - Why does `SpotdlSettings` bridge `spotDL Command Builder` across 11 other communities (betweenness `0.028`)?

---

## 4. Backend Modules Reference (`src/keo/`)

### Entrypoints & Core Records
- [src/keo/main.py](../src/keo/main.py): `build_app()` FastAPI factory (`uvicorn --factory keo.main:build_app`). Loads `Settings`, initializes `Library`, `Spotdl`, `CookieGate`, `Worker`, `Catalog`, `Deezer`, and `Scheduler`, wires `_on_success()` (media server refresh) and `_on_failure()` (webhook notification), and manages `Worker` + `Scheduler` lifecycle in FastAPI `lifespan()`.
- [src/keo/reset_password.py](../src/keo/reset_password.py): `reset_password()`, `main()` (`keo-reset-password` CLI). Resets admin password in `keo.db` back to `KEO_TOKEN` (if set) or clears password to re-open `/setup`, preserving library data and API key.
- [src/keo/records.py](../src/keo/records.py): Immutable shared dataclasses `SongRow`, `PlaylistRef`, `MoodRef`, `HistoryItem` with `.primary_artist()` and `.all_artists()`.

### Configuration & Cookie Gate
- [src/keo/config.py](../src/keo/config.py):
  - `load_settings()` reads environment variables (`KEO_TOKEN`, `KEO_USERNAME`, `KEO_API_KEY`, `KEO_RESET_PASSWORD`, `KEO_MUSIC_DIR`, `KEO_DATA_DIR`, `KEO_CONFIG`, `KEO_YTM_AUTH`, `KEO_YTM_CLIENT_ID`, `KEO_YTM_CLIENT_SECRET`, `TZ`) and `keo.toml`. Prefers `data/browser.json` over `KEO_YTM_AUTH`.
  - `SpotdlSettings` & `Settings` dataclasses with strict validation (`ConfigError`) for formats, bitrates, audio/lyrics providers, OAuth fields, and file existence.
  - In-place `keo.toml` writers: `apply_choice()`, `save_choice()`, `save_cookie_file()`, `save_recycle_days()`, `save_integrations()`.
  - Offline checks: `auth_gaps()`, `cookie_ready()`, `is_premium()`.
- [src/keo/cookies.py](../src/keo/cookies.py):
  - `CookieGate`, `ProbeResult`, `live_probe()`, `classify()`, `settings_are_premium()`.
  - Probes YouTube Music via `yt_dlp` against `PROBE_URL` to classify `cookies.txt` as `premium` (formats `141`/`774`), `free`, `expired`, or `unknown`.
  - Caches valid premium checks for 30 minutes (`FRESH_SECONDS = 1800`) and blocks premium downloads (`opus`/`m4a` or `bitrate = "disable"`) when cookies are missing, expired, or non-Premium.

### Music Catalogs
- [src/keo/catalog.py](../src/keo/catalog.py):
  - `open_ytmusic()` supports browser headers JSON or OAuth JSON (`refresh_token` + `OAuthCredentials`).
  - `Catalog` wraps `YTMusic` with an `RLock` and supports thread-safe hot-reloading (`use(ytm)`, `is_configured()`).
  - Operations: `search()`, `suggestions()`, `charts()` (Vietnam `VN` daily/weekly/videos), `moods()`, `mood_playlists()` (raw `FEmusic_moods_and_genres_category` browse to avoid `ytmusicapi` crashes), `playlist()` (supports Liked Music `LM`/`liked`), `find_artist()`, `artist_releases()` (top songs + up to 3 singles + up to 2 albums), `radio()`, `history()`.
- [src/keo/deezer.py](../src/keo/deezer.py):
  - Zero-auth, rate-limited (`0.12s` min interval) Deezer Public API client returning `ReleaseGroup` and `MBTrack` dataclasses plus `synthetic_mb_id()` (`mb:...`).
  - Operations: `artist_release_groups()`, `release_group_tracks()`, `search_albums()`, `search_tracks()`.

### Filesystem, Media Info, Recycle Bin & System
- [src/keo/scan.py](../src/keo/scan.py): Walks `music_dir` (ignoring `.recycle`), guards against wiping DB paths on empty mounts, indexes single files (`scan_file()`), reads `mutagen` tags (`artist`, `title`, `album`, `albumartist`, `tracknumber`, `discnumber`, `WOAS` Spotify ID, cover art) with `Artist - Title` filename fallback, caches `AudioView`, and previews/applies `output_template` renames (`plan_organize()`, `organize_library()`, moving `.lrc` sidecars and pruning empty dirs).
- [src/keo/audio_info.py](../src/keo/audio_info.py): Parses codec, profile, bitrate (with Ogg Opus container fallback), sample rate, channels, bit depth, and duration via `pymediainfo`, and extracts embedded cover art (`APIC`, `covr`, FLAC `Picture`) via `mutagen`.
- [src/keo/recycle.py](../src/keo/recycle.py): Soft-deletes audio files and `.lrc` sidecars into `music/.recycle/` with collision-safe timestamps, path-traversal protection (`_safe_entry()`), single-file restore + `scan_file()` re-index, permanent delete, empty trash, and retention-based `cleanup_recycle()`.
- [src/keo/system.py](../src/keo/system.py): Online SQLite backup (`keo.db`, `archive.txt`, `keo.toml`) into `data/backups/YYYY-MM-DD` (retains last 4), PyPI update checks (`yt-dlp`, `ytmusicapi`, `spotdl`, `pymediainfo`), and `run_health_checks()` (YTM auth, cookies, API key length, music dir writability/free space, `ffmpeg`, package versions, last history pull, worker backoff).
- [src/keo/notify.py](../src/keo/notify.py): `send_notification()` (POST webhook for Discord, ntfy, Gotify, or generic JSON on download failure) and `trigger_media_refresh()` (HTTP GET to refresh Navidrome/Subsonic, Jellyfin, or Plex on download success).

---

## 5. Data Model & SQLite Schema (`src/keo/library.py`)

Kéo persists all state in `data/keo.db` (SQLite WAL mode, schema **v16**, serialized via `Library._lock`).

| Table | Purpose & Key Columns |
|---|---|
| `songs` | Owned & bookmarked library tracks: `id, video_id, artist_key, title_key, spotify_id, artist, title, audio_path, audio_mtime, audio_size, audio_card, audio_details, has_cover, album, album_key, album_artist, mb_release_group_id, cover_url, album_type, track_number, disc_number`. Unique on `(artist_key, title_key, album_key)`. |
| `songs_fts` | Disposable FTS5 (`unicode61`) virtual index over `(artist, title, album)` keyed by `songs.id`. |
| `jobs` | Download queue & history: `id, video_id, artist, title, spotify_url, spotify_id, status ('queued'|'running'|'succeeded'|'failed'), source ('manual'|'history'|'review'|'library'|'youtube'), error, created_at, updated_at, format, premium`. Partial unique index `jobs_one_active` on `video_id WHERE status IN ('queued','running')`. |
| `review` | Pending triage queue: `video_id, heard_artist, heard_title, candidate_artist, candidate_title, spotify_url, spotify_id, reason ('pending'|'close_match'|'weak_match'|'no_metadata'), created_at, source_type, source_label, played_label, thumbnail_url`. |
| `dismissed` | Permanently ignored tracks (`video_id, artist, title, created_at`) skipped by future syncs. |
| `watched_playlists` | Synced YouTube Music playlists (`playlist_id, title, auto_queue, last_synced_at, created_at`). |
| `followed_artists` | Followed YouTube Music artists (`channel_id, name, auto_queue, last_synced_at, created_at`). |
| `history_pulls` & `history_items` | Listening history pull runs and individual played track records. |
| `events` | Activity audit log (`id, created_at, song, kind, detail`). |
| `scheduled_tasks` | Last-run timestamps and intervals for `history_pull`, `library_scan`, `recycle_sweep`, `housekeeping`, `backup`, `search_reindex`. |
| `auth_user` | Single row (`id = 1`): `username, password_hash (PBKDF2-HMAC-SHA512), salt, api_key, api_key_rotated, session_secret, updated_at`. |

---

## 6. Download Pipeline & Fallback Strategy

Managed by `Worker` ([src/keo/jobs.py](../src/keo/jobs.py)), a single-threaded sequential queue:

1. **Submission & Guards**: `submit(..., allow_missing=False)` checks `_is_owned_for_submit()` (allowing downloads for bookmarked rows with `audio_path=None` when `allow_missing=True`), verifies `MIN_FREE_BYTES = 100 MB` disk space, and enforces `CookieGate` on all premium download paths (including `source == "youtube"`).
2. **Spotify Lookup & Matching**: Calls `Spotdl.lookup()` ([src/keo/spotdl_cmd.py](../src/keo/spotdl_cmd.py)) and evaluates candidate similarity using [src/keo/match.py](../src/keo/match.py) (`normalize()` NFKC casefold stripping `feat.`/`ft.` + punctuation, exact title + word-boundary artist overlap, and `edition_flags()` for `live`/`remix`/`cover`/`karaoke`/`instrumental`/`sped up`/`nightcore`).
3. **Primary Download (`spotdl`)**: Prunes stale `archive.txt` entries ([src/keo/archive.py](../src/keo/archive.py)) if no audio file exists on disk, runs `spotdl` with isolated `HOME` (`data/spotdl-home`), pairing `https://music.youtube.com/watch?v={video_id}|{spotify_url}` when a real YouTube ID is present (or `{spotify_url}` alone for `mb:`/absent IDs).
4. **Automatic `yt-dlp` Fallback & Direct YouTube**: Triggered when `source == "youtube"`, Spotify has no metadata or a weak match, spotDL exits 0 without producing an audio file, or spotDL fails after a 120s retry.
   - Uses [src/keo/youtube_dl.py](../src/keo/youtube_dl.py) (`--no-simulate --print after_move:filepath --extract-audio --embed-metadata --embed-thumbnail`), enforcing `max_fallback_duration` on automatic fallback (not direct YouTube).
   - Uses `ytsearch1:{artist} - {title}` when `video_id` is empty or starts with `mb:`.
   - Writes `mutagen` tags (`artist`, `title`, `album`, `albumartist`, `tracknumber`, `discnumber`) and optionally fetches synced `.lrc` lyrics via `fetch_lrclib_lrc()` (`lrclib.net`, zero-key).
5. **Verification, Backoff & Callbacks**: Refuses to mark a job `succeeded` if `music_dir` is set and no audio file exists on disk; logs resolution path (`spotdl`, `youtube-fallback`, `youtube-direct`) to `events`; applies exponential provider backoff (`60s, 300s, 900s, 3600s`) on HTTP 429 / rate limits / expired cookies; triggers `on_success` (media server refresh) or `on_failure` (webhook).

---

## 7. Background Automation & Scheduling (`src/keo/history.py`)

`Scheduler` ticks every 60 seconds and executes daily jobs at `history_hour` (default `22:00` local `TZ`):
- **Daily Library Scan** (`scan()`) — reconciles disk files, tags, and missing paths.
- **Recycle Bin Sweep** (`cleanup_recycle()`) — removes trashed files older than `recycle_days`.
- **Database Housekeeping** (`housekeep()`) — trims history pulls/events older than 30 days and finished jobs beyond 500.
- **Watched Playlists Sync** (`sync_watched_playlists()`) — diffs playlists against library, sending unseen tracks to Review or auto-queuing (falling back to Review if `CookieGate` blocks).
- **Followed Artists Sync** (`sync_followed_artists()`) — checks new releases and adds unseen tracks to Review or auto-queues.
- **YouTube Music History Pull** (`run_pull()`) — pulls `Today`, `Yesterday`, `This week` shelves with live `HistoryProgress` tracking (`try_start_fetching()` prevents concurrent pulls).
- **Weekly Backup** (`backup_data()`) — snapshots DB, archive, and config.

---

## 8. Authentication, Onboarding & Security

Implemented in [src/keo/web/auth.py](../src/keo/web/auth.py), [src/keo/web/deps.py](../src/keo/web/deps.py), and [src/keo/web/routes_api.py](../src/keo/web/routes_api.py):
- **3-Way API Key + Session Cookie**: `is_authorized()` accepts `?apikey=`, `X-Api-Key`, `Authorization: Bearer <key>`, or HMAC-signed `keo_session` cookie (`secure=True` over HTTPS).
- **Brute-Force Protection**: `POST /api/auth/login` rate-limits at 10 failed attempts / 60s per `(IP, username)`.
- **Password Storage**: PBKDF2-HMAC-SHA512 with per-user salt; `POST /api/auth/credentials` requires `current_password`.
- **First-Run Onboarding**: When `library.needs_setup()` is true, SPA routes redirect (`303`) to `/setup`. Unauthenticated SPA routes redirect to `/login`.

---

## 9. Complete HTTP / REST API Surface (`src/keo/web/`)

| Domain | Endpoints | Router Module |
|---|---|---|
| **System & Dashboard** | `GET /ping`, `GET /api/system/status`, `GET /api/dashboard` | `app.py`, `routes_api.py` |
| **Auth & Setup** | `GET /api/auth/status`, `POST /api/auth/setup`, `POST /api/auth/login`, `POST /api/auth/logout`, `POST /api/auth/credentials`, `POST /api/auth/api-key/reset` | `routes_api.py` |
| **Search & Browse** | `GET /api/search` (`source=deezer\|musicbrainz\|ytm`), `GET /api/suggestions`, `GET /api/charts`, `GET /api/moods`, `GET /api/moods/{params}`, `GET /api/playlists/{playlist_id}`, `GET /api/songs/{video_id}/radio` | `routes_search.py`, `routes_browse.py` |
| **Library & Songs** | `GET /api/library` (filters, FTS5 search, sort, `view=all\|albums\|non-albums`, pagination), `GET /api/library/{kind}/{ident}`, `DELETE /api/library/{kind}/{ident}` (`scope=file\|library`), `GET /api/library/{kind}/{ident}/cover` (+ `ETag`/`304`), `POST /api/library/song/{ident}/link`, `POST /api/library/tracks`, `POST /api/library/albums`, `POST /api/library/albums/sync`, `GET /api/library/release-group/{rg_id}/tracks`, `POST /api/library/spotify/{spotify_id}/download`, `POST /api/library/video/{video_id}/download`, `POST /api/library/redownload-missing`, `POST /api/library/upgrade-all`, `POST /api/library/rescan`, `POST /api/library/bulk`, `GET /api/library/artist-check`, `POST /api/library/{kind}/{ident}/check-album` | `routes_api.py`, `routes_library.py` |
| **Organize & Trash** | `GET /api/library/organize/preview`, `POST /api/library/organize`, `GET /api/library/trash`, `POST /api/library/trash/restore`, `DELETE /api/library/trash/{name}`, `DELETE /api/library/trash` | `routes_api.py`, `routes_library.py` |
| **Downloads, Review & Discovery** | `POST /api/downloads`, `GET /api/review`, `GET /api/review/full`, `GET /api/review/{video_id}/candidates`, `POST /api/review/{video_id}/pick`, `POST /api/review/{video_id}/download`, `POST /api/review/{video_id}/download-youtube`, `POST /api/review/{video_id}/dismiss`, `GET /api/review/dismissed`, `DELETE /api/review/dismissed/{video_id}`, `POST /api/review/bulk-download`, `POST /api/review/bulk-dismiss`, `POST /api/history/pull`, `GET /api/history/status`, `POST /api/review/playlists`, `POST /api/review/playlists/sync`, `DELETE /api/review/playlists/{playlist_id}`, `POST /api/review/artists`, `POST /api/review/artists/sync`, `DELETE /api/review/artists/{channel_id}`, `GET /api/activity`, `GET /api/jobs`, `POST /api/jobs/{job_id}/retry`, `GET /jobs` | `routes_api.py`, `routes_queue.py` |
| **Settings & Maintenance** | `GET /api/settings`, `POST /api/settings`, `POST /api/settings/ytm`, `POST /api/settings/cookie`, `POST /api/settings/cookie/check`, `POST /api/settings/integrations`, `POST /api/settings/backup`, `POST /api/settings/check-updates`, `POST /api/settings/tasks/{name}/run` | `routes_api.py`, `routes_settings.py` |

---

## 10. Frontend SPA (`ui/src/`)

Built with Vue 3, Vue Router, Nuxt UI v4 (`@nuxt/ui`), and Tailwind CSS v4 into `src/keo/web/ui_dist/`:

- **Shell & Shared**:
  - [ui/src/App.vue](../ui/src/App.vue) & [ui/src/composables/useSidebarState.ts](../ui/src/composables/useSidebarState.ts): Collapsible `UDashboardSidebar`, live badge counts (`Review`, `Activity`, `Settings` warning), `Cmd+K` search shortcut, color mode switcher, sign-out.
  - [ui/src/api.ts](../ui/src/api.ts): Typed fetch wrappers (`apiGet`, `apiPostJson`, `apiPostForm`, `apiDelete`, `parseErrorDetail`).
  - [ui/src/components/SongList.vue](../ui/src/components/SongList.vue), [ui/src/components/AlbumDetailSlideover.vue](../ui/src/components/AlbumDetailSlideover.vue), [ui/src/components/SourceBadge.vue](../ui/src/components/SourceBadge.vue).
- **Pages (11 Views)**:
  - `SetupPage.vue` (`/setup`) — 2-step first-run onboarding wizard (`UStepper`: account creation + YTM auth & optional Premium cookies).
  - `LoginPage.vue` (`/login`) — Username/password sign-in with "Remember me".
  - `HomePage.vue` (`/`) — Dashboard KPIs (Review, Library size/missing, Jobs & attention list, auth/config warnings).
  - `LibraryPage.vue` (`/library`) — `Albums` / `Non-albums` tabs, virtualized Grid (adjustable cover size slider) & List views, filters (`All`, `Missing`, `Upgradable`, `Unmatched`), FTS search, bulk actions, `AlbumDetailSlideover`, and Artist Check `USlideover` (Deezer + YTM fallback).
  - `SongDetailPage.vue` (`/library/:kind/:ident`) — Audio MediaInfo spec card, cover art, file/Spotify/Video IDs, manual YTM linking for unmatched files, trash/remove modal, per-song job history with expandable spotDL logs.
  - `OrganizePreviewPage.vue` (`/library/organize/preview`) — Preview and apply `output_template` file renames.
  - `TrashPage.vue` (`/library/trash`) — Soft-deleted files table with Restore, Delete permanently, and Empty trash.
  - `SearchPage.vue` (`/search`) — Deezer / YouTube Music source toggle, debounced YTM suggestions, Deezer album grid + track slideover, song list.
  - `BrowsePage.vue` (`/charts`, `/moods`, `/moods/:params`, `/playlists/:id`, `/songs/:videoId/radio`) — Multi-mode YTM explorer.
  - `ReviewPage.vue` (`/review`, `/review/:videoId/pick`) — Live-polling history pull bar, filter chips, multi-select batch bar, spotDL/YouTube/Pick-match/Hide/Ignore actions, Ignored slideover, Watched playlists & Followed artists management.
  - `ActivityPage.vue` (`/activity`) — Auto-polling download jobs table (retry + error details) and activity events log.
  - `SettingsPage.vue` (`/settings`) — Security/API key, YTM auth & cookies, System health/backups/updates, Scheduled tasks manual triggers, Audio & spotDL button groups, Integrations & Recycle bin retention.

---

## 11. Deployment, Testing & CI/CD

- **Docker**: [Dockerfile](../Dockerfile) builds the frontend and Python package with `libmediainfo` and `ffmpeg`. [compose.yaml](../compose.yaml) mounts `music/`, `data/`, `keo.toml` and loads optional `.env` overrides; [compose.dev.yaml](../compose.dev.yaml) builds locally.
- **Unit & API Tests (`tests/`)**: Comprehensive `pytest` suite (`conftest.py`, `fakes.py`, `test_catalog.py`, `test_config.py`, `test_cookies.py`, `test_deezer.py`, `test_first_run_setup.py`, `test_history.py`, `test_jobs.py`, `test_library.py`, `test_main.py`, `test_match.py`, `test_notify.py`, `test_recycle.py`, `test_scan.py`, `test_settings.py`, `test_spotdl_cmd.py`, `test_system.py`, `test_web_*`, `test_youtube_dl.py`).
- **E2E Tests (`e2e/`)**: Playwright tests (`smoke.spec.ts`, `ui-polish.spec.ts`) configured via [playwright.config.ts](../playwright.config.ts).
- **CI/CD**: [.github/workflows/ci.yml](../.github/workflows/ci.yml) runs tests on push/PR/schedule; [.github/workflows/publish.yml](../.github/workflows/publish.yml) builds and publishes container images after tests pass.
