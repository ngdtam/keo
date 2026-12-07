# Kéo Feature & Function Inventory

Read this file before adding, changing, or removing code so existing features, routes, and database contracts are not accidentally broken or duplicated.

---

## 1. Entry Points & Runtime (`src/keo/`)

| Module | Functions / Classes | Responsibility |
|---|---|---|
| `src/keo/main.py` | `build_app()` | FastAPI factory (`uvicorn --factory keo.main:build_app`). Loads `Settings`, initializes `Library`, `Spotdl`, `CookieGate`, `Worker`, `Catalog`, `Scheduler`, wires webhook/media-refresh callbacks, and starts/stops `Worker` + `Scheduler` in app lifespan. |
| `src/keo/reset_password.py` | `reset_password()`, `main()` | CLI command (`keo-reset-password`). Resets password in `keo.db` back to `KEO_TOKEN` (if set) or clears password to re-open `/setup`, preserving library data and API key. |
| `src/keo/records.py` | `SongRow`, `PlaylistRef`, `MoodRef`, `HistoryItem` | Immutable dataclasses shared across catalog, history, and library modules. |

---

## 2. Configuration & Auth Gate (`src/keo/config.py`, `src/keo/cookies.py`)

| Module | Functions / Classes | Responsibility |
|---|---|---|
| `src/keo/config.py` | `SpotdlSettings`, `Settings`, `ConfigError`, `load_settings()` | Reads environment variables (`KEO_TOKEN`, `KEO_USERNAME`, `KEO_API_KEY`, `KEO_RESET_PASSWORD`, `KEO_MUSIC_DIR`, `KEO_DATA_DIR`, `KEO_CONFIG`, `KEO_YTM_AUTH`, `KEO_YTM_CLIENT_ID`, `KEO_YTM_CLIENT_SECRET`, `TZ`) and `keo.toml`. Prefers `data/browser.json` over `KEO_YTM_AUTH`. Validates enum choices, bitrates, audio/lyrics providers, OAuth fields, and file existence. |
| `src/keo/config.py` | `auth_gaps()`, `cookie_ready()`, `is_premium()`, `apply_choice()`, `save_choice()`, `save_cookie_file()`, `save_recycle_days()`, `save_integrations()` | Validates YouTube Music browser/OAuth JSON fields without network calls; persists single-button `SpotdlSettings` edits, `cookie_file`, `recycle_days`, `notify_url`, and `media_refresh_url` in place into `keo.toml`. |
| `src/keo/cookies.py` | `CookieGate`, `live_probe()`, `classify()`, `settings_are_premium()` | Probes YouTube Music via `yt_dlp` against `PROBE_URL` to classify `cookies.txt` as `premium` (formats `141`/`774`), `free`, `expired`, or `unknown`. Caches valid premium checks for 30 minutes (`FRESH_SECONDS = 1800`) and blocks premium downloads (`opus`/`m4a` or `bitrate = "disable"`) when cookies are missing, expired, or non-Premium. |

---

## 3. Catalogs (`src/keo/catalog.py`, `src/keo/deezer.py`)

### YouTube Music Catalog (`src/keo/catalog.py`)

| Function / Method | Responsibility |
|---|---|
| `open_ytmusic(auth_path, client_id, client_secret)` | Opens `YTMusic` using browser headers JSON or OAuth JSON (`refresh_token` + `OAuthCredentials`). |
| `Catalog.is_configured()`, `Catalog.use(ytm)` | Thread-safe hot-swap, `RLock`-serialized `YTMusic` requests, and status check for the `YTMusic` client. |
| `Catalog.search(query)` | Searches YouTube Music songs (`filter="songs"`, limit 20). |
| `Catalog.suggestions(query)` | Fetches search autocomplete suggestions. |
| `Catalog.charts()` | Fetches Vietnam (`VN`) charts (`daily`, `weekly`, `videos` carousels). |
| `Catalog.moods()` | Fetches mood and genre categories grouped by section. |
| `Catalog.mood_playlists(params)` | Fetches playlists for a mood/genre category (uses raw `browse` request on `FEmusic_moods_and_genres_category` to avoid `ytmusicapi` crashes on song/video shelves). |
| `src/keo/catalog.py` | `Catalog.playlist(playlist_id, *, limit=100)` | Fetches a playlist (configurable `limit`, `None`/`0` for all tracks) or Liked Music (`LM` / `liked` via `get_liked_songs`). |
| `Catalog.find_artist(query)` | Searches top artist match (`filter="artists"`, limit 1) returning `(channel_id, name)`. |
| `Catalog.artist_releases(channel_id)` | Collects deduplicated songs from an artist's top songs, up to 3 latest singles, and up to 2 latest albums. |
| `Catalog.radio(video_id)` | Fetches watch playlist / song radio (limit 25). |
| `Catalog.history()` | Fetches user's YouTube Music play history items with `played_label` (`Today`, `Yesterday`, `This week`, etc.). |

### Deezer Public API (`src/keo/deezer.py`)

| Function / Class | Responsibility |
|---|---|
| `ReleaseGroup`, `MBTrack`, `DeezerError`, `synthetic_mb_id()` | Immutable metadata dataclasses (`ReleaseGroup` for albums/EPs/singles + `cover_medium` URLs; `MBTrack` for tracklist items including `track_number` and `disc_number`), request failure exception, and stable `mb:` synthetic ID generator. |
| `Deezer.artist_release_groups(query, limit=50)` | Rate-limited (`0.12s` minimum interval) Deezer artist search returning `(artist_id, artist_name, list[ReleaseGroup])` for their albums/EPs/singles. |
| `Deezer.release_group_tracks(rg_id, *, album_title="", artist_name="", album_type="")` | Fetches `/album/{rg_id}` tracklist in order with `track_number`, `disc_number`, and `cover_url`, preferring Deezer's canonical album title over fallback `album_title` and promoting mistagged `"single"` releases with >6 tracks to `"album"`. |
| `Deezer.search_albums(query, limit=10)` | Searches Deezer albums (`/search/album`) returning `list[ReleaseGroup]`. |
| `Deezer.search_tracks(query, limit=20)` | Searches Deezer tracks (`/search/track`) returning `list[MBTrack]`. |

---

## 4. Download Pipeline & Matching (`src/keo/jobs.py`, `src/keo/spotdl_cmd.py`, `src/keo/youtube_dl.py`, `src/keo/match.py`, `src/keo/archive.py`)

| Module | Functions / Classes | Responsibility |
|---|---|---|
| `src/keo/jobs.py` | `Worker` (`submit`, `retry`, `backoff_status`, `cookie_block_reason`, `run_once`, `start`, `stop`) | Single-thread background download worker. `submit(..., allow_missing=False)` checks `_is_owned_for_submit()`, allowing downloads for bookmarked `songs` rows whose `audio_path` is `None` when `allow_missing=True`. Checks disk free space (`MIN_FREE_BYTES = 100 MB`), enforces `CookieGate` for premium settings before all download paths (including `source == "youtube"`), matches tracks on Spotify via `Spotdl.lookup()` and `is_close()`, drops stale `archive.txt` entries when no audio file exists on disk, downloads via `Spotdl.download()`, and falls back to `download_youtube_audio()` (`yt-dlp`, with `max_fallback_duration` cap on automatic fallback) when Spotify has no metadata, has a weak match, `source == "youtube"`, spotDL exits 0 without producing an audio file, or spotDL fails after one delayed retry (`120s`), refusing to mark jobs `succeeded` when `music_dir` is set and no audio file exists on disk, writing artist/title/album/album_artist/track/disc tags, optionally fetching synced `.lrc` via `fetch_lrclib_lrc()` when `generate_lrc` + `synced` lyrics are enabled, resolving output path via `--print after_move:filepath` without double directory walks, and logging resolution path (`spotdl`, `youtube-fallback`, `youtube-direct`) in `events`. Tracks exponential provider backoff (`60s, 300s, 900s, 3600s`) on HTTP 429 / rate limit / expired cookie errors. Triggers `on_success` (media server refresh) and `on_failure` (webhook notification). |
| `src/keo/spotdl_cmd.py` | `Spotdl` (`lookup`, `download`, `use`), `build_args()`, `parse_save_output()`, `Paths` | Serializes `spotdl` subprocess executions with isolated `HOME` (`data/spotdl-home`). Verifies download completion against `data/archive.txt`. Supports `https://music.youtube.com/watch?v={video_id}\|{spotify_url}` direct pairing for YouTube IDs, while passing `{spotify_url}` alone when `video_id` is absent or starts with `mb:`. |
| `src/keo/youtube_dl.py` | `download_youtube_audio()`, `build_yt_dlp_args()`, `resolve_yt_dlp_output()`, `format_output_template()`, `sanitize_filename()`, `write_tags()`, `read_audio_duration()`, `fetch_lrclib_lrc()` | Direct YouTube audio fallback via `yt-dlp` (`--no-simulate --print after_move:filepath --extract-audio --embed-metadata --embed-thumbnail`), preferring native streams (`-f bestaudio[ext=m4a]/bestaudio` for `m4a` and `bestaudio[acodec=opus]/bestaudio` for `opus`) to avoid lossy transcoding, forwarding `bitrate` to `--audio-quality` (capping `m4a` fallback transcodes at `256K` for `auto`/`disable`), honoring `output_template`, `max_filename_length`, and `cookie_file`, writing artist/title/album/albumartist/tracknumber/discnumber tags with `mutagen`, and fetching optional zero-key synced `.lrc` lyrics from `lrclib.net`. Uses `ytsearch1:{artist} - {title}` instead of a watch URL when `video_id` is empty or starts with `mb:`. |
| `src/keo/match.py` | `Name`, `normalize()`, `is_close()`, `edition_flags()` | NFKC casefold normalization stripping `feat.`/`ft.` clauses and punctuation; checks exact normalized title match and word-boundary artist containment; detects alternate-edition markers (`live`, `remix`, `cover`, `karaoke`, `instrumental`, `sped up`, `nightcore`, etc.). |
| `src/keo/archive.py` | `track_id()`, `archive_ids()`, `drop_track()` | Reads and prunes Spotify track IDs in spotDL's `archive.txt`. |

---

## 5. SQLite Store (`src/keo/library.py`)

Single SQLite connection (`data/keo.db`, WAL mode, schema v17) serialized by `Library._lock`.

### Tables
- `songs`: `id, video_id, artist_key, title_key, spotify_id, artist, title, audio_path, audio_mtime, audio_size, audio_card, audio_details, has_cover, album, album_key, album_artist, mb_release_group_id, cover_url, album_type, track_number, disc_number` (`UNIQUE (artist_key, title_key, album_key)`)
- `songs_fts`: disposable FTS5 (`unicode61`) virtual index over `(artist, title, album)` keyed by `songs.id`
- `jobs`: `id, video_id, artist, title, spotify_url, spotify_id, status ('queued'|'running'|'succeeded'|'failed'), source ('manual'|'history'|'review'|'library'|'youtube'), error, created_at, updated_at, format, premium` (partial unique index `jobs_one_active` on `video_id WHERE status IN ('queued', 'running')`)
- `review`: `video_id, heard_artist, heard_title, candidate_artist, candidate_title, spotify_url, spotify_id, reason ('pending'|'close_match'|'weak_match'|'no_metadata'), created_at, source_type, source_label, played_label, thumbnail_url`
- `dismissed`: `video_id, artist, title, created_at` (permanent dismissals skipped by future history/playlist/artist syncs)
- `watched_playlists`: `playlist_id, title, auto_queue, last_synced_at, created_at`
- `followed_artists`: `channel_id, name, auto_queue, last_synced_at, created_at`
- `history_pulls` & `history_items`: pull timestamps/status and individual played items
- `events`: `id, created_at, song, kind, detail` (activity log)
- `scheduled_tasks`: `name, interval_hours, last_run`
- `auth_user`: single row (`id = 1`) storing `username, password_hash (PBKDF2-HMAC-SHA512), salt, api_key, api_key_rotated, session_secret, updated_at`

### Key `Library` Methods
- **Ownership & Songs**: `is_owned()` (matches `video_id`, job-linked `spotify_id`, normalized `(artist_key, title_key)`, artist token overlap, or artist in filename), `is_owned_spotify()`, `has_spotify()`, `has_song()`, `audio_path()`, `song_title()`, `set_audio_path()`, `set_song_audio_path()` (supports `None` to clear audio path & cache metadata without deleting row), `drop_archive_track()`, `forget_spotify()`, `forget_video()`, `forget_song()`, `list_songs()`, `get_song()`, `get_song_by_identifier()`, `upsert_scanned_song()`, `add_to_library()` (bookmarks tracks/albums in `songs` without creating a download job or setting `audio_path`, upserting by `video_id`, normalized `(artist_key, title_key, album_key)`, `mb_release_group_id` + `title_key` with artist token overlap, or `(title_key, album)` and backfilling album/track/disc metadata via `COALESCE`), `link_song()` (links/merges local unmatched song to a YouTube `video_id`), `set_audio_cache()` (caches audio inspection metadata and preserves existing `album`/`track_number`/`disc_number` when `mb_release_group_id` is set), `set_song_album()`, `set_song_spotify_id()`, `sync_song_metadata()`, `clear_missing_audio()`, `mark_owned()` (inserts or updates `video_id`/`spotify_id` on matching `video_id` or `(artist_key, title_key)` rows without overwriting existing IDs)
- **Jobs**: `enqueue()`, `claim_next()`, `set_candidate()`, `finish()`, `get_job()`, `list_jobs()`, `active_job()`, `count_active_jobs()`, `retry()`, `requeue_running()`, `drop_spotify_jobs()`, `drop_video_jobs()`
- **Review & Discovery**: `add_review()`, `get_review()`, `list_review()`, `dismiss()`, `is_dismissed()`, `list_dismissed()`, `undismiss()`, `watch_playlist()`, `unwatch_playlist()`, `list_watched_playlists()`, `set_watched_playlist_synced()`, `follow_artist()`, `unfollow_artist()`, `list_followed_artists()`, `set_followed_artist_synced()`
- **History, Events & Maintenance**: `record_pull()`, `has_ok_pull_on()`, `last_pull()`, `count_recent()`, `record_event()`, `list_events()`, `housekeep()` (trims pulls/events > 30 days and finished jobs > 500), `rebuild_search_index()`, `search_song_ids()`, `record_task_run()`, `list_tasks()` (includes `search_reindex`)
- **Auth**: `get_auth_user()`, `needs_setup()`, `ensure_auth_user()`, `verify_user()`, `create_initial_user()`, `ensure_session_secret()`, `reset_auth_password()`, `update_credentials()`, `reset_api_key()`

---

## 6. Filesystem, Media Metadata, Recycle Bin & System (`src/keo/scan.py`, `src/keo/audio_info.py`, `src/keo/recycle.py`, `src/keo/system.py`, `src/keo/notify.py`)

| Module | Functions / Classes | Responsibility |
|---|---|---|
| `src/keo/scan.py` | `scan()`, `scan_file()`, `refresh_song_cache()`, `read_tags()`, `read_album_tag()`, `read_spotify_id_tag()`, `plan_organize()`, `organize_library()` | Walks `music_dir` (ignoring `.recycle`), guards against wiping tracked paths when `music_dir` is an empty mount, clears missing file paths in DB, exposes single-file `scan_file()` indexing, reads `artist`/`title`/`album`/`albumartist`/`tracknumber`/`discnumber` in a single `mutagen` pass (falling back to `Artist - Title` filename stem) and `WOAS` + cover presence in one raw pass, caches `AudioView` + cover presence + album/track/disc tags, and previews/executes file + `.lrc` sidecar renames according to `output_template` (cleaning empty directories). |
| `src/keo/audio_info.py` | `load()`, `view_track()`, `cover_bytes()`, `cover_from_audio()`, `reset_cache()`, `AudioView` | Parses codec, profile, bitrate (including Ogg Opus container bitrate fallback), sample rate, channels, bit depth, and duration via `pymediainfo`, and extracts embedded cover art (`APIC`, `covr`, FLAC `Picture`) via `mutagen`. |
| `src/keo/recycle.py` | `move_to_recycle()`, `list_recycle()`, `restore_from_recycle()`, `delete_from_recycle()`, `empty_recycle()`, `cleanup_recycle()` | Manages soft-deleted audio files (and `.lrc` sidecars) under `music/.recycle/` with collision-safe timestamps, path-traversal protection, single-file restore + `scan_file()` re-indexing, and retention-based auto-cleanup (`recycle_days`). |
| `src/keo/history.py` | `Scheduler`, `HistoryProgress` (`try_start_fetching`), `run_pull()`, `sync_watched_playlists()`, `sync_followed_artists()`, `is_due()` | Background scheduler ticking every 60s. At `history_hour` (default 22:00 local `TZ`), runs daily library scan, recycle bin sweep, DB housekeeping, watched playlist sync (to review or auto-queue with `CookieGate` fallback to review), followed artist release sync (to review), weekly backup, and YouTube Music history pull (`Today`, `Yesterday`, `This week` shelves -> review queue, recording `history_pull` task run). |
| `src/keo/system.py` | `backup_data()`, `last_backup_date()`, `check_package_updates()`, `run_health_checks()` | Online SQLite backup (`keo.db`, `archive.txt`, `keo.toml`) into `data/backups/YYYY-MM-DD` (retaining last 4 backups); checks PyPI for `yt-dlp`, `ytmusicapi`, `spotdl`, `pymediainfo` updates; reports health checks (YTM auth, cookies, API key length, music dir writability & free disk space, `ffmpeg`, package versions, last history pull, worker backoff). |
| `src/keo/notify.py` | `send_notification()`, `trigger_media_refresh()` | Sends download-failure POST webhooks (Discord-formatted or generic/ntfy/Gotify JSON) and download-success GET requests to refresh media servers (Navidrome/Subsonic, Jellyfin, Plex). |

---

## 7. Web App & HTTP Endpoints (`src/keo/web/`)

### Authentication (`src/keo/web/auth.py`, `src/keo/web/deps.py`)
- **3-Way API Key + Session Cookie**: `is_authorized()` accepts `?apikey=`, `X-Api-Key` header, `Authorization: Bearer <key>`, or HMAC-signed `keo_session` cookie (`secure=True` over HTTPS; `POST /api/auth/login` rate-limits at 10 failed attempts / 60s per `(IP, username)`; `POST /api/auth/credentials` requires `current_password`).
- **First-Run Setup Guard**: When `library.needs_setup()` is true, SPA requests redirect (`303`) to `/setup`. Unauthenticated SPA requests redirect to `/login`.

### JSON API & Form Routes

| Area | Endpoints | Implementation |
|---|---|---|
| **System & Dashboard** | `GET /ping`, `GET /api/system/status`, `GET /api/dashboard` | `app.py`, `routes_api.py` |
| **Auth & Setup** | `GET /api/auth/status`, `POST /api/auth/setup`, `POST /api/auth/login`, `POST /api/auth/logout`, `POST /api/auth/credentials`, `POST /api/auth/api-key/reset` | `routes_api.py` |
| **Search & Browse** | `GET /api/search` (supports optional `source=deezer\|musicbrainz\|ytm`; returns legacy YTM list when omitted, `{source, songs, albums}` annotated with `in_library`/`owned`/`active` when set, falling back to YTM on empty/failed Deezer), `GET /api/suggestions`, `GET /api/charts`, `GET /api/moods`, `GET /api/moods/{params}`, `GET /api/playlists/{playlist_id}`, `GET /api/songs/{video_id}/radio` (resolves `mb:`/`dz:` IDs via YTM search) | `routes_search.py`, `routes_browse.py` |
| **Library & Songs** | `GET /api/library` (filters: `all`, `missing`, `upgradable`, `unmatched`, `in_album`, `no_album`; sort: `artist`, `title`, `size`; query `q` using FTS5 + substring; `artist` filter; `view`: `all` \| `albums` \| `non-albums`; optional `limit`/`offset`; trims unused arrays when `view=albums` or `view=non-albums`; groups albums by `mb_release_group_id` or `(album, album_artist)`), `GET /api/library/{kind}/{ident}`, `DELETE /api/library/{kind}/{ident}` (`scope=file\|library`), `GET /api/library/{kind}/{ident}/cover` & `GET /library/{kind}/{ident}/cover` (local `data/covers/` cache + `ETag`/`Cache-Control` + `304`), `POST /api/library/song/{ident}/link`, `POST /api/library/tracks` (bookmark track without downloading), `POST /api/library/albums` (bookmark album via Deezer `rg_id` or explicit `tracks`), `POST /api/library/albums/sync` (match a library album on Deezer and bookmark missing tracks), `GET /api/library/release-group/{rg_id}/tracks` (Deezer tracklist including `disc_number`, `owned`, `active`), `POST /api/library/spotify/{spotify_id}/download`, `POST /api/library/video/{video_id}/download`, `POST /api/library/redownload-missing`, `POST /api/library/upgrade-all`, `POST /api/library/rescan`, `POST /api/library/bulk` (`redownload` / `delete`), `GET /api/library/artist-check` (Deezer releases first, YTM tracks fallback), `POST /api/library/{kind}/{ident}/check-album` | `routes_api.py`, `routes_library.py` |
| **Organize & Trash** | `GET /api/library/organize/preview`, `POST /api/library/organize`, `GET /api/library/trash`, `POST /api/library/trash/restore`, `DELETE /api/library/trash/{name}`, `DELETE /api/library/trash` | `routes_api.py`, `routes_library.py` |
| **Downloads, Review & Discovery** | `POST /api/downloads` (optional `video_id`, supports `recording_id` -> `mb:{recording_id}` or SHA-1 `mb:{digest}`, plus `allow_missing`), `GET /api/review`, `GET /api/review/full`, `GET /api/review/{video_id}/candidates`, `POST /api/review/{video_id}/pick`, `POST /api/review/{video_id}/download`, `POST /api/review/{video_id}/download-youtube`, `POST /api/review/{video_id}/dismiss`, `GET /api/review/dismissed`, `DELETE /api/review/dismissed/{video_id}`, `POST /api/review/bulk-download`, `POST /api/review/bulk-dismiss`, `POST /api/history/pull`, `GET /api/history/status`, `POST /api/review/playlists`, `POST /api/review/playlists/sync`, `DELETE /api/review/playlists/{playlist_id}`, `POST /api/review/artists`, `POST /api/review/artists/sync`, `DELETE /api/review/artists/{channel_id}`, `GET /api/activity`, `GET /api/jobs`, `POST /api/jobs/{job_id}/retry`, `GET /jobs` | `routes_api.py`, `routes_queue.py` |
| **Settings & Maintenance** | `GET /api/settings`, `POST /api/settings`, `POST /api/settings/ytm` (raw headers or `browser.json` upload), `POST /api/settings/cookie`, `POST /api/settings/cookie/check`, `POST /api/settings/integrations`, `POST /api/settings/backup`, `POST /api/settings/check-updates`, `POST /api/settings/tasks/{name}/run` (`history_pull`, `library_scan`, `recycle_sweep`, `housekeeping`, `backup`, `search_reindex`) | `routes_api.py`, `routes_settings.py` |

---

## 8. Frontend SPA (`ui/src/`)

Vue 3 + Vue Router + Nuxt UI v4 (`@nuxt/ui`), built to `src/keo/web/ui_dist`.

| File / Route | Features |
|---|---|
| `App.vue` | Collapsible/resizable `UDashboardSidebar` with geometric disc brand mark, live badge counts (`Review` waiting count synchronized via `composables/useSidebarState.ts`, `Activity` active jobs count, `Settings` warning indicator), `Cmd+K` (`meta_k`) search shortcut, color mode switcher, and sign-out button. |
| `pages/SetupPage.vue` (`/setup`) | 2-step first-run onboarding wizard with `UStepper`: Step 1 creates admin username & password; Step 2 connects YouTube Music (paste `/browse` request headers or upload `browser.json` via `UFileUpload`) and optional YouTube Music Premium `cookies.txt` via `UFileUpload` (with one-click switch to Opus + best bitrate). |
| `pages/LoginPage.vue` (`/login`) | Username/password sign-in with "Remember me", redirect to `/setup` if unconfigured, and link to password reset docs. |
| `pages/HomePage.vue` (`/`) | Dashboard KPI cards (with `USkeleton` loading, `tabular-nums`, and icons) for Review queue count, Library count/size/missing, Jobs (queued/running/failed + attention list linking to `/activity`), and auth/config warning alerts. |
| `pages/LibraryPage.vue` (`/library`) | `Albums` / `Non-albums` `UTabs` (`?view=`); scroll-virtualized Grid (clean cover art + completion hairline bar + adjustable cover size slider persisted in `localStorage`) and `UTable` List views (`localStorage`) for >120 items; filter tabs (`All`, `Missing`, `Upgradable`, `Unmatched`); artist/title/album search; sort (`Artist`, `Title`, `Size`); artist filter banner; shared `AlbumDetailSlideover` (`owned_count / track_count`, tracklist ordered by disc/track, per-track `Download`, `Download missing`, `Sync from Deezer`); Artist Check `USlideover` supporting Deezer releases (lazy-loaded tracklists, `Add album`, per-track `Add` & `Queue` via `recording_id`) and YouTube Music fallback (`All`/`Missing`/`Owned` tabs + `Queue`); `Single` label in Non-albums, `Bookmarked` vs `Missing` badges, `SourceBadge`, row `UDropdownMenu` (`Open details`, `Check album`, `Artist releases`); bulk selection bar (`Re-download selected`, `Delete selected` with confirmation `UModal`); toolbar actions (`Rescan`, `Re-download missing`, `Upgrade all`, and `UDropdownMenu` for `Preview rename`, `Organize library`, `Trash`); `USkeleton`/`UEmpty` states. |
| `pages/SongDetailPage.vue` (`/library/:kind/:ident`) | `UBreadcrumb` navigation (`Library / Artist / Song`), cover art (with `@error` fallback), status/quality/size badges (`Bookmarked` & `Missing` download support), split Audio details card (MediaInfo spec grid in `tabular-nums` + File path/Spotify ID/Video ID with copy buttons), Radio link, Download button (when missing/bookmarked), `More` `UDropdownMenu` with confirmation `UModal` for `Remove file` (to trash) vs `Remove from library`, YouTube Music candidate search & manual link form for unmatched local files (`kind === 'song'`), and per-song download job history `UTable` with `UCollapsible` spotDL output (plus copy button) and Retry button. |
| `pages/OrganizePreviewPage.vue` (`/library/organize/preview`) | Displays current `output_template`, table of planned relative path renames (`- src` / `+ dst`), and `Apply renames` button. |
| `pages/TrashPage.vue` (`/library/trash`) | Shows retention policy (`recycle_days`), `UTable` of files in `.recycle/` (or `UEmpty`), per-file `Restore` and `Delete permanently` buttons, and `Empty trash` button with confirmation `UModal`s. |
| `pages/SearchPage.vue` (`/search`) | `Deezer` / `YouTube Music` source toggle (`?source=`), debounced YouTube Music search suggestions (`<datalist>`), Deezer **Albums** grid (`Add to library` / `In library` and `View tracks` via shared `AlbumDetailSlideover`), **Songs** list via `SongList.vue`, and `USkeleton`/`UEmpty` states. |
| `components/SongList.vue` | Renders divided search/browse song list rows with 40×40 cover thumbnails (with `@error` fallback), `Radio` icon button (when `video_id` is present), `Add to library` (`In library` when tracked), `Download` (`Owned`/`Queued` badges, `allow_missing: true` and `recording_id` support) + progress bar, and `UEmpty` empty state. |
| `components/SourceBadge.vue` | Reusable `UTooltip` + `UBadge` rendering Spotify/YouTube SVG or Local drive icon for library items. |
| `components/AlbumDetailSlideover.vue` | Reusable `USlideover` displaying album artwork, artist/progress header, and tracklist rows shared by `LibraryPage.vue` and `SearchPage.vue`. |
| `pages/BrowsePage.vue` (`/charts`, `/moods`, `/moods/:params`, `/playlists/:id`, `/songs/:videoId/radio`) | Multi-mode browser for Vietnam charts, Moods & genres sections, mood playlists, playlist tracklists, and song radio tracklists with `USkeleton`/`UEmpty` states. |
| `pages/ReviewPage.vue` (`/review`, `/review/:videoId/pick`) | `Check history now` button with concurrency-guarded live polling progress bar and failed-pull warning banner; `Ignored` tracks `USlideover` with one-click `Restore`; search & source/queue filter chips; multi-select checkboxes & batch bar (`Download selected`, `YouTube selected`, `Hide selected`, `Ignore selected`); review items list with 40×40 cover thumbnails, `Listen on YTM` external link, source provenance (`History`/`Playlist`/`Artist`), inline `Queued`/`Downloading…` job status badges, `Download` (spotDL), `YouTube` (direct yt-dlp, cookie-gated), `Pick match` (candidate picker at `/review/:videoId/pick` with thumbnails, YTM links, co-artist preservation, permanent dismiss of replaced IDs), `Hide`, and `Ignore`; Watched playlists card (add by ID/URL, `Auto-queue new tracks` toggle, `Sync now` returning added count, `last_synced_at`, `Unwatch`); Followed artists card (add by name/channel URL, `Sync now` returning added count, `last_synced_at`, `Unfollow`). |
| `pages/ActivityPage.vue` (`/activity`) | Auto-polling download jobs table (with progress bar, expandable error details, and `Retry` button) and history events log (`downloaded`, `failed`, `deleted`, `restored`, `reset`). |
| `pages/SettingsPage.vue` (`/settings`) | **Security & API** (change username/password, view/copy/regenerate API key, links to `/docs` and `/openapi.json`); **YouTube Music & Cookies** (auth alerts, upload/check `cookies.txt` via `UFileUpload`, inline form to paste browser headers or upload `browser.json` via `UFileUpload`); **System** (health check alerts, last backup date, `Run backup now`, `Check yt-dlp & spotDL updates`); **Scheduled tasks** (`Run now` for `history_pull`, `library_scan`, `recycle_sweep`, `housekeeping`, `backup`); **Audio & spotDL** button groups (`Format`, `Bitrate`, `Audio`, `Lyrics`, `Album type`, `Filename restrict`, boolean flags); **Integrations & Recycle bin** (`Trash retention (days)`, `Notify webhook URL`, `Media server refresh URL`), plus `USkeleton` loading state. |
