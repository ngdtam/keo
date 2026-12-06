# Graph Report - music_project  (2026-12-05)

## Corpus Check
- 106 files · ~82,201 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 4, .lock 3, .example 1)

## Summary
- 1954 nodes · 5234 edges · 84 communities (74 shown, 10 thin omitted)
- Extraction: 76% EXTRACTED · 24% INFERRED · 0% AMBIGUOUS · INFERRED: 1270 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `818710bd`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- Audio Metadata & Disk Scan
- Core Web API Routes
- YouTube Music Catalog
- test_web_settings.py
- Library Queue & Ownership
- Library Routes & Dashboard Stats
- Vue Frontend Shell & Dependencies
- Download Worker & Backoff
- Deezer
- Review Page UI
- spotDL Command Builder
- routes_settings.py
- library.py
- build_app
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- Web Test Fixtures & Home API
- Native YouTube Audio Downloader
- GitHub Publish Workflow
- Queue & History API Routes
- Project Docs & Feature Inventory
- Library Bookmarking & Upsert
- Library SQLite & FTS Internals
- Queue API Tests & Formatting
- test_cookies.py
- Song List & Browse UI
- Auth Gaps & Settings Choices
- First-Run Setup & Password Reset
- Frontend Vite & Build Tooling
- TOML & Env Config Loader
- Setup Wizard UI
- Auth Dependencies & Browse/Search Routes
- CookieGate
- Library Schema & Ownership Tests
- sync_followed_artists
- GitHub CI Workflow
- .claim_next
- Frontend JSON API Helpers
- Docker Compose Runtime Config
- spotDL Download Results & Fakes
- Activity Page UI
- History Pull Progress Tracker
- History Pull Scheduling & Counts
- Review Queue & Dismissal Tests
- History Review & Dismissal Flow
- Frontend TypeScript Config
- ConfigError
- Session Auth & SPA Fallback
- Auth User & Password Hashing
- Background Scheduler Loop
- api.ts
- useSidebarState
- Playwright E2E Tests
- Review & Detail API Actions
- spotDL Candidate Lookup & Parsing
- Paths
- Browse API Tests
- ._process
- LRCLIB Synced Lyrics Fetcher
- Cookie Live Probe Logger
- test_web_ui_api.py
- Docker Compose Dev Override
- test_trigger_media_refresh_gets_url_and_swallows_errors
- test_web_search.py
- json
- Unconfigured YTM Artist Check Test
- Review Page History Polling
- API JSON Serialization Helper
- Python Package Manifest
- 1. Knowledge base first: graphify
- test_web_auth_api.py
- Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`
- MBTrack
- Kéo (`music_project`) — Complete Project Overview
- Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded
- test_web_home.py
- spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
- yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`
- Plan: Fix 4 Windows Path Failures in Baseline Pytest
- open_ytmusic

## God Nodes (most connected - your core abstractions)
1. `Library` - 139 edges
2. `SpotdlSettings` - 89 edges
3. `get_services()` - 85 edges
4. `Worker` - 55 edges
5. `Catalog` - 53 edges
6. `apiPostJson()` - 49 edges
7. `ConfigError` - 47 edges
8. `run_pull()` - 36 edges
9. `CookieGate` - 34 edges
10. `Spotdl` - 31 edges

## Surprising Connections (you probably didn't know these)
- `Solution` --references--> `build_yt_dlp_args()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Why This Works` --references--> `resolve_yt_dlp_output()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `1. Knowledge base first: graphify` --references--> `Catalog`  [INFERRED]
  AGENTS.md → src/keo/catalog.py
- `1. Knowledge base first: graphify` --references--> `ConfigError`  [INFERRED]
  AGENTS.md → src/keo/config.py
- `1. Knowledge base first: graphify` --references--> `SpotdlSettings`  [INFERRED]
  AGENTS.md → src/keo/config.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (84 total, 10 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.03
Nodes (87): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, albumWindow, allVisibleAlbums (+79 more)

### Community 1 - "Audio Metadata & Disk Scan"
Cohesion: 0.05
Nodes (61): Filesystem, Media Info, Recycle Bin & System, AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall (+53 more)

### Community 2 - "Core Web API Routes"
Cohesion: 0.07
Nodes (73): edition_flags(), get_services(), api_activity(), api_auth_status(), api_check_cookie(), api_check_updates(), api_dashboard(), api_library() (+65 more)

### Community 3 - "YouTube Music Catalog"
Cohesion: 0.05
Nodes (36): Surprising Connections, Prevention, Problem, Solution, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves, Catalog, _add(), _mood_playlists_from_browse() (+28 more)

### Community 4 - "test_web_settings.py"
Cohesion: 0.09
Nodes (12): ScheduledTask, test_history_pull_triggers_background_pull(), auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_writes_the_file_and_hides_the_bytes() (+4 more)

### Community 5 - "Library Queue & Ownership"
Cohesion: 0.10
Nodes (50): test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(), test_external_api_cover_library_trash_review_and_tasks(), test_dashboard_counts_review_and_jobs(), _file() (+42 more)

### Community 6 - "Library Routes & Dashboard Stats"
Cohesion: 0.05
Nodes (72): DeezerError, synthetic_mb_id(), inside_music(), Job, _artists_close(), is_close(), Name, cleanup_recycle() (+64 more)

### Community 7 - "Vue Frontend Shell & Dependencies"
Cohesion: 0.06
Nodes (31): vue, vue-router, vue-router@^4.5.0, navItems, { reviewCount, activeJobsCount, settingsWarn, refreshSidebar }, route, router, signOut() (+23 more)

### Community 8 - "Download Worker & Backoff"
Cohesion: 0.10
Nodes (42): Prevention, Worker, candidate(), test_close_match_review_downloads_and_clears_review(), submit(), test_a_premium_job_fails_before_lookup_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker() (+34 more)

### Community 9 - "Deezer"
Cohesion: 0.18
Nodes (9): Music Catalogs, _album_to_rg(), Deezer, _default_fetch(), ReleaseGroup, test_deezer_artist_release_groups_and_tracks(), fake_fetch(), test_deezer_rate_limits_bursts() (+1 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (42): activeJobs, allFilteredSelected, artistAutoQueue, artistInput, brokenThumbs, busy, CandidatesResponse, dismissed (+34 more)

### Community 11 - "spotDL Command Builder"
Cohesion: 0.15
Nodes (28): SpotdlSettings, build_args(), _flag(), Spotdl, _value(), _button_settings(), _parse_spotdl(), runner() (+20 more)

### Community 12 - "routes_settings.py"
Cohesion: 0.10
Nodes (30): Configuration & Cookie Gate, cookie_ready(), _is_oauth(), is_premium(), _render(), _replace_assignment(), save_choice(), save_cookie_file() (+22 more)

### Community 13 - "library.py"
Cohesion: 0.08
Nodes (10): archive_ids(), drop_track(), track_id(), settings_are_premium(), Services, _start_thread(), format_output_template(), resolve_yt_dlp_output() (+2 more)

### Community 14 - "build_app"
Cohesion: 0.13
Nodes (12): 4. Backend Modules Reference (`src/keo/`), Entrypoints & Core Records, build_app(), lifespan(), _on_failure(), _on_success(), _is_discord(), send_notification() (+4 more)

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.08
Nodes (33): accountUsername, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea(), currentPassword (+25 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.06
Nodes (33): AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addedAlbum, addedTrackIds, addingAlbum (+25 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (31): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, confirmDeleteSong(), coverBroken, data (+23 more)

### Community 18 - "Web Test Fixtures & Home API"
Cohesion: 0.20
Nodes (12): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+4 more)

### Community 19 - "Native YouTube Audio Downloader"
Cohesion: 0.14
Nodes (15): Diagnosis (Verified on Current Tree), build_yt_dlp_args(), download_youtube_audio(), DownloadResult, test_build_yt_dlp_args_default(), test_build_yt_dlp_args_supports_artist_subfolder_template(), test_build_yt_dlp_args_uses_output_template_and_max_length(), test_build_yt_dlp_args_uses_ytsearch_for_synthetic_mb_id() (+7 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.13
Nodes (23): Solution, CatalogError, require_download(), api_download(), api_history_pull(), api_history_status(), api_jobs(), api_retry() (+15 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "Library Bookmarking & Upsert"
Cohesion: 0.12
Nodes (19): test_add_to_library_inserts_and_deduplicates(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_mark_owned_updates_bookmarked_song_in_place(), test_scanned_song_cache_and_missing_cleanup(), test_album_grouping_uses_album_artist_and_trims_payload_with_fts(), test_artist_check_musicbrainz_and_release_group_tracks(), test_collect_rows_merges_mid_download_spotify_candidate_with_bookmarked_song(), test_cover_etag_304_and_local_cache() (+11 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.10
Nodes (17): format_job_time(), add_weak_row(), _cookie(), test_a_free_account_is_409(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_an_expired_cookie_is_409_and_the_next_tap_does_not_probe(), test_an_unknown_probe_is_409() (+9 more)

### Community 26 - "test_cookies.py"
Cohesion: 0.19
Nodes (19): classify(), ProbeResult, Clock, cookie(), gate(), premium_info(), Script, test_a_broken_probe_is_unknown() (+11 more)

### Community 27 - "Song List & Browse UI"
Cohesion: 0.09
Nodes (22): added, adding, addToLibrary(), brokenCovers, download(), loading, queued, SongItem (+14 more)

### Community 28 - "Auth Gaps & Settings Choices"
Cohesion: 0.25
Nodes (13): apply_choice(), test_a_normal_format_works_without_a_cookie_file(), test_an_audio_source_can_be_added_and_removed(), test_m4a_and_disable_need_a_cookie_file_that_exists(), test_opus_without_a_cookie_file_is_refused(), test_refused_choice_does_not_touch_the_file(), test_removing_synced_while_lrc_is_on_is_refused(), test_save_choice_appends_a_missing_line() (+5 more)

### Community 29 - "First-Run Setup & Password Reset"
Cohesion: 0.19
Nodes (11): hash_password(), SetupAlreadyCompleteError, _make_request(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_reset_password_cli_helper() (+3 more)

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.10
Nodes (25): @iconify-json/lucide, @nuxt/ui, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-tsc, dependencies (+17 more)

### Community 31 - "TOML & Env Config Loader"
Cohesion: 0.21
Nodes (19): load_settings(), test_bad_setting_is_named(), test_concurrent_config_writes_preserve_all_updates(), test_data_dir_browser_json_takes_precedence_over_ytm_auth(), test_defaults_suit_a_regular_account(), test_example_file_matches_the_defaults(), test_file_timezone_is_ignored(), test_generate_lrc_with_synced_lyrics_is_accepted() (+11 more)

### Community 32 - "Setup Wizard UI"
Cohesion: 0.09
Nodes (20): authFile, AuthStatusResponse, checking, confirmPassword, cookieFile, createAccount(), hasPremium, headersRaw (+12 more)

### Community 33 - "Auth Dependencies & Browse/Search Routes"
Cohesion: 0.10
Nodes (13): LoginRequired, require_api(), require_page(), _sidebar_status(), song_json(), api_charts(), api_mood(), api_moods() (+5 more)

### Community 34 - "CookieGate"
Cohesion: 0.17
Nodes (8): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), Top 10 God Nodes (Most Connected Abstractions), CookieGate, test_a_raised_probe_is_unknown_and_keeps_the_old_verdict(), __call__(), test_missing_yt_dlp_is_unknown()

### Community 35 - "Library Schema & Ownership Tests"
Cohesion: 0.12
Nodes (20): 6. Download Pipeline & Fallback Strategy, Why This Works, _artist_in_filename(), _artist_tokens(), _artists_overlap(), normalize(), test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job() (+12 more)

### Community 36 - "sync_followed_artists"
Cohesion: 0.14
Nodes (7): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists(), test_migrate_v15_to_v16_adds_followed_artists_auto_queue(), test_review_follow_sync_and_unfollow_artist_routes()

### Community 37 - "GitHub CI Workflow"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - ".claim_next"
Cohesion: 0.29
Nodes (4): test_claim_next_takes_the_oldest_queued_job(), test_requeue_running_after_a_restart(), test_retry_requeues_a_failed_job(), test_retry_a_failed_job()

### Community 39 - "Frontend JSON API Helpers"
Cohesion: 0.20
Nodes (18): apiPostJson(), addReleaseGroupToLibrary(), addRgTrackToLibrary(), downloadAlbumMissing(), downloadAlbumTrack(), libraryMenuItems, loadLibrary(), queueArtistTrack() (+10 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.12
Nodes (16): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+8 more)

### Community 41 - "spotDL Download Results & Fakes"
Cohesion: 0.20
Nodes (7): DownloadResult, Lookup, tail(), FakeSpotdl, test_tail_keeps_the_last_40_lines(), test_run_health_checks_api_key_length(), download()

### Community 42 - "Activity Page UI"
Cohesion: 0.14
Nodes (15): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+7 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.31
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "History Pull Scheduling & Counts"
Cohesion: 0.17
Nodes (12): is_due(), HeardCount, HistoryItem, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_failed_history_call_changes_nothing(), test_not_due_after_an_ok_pull_today(), test_not_due_before_the_hour(), test_not_retried_the_same_day_after_an_attempt() (+4 more)

### Community 45 - "Review Queue & Dismissal Tests"
Cohesion: 0.13
Nodes (15): DismissedRow, ReviewRow, test_add_review_keeps_or_replaces(), test_add_review_supports_close_match_reason_and_migrates_old_table(), test_add_review_supports_pending_reason(), test_dismiss_removes_from_review_and_does_not_blacklist(), test_mark_owned_clears_the_review_row(), test_migrate_v13_to_v15_adds_dismissed_and_review_columns() (+7 more)

### Community 46 - "History Review & Dismissal Flow"
Cohesion: 0.26
Nodes (17): Prevention, plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match(), test_multiple_unowned_songs_are_all_added_to_review(), test_owned_song_is_skipped() (+9 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "ConfigError"
Cohesion: 0.19
Nodes (10): _blank(), _check_spotdl(), _coerce(), ConfigError, _load_file(), _one_of(), _require(), _some_of() (+2 more)

### Community 49 - "Session Auth & SPA Fallback"
Cohesion: 0.17
Nodes (8): create_app(), spa_index(), _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized(), session_value(), test_auth_helpers_api_key_sources_rotation_and_session_isolation()

### Community 50 - "Auth User & Password Hashing"
Cohesion: 0.31
Nodes (5): AuthUser, _now(), _row_to_auth_user(), _validate_credentials(), test_create_app_reset_password_env_preserves_api_key()

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.14
Nodes (9): Scheduler, HistoryPull, WatchedPlaylist, test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull() (+1 more)

### Community 52 - "api.ts"
Cohesion: 0.09
Nodes (30): 3. Project map, 10. Frontend SPA (`ui/src/`), Settings, apiDelete(), apiGet(), apiPostForm(), handleResponse(), parseErrorDetail() (+22 more)

### Community 53 - "useSidebarState"
Cohesion: 0.33
Nodes (6): useSidebarState(), setReviewCount(), applyReviewResponse(), hasPendingReviewJobs(), startJobPolling(), stopJobPolling()

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.19
Nodes (6): readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "Review & Detail API Actions"
Cohesion: 0.21
Nodes (17): refreshSidebar(), bulkDismiss(), bulkDownload(), clearSelection(), dismissItem(), downloadReviewItem(), followArtist(), loadReview() (+9 more)

### Community 56 - "spotDL Candidate Lookup & Parsing"
Cohesion: 0.29
Nodes (5): Candidate, _candidate(), parse_save_output(), test_parse_save_output_reads_the_first_song_after_log_lines(), test_parse_save_output_without_a_song()

### Community 57 - "Paths"
Cohesion: 0.20
Nodes (3): Paths, _prepare_home(), paths()

### Community 59 - "._process"
Cohesion: 0.21
Nodes (9): Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, _is_provider_error() (+1 more)

### Community 61 - "Cookie Live Probe Logger"
Cohesion: 0.20
Nodes (4): live_probe(), _Logger, _youtube_dl(), read_audio_duration()

### Community 63 - "test_web_ui_api.py"
Cohesion: 0.15
Nodes (5): Event, test_record_and_list_events(), test_activity_api_lists_recorded_events(), test_api_dashboard_library_review_activity_and_settings(), test_api_library_detail_handles_spotify_and_404()

### Community 64 - "Docker Compose Dev Override"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 65 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.20
Nodes (4): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 66 - "test_web_search.py"
Cohesion: 0.17
Nodes (3): test_download_api_reports_an_owned_song(), test_search_annotates_library_and_owned_status(), test_search_musicbrainz_returns_albums_and_songs()

### Community 67 - "json"
Cohesion: 0.27
Nodes (8): auth_gaps(), _latest_pypi_version(), env(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete(), test_oauth_auth_is_complete_when_the_client_is_set(), test_oauth_auth_names_missing_token_fields_and_client()

### Community 69 - "Review Page History Polling"
Cohesion: 0.67
Nodes (3): checkHistoryNow(), startPolling(), stopPolling()

### Community 73 - "1. Knowledge base first: graphify"
Cohesion: 0.22
Nodes (8): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 74 - "test_web_auth_api.py"
Cohesion: 0.22
Nodes (3): _make_request(), test_library_migrates_v6_to_v7_with_auth_user(), test_login_rate_limit_and_https_secure_cookie()

### Community 75 - "Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`"
Cohesion: 0.25
Nodes (7): Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`, Prevention, Problem, Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 77 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.29
Nodes (7): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 5. Data Model & SQLite Schema (`src/keo/library.py`), 8. Authentication, Onboarding & Security, 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview

### Community 78 - "Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded"
Cohesion: 0.29
Nodes (5): Problem, Related Issues, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms, What Didn't Work

### Community 79 - "test_web_home.py"
Cohesion: 0.43
Nodes (4): _open(), test_auth_gap_shows_the_settings_sentence(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning()

### Community 80 - "spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL"
Cohesion: 0.33
Nodes (5): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works

### Community 81 - "yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`"
Cohesion: 0.33
Nodes (5): Prevention, Problem, Solution, Why This Works, yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`

### Community 82 - "Plan: Fix 4 Windows Path Failures in Baseline Pytest"
Cohesion: 0.50
Nodes (3): Changes, Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 658 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library SQLite & FTS Internals` to `Audio Metadata & Disk Scan`, `test_web_settings.py`, `Library Queue & Ownership`, `Library Routes & Dashboard Stats`, `Download Worker & Backoff`, `routes_settings.py`, `library.py`, `build_app`, `Web Test Fixtures & Home API`, `Library Bookmarking & Upsert`, `First-Run Setup & Password Reset`, `CookieGate`, `Library Schema & Ownership Tests`, `sync_followed_artists`, `.claim_next`, `spotDL Download Results & Fakes`, `History Pull Progress Tracker`, `History Pull Scheduling & Counts`, `Review Queue & Dismissal Tests`, `History Review & Dismissal Flow`, `Session Auth & SPA Fallback`, `Auth User & Password Hashing`, `Background Scheduler Loop`, `api.ts`, `._process`, `test_web_ui_api.py`, `1. Knowledge base first: graphify`, `test_web_auth_api.py`?**
  _High betweenness centrality (0.127) - this node is a cross-community bridge._
- **Are the 45 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 45 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02543859649122807 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `Frontend JSON API Helpers` to `Library Page UI`, `Setup Wizard UI`, `CookieGate`, `Review Page History Polling`, `Vue Frontend Shell & Dependencies`, `1. Knowledge base first: graphify`, `Activity Page UI`, `Review Page UI`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `api.ts`, `Review & Detail API Actions`, `Song List & Browse UI`?**
  _High betweenness centrality (0.126) - this node is a cross-community bridge._
- **Are the 72 inferred relationships involving `SpotdlSettings` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`SpotdlSettings` has 72 INFERRED edges - model-reasoned connections that need verification._
- **Should `Audio Metadata & Disk Scan` be split into smaller, more focused modules?**
  _Cohesion score 0.054392236976506636 - nodes in this community are weakly interconnected._