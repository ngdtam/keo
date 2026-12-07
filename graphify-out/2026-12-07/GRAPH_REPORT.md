# Graph Report - music_project  (2026-12-06)

## Corpus Check
- 107 files · ~83,991 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 4, .lock 3, .example 1)

## Summary
- 1970 nodes · 5230 edges · 74 communities (70 shown, 4 thin omitted)
- Extraction: 76% EXTRACTED · 24% INFERRED · 0% AMBIGUOUS · INFERRED: 1257 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2e7afca3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- scan.py
- Core Web API Routes
- Catalog
- .add_to_library
- Library Queue & Ownership
- routes_library.py
- vue
- Download Worker & Backoff
- Deezer
- Review Page UI
- spotDL Command Builder
- routes_settings.py
- deps.py
- build_app
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- conftest.py
- youtube_dl.py
- GitHub Publish Workflow
- Queue & History API Routes
- Project Docs & Feature Inventory
- library.py
- Library SQLite & FTS Internals
- Queue API Tests & Formatting
- test_cookies.py
- Song List & Browse UI
- json
- test_first_run_setup.py
- Frontend Vite & Build Tooling
- TOML & Env Config Loader
- Setup Wizard UI
- Auth Dependencies & Browse/Search Routes
- Kéo (`music_project`) — Complete Project Overview
- test_library.py
- sync_followed_artists
- GitHub CI Workflow
- auth.py
- Frontend JSON API Helpers
- Docker Compose Runtime Config
- .audio_path
- Activity Page UI
- History Pull Progress Tracker
- History Pull Scheduling & Counts
- Review Queue & Dismissal Tests
- MBTrack
- Frontend TypeScript Config
- Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded
- test_web_search.py
- _now
- Background Scheduler Loop
- apiPostJson
- deezer.py
- Playwright E2E Tests
- .record_event
- _json_safe
- ._process
- CookieGate
- Docker Compose Dev Override
- test_trigger_media_refresh_gets_url_and_swallows_errors
- run_health_checks
- itemKey
- Unconfigured YTM Artist Check Test
- syncQueryAndReload
- recycle.py
- Python Package Manifest
- TrashPage.vue
- routes_settings.py
- Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`
- Plan: Fix 4 Windows Path Failures in Baseline Pytest
- is_close
- virtualWindow

## God Nodes (most connected - your core abstractions)
1. `Library` - 138 edges
2. `SpotdlSettings` - 87 edges
3. `get_services()` - 85 edges
4. `Catalog` - 52 edges
5. `Worker` - 50 edges
6. `apiPostJson()` - 49 edges
7. `ConfigError` - 38 edges
8. `run_pull()` - 35 edges
9. `CookieGate` - 32 edges
10. `normalize()` - 30 edges

## Surprising Connections (you probably didn't know these)
- `1. Knowledge base first: graphify` --references--> `Worker`  [INFERRED]
  AGENTS.md → src/keo/jobs.py
- `3. Project map` --references--> `Worker`  [INFERRED]
  AGENTS.md → src/keo/jobs.py
- `6. Download Pipeline & Fallback Strategy` --references--> `Worker`  [INFERRED]
  docs/project-overview.md → src/keo/jobs.py
- `Entrypoints & Core Records` --references--> `Worker`  [INFERRED]
  docs/project-overview.md → src/keo/jobs.py
- `Hyperedges (Cross-Cutting Pipelines)` --references--> `Worker`  [INFERRED]
  docs/project-overview.md → src/keo/jobs.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (74 total, 4 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.03
Nodes (65): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, allVisibleAlbums, allVisibleRows (+57 more)

### Community 1 - "scan.py"
Cohesion: 0.05
Nodes (61): Filesystem, Media Info, Recycle Bin & System, AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall (+53 more)

### Community 2 - "Core Web API Routes"
Cohesion: 0.07
Nodes (74): edition_flags(), get_services(), api_activity(), api_auth_status(), api_check_cookie(), api_check_updates(), api_dashboard(), api_library() (+66 more)

### Community 3 - "Catalog"
Cohesion: 0.06
Nodes (37): Surprising Connections, Prevention, Problem, Solution, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves, Catalog, _add(), CatalogError (+29 more)

### Community 4 - ".add_to_library"
Cohesion: 0.11
Nodes (23): Prevention / Guardrail, test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_inserts_and_deduplicates(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_mark_owned_updates_bookmarked_song_in_place(), test_scanned_song_cache_and_missing_cleanup(), test_set_audio_cache_preserves_release_group_album_and_track(), test_album_grouping_uses_album_artist_and_trims_payload_with_fts() (+15 more)

### Community 5 - "Library Queue & Ownership"
Cohesion: 0.11
Nodes (48): test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(), test_external_api_cover_library_trash_review_and_tasks(), test_dashboard_counts_review_and_jobs(), _file(), test_add_to_library_tracks_and_albums_without_queuing_jobs() (+40 more)

### Community 6 - "routes_library.py"
Cohesion: 0.11
Nodes (31): synthetic_mb_id(), inside_music(), Job, add_library_album(), add_library_track(), AddAlbumRequest, AddAlbumTrack, AddTrackRequest (+23 more)

### Community 7 - "vue"
Cohesion: 0.09
Nodes (18): vue, navItems, { reviewCount, activeJobsCount, settingsWarn, refreshSidebar }, route, router, signOut(), meta, props (+10 more)

### Community 8 - "Download Worker & Backoff"
Cohesion: 0.10
Nodes (39): Prevention, Worker, candidate(), submit(), test_a_premium_job_fails_before_lookup_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned() (+31 more)

### Community 9 - "Deezer"
Cohesion: 0.26
Nodes (5): Deezer, test_deezer_artist_release_groups_and_tracks(), fake_fetch(), test_deezer_rate_limits_bursts(), test_deezer_search_and_error_wrapping()

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (71): apiDelete(), syncSidebar(), useSidebarState(), refreshSidebar(), setReviewCount(), activeJobs, allFilteredSelected, applyReviewResponse() (+63 more)

### Community 11 - "spotDL Command Builder"
Cohesion: 0.07
Nodes (38): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, build_args(), _flag(), Lookup (+30 more)

### Community 12 - "routes_settings.py"
Cohesion: 0.12
Nodes (39): Diagnosis (Verified on Current Tree), Configuration & Cookie Gate, Top 10 God Nodes (Most Connected Abstractions), apply_choice(), _blank(), _check_spotdl(), _coerce(), ConfigError (+31 more)

### Community 13 - "deps.py"
Cohesion: 0.10
Nodes (8): live_probe(), settings_are_premium(), _youtube_dl(), create_app(), spa_index(), LoginRequired, Services, _start_thread()

### Community 14 - "build_app"
Cohesion: 0.13
Nodes (11): Entrypoints & Core Records, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success(), _is_discord(), send_notification() (+3 more)

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.08
Nodes (33): accountUsername, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea(), currentPassword (+25 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.06
Nodes (33): AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addedAlbum, addedTrackIds, addingAlbum (+25 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (30): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, data, downloadSong() (+22 more)

### Community 18 - "conftest.py"
Cohesion: 0.05
Nodes (22): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+14 more)

### Community 19 - "youtube_dl.py"
Cohesion: 0.06
Nodes (28): Prevention, Problem, Solution, Why This Works, yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`, _Logger, build_yt_dlp_args(), download_youtube_audio() (+20 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.15
Nodes (24): Solution, require_download(), api_review_bulk_download(), _activity_events(), api_download(), api_history_pull(), api_history_status(), api_jobs() (+16 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "library.py"
Cohesion: 0.17
Nodes (8): archive_ids(), drop_track(), track_id(), _artist_in_filename(), _artist_tokens(), _artists_overlap(), SetupAlreadyCompleteError, normalize()

### Community 24 - "Library SQLite & FTS Internals"
Cohesion: 0.08
Nodes (5): DismissedRow, Library, reset_password(), test_reset_password_cli_helper(), test_old_jobs_table_can_queue_a_library_download()

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.09
Nodes (18): add_weak_row(), _cookie(), test_a_free_account_is_409(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_an_expired_cookie_is_409_and_the_next_tap_does_not_probe(), test_an_unknown_probe_is_409(), test_job_time_uses_the_configured_zone() (+10 more)

### Community 26 - "test_cookies.py"
Cohesion: 0.07
Nodes (31): classify(), ProbeResult, ScheduledTask, Clock, cookie(), gate(), premium_info(), Script (+23 more)

### Community 27 - "Song List & Browse UI"
Cohesion: 0.09
Nodes (22): added, adding, addToLibrary(), brokenCovers, download(), loading, queued, SongItem (+14 more)

### Community 28 - "json"
Cohesion: 0.16
Nodes (12): auth_gaps(), Candidate, _candidate(), parse_save_output(), env(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete() (+4 more)

### Community 29 - "test_first_run_setup.py"
Cohesion: 0.12
Nodes (6): _make_request(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), _make_request()

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.09
Nodes (27): @iconify-json/lucide, @nuxt/ui, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-router, vue-tsc (+19 more)

### Community 31 - "TOML & Env Config Loader"
Cohesion: 0.25
Nodes (18): load_settings(), test_bad_setting_is_named(), test_data_dir_browser_json_takes_precedence_over_ytm_auth(), test_defaults_suit_a_regular_account(), test_example_file_matches_the_defaults(), test_file_timezone_is_ignored(), test_generate_lrc_with_synced_lyrics_is_accepted(), test_invalid_toml_is_rejected() (+10 more)

### Community 32 - "Setup Wizard UI"
Cohesion: 0.10
Nodes (19): authFile, AuthStatusResponse, checking, confirmPassword, cookieFile, hasPremium, headersRaw, password (+11 more)

### Community 33 - "Auth Dependencies & Browse/Search Routes"
Cohesion: 0.14
Nodes (12): require_api(), require_page(), _sidebar_status(), song_json(), api_charts(), api_mood(), api_moods(), api_playlist() (+4 more)

### Community 34 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.33
Nodes (6): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 5. Data Model & SQLite Schema (`src/keo/library.py`), 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview

### Community 35 - "test_library.py"
Cohesion: 0.10
Nodes (22): 6. Download Pipeline & Fallback Strategy, Why This Works, test_artists_overlap_avoids_false_positives(), test_claim_next_takes_the_oldest_queued_job(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome(), test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table() (+14 more)

### Community 36 - "sync_followed_artists"
Cohesion: 0.13
Nodes (13): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists() (+5 more)

### Community 37 - "GitHub CI Workflow"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - "auth.py"
Cohesion: 0.22
Nodes (8): 8. Authentication, Onboarding & Security, _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized(), session_value(), test_token_free_auth_helpers_sessions_and_lockout_reset(), test_auth_helpers_api_key_sources_rotation_and_session_isolation()

### Community 39 - "Frontend JSON API Helpers"
Cohesion: 0.23
Nodes (14): addReleaseGroupToLibrary(), addRgTrackToLibrary(), checkRowAlbum(), downloadAlbumMissing(), downloadAlbumTrack(), downloadRow(), libraryMenuItems, loadLibrary() (+6 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.12
Nodes (16): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+8 more)

### Community 41 - ".audio_path"
Cohesion: 0.40
Nodes (4): DownloadResult, test_download_stores_nothing_when_no_file_appears(), test_download_stores_one_new_file(), download()

### Community 42 - "Activity Page UI"
Cohesion: 0.14
Nodes (15): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+7 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "History Pull Scheduling & Counts"
Cohesion: 0.15
Nodes (12): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), is_due(), HeardCount, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_after_an_ok_pull_today(), test_not_due_before_the_hour() (+4 more)

### Community 45 - "Review Queue & Dismissal Tests"
Cohesion: 0.16
Nodes (28): Prevention, ReviewRow, plays(), pull(), test_close_match_review_downloads_and_clears_review(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match() (+20 more)

### Community 46 - "MBTrack"
Cohesion: 0.26
Nodes (7): 4. Backend Modules Reference (`src/keo/`), Music Catalogs, MBTrack, ReleaseGroup, FakeMusicBrainz, test_artist_check_musicbrainz_and_release_group_tracks(), test_bookmark_track_and_album_assign_synthetic_mb_id_and_download_bookmarked_video()

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded"
Cohesion: 0.17
Nodes (10): Problem, Related Issues, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms, What Didn't Work, Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output, Problem, Related Issues (+2 more)

### Community 49 - "test_web_search.py"
Cohesion: 0.17
Nodes (3): test_download_api_reports_an_owned_song(), test_search_annotates_library_and_owned_status(), test_search_musicbrainz_returns_albums_and_songs()

### Community 50 - "_now"
Cohesion: 0.19
Nodes (11): AuthUser, hash_password(), _now(), _row_to_auth_user(), _validate_credentials(), test_v7_migrated_user_login_without_token_backfills_session_secret(), test_create_app_reset_password_env_preserves_api_key(), test_library_auth_user_seed_verify_update_and_rotate() (+3 more)

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.17
Nodes (7): Scheduler, HistoryPull, test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull()

### Community 52 - "apiPostJson"
Cohesion: 0.08
Nodes (31): 3. Project map, 10. Frontend SPA (`ui/src/`), apiGet(), apiPostForm(), apiPostJson(), handleResponse(), parseErrorDetail(), error (+23 more)

### Community 53 - "deezer.py"
Cohesion: 0.25
Nodes (3): _album_to_rg(), DeezerError, _default_fetch()

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.19
Nodes (6): readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - ".record_event"
Cohesion: 0.33
Nodes (4): Event, test_record_and_list_events(), test_activity_api_lists_recorded_events(), test_api_dashboard_library_review_activity_and_settings()

### Community 59 - "._process"
Cohesion: 0.39
Nodes (4): Solution, Why This Works, _is_provider_error(), test_owned_by_spotify_id_in_songs_or_archive()

### Community 60 - "CookieGate"
Cohesion: 0.24
Nodes (5): 2. Ponytail mode (always on, level: full), cookie_ready(), CookieGate, test_a_raised_probe_is_unknown_and_keeps_the_old_verdict(), test_missing_yt_dlp_is_unknown()

### Community 64 - "Docker Compose Dev Override"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 65 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.20
Nodes (4): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 66 - "run_health_checks"
Cohesion: 0.11
Nodes (24): Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution, _pkg_version(), run_health_checks(), api_system_status(), _dashboard_stats() (+16 more)

### Community 67 - "itemKey"
Cohesion: 0.22
Nodes (9): allVisibleSelected, isSelected(), itemKey(), openArtistCheck(), rowMenuItems(), selectedAlbumTracks, statusDotClass(), toggleAllVisible() (+1 more)

### Community 69 - "syncQueryAndReload"
Cohesion: 0.25
Nodes (8): clearArtistFilter(), filterByArtist(), onSearchInput(), onSortChange(), primaryArtistName(), setFilter(), setLibraryView(), syncQueryAndReload()

### Community 70 - "recycle.py"
Cohesion: 0.17
Nodes (21): 1. Knowledge base first: graphify, 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader), cleanup_recycle() (+13 more)

### Community 73 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 74 - "routes_settings.py"
Cohesion: 0.11
Nodes (13): is_premium(), backup_data(), check_package_updates(), last_backup_date(), _latest_pypi_version(), _check_cookie(), _group(), _label() (+5 more)

### Community 75 - "Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`"
Cohesion: 0.25
Nodes (7): Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`, Prevention, Problem, Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 76 - "Plan: Fix 4 Windows Path Failures in Baseline Pytest"
Cohesion: 0.50
Nodes (3): Changes, Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification

### Community 79 - "is_close"
Cohesion: 0.25
Nodes (9): _artists_close(), is_close(), Name, test_artist_inside_a_longer_name_as_whole_words_is_close(), test_different_title_is_not_close(), test_empty_artist_is_not_close(), test_normalize(), test_part_of_a_word_is_not_close() (+1 more)

### Community 80 - "virtualWindow"
Cohesion: 0.67
Nodes (3): albumWindow, rowWindow, virtualWindow()

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 662 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **4 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library SQLite & FTS Internals` to `scan.py`, `.add_to_library`, `Library Queue & Ownership`, `Download Worker & Backoff`, `routes_settings.py`, `deps.py`, `build_app`, `conftest.py`, `library.py`, `test_cookies.py`, `test_first_run_setup.py`, `test_library.py`, `sync_followed_artists`, `auth.py`, `.audio_path`, `History Pull Progress Tracker`, `History Pull Scheduling & Counts`, `Review Queue & Dismissal Tests`, `_now`, `Background Scheduler Loop`, `apiPostJson`, `.record_event`, `._process`, `CookieGate`, `recycle.py`, `routes_settings.py`?**
  _High betweenness centrality (0.154) - this node is a cross-community bridge._
- **Are the 44 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 44 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02702702702702703 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `apiPostJson` to `Library Page UI`, `Setup Wizard UI`, `recycle.py`, `vue`, `Frontend JSON API Helpers`, `TrashPage.vue`, `Activity Page UI`, `Review Page UI`, `routes_settings.py`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `Song List & Browse UI`?**
  _High betweenness centrality (0.123) - this node is a cross-community bridge._
- **Are the 70 inferred relationships involving `SpotdlSettings` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`SpotdlSettings` has 70 INFERRED edges - model-reasoned connections that need verification._
- **Should `scan.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05343320848938826 - nodes in this community are weakly interconnected._