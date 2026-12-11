# Graph Report - music_project  (2026-12-11)

## Corpus Check
- 114 files · ~96,025 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: (none) 4, .lock 3, .example 1)

## Summary
- 2139 nodes · 5610 edges · 86 communities (75 shown, 11 thin omitted)
- Extraction: 75% EXTRACTED · 25% INFERRED · 0% AMBIGUOUS · INFERRED: 1378 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `70e0542a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- test_web_library.py
- routes_api.py
- SongRow
- apiPostJson
- .mark_owned
- routes_library.py
- itemKey
- Worker
- routes_browse.py
- Review Page UI
- download_youtube_audio
- routes_settings.py
- HistoryItem
- library.py
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- Deezer
- test_youtube_dl.py
- GitHub Publish Workflow
- Queue & History API Routes
- Project Docs & Feature Inventory
- .list_followed_artists
- Library
- Queue API Tests & Formatting
- ._process_youtube
- BrowsePage.vue
- test_cookies.py
- app.py
- Frontend Vite & Build Tooling
- test_history.py
- Setup Wizard UI
- .record_event
- syncQueryAndReload
- test_library.py
- Architecture decisions and invariants from Kéo audit Waves 1 to 3
- GitHub CI Workflow
- .get_review
- showError
- Docker Compose Runtime Config
- test_first_run_setup.py
- Activity Page UI
- History Pull Progress Tracker
- SpotdlSettings
- Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)
- pytest
- Frontend TypeScript Config
- `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker
- PlaylistRef
- virtualWindow
- Background Scheduler Loop
- vue
- Playwright E2E Tests
- test_web_settings.py
- Library & Catalog
- Catalog
- App.vue
- scan.py
- DownloadConfig
- CatalogError
- conftest.py
- test_embed_cover_art_supports_containers_and_guards_invalid_inputs
- .audio_path
- recycle.py
- Python Package Manifest
- TrashPage.vue
- _song
- Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`
- test_fetch_lrclib_lyrics_returns_synced_and_plain
- keo
- normalize
- FakeYTMusic
- SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search
- fetch_lrclib_lrc
- spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
- test_embed_lyrics_supports_containers_and_ignores_blank_or_bad
- classify
- Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output
- audit-waves-1-to-3-architecture-and-tradeoffs.md
- test_web_browse.py
- 1. Knowledge base first: graphify
- routes_settings.py
- test_artist_check_unconfigured_ytm_when_musicbrainz_misses
- Plan: Fix 4 Windows Path Failures in Baseline Pytest

## God Nodes (most connected - your core abstractions)
1. `Library` - 165 edges
2. `get_services()` - 89 edges
3. `SpotdlSettings` - 66 edges
4. `Worker` - 64 edges
5. `Catalog` - 53 edges
6. `apiPostJson()` - 48 edges
7. `ConfigError` - 44 edges
8. `normalize()` - 37 edges
9. `run_pull()` - 36 edges
10. `CookieGate` - 35 edges

## Surprising Connections (you probably didn't know these)
- `Why This Works` --references--> `resolve_yt_dlp_output()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Solution` --references--> `is_synthetic_id()`  [INFERRED]
  docs/solutions/integration-issues/spotdl-needs-ytm-pipe-url-for-premium-256k.md → src/keo/match.py
- `Prevention` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `What Didn't Work` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `Solution` --references--> `build_yt_dlp_args()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (86 total, 11 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.03
Nodes (65): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, allVisibleAlbums, allVisibleRows (+57 more)

### Community 1 - "test_web_library.py"
Cohesion: 0.08
Nodes (45): Solution, Prevention / Guardrail, Prevention / Guardrail, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution, MBTrack (+37 more)

### Community 2 - "routes_api.py"
Cohesion: 0.06
Nodes (87): edition_flags(), _pkg_version(), get_services(), _sidebar_status(), api_activity(), api_auth_status(), api_check_cookie(), api_check_updates() (+79 more)

### Community 3 - "SongRow"
Cohesion: 0.23
Nodes (5): _add(), _songs(), SongRow, test_unconfigured_catalog_raises_and_hot_reloads_with_use(), search()

### Community 4 - "apiPostJson"
Cohesion: 0.15
Nodes (20): 3. Project map, 10. Frontend SPA (`ui/src/`), apiGet(), apiPostForm(), apiPostJson(), handleResponse(), parseErrorDetail(), error (+12 more)

### Community 5 - ".mark_owned"
Cohesion: 0.11
Nodes (43): Why This Works, test_owned_song_is_not_queued(), test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_owned_by_spotify_id_in_songs(), test_retry_requeues_a_failed_job() (+35 more)

### Community 6 - "routes_library.py"
Cohesion: 0.07
Nodes (55): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Problem / Symptom, Root Cause, Solution, synthetic_mb_id(), inside_music(), Job (+47 more)

### Community 7 - "itemKey"
Cohesion: 0.22
Nodes (9): allVisibleSelected, isSelected(), itemKey(), openArtistCheck(), rowMenuItems(), selectedAlbumTracks, statusDotClass(), toggleAllVisible() (+1 more)

### Community 8 - "Worker"
Cohesion: 0.08
Nodes (36): Worker, submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned(), test_queue_error_does_not_kill_the_worker(), test_retry_requeues_job_and_succeeds() (+28 more)

### Community 9 - "routes_browse.py"
Cohesion: 0.17
Nodes (12): charts_country_label(), is_synthetic_id(), annotate_songs(), song_json(), api_charts(), api_mood(), api_moods(), api_playlist() (+4 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (69): apiDelete(), syncSidebar(), refreshSidebar(), activeJobs, allFilteredSelected, applyReviewResponse(), artistAutoQueue, artistInput (+61 more)

### Community 11 - "download_youtube_audio"
Cohesion: 0.11
Nodes (16): Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap (+8 more)

### Community 12 - "routes_settings.py"
Cohesion: 0.19
Nodes (20): Configuration & Cookie Gate, Problem, atomic_write_bytes(), _blank(), _check_spotdl(), _coerce(), is_premium(), _load_file() (+12 more)

### Community 13 - "HistoryItem"
Cohesion: 0.36
Nodes (6): HeardCount, HistoryItem, test_count_recent_counts_today_yesterday_and_this_week(), test_count_today_counts_only_today(), test_failed_pull_is_not_an_ok_pull(), test_run_health_checks_reports_music_tools_and_pull()

### Community 14 - "library.py"
Cohesion: 0.06
Nodes (15): Prevention, _artist_in_filename(), _artist_tokens(), _artists_overlap(), _artists_close(), clean_title(), fold_diacritics(), normalize() (+7 more)

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.08
Nodes (34): accountUsername, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea(), currentPassword (+26 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.06
Nodes (33): AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addedAlbum, addedTrackIds, addingAlbum (+25 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (31): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, data, downloadSong() (+23 more)

### Community 18 - "Deezer"
Cohesion: 0.08
Nodes (14): _album_to_rg(), Deezer, DeezerError, _default_fetch(), ReleaseGroup, FakeMusicBrainz, test_deezer_artist_release_groups_and_tracks(), fake_fetch() (+6 more)

### Community 19 - "test_youtube_dl.py"
Cohesion: 0.17
Nodes (13): build_yt_dlp_args(), sanitize_filename(), test_build_yt_dlp_args_default(), test_build_yt_dlp_args_prefers_native_m4a_and_honors_bitrate(), test_build_yt_dlp_args_supports_artist_subfolder_template(), test_build_yt_dlp_args_uses_music_youtube_with_cookies_and_honors_skip_album_art(), test_build_yt_dlp_args_uses_output_template_and_max_length(), test_build_yt_dlp_args_uses_ytsearch_for_synthetic_mb_id() (+5 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.15
Nodes (25): Solution, require_download(), api_review_bulk_download(), api_download(), api_download_batch(), api_history_pull(), api_history_status(), api_jobs() (+17 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - ".list_followed_artists"
Cohesion: 0.50
Nodes (3): FollowedArtist, test_migrate_v15_to_v16_adds_followed_artists_auto_queue(), test_review_follow_sync_and_unfollow_artist_routes()

### Community 24 - "Library"
Cohesion: 0.06
Nodes (11): Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work, Why This Works (+3 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.09
Nodes (20): format_job_time(), add_weak_row(), _cookie(), test_a_free_account_is_409(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_an_expired_cookie_is_409_and_the_next_tap_does_not_probe(), test_an_unknown_probe_is_409() (+12 more)

### Community 26 - "._process_youtube"
Cohesion: 0.20
Nodes (8): 2. Worker Staging, Retries & Process Lifecycle (Wave 2 — Schema v19), Symptoms, Solution, _is_provider_error(), embed_lyrics(), read_audio_duration(), resolve_yt_dlp_output(), write_tags()

### Community 27 - "BrowsePage.vue"
Cohesion: 0.08
Nodes (25): added, adding, addToLibrary(), brokenCovers, download(), loading, playingKey, queued (+17 more)

### Community 28 - "test_cookies.py"
Cohesion: 0.16
Nodes (24): cookie_ready(), SpotdlSettings, _cookie_mtime(), CookieGate, ProbeResult, Clock, cookie(), gate() (+16 more)

### Community 29 - "app.py"
Cohesion: 0.09
Nodes (13): 3. Security Controls (Wave 2 — Schema v19), CatalogError, create_app(), spa_index(), _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized() (+5 more)

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.11
Nodes (21): @iconify-json/lucide, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-tsc, @iconify-json/lucide@^1.2.0, devDependencies (+13 more)

### Community 31 - "test_history.py"
Cohesion: 0.21
Nodes (20): Prevention, is_due(), plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_existing_review_row_is_kept_on_another_weak_match() (+12 more)

### Community 32 - "Setup Wizard UI"
Cohesion: 0.10
Nodes (19): authFile, AuthStatusResponse, checking, confirmPassword, cookieFile, hasPremium, headersRaw, password (+11 more)

### Community 33 - ".record_event"
Cohesion: 0.33
Nodes (4): Event, test_record_and_list_events(), test_activity_api_lists_recorded_events(), test_api_dashboard_library_review_activity_and_settings()

### Community 34 - "syncQueryAndReload"
Cohesion: 0.25
Nodes (8): clearArtistFilter(), filterByArtist(), onSearchInput(), onSortChange(), primaryArtistName(), setFilter(), setLibraryView(), syncQueryAndReload()

### Community 35 - "test_library.py"
Cohesion: 0.09
Nodes (24): 6. Download Pipeline & Fallback Strategy, Why This Works, _now(), test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome(), test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table() (+16 more)

### Community 36 - "Architecture decisions and invariants from Kéo audit Waves 1 to 3"
Cohesion: 0.29
Nodes (7): 4. Real-Time & Playback UX (Wave 3), Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, When to Apply, Why This Matters

### Community 37 - "GitHub CI Workflow"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - ".get_review"
Cohesion: 0.13
Nodes (22): sync_followed_artists(), sync_watched_playlists(), ReviewRow, test_close_match_review_downloads_and_clears_review(), test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists() (+14 more)

### Community 39 - "showError"
Cohesion: 0.23
Nodes (14): addReleaseGroupToLibrary(), addRgTrackToLibrary(), checkRowAlbum(), downloadAlbumMissing(), downloadAlbumTrack(), downloadRow(), libraryMenuItems, loadLibrary() (+6 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.13
Nodes (15): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+7 more)

### Community 41 - "test_first_run_setup.py"
Cohesion: 0.06
Nodes (34): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 5. Data Model & SQLite Schema (`src/keo/library.py`), 8. Authentication, Onboarding & Security, 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview, Surprising Connections (+26 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.13
Nodes (16): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+8 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.18
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "SpotdlSettings"
Cohesion: 0.18
Nodes (17): apply_choice(), auth_gaps(), _latest_pypi_version(), test_a_normal_format_works_without_a_cookie_file(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete(), test_generate_lrc_can_be_toggled_directly() (+9 more)

### Community 45 - "Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)"
Cohesion: 0.15
Nodes (9): services, Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works (+1 more)

### Community 46 - "pytest"
Cohesion: 0.14
Nodes (28): Diagnosis (Verified on Current Tree), Top 10 God Nodes (Most Connected Abstractions), ConfigError, _is_oauth(), load_settings(), _require(), Settings, _zone() (+20 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "`yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker"
Cohesion: 0.33
Nodes (5): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker

### Community 49 - "PlaylistRef"
Cohesion: 0.53
Nodes (5): Solution, _mood_playlists_from_browse(), PlaylistRef, test_mood_playlists_from_browse_skips_non_playlist_sections(), _two_row()

### Community 50 - "virtualWindow"
Cohesion: 0.67
Nodes (3): albumWindow, rowWindow, virtualWindow()

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.12
Nodes (13): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), Scheduler, HistoryPull, WatchedPlaylist, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day() (+5 more)

### Community 52 - "vue"
Cohesion: 0.08
Nodes (27): @nuxt/ui, vue, vue-router, dependencies, @nuxt/ui@^4.0.0, vue@^3.5.0, vue-router@^4.5.0, meta (+19 more)

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.19
Nodes (6): readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 57 - "test_web_settings.py"
Cohesion: 0.10
Nodes (10): ScheduledTask, auth_file(), config_file(), page(), test_cookie_upload_writes_the_file_and_hides_the_bytes(), test_current_premium_choice_without_a_cookie_file_is_shown(), test_opus_is_saved_when_the_cookie_file_exists(), test_settings_runs_history_pull_task() (+2 more)

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "Catalog"
Cohesion: 0.21
Nodes (12): Catalog, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_mood_playlists(), test_moods(), test_playlist() (+4 more)

### Community 60 - "App.vue"
Cohesion: 0.14
Nodes (15): navItems, { reviewCount, activeJobsCount, settingsWarn, refreshSidebar, disconnectEvents }, route, router, signOut(), activeJobsCount, connectEvents(), disconnectEvents() (+7 more)

### Community 62 - "scan.py"
Cohesion: 0.05
Nodes (64): AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall, _parse() (+56 more)

### Community 65 - "conftest.py"
Cohesion: 0.08
Nodes (19): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+11 more)

### Community 70 - "recycle.py"
Cohesion: 0.07
Nodes (35): 4. Backend Modules Reference (`src/keo/`), Entrypoints & Core Records, Filesystem, Media Info, Recycle Bin & System, Music Catalogs, open_ytmusic(), build_app(), lifespan(), _on_failure() (+27 more)

### Community 73 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 74 - "_song"
Cohesion: 0.19
Nodes (9): Prevention, Problem, Solution, What Didn't Work, Why This Works, `ytmusicapi` injects OMV/UGC view counts into item `artists`, _parse_duration(), _song() (+1 more)

### Community 75 - "Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`"
Cohesion: 0.25
Nodes (7): Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`, Prevention, Problem, Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 78 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 79 - "normalize"
Cohesion: 0.17
Nodes (17): Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Problem, Solution, Symptoms, What Didn't Work, Why This Works, is_close(), Name (+9 more)

### Community 84 - "SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search"
Cohesion: 0.40
Nodes (5): Prevention, Problem, Related, Root Cause, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search

### Community 86 - "spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL"
Cohesion: 0.15
Nodes (10): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, Prevention, Problem, Solution (+2 more)

### Community 88 - "classify"
Cohesion: 0.12
Nodes (10): classify(), live_probe(), _Logger, _probe_one(), _youtube_dl(), test_a_broken_probe_is_unknown(), test_any_other_format_list_is_free(), test_format_141_or_774_is_premium() (+2 more)

### Community 89 - "Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output"
Cohesion: 0.17
Nodes (10): Problem, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms, What Didn't Work, Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output, Prevention, Problem, Related Issues (+2 more)

### Community 90 - "audit-waves-1-to-3-architecture-and-tradeoffs.md"
Cohesion: 0.25
Nodes (3): Prevention, Problem, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves

### Community 93 - "test_web_browse.py"
Cohesion: 0.17
Nodes (4): test_browse_api_needs_the_token(), test_radio_and_playlist_annotate_library_ownership_and_active_jobs(), test_radio_api_resolves_mb_synthetic_id(), test_search_annotates_library_and_owned_status()

### Community 94 - "1. Knowledge base first: graphify"
Cohesion: 0.22
Nodes (8): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 96 - "routes_settings.py"
Cohesion: 0.13
Nodes (12): backup_data(), check_package_updates(), last_backup_date(), _check_updates(), _context(), _group(), _label(), _run_backup() (+4 more)

### Community 102 - "Plan: Fix 4 Windows Path Failures in Baseline Pytest"
Cohesion: 0.50
Nodes (3): Changes, Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 746 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `test_web_library.py`, `apiPostJson`, `.mark_owned`, `Worker`, `HistoryItem`, `library.py`, `.list_followed_artists`, `._process_youtube`, `app.py`, `test_history.py`, `.record_event`, `test_library.py`, `.get_review`, `test_first_run_setup.py`, `History Pull Progress Tracker`, `pytest`, `Background Scheduler Loop`, `test_web_settings.py`, `scan.py`, `DownloadConfig`, `conftest.py`, `.audio_path`, `recycle.py`, `normalize`, `test_web_browse.py`, `1. Knowledge base first: graphify`, `routes_settings.py`?**
  _High betweenness centrality (0.137) - this node is a cross-community bridge._
- **Are the 48 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 48 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02702702702702703 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `apiPostJson` to `Library Page UI`, `Setup Wizard UI`, `showError`, `TrashPage.vue`, `Activity Page UI`, `Review Page UI`, `pytest`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `vue`, `BrowsePage.vue`, `App.vue`, `1. Knowledge base first: graphify`?**
  _High betweenness centrality (0.114) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_web_library.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0750151240169389 - nodes in this community are weakly interconnected._