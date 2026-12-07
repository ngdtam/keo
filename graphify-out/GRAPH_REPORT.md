# Graph Report - music_project  (2026-12-07)

## Corpus Check
- 108 files · ~84,550 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 4, .lock 3, .example 1)

## Summary
- 1979 nodes · 5248 edges · 93 communities (81 shown, 12 thin omitted)
- Extraction: 76% EXTRACTED · 24% INFERRED · 0% AMBIGUOUS · INFERRED: 1264 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2e7afca3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- scan.py
- routes_api.py
- Catalog
- .add_to_library
- Library Queue & Ownership
- routes_library.py
- get_services
- Download Worker & Backoff
- deezer.py
- Review Page UI
- spotDL Command Builder
- routes_settings.py
- app.py
- build_app
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- conftest.py
- test_youtube_dl.py
- GitHub Publish Workflow
- Queue & History API Routes
- Project Docs & Feature Inventory
- spotdl_cmd.py
- Library SQLite & FTS Internals
- Queue API Tests & Formatting
- test_web_settings.py
- Song List & Browse UI
- json
- test_first_run_setup.py
- Frontend Vite & Build Tooling
- TOML & Env Config Loader
- Setup Wizard UI
- Auth Dependencies & Browse/Search Routes
- test_history.py
- test_library.py
- sync_followed_artists
- GitHub CI Workflow
- auth.py
- Frontend JSON API Helpers
- Docker Compose Runtime Config
- .audio_path
- Activity Page UI
- History Pull Progress Tracker
- HistoryItem
- Review Queue & Dismissal Tests
- jobs.py
- Frontend TypeScript Config
- Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded
- FakeCatalog
- _now
- Background Scheduler Loop
- api.ts
- test_catalog.py
- Playwright E2E Tests
- test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not
- _json_safe
- test_cookies.py
- test_web_home.py
- ._process
- CookieGate
- loadReview
- catalog.py
- api_login
- history.py
- test_trigger_media_refresh_gets_url_and_swallows_errors
- run_health_checks
- Job
- Unconfigured YTM Artist Check Test
- FakeYTMusic
- recycle.py
- Python Package Manifest
- TrashPage.vue
- routes_settings.py
- Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`
- showError
- Paths
- pathlib
- is_close
- cookies.py
- test_web_browse.py
- AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)
- yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`
- .mood_playlists
- spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
- CatalogError
- classify
- .list_tasks
- test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses
- SetupAlreadyCompleteError
- Clock
- checkHistoryNow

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
- `Why This Works` --references--> `resolve_yt_dlp_output()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Solution` --references--> `build_yt_dlp_args()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Why This Works` --references--> `download_youtube_audio()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-m4a-transcodes-opus-at-453kbps-without-format-selector.md → src/keo/youtube_dl.py
- `Entrypoints & Core Records` --references--> `Spotdl`  [INFERRED]
  docs/project-overview.md → src/keo/spotdl_cmd.py
- `1. Knowledge base first: graphify` --references--> `ConfigError`  [INFERRED]
  AGENTS.md → src/keo/config.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (93 total, 12 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.03
Nodes (87): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, albumWindow, allVisibleAlbums (+79 more)

### Community 1 - "scan.py"
Cohesion: 0.06
Nodes (58): Filesystem, Media Info, Recycle Bin & System, AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall (+50 more)

### Community 2 - "routes_api.py"
Cohesion: 0.07
Nodes (44): edition_flags(), api_check_updates(), api_library_bulk(), api_library_link_song(), api_library_organize(), api_library_organize_preview(), api_library_redownload_missing(), api_library_rescan() (+36 more)

### Community 3 - "Catalog"
Cohesion: 0.23
Nodes (8): Surprising Connections, Catalog, test_unconfigured_catalog_raises_and_hot_reloads_with_use(), test_first_run_setup_api_and_ytm_hot_reload(), test_setup_remember_false_omits_max_age(), test_setup_spa_redirects(), test_ytm_oauth_requires_client_credentials_and_unconfigured_search_returns_502(), test_current_premium_choice_without_a_cookie_file_is_shown()

### Community 4 - ".add_to_library"
Cohesion: 0.12
Nodes (24): Prevention / Guardrail, test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_inserts_and_deduplicates(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_mark_owned_updates_bookmarked_song_in_place(), test_scanned_song_cache_and_missing_cleanup(), test_set_audio_cache_preserves_release_group_album_and_track(), test_album_grouping_uses_album_artist_and_trims_payload_with_fts() (+16 more)

### Community 5 - "Library Queue & Ownership"
Cohesion: 0.11
Nodes (49): test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_retry_requeues_a_failed_job(), test_plan_organize_prefers_embedded_tags_over_stale_db_artist(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(), test_external_api_cover_library_trash_review_and_tasks() (+41 more)

### Community 6 - "routes_library.py"
Cohesion: 0.14
Nodes (21): synthetic_mb_id(), add_library_album(), add_library_track(), AddAlbumRequest, AddAlbumTrack, AddTrackRequest, _bookmark_deezer_tracks(), _cached_cover() (+13 more)

### Community 7 - "get_services"
Cohesion: 0.20
Nodes (21): get_services(), api_activity(), api_auth_status(), api_dashboard(), api_library(), api_library_cover(), api_library_delete(), api_library_detail() (+13 more)

### Community 8 - "Download Worker & Backoff"
Cohesion: 0.10
Nodes (38): 6. Download Pipeline & Fallback Strategy, Why This Works, Prevention, Worker, candidate(), submit(), test_a_premium_job_fails_before_lookup_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium() (+30 more)

### Community 9 - "deezer.py"
Cohesion: 0.06
Nodes (24): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 4. Backend Modules Reference (`src/keo/`), 5. Data Model & SQLite Schema (`src/keo/library.py`), 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview, Music Catalogs (+16 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (42): activeJobs, allFilteredSelected, artistAutoQueue, artistInput, brokenThumbs, busy, CandidatesResponse, dismissed (+34 more)

### Community 11 - "spotDL Command Builder"
Cohesion: 0.14
Nodes (28): 1. Knowledge base first: graphify, Top 10 God Nodes (Most Connected Abstractions), SpotdlSettings, build_args(), Spotdl, _button_settings(), _parse_spotdl(), runner() (+20 more)

### Community 12 - "routes_settings.py"
Cohesion: 0.14
Nodes (27): Configuration & Cookie Gate, apply_choice(), _blank(), _check_spotdl(), _coerce(), ConfigError, _is_oauth(), _load_file() (+19 more)

### Community 13 - "app.py"
Cohesion: 0.15
Nodes (4): create_app(), spa_index(), LoginRequired, Services

### Community 14 - "build_app"
Cohesion: 0.16
Nodes (9): Entrypoints & Core Records, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success(), _is_discord(), send_notification() (+1 more)

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.08
Nodes (35): apiPostForm(), accountUsername, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea() (+27 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.06
Nodes (33): AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addedAlbum, addedTrackIds, addingAlbum (+25 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (30): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, data, downloadSong() (+22 more)

### Community 18 - "conftest.py"
Cohesion: 0.14
Nodes (13): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+5 more)

### Community 19 - "test_youtube_dl.py"
Cohesion: 0.10
Nodes (25): Changes, Diagnosis (Verified on Current Tree), Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification, Prevention, Problem, Related Issues, Solution (+17 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.14
Nodes (19): Solution, require_download(), api_download(), api_history_pull(), api_history_status(), api_jobs(), api_retry(), api_review() (+11 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "spotdl_cmd.py"
Cohesion: 0.10
Nodes (16): archive_ids(), drop_track(), track_id(), settings_are_premium(), Candidate, _candidate(), DownloadResult, _flag() (+8 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.09
Nodes (20): format_job_time(), add_weak_row(), _cookie(), test_a_free_account_is_409(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_activity_api_lists_recorded_events(), test_an_expired_cookie_is_409_and_the_next_tap_does_not_probe() (+12 more)

### Community 26 - "test_web_settings.py"
Cohesion: 0.11
Nodes (8): ProbeResult, auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_writes_the_file_and_hides_the_bytes(), test_opus_is_saved_when_the_cookie_file_exists()

### Community 27 - "Song List & Browse UI"
Cohesion: 0.09
Nodes (22): added, adding, addToLibrary(), brokenCovers, download(), loading, queued, SongItem (+14 more)

### Community 28 - "json"
Cohesion: 0.17
Nodes (12): auth_gaps(), env(), test_a_normal_format_works_without_a_cookie_file(), test_an_audio_source_can_be_added_and_removed(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete(), test_oauth_auth_is_complete_when_the_client_is_set() (+4 more)

### Community 29 - "test_first_run_setup.py"
Cohesion: 0.12
Nodes (6): _make_request(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), _make_request()

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.10
Nodes (25): @iconify-json/lucide, @nuxt/ui, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-tsc, dependencies (+17 more)

### Community 31 - "TOML & Env Config Loader"
Cohesion: 0.23
Nodes (19): load_settings(), test_bad_setting_is_named(), test_concurrent_config_writes_preserve_all_updates(), test_data_dir_browser_json_takes_precedence_over_ytm_auth(), test_defaults_suit_a_regular_account(), test_example_file_matches_the_defaults(), test_file_timezone_is_ignored(), test_generate_lrc_with_synced_lyrics_is_accepted() (+11 more)

### Community 32 - "Setup Wizard UI"
Cohesion: 0.09
Nodes (20): authFile, AuthStatusResponse, checking, confirmPassword, cookieFile, createAccount(), hasPremium, headersRaw (+12 more)

### Community 33 - "Auth Dependencies & Browse/Search Routes"
Cohesion: 0.13
Nodes (13): require_api(), require_page(), _sidebar_status(), song_json(), _start_thread(), api_charts(), api_mood(), api_moods() (+5 more)

### Community 34 - "test_history.py"
Cohesion: 0.19
Nodes (20): Prevention, is_due(), plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_existing_review_row_is_kept_on_another_weak_match() (+12 more)

### Community 35 - "test_library.py"
Cohesion: 0.15
Nodes (16): test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome(), test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_migrate_v16_to_v17_deduplicates_and_restores_album(), test_migrates_v0_db_preserving_rows(), test_migrates_v9_db_to_v10_preserving_rows() (+8 more)

### Community 36 - "sync_followed_artists"
Cohesion: 0.15
Nodes (13): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists() (+5 more)

### Community 37 - "GitHub CI Workflow"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - "auth.py"
Cohesion: 0.24
Nodes (8): 8. Authentication, Onboarding & Security, _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized(), session_value(), test_token_free_auth_helpers_sessions_and_lockout_reset(), test_auth_helpers_api_key_sources_rotation_and_session_isolation()

### Community 39 - "Frontend JSON API Helpers"
Cohesion: 0.21
Nodes (17): apiPostJson(), addReleaseGroupToLibrary(), addRgTrackToLibrary(), downloadAlbumMissing(), downloadRow(), libraryMenuItems, loadLibrary(), queueArtistTrack() (+9 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.12
Nodes (16): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+8 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.14
Nodes (15): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+7 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "HistoryItem"
Cohesion: 0.27
Nodes (7): HeardCount, HistoryItem, test_history_preserves_multiple_artists(), test_count_recent_counts_today_yesterday_and_this_week(), test_count_today_counts_only_today(), test_failed_pull_is_not_an_ok_pull(), test_run_health_checks_reports_music_tools_and_pull()

### Community 45 - "Review Queue & Dismissal Tests"
Cohesion: 0.19
Nodes (14): DismissedRow, ReviewRow, test_close_match_review_downloads_and_clears_review(), test_add_review_keeps_or_replaces(), test_add_review_supports_close_match_reason_and_migrates_old_table(), test_add_review_supports_pending_reason(), test_dismiss_removes_from_review_and_does_not_blacklist(), test_mark_owned_clears_the_review_row() (+6 more)

### Community 46 - "jobs.py"
Cohesion: 0.15
Nodes (9): _is_provider_error(), fetch_lrclib_lrc(), format_output_template(), read_audio_duration(), resolve_yt_dlp_output(), sanitize_filename(), write_tags(), test_sanitize_filename() (+1 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded"
Cohesion: 0.17
Nodes (10): Problem, Related Issues, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms, What Didn't Work, Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output, Problem, Related Issues (+2 more)

### Community 49 - "FakeCatalog"
Cohesion: 0.21
Nodes (3): MoodRef, FakeCatalog, test_moods()

### Community 50 - "_now"
Cohesion: 0.18
Nodes (10): AuthUser, hash_password(), _row_to_auth_user(), _validate_credentials(), test_v7_migrated_user_login_without_token_backfills_session_secret(), test_create_app_reset_password_env_preserves_api_key(), test_library_auth_user_seed_verify_update_and_rotate(), test_library_migrates_v6_to_v7_with_auth_user() (+2 more)

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.14
Nodes (10): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), Scheduler, HistoryPull, test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured() (+2 more)

### Community 52 - "api.ts"
Cohesion: 0.05
Nodes (44): 3. Project map, 10. Frontend SPA (`ui/src/`), vue, vue-router, Settings, vue-router@^4.5.0, apiGet(), handleResponse() (+36 more)

### Community 53 - "test_catalog.py"
Cohesion: 0.17
Nodes (11): PlaylistRef, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_mood_playlists(), test_mood_playlists_from_browse_skips_non_playlist_sections(), test_playlist(), test_radio() (+3 more)

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.19
Nodes (6): readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not"
Cohesion: 0.40
Nodes (5): Event, test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not(), ok_runner(), spy_runner(), test_record_and_list_events()

### Community 57 - "test_cookies.py"
Cohesion: 0.33
Nodes (12): cookie(), gate(), premium_info(), Script, test_bitrate_disable_is_premium(), test_expired_sticks_until_check(), test_free_settings_skip_the_probe(), test_free_sticks_until_check() (+4 more)

### Community 58 - "test_web_home.py"
Cohesion: 0.18
Nodes (5): _open(), test_auth_gap_shows_the_settings_sentence(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning(), test_api_library_detail_handles_spotify_and_404()

### Community 59 - "._process"
Cohesion: 0.17
Nodes (8): Solution, Why This Works, _now(), test_owned_by_spotify_id_in_songs_or_archive(), test_requeue_running_after_a_restart(), test_collect_rows_merges_mid_download_spotify_candidate_with_bookmarked_song(), test_queued_and_running_jobs_not_counted_as_missing_and_detail_keeps_jobs(), test_api_dashboard_library_review_activity_and_settings()

### Community 60 - "CookieGate"
Cohesion: 0.26
Nodes (4): CookieGate, test_a_raised_probe_is_unknown_and_keeps_the_old_verdict(), __call__(), test_missing_yt_dlp_is_unknown()

### Community 61 - "loadReview"
Cohesion: 0.23
Nodes (14): syncSidebar(), useSidebarState(), refreshSidebar(), setReviewCount(), applyReviewResponse(), bulkDismiss(), bulkDownload(), clearSelection() (+6 more)

### Community 62 - "catalog.py"
Cohesion: 0.23
Nodes (5): _add(), _parse_duration(), _song(), _songs(), SongRow

### Community 63 - "api_login"
Cohesion: 0.23
Nodes (12): api_login(), api_logout(), api_setup(), api_update_credentials(), CredentialsRequest, _is_https(), _login_failures(), LoginRequest (+4 more)

### Community 64 - "history.py"
Cohesion: 0.13
Nodes (7): build, image, services, keo, check_package_updates(), _latest_pypi_version(), test_check_package_updates_compares_pypi_versions()

### Community 65 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.22
Nodes (4): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 66 - "run_health_checks"
Cohesion: 0.13
Nodes (18): Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution, _dashboard_stats(), _collect_rows(), _format_bytes(), _group_albums() (+10 more)

### Community 67 - "Job"
Cohesion: 0.30
Nodes (11): inside_music(), Job, _bulk_library_items(), _indicator(), _job_lines(), _known_file(), _live(), _redownload() (+3 more)

### Community 70 - "recycle.py"
Cohesion: 0.29
Nodes (14): cleanup_recycle(), delete_from_recycle(), empty_recycle(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem, restore_from_recycle() (+6 more)

### Community 73 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 74 - "routes_settings.py"
Cohesion: 0.12
Nodes (18): cookie_ready(), is_premium(), backup_data(), last_backup_date(), _pkg_version(), run_health_checks(), api_check_cookie(), api_run_backup() (+10 more)

### Community 75 - "Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`"
Cohesion: 0.25
Nodes (7): Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`, Prevention, Problem, Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 76 - "showError"
Cohesion: 0.20
Nodes (12): apiDelete(), followArtist(), openIgnored(), pickCandidate(), restoreDismissed(), showError(), syncArtists(), syncPlaylists() (+4 more)

### Community 77 - "Paths"
Cohesion: 0.24
Nodes (3): Paths, _prepare_home(), paths()

### Community 78 - "pathlib"
Cohesion: 0.22
Nodes (4): main(), reset_password(), test_reset_password_cli_helper(), test_build_app_wires_the_services()

### Community 79 - "is_close"
Cohesion: 0.14
Nodes (16): _artist_in_filename(), _artist_tokens(), _artists_overlap(), _row_to_song(), Song, _artists_close(), is_close(), Name (+8 more)

### Community 80 - "cookies.py"
Cohesion: 0.24
Nodes (3): live_probe(), _Logger, _youtube_dl()

### Community 82 - "AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)"
Cohesion: 0.25
Nodes (7): 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 83 - "yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`"
Cohesion: 0.25
Nodes (5): Prevention, Problem, Solution, Why This Works, yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`

### Community 84 - ".mood_playlists"
Cohesion: 0.33
Nodes (5): Prevention, Problem, Solution, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves, _mood_playlists_from_browse()

### Community 85 - "spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL"
Cohesion: 0.40
Nodes (5): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works

### Community 87 - "classify"
Cohesion: 0.40
Nodes (5): classify(), test_a_broken_probe_is_unknown(), test_any_other_format_list_is_free(), test_format_141_or_774_is_premium(), test_warning_beats_a_premium_format()

### Community 88 - ".list_tasks"
Cohesion: 0.40
Nodes (4): ScheduledTask, test_history_pull_triggers_background_pull(), test_settings_runs_history_pull_task(), test_settings_shows_scheduled_tasks_and_runs_one()

### Community 92 - "checkHistoryNow"
Cohesion: 0.67
Nodes (3): checkHistoryNow(), startPolling(), stopPolling()

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 663 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library SQLite & FTS Internals` to `scan.py`, `.add_to_library`, `Library Queue & Ownership`, `Download Worker & Backoff`, `spotDL Command Builder`, `app.py`, `build_app`, `conftest.py`, `spotdl_cmd.py`, `test_first_run_setup.py`, `Auth Dependencies & Browse/Search Routes`, `test_history.py`, `test_library.py`, `sync_followed_artists`, `auth.py`, `.audio_path`, `History Pull Progress Tracker`, `HistoryItem`, `Review Queue & Dismissal Tests`, `jobs.py`, `_now`, `Background Scheduler Loop`, `api.ts`, `test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not`, `._process`, `CookieGate`, `history.py`, `run_health_checks`, `recycle.py`, `routes_settings.py`, `pathlib`, `is_close`, `AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)`, `.list_tasks`?**
  _High betweenness centrality (0.154) - this node is a cross-community bridge._
- **Are the 44 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 44 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02543859649122807 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `Frontend JSON API Helpers` to `Library Page UI`, `Setup Wizard UI`, `TrashPage.vue`, `Activity Page UI`, `spotDL Command Builder`, `Review Page UI`, `showError`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `api.ts`, `Song List & Browse UI`, `checkHistoryNow`, `loadReview`?**
  _High betweenness centrality (0.120) - this node is a cross-community bridge._
- **Are the 70 inferred relationships involving `SpotdlSettings` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`SpotdlSettings` has 70 INFERRED edges - model-reasoned connections that need verification._
- **Should `scan.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05533279871692061 - nodes in this community are weakly interconnected._