# Graph Report - music_project  (2026-12-05)

## Corpus Check
- 106 files · ~82,209 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 4, .lock 3, .example 1)

## Summary
- 1957 nodes · 5202 edges · 87 communities (78 shown, 9 thin omitted)
- Extraction: 75% EXTRACTED · 25% INFERRED · 0% AMBIGUOUS · INFERRED: 1278 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `818710bd`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- audio_info.py
- Core Web API Routes
- YouTube Music Catalog
- test_web_settings.py
- Library Queue & Ownership
- routes_library.py
- Vue Frontend Shell & Dependencies
- Download Worker & Backoff
- test_deezer_search_and_error_wrapping
- Review Page UI
- spotDL Command Builder
- routes_settings.py
- library.py
- main.py
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- conftest.py
- youtube_dl.py
- GitHub Publish Workflow
- Queue & History API Routes
- Project Docs & Feature Inventory
- Library Bookmarking & Upsert
- Library SQLite & FTS Internals
- Queue API Tests & Formatting
- test_cookies.py
- Song List & Browse UI
- Auth Gaps & Settings Choices
- test_first_run_setup.py
- Frontend Vite & Build Tooling
- TOML & Env Config Loader
- Setup Wizard UI
- Auth Dependencies & Browse/Search Routes
- CookieGate
- test_library.py
- sync_followed_artists
- GitHub CI Workflow
- _now
- Frontend JSON API Helpers
- Docker Compose Runtime Config
- .audio_path
- Activity Page UI
- History Pull Progress Tracker
- History Pull Scheduling & Counts
- Review Queue & Dismissal Tests
- History Review & Dismissal Flow
- Frontend TypeScript Config
- CatalogError
- Session Auth & SPA Fallback
- Auth User & Password Hashing
- Background Scheduler Loop
- api.ts
- loadReview
- Playwright E2E Tests
- Review & Detail API Actions
- spotDL Candidate Lookup & Parsing
- Paths
- Browse API Tests
- ._process
- scan.py
- Cookie Live Probe Logger
- CLI Entrypoint & App Wiring
- .list_songs
- Docker Compose Dev Override
- test_trigger_media_refresh_gets_url_and_swallows_errors
- test_web_search.py
- system.py
- Unconfigured YTM Artist Check Test
- Review Page History Polling
- recycle.py
- Python Package Manifest
- TrashPage.vue
- test_web_auth_api.py
- Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`
- MBTrack
- Kéo (`music_project`) — Complete Project Overview
- Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded
- is_close
- spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
- backup_data
- api_setup
- ReleaseGroup
- create_app
- reset_password
- SetupAlreadyCompleteError

## God Nodes (most connected - your core abstractions)
1. `Library` - 139 edges
2. `SpotdlSettings` - 88 edges
3. `get_services()` - 85 edges
4. `Worker` - 55 edges
5. `Catalog` - 53 edges
6. `apiPostJson()` - 49 edges
7. `ConfigError` - 38 edges
8. `run_pull()` - 36 edges
9. `CookieGate` - 34 edges
10. `Spotdl` - 31 edges

## Surprising Connections (you probably didn't know these)
- `Diagnosis (Verified on Current Tree)` --references--> `test_premium_settings_load()`  [INFERRED]
  docs/plans/2026-12-05-fix-windows-toml-and-path-tests.md → tests/test_config.py
- `Diagnosis (Verified on Current Tree)` --references--> `test_concurrent_config_writes_preserve_all_updates()`  [INFERRED]
  docs/plans/2026-12-05-fix-windows-toml-and-path-tests.md → tests/test_config.py
- `Diagnosis (Verified on Current Tree)` --references--> `test_cookie_upload_writes_the_file_and_hides_the_bytes()`  [INFERRED]
  docs/plans/2026-12-05-fix-windows-toml-and-path-tests.md → tests/test_web_settings.py
- `Filesystem, Media Info, Recycle Bin & System` --references--> `AudioView`  [INFERRED]
  docs/project-overview.md → src/keo/audio_info.py
- `1. Knowledge base first: graphify` --references--> `SpotdlSettings`  [INFERRED]
  AGENTS.md → src/keo/config.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (87 total, 9 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.03
Nodes (87): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, albumWindow, allVisibleAlbums (+79 more)

### Community 1 - "audio_info.py"
Cohesion: 0.12
Nodes (23): AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall, _parse() (+15 more)

### Community 2 - "Core Web API Routes"
Cohesion: 0.08
Nodes (66): get_services(), api_activity(), api_auth_status(), api_check_cookie(), api_check_updates(), api_dashboard(), api_library(), api_library_bulk() (+58 more)

### Community 3 - "YouTube Music Catalog"
Cohesion: 0.06
Nodes (36): Surprising Connections, Prevention, Problem, Solution, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves, Catalog, _add(), _mood_playlists_from_browse() (+28 more)

### Community 4 - "test_web_settings.py"
Cohesion: 0.09
Nodes (12): ScheduledTask, test_history_pull_triggers_background_pull(), auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_writes_the_file_and_hides_the_bytes() (+4 more)

### Community 5 - "Library Queue & Ownership"
Cohesion: 0.11
Nodes (49): test_owned_song_is_not_queued(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_plan_organize_prefers_embedded_tags_over_stale_db_artist(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(), test_external_api_cover_library_trash_review_and_tasks(), test_dashboard_counts_review_and_jobs() (+41 more)

### Community 6 - "routes_library.py"
Cohesion: 0.13
Nodes (32): inside_music(), Job, _dashboard_stats(), _bulk_library_items(), _cached_cover(), _collect_rows(), _delete_song_item(), _format_bytes() (+24 more)

### Community 7 - "Vue Frontend Shell & Dependencies"
Cohesion: 0.06
Nodes (34): @nuxt/ui, vue, vue-router, dependencies, @nuxt/ui@^4.0.0, vue@^3.5.0, vue-router@^4.5.0, navItems (+26 more)

### Community 8 - "Download Worker & Backoff"
Cohesion: 0.11
Nodes (35): Prevention, Worker, candidate(), submit(), test_a_premium_job_fails_before_lookup_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned() (+27 more)

### Community 9 - "test_deezer_search_and_error_wrapping"
Cohesion: 0.24
Nodes (4): test_deezer_artist_release_groups_and_tracks(), fake_fetch(), test_deezer_rate_limits_bursts(), test_deezer_search_and_error_wrapping()

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (42): activeJobs, allFilteredSelected, artistAutoQueue, artistInput, brokenThumbs, busy, CandidatesResponse, dismissed (+34 more)

### Community 11 - "spotDL Command Builder"
Cohesion: 0.15
Nodes (28): SpotdlSettings, build_args(), _flag(), Spotdl, _value(), _button_settings(), _parse_spotdl(), runner() (+20 more)

### Community 12 - "routes_settings.py"
Cohesion: 0.12
Nodes (30): Configuration & Cookie Gate, _blank(), _check_spotdl(), _coerce(), ConfigError, cookie_ready(), _is_oauth(), is_premium() (+22 more)

### Community 13 - "library.py"
Cohesion: 0.10
Nodes (6): archive_ids(), drop_track(), track_id(), settings_are_premium(), edition_flags(), _start_thread()

### Community 14 - "main.py"
Cohesion: 0.15
Nodes (10): Entrypoints & Core Records, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success(), _is_discord(), send_notification() (+2 more)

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
Cohesion: 0.07
Nodes (18): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+10 more)

### Community 19 - "youtube_dl.py"
Cohesion: 0.06
Nodes (30): Changes, Diagnosis (Verified on Current Tree), Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification, Prevention, Problem, Solution, Why This Works (+22 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.16
Nodes (22): Solution, require_download(), api_review_bulk_download(), api_download(), api_history_pull(), api_history_status(), api_jobs(), api_retry() (+14 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "Library Bookmarking & Upsert"
Cohesion: 0.10
Nodes (23): _artist_in_filename(), _artist_tokens(), _artists_overlap(), _row_to_song(), Song, normalize(), test_scanned_song_cache_and_missing_cleanup(), test_album_grouping_uses_album_artist_and_trims_payload_with_fts() (+15 more)

### Community 24 - "Library SQLite & FTS Internals"
Cohesion: 0.09
Nodes (3): DismissedRow, HistoryPull, Library

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.09
Nodes (19): add_weak_row(), _cookie(), test_a_free_account_is_409(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_an_expired_cookie_is_409_and_the_next_tap_does_not_probe(), test_an_unknown_probe_is_409(), test_job_time_uses_the_configured_zone() (+11 more)

### Community 26 - "test_cookies.py"
Cohesion: 0.19
Nodes (19): classify(), ProbeResult, Clock, cookie(), gate(), premium_info(), Script, test_a_broken_probe_is_unknown() (+11 more)

### Community 27 - "Song List & Browse UI"
Cohesion: 0.09
Nodes (22): added, adding, addToLibrary(), brokenCovers, download(), loading, queued, SongItem (+14 more)

### Community 28 - "Auth Gaps & Settings Choices"
Cohesion: 0.15
Nodes (19): apply_choice(), auth_gaps(), env(), test_a_normal_format_works_without_a_cookie_file(), test_an_audio_source_can_be_added_and_removed(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete() (+11 more)

### Community 29 - "test_first_run_setup.py"
Cohesion: 0.17
Nodes (6): _make_request(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_v7_migrated_user_login_without_token_backfills_session_secret()

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.11
Nodes (21): @iconify-json/lucide, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-tsc, @iconify-json/lucide@^1.2.0, devDependencies (+13 more)

### Community 31 - "TOML & Env Config Loader"
Cohesion: 0.23
Nodes (19): load_settings(), test_bad_setting_is_named(), test_concurrent_config_writes_preserve_all_updates(), test_data_dir_browser_json_takes_precedence_over_ytm_auth(), test_defaults_suit_a_regular_account(), test_example_file_matches_the_defaults(), test_file_timezone_is_ignored(), test_generate_lrc_with_synced_lyrics_is_accepted() (+11 more)

### Community 32 - "Setup Wizard UI"
Cohesion: 0.09
Nodes (20): authFile, AuthStatusResponse, checking, confirmPassword, cookieFile, createAccount(), hasPremium, headersRaw (+12 more)

### Community 33 - "Auth Dependencies & Browse/Search Routes"
Cohesion: 0.17
Nodes (10): LoginRequired, require_api(), require_page(), _sidebar_status(), song_json(), api_charts(), api_mood(), api_moods() (+2 more)

### Community 34 - "CookieGate"
Cohesion: 0.10
Nodes (18): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 3. Project map, 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits (+10 more)

### Community 35 - "test_library.py"
Cohesion: 0.16
Nodes (15): 6. Download Pipeline & Fallback Strategy, Why This Works, test_add_to_library_inserts_and_deduplicates(), test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_mark_owned_updates_bookmarked_song_in_place(), test_old_database_leaves_pull_facts_null() (+7 more)

### Community 36 - "sync_followed_artists"
Cohesion: 0.16
Nodes (12): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists() (+4 more)

### Community 37 - "GitHub CI Workflow"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - "_now"
Cohesion: 0.19
Nodes (8): _now(), test_claim_next_takes_the_oldest_queued_job(), test_finish_records_the_outcome(), test_requeue_running_after_a_restart(), test_retry_requeues_a_failed_job(), test_collect_rows_merges_mid_download_spotify_candidate_with_bookmarked_song(), test_queued_and_running_jobs_not_counted_as_missing_and_detail_keeps_jobs(), test_retry_a_failed_job()

### Community 39 - "Frontend JSON API Helpers"
Cohesion: 0.20
Nodes (18): apiPostJson(), addReleaseGroupToLibrary(), addRgTrackToLibrary(), downloadAlbumMissing(), downloadRow(), libraryMenuItems, loadLibrary(), queueArtistTrack() (+10 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.12
Nodes (16): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+8 more)

### Community 41 - ".audio_path"
Cohesion: 0.47
Nodes (4): DownloadResult, test_download_stores_nothing_when_no_file_appears(), test_download_stores_one_new_file(), download()

### Community 42 - "Activity Page UI"
Cohesion: 0.14
Nodes (15): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+7 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "History Pull Scheduling & Counts"
Cohesion: 0.18
Nodes (10): Architecture Health & Open Questions, is_due(), HeardCount, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_after_an_ok_pull_today(), test_not_due_before_the_hour(), test_not_retried_the_same_day_after_an_attempt(), test_count_recent_counts_today_yesterday_and_this_week() (+2 more)

### Community 45 - "Review Queue & Dismissal Tests"
Cohesion: 0.21
Nodes (14): Prevention, ReviewRow, test_close_match_review_downloads_and_clears_review(), test_add_review_keeps_or_replaces(), test_add_review_supports_close_match_reason_and_migrates_old_table(), test_add_review_supports_pending_reason(), test_dismiss_removes_from_review_and_does_not_blacklist(), test_mark_owned_clears_the_review_row() (+6 more)

### Community 46 - "History Review & Dismissal Flow"
Cohesion: 0.33
Nodes (14): plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing(), test_multiple_unowned_songs_are_all_added_to_review(), test_owned_song_is_skipped() (+6 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "CatalogError"
Cohesion: 0.10
Nodes (21): CatalogError, DeezerError, synthetic_mb_id(), add_library_album(), add_library_track(), AddAlbumRequest, AddAlbumTrack, AddTrackRequest (+13 more)

### Community 49 - "Session Auth & SPA Fallback"
Cohesion: 0.22
Nodes (8): 8. Authentication, Onboarding & Security, _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized(), session_value(), test_token_free_auth_helpers_sessions_and_lockout_reset(), test_auth_helpers_api_key_sources_rotation_and_session_isolation()

### Community 50 - "Auth User & Password Hashing"
Cohesion: 0.24
Nodes (7): AuthUser, hash_password(), _row_to_auth_user(), _validate_credentials(), test_create_app_reset_password_env_preserves_api_key(), test_library_auth_user_seed_verify_update_and_rotate(), test_login_rate_limit_and_https_secure_cookie()

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.21
Nodes (6): Scheduler, test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull()

### Community 52 - "api.ts"
Cohesion: 0.18
Nodes (13): 10. Frontend SPA (`ui/src/`), apiGet(), apiPostForm(), handleResponse(), parseErrorDetail(), activeJobsCount, reviewCount, settingsWarn (+5 more)

### Community 53 - "loadReview"
Cohesion: 0.23
Nodes (14): syncSidebar(), useSidebarState(), refreshSidebar(), setReviewCount(), applyReviewResponse(), bulkDismiss(), bulkDownload(), clearSelection() (+6 more)

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.19
Nodes (6): readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "Review & Detail API Actions"
Cohesion: 0.20
Nodes (12): apiDelete(), followArtist(), openIgnored(), pickCandidate(), restoreDismissed(), showError(), syncArtists(), syncPlaylists() (+4 more)

### Community 56 - "spotDL Candidate Lookup & Parsing"
Cohesion: 0.29
Nodes (5): Candidate, _candidate(), parse_save_output(), test_parse_save_output_reads_the_first_song_after_log_lines(), test_parse_save_output_without_a_song()

### Community 57 - "Paths"
Cohesion: 0.15
Nodes (5): Paths, _prepare_home(), tail(), paths(), test_tail_keeps_the_last_40_lines()

### Community 59 - "._process"
Cohesion: 0.12
Nodes (15): Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, _is_provider_error() (+7 more)

### Community 60 - "scan.py"
Cohesion: 0.15
Nodes (19): Filesystem, Media Info, Recycle Bin & System, _cache_song(), EasyTags, _fallback_artist_title(), _first_tag(), _has_cover(), organize_library(), _parse_int_pair() (+11 more)

### Community 61 - "Cookie Live Probe Logger"
Cohesion: 0.29
Nodes (3): live_probe(), _Logger, _youtube_dl()

### Community 63 - ".list_songs"
Cohesion: 0.23
Nodes (16): list_audio(), scan(), ScanResult, test_list_audio_finds_nested_artist_folders_and_skips_recycle(), test_organize_library_renames_audio_and_lrc_sidecar(), test_read_tags_and_organize_preserve_multiple_artists(), test_scan_clears_deleted_files_and_handles_corrupt_tags(), test_scan_extracts_album_artist_track_and_disc_numbers() (+8 more)

### Community 64 - "Docker Compose Dev Override"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 65 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.20
Nodes (4): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 66 - "test_web_search.py"
Cohesion: 0.15
Nodes (3): test_download_api_reports_an_owned_song(), test_search_annotates_library_and_owned_status(), test_search_musicbrainz_returns_albums_and_songs()

### Community 67 - "system.py"
Cohesion: 0.15
Nodes (7): check_package_updates(), _latest_pypi_version(), _pkg_version(), run_health_checks(), _check_updates(), test_check_package_updates_compares_pypi_versions(), test_run_health_checks_reports_music_tools_and_pull()

### Community 69 - "Review Page History Polling"
Cohesion: 0.67
Nodes (3): checkHistoryNow(), startPolling(), stopPolling()

### Community 70 - "recycle.py"
Cohesion: 0.30
Nodes (14): cleanup_recycle(), delete_from_recycle(), empty_recycle(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem, restore_from_recycle() (+6 more)

### Community 73 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 74 - "test_web_auth_api.py"
Cohesion: 0.17
Nodes (5): Lookup, FakeSpotdl, _make_request(), test_library_migrates_v6_to_v7_with_auth_user(), test_run_health_checks_api_key_length()

### Community 75 - "Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`"
Cohesion: 0.25
Nodes (7): Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`, Prevention, Problem, Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 77 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.25
Nodes (8): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 4. Backend Modules Reference (`src/keo/`), 5. Data Model & SQLite Schema (`src/keo/library.py`), 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview, Music Catalogs

### Community 78 - "Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded"
Cohesion: 0.29
Nodes (5): Problem, Related Issues, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms, What Didn't Work

### Community 79 - "is_close"
Cohesion: 0.30
Nodes (9): _artists_close(), is_close(), Name, test_artist_inside_a_longer_name_as_whole_words_is_close(), test_different_title_is_not_close(), test_empty_artist_is_not_close(), test_normalize(), test_part_of_a_word_is_not_close() (+1 more)

### Community 80 - "spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL"
Cohesion: 0.33
Nodes (5): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works

### Community 81 - "backup_data"
Cohesion: 0.23
Nodes (8): backup_data(), last_backup_date(), _run_backup(), test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_migrates_v0_db_preserving_rows(), test_migrates_v9_db_to_v10_preserving_rows(), test_backup_data_copies_db_archive_config_and_rotates()

### Community 82 - "api_setup"
Cohesion: 0.31
Nodes (9): api_logout(), api_setup(), api_update_credentials(), CredentialsRequest, _is_https(), _set_session_cookie(), SetupRequest, UpdateCredentialsRequest (+1 more)

### Community 83 - "ReleaseGroup"
Cohesion: 0.39
Nodes (3): _album_to_rg(), _default_fetch(), ReleaseGroup

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 660 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library SQLite & FTS Internals` to `YouTube Music Catalog`, `test_web_settings.py`, `Library Queue & Ownership`, `Download Worker & Backoff`, `library.py`, `main.py`, `conftest.py`, `Library Bookmarking & Upsert`, `test_first_run_setup.py`, `CookieGate`, `test_library.py`, `sync_followed_artists`, `_now`, `.audio_path`, `History Pull Progress Tracker`, `History Pull Scheduling & Counts`, `Review Queue & Dismissal Tests`, `Session Auth & SPA Fallback`, `Auth User & Password Hashing`, `Background Scheduler Loop`, `._process`, `scan.py`, `.list_songs`, `test_web_search.py`, `system.py`, `recycle.py`, `test_web_auth_api.py`, `backup_data`, `reset_password`?**
  _High betweenness centrality (0.129) - this node is a cross-community bridge._
- **Are the 45 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 45 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02543859649122807 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `Frontend JSON API Helpers` to `Library Page UI`, `Setup Wizard UI`, `CookieGate`, `Review Page History Polling`, `Vue Frontend Shell & Dependencies`, `TrashPage.vue`, `Activity Page UI`, `Review Page UI`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `api.ts`, `loadReview`, `Review & Detail API Actions`, `Song List & Browse UI`?**
  _High betweenness centrality (0.117) - this node is a cross-community bridge._
- **Are the 72 inferred relationships involving `SpotdlSettings` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`SpotdlSettings` has 72 INFERRED edges - model-reasoned connections that need verification._
- **Should `audio_info.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11596638655462185 - nodes in this community are weakly interconnected._