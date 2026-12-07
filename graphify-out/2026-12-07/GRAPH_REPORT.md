# Graph Report - music_project  (2026-12-07)

## Corpus Check
- 108 files · ~84,701 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 4, .lock 3, .example 1)

## Summary
- 1982 nodes · 5259 edges · 84 communities (77 shown, 7 thin omitted)
- Extraction: 76% EXTRACTED · 24% INFERRED · 0% AMBIGUOUS · INFERRED: 1272 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `15141de5`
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
- SpotdlSettings
- Download Worker & Backoff
- deezer.py
- Review Page UI
- Spotdl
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
- deps.py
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
- .list_followed_artists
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
- test_spotdl_cmd.py
- parse_save_output
- _now
- Background Scheduler Loop
- api.ts
- OrganizePreviewPage.vue
- Playwright E2E Tests
- test_web_auth_api.py
- main.py
- CookieGate
- test_web_home.py
- ._process
- Kéo (`music_project`) — Complete Project Overview
- loadReview
- test_main.py
- Plan: Fix 4 Windows Path Failures in Baseline Pytest
- history.py
- plan_organize
- run_health_checks
- Unconfigured YTM Artist Check Test
- recycle.py
- Python Package Manifest
- TrashPage.vue
- Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`
- showError
- Paths
- _now
- is_close
- cookies.py
- test_web_browse.py
- AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)
- yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`
- spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
- test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses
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
- `Music Catalogs` --references--> `synthetic_mb_id()`  [INFERRED]
  docs/project-overview.md → src/keo/deezer.py
- `3. Project map` --references--> `Deezer`  [INFERRED]
  AGENTS.md → src/keo/deezer.py
- `Entrypoints & Core Records` --references--> `Deezer`  [INFERRED]
  docs/project-overview.md → src/keo/deezer.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (84 total, 7 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.03
Nodes (85): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, albumWindow, allVisibleAlbums (+77 more)

### Community 1 - "scan.py"
Cohesion: 0.05
Nodes (61): AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall, _parse() (+53 more)

### Community 2 - "routes_api.py"
Cohesion: 0.06
Nodes (73): edition_flags(), _pkg_version(), api_activity(), api_auth_status(), api_check_cookie(), api_check_updates(), api_library_bulk(), api_library_cover() (+65 more)

### Community 3 - "Catalog"
Cohesion: 0.06
Nodes (35): Surprising Connections, Prevention, Problem, Solution, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves, Catalog, _add(), _mood_playlists_from_browse() (+27 more)

### Community 4 - ".add_to_library"
Cohesion: 0.12
Nodes (22): Prevention / Guardrail, test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_inserts_and_deduplicates(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_mark_owned_updates_bookmarked_song_in_place(), test_scanned_song_cache_and_missing_cleanup(), test_set_audio_cache_preserves_release_group_album_and_track(), test_album_grouping_uses_album_artist_and_trims_payload_with_fts() (+14 more)

### Community 5 - "Library Queue & Ownership"
Cohesion: 0.13
Nodes (44): test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_plan_organize_prefers_embedded_tags_over_stale_db_artist(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(), test_dashboard_counts_review_and_jobs(), test_add_to_library_tracks_and_albums_without_queuing_jobs(), test_album_type_routing_bookmarked_badge_and_track_order() (+36 more)

### Community 6 - "routes_library.py"
Cohesion: 0.11
Nodes (35): DeezerError, synthetic_mb_id(), inside_music(), Job, Song, add_library_album(), add_library_track(), AddAlbumRequest (+27 more)

### Community 7 - "SpotdlSettings"
Cohesion: 0.24
Nodes (18): 1. Knowledge base first: graphify, Top 10 God Nodes (Most Connected Abstractions), apply_choice(), ConfigError, SpotdlSettings, _toggle(), test_a_normal_format_works_without_a_cookie_file(), test_an_audio_source_can_be_added_and_removed() (+10 more)

### Community 8 - "Download Worker & Backoff"
Cohesion: 0.11
Nodes (36): Prevention, Worker, candidate(), submit(), test_a_premium_job_fails_before_lookup_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned() (+28 more)

### Community 9 - "deezer.py"
Cohesion: 0.06
Nodes (19): Music Catalogs, _album_to_rg(), Deezer, _default_fetch(), MBTrack, ReleaseGroup, FakeMusicBrainz, test_deezer_artist_release_groups_and_tracks() (+11 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (42): activeJobs, allFilteredSelected, artistAutoQueue, artistInput, brokenThumbs, busy, CandidatesResponse, dismissed (+34 more)

### Community 11 - "Spotdl"
Cohesion: 0.22
Nodes (12): Spotdl, runner(), test_download_exit_zero_without_an_archive_entry_is_not_finished(), test_download_is_finished_when_the_archive_has_the_song(), add_to_archive(), test_download_non_zero_exit_is_not_finished(), test_download_pairs_youtube_music_url_with_spotify_url(), test_download_skips_youtube_music_url_for_synthetic_mb_video_id() (+4 more)

### Community 12 - "routes_settings.py"
Cohesion: 0.15
Nodes (23): Configuration & Cookie Gate, _blank(), _check_spotdl(), _coerce(), cookie_ready(), is_premium(), _load_file(), _one_of() (+15 more)

### Community 13 - "app.py"
Cohesion: 0.15
Nodes (4): create_app(), spa_index(), LoginRequired, Services

### Community 14 - "build_app"
Cohesion: 0.23
Nodes (7): Entrypoints & Core Records, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success(), trigger_media_refresh()

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.08
Nodes (32): accountUsername, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea(), currentPassword (+24 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.05
Nodes (36): AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addAlbumToLibrary(), addedAlbum, addedTrackIds (+28 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (31): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, data, downloadSong() (+23 more)

### Community 18 - "conftest.py"
Cohesion: 0.10
Nodes (14): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+6 more)

### Community 19 - "test_youtube_dl.py"
Cohesion: 0.13
Nodes (21): Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap (+13 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.13
Nodes (23): Solution, CatalogError, require_download(), api_review_bulk_download(), api_download(), api_history_pull(), api_history_status(), api_jobs() (+15 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "deps.py"
Cohesion: 0.10
Nodes (10): build, image, services, keo, archive_ids(), drop_track(), track_id(), _flag() (+2 more)

### Community 24 - "Library SQLite & FTS Internals"
Cohesion: 0.10
Nodes (3): DismissedRow, Library, test_old_jobs_table_can_queue_a_library_download()

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.09
Nodes (19): format_job_time(), add_weak_row(), _cookie(), test_a_free_account_is_409(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_activity_api_lists_recorded_events(), test_an_expired_cookie_is_409_and_the_next_tap_does_not_probe() (+11 more)

### Community 26 - "test_web_settings.py"
Cohesion: 0.10
Nodes (10): ScheduledTask, test_history_pull_triggers_background_pull(), auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_opus_is_saved_when_the_cookie_file_exists() (+2 more)

### Community 27 - "Song List & Browse UI"
Cohesion: 0.09
Nodes (22): added, adding, addToLibrary(), brokenCovers, download(), loading, queued, SongItem (+14 more)

### Community 28 - "json"
Cohesion: 0.24
Nodes (9): auth_gaps(), _is_oauth(), env(), test_oauth_file_needs_client_credentials(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete(), test_oauth_auth_is_complete_when_the_client_is_set() (+1 more)

### Community 29 - "test_first_run_setup.py"
Cohesion: 0.18
Nodes (5): _make_request(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup()

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.09
Nodes (27): @iconify-json/lucide, @nuxt/ui, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-router, vue-tsc (+19 more)

### Community 31 - "TOML & Env Config Loader"
Cohesion: 0.16
Nodes (23): Diagnosis (Verified on Current Tree), load_settings(), _require(), Settings, _zone(), test_bad_setting_is_named(), test_concurrent_config_writes_preserve_all_updates(), test_data_dir_browser_json_takes_precedence_over_ytm_auth() (+15 more)

### Community 32 - "Setup Wizard UI"
Cohesion: 0.08
Nodes (28): 3. Project map, 10. Frontend SPA (`ui/src/`), apiGet(), apiPostForm(), handleResponse(), parseErrorDetail(), uploadCookie(), authFile (+20 more)

### Community 33 - "Auth Dependencies & Browse/Search Routes"
Cohesion: 0.17
Nodes (14): get_services(), require_api(), require_page(), _sidebar_status(), song_json(), api_library_detail(), api_charts(), api_mood() (+6 more)

### Community 34 - "test_history.py"
Cohesion: 0.26
Nodes (16): Prevention, plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing(), test_multiple_unowned_songs_are_all_added_to_review() (+8 more)

### Community 35 - "test_library.py"
Cohesion: 0.09
Nodes (22): test_artists_overlap_avoids_false_positives(), test_claim_next_takes_the_oldest_queued_job(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome(), test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_migrate_v16_to_v17_deduplicates_and_restores_album(), test_migrates_v0_db_preserving_rows() (+14 more)

### Community 36 - ".list_followed_artists"
Cohesion: 0.50
Nodes (3): FollowedArtist, test_migrate_v15_to_v16_adds_followed_artists_auto_queue(), test_review_follow_sync_and_unfollow_artist_routes()

### Community 37 - "GitHub CI Workflow"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - "auth.py"
Cohesion: 0.24
Nodes (8): 8. Authentication, Onboarding & Security, _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized(), session_value(), test_token_free_auth_helpers_sessions_and_lockout_reset(), test_auth_helpers_api_key_sources_rotation_and_session_isolation()

### Community 39 - "Frontend JSON API Helpers"
Cohesion: 0.29
Nodes (15): apiPostJson(), addReleaseGroupToLibrary(), addRgTrackToLibrary(), checkRowAlbum(), downloadAlbumMissing(), downloadAlbumTrack(), downloadRow(), libraryMenuItems (+7 more)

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

### Community 44 - "HistoryItem"
Cohesion: 0.15
Nodes (14): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), is_due(), HeardCount, HistoryItem, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_after_an_ok_pull_today() (+6 more)

### Community 45 - "Review Queue & Dismissal Tests"
Cohesion: 0.13
Nodes (21): sync_followed_artists(), sync_watched_playlists(), ReviewRow, test_close_match_review_downloads_and_clears_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists(), test_sync_watched_playlists_falls_back_to_review_when_cookie_missing() (+13 more)

### Community 46 - "jobs.py"
Cohesion: 0.15
Nodes (9): _is_provider_error(), fetch_lrclib_lrc(), format_output_template(), read_audio_duration(), resolve_yt_dlp_output(), sanitize_filename(), write_tags(), test_sanitize_filename() (+1 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "test_spotdl_cmd.py"
Cohesion: 0.31
Nodes (13): build_args(), _button_settings(), _parse_spotdl(), test_a_free_format_omits_the_cookie_file(), test_bitrate_disable_passes_the_cookie_file(), test_download_args_always_keep_the_library_rules(), test_operator_choices_are_passed(), test_optional_flags_are_left_out_by_default() (+5 more)

### Community 49 - "parse_save_output"
Cohesion: 0.17
Nodes (8): Candidate, _candidate(), Lookup, parse_save_output(), tail(), test_parse_save_output_reads_the_first_song_after_log_lines(), test_parse_save_output_without_a_song(), test_tail_keeps_the_last_40_lines()

### Community 50 - "_now"
Cohesion: 0.14
Nodes (9): AuthUser, hash_password(), _row_to_auth_user(), _row_to_song(), SetupAlreadyCompleteError, _validate_credentials(), test_v7_migrated_user_login_without_token_backfills_session_secret(), test_library_auth_user_seed_verify_update_and_rotate() (+1 more)

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.14
Nodes (9): Scheduler, HistoryPull, WatchedPlaylist, test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull() (+1 more)

### Community 52 - "api.ts"
Cohesion: 0.07
Nodes (25): vue, navItems, { reviewCount, activeJobsCount, settingsWarn, refreshSidebar }, route, router, signOut(), meta, props (+17 more)

### Community 53 - "OrganizePreviewPage.vue"
Cohesion: 0.15
Nodes (11): applying, applyRenames(), columns, error, loading, moves, OrganizeMove, OrganizePreviewResponse (+3 more)

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.19
Nodes (6): readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "test_web_auth_api.py"
Cohesion: 0.21
Nodes (5): _make_request(), test_create_app_reset_password_env_preserves_api_key(), test_external_api_cover_library_trash_review_and_tasks(), test_library_migrates_v6_to_v7_with_auth_user(), test_run_health_checks_api_key_length()

### Community 57 - "CookieGate"
Cohesion: 0.12
Nodes (23): classify(), CookieGate, ProbeResult, Clock, cookie(), gate(), premium_info(), Script (+15 more)

### Community 58 - "test_web_home.py"
Cohesion: 0.18
Nodes (5): _open(), test_auth_gap_shows_the_settings_sentence(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning(), test_api_library_detail_handles_spotify_and_404()

### Community 59 - "._process"
Cohesion: 0.19
Nodes (9): Solution, Why This Works, Event, test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not(), ok_runner(), spy_runner(), test_owned_by_spotify_id_in_songs_or_archive(), test_record_and_list_events() (+1 more)

### Community 60 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.29
Nodes (7): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 4. Backend Modules Reference (`src/keo/`), 5. Data Model & SQLite Schema (`src/keo/library.py`), 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview

### Community 61 - "loadReview"
Cohesion: 0.23
Nodes (14): syncSidebar(), useSidebarState(), refreshSidebar(), setReviewCount(), applyReviewResponse(), bulkDismiss(), bulkDownload(), clearSelection() (+6 more)

### Community 63 - "Plan: Fix 4 Windows Path Failures in Baseline Pytest"
Cohesion: 0.50
Nodes (3): Changes, Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification

### Community 64 - "history.py"
Cohesion: 0.16
Nodes (6): backup_data(), check_package_updates(), last_backup_date(), _latest_pypi_version(), test_backup_data_copies_db_archive_config_and_rotates(), test_check_package_updates_compares_pypi_versions()

### Community 65 - "plan_organize"
Cohesion: 0.50
Nodes (3): plan_organize(), api_library_organize_preview(), _plan_organize()

### Community 66 - "run_health_checks"
Cohesion: 0.11
Nodes (23): Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution, api_dashboard(), api_library(), api_library_redownload_missing(), api_library_trash() (+15 more)

### Community 70 - "recycle.py"
Cohesion: 0.23
Nodes (16): Filesystem, Media Info, Recycle Bin & System, cleanup_recycle(), delete_from_recycle(), empty_recycle(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem (+8 more)

### Community 73 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 75 - "Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`"
Cohesion: 0.25
Nodes (7): Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`, Prevention, Problem, Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 76 - "showError"
Cohesion: 0.20
Nodes (12): apiDelete(), followArtist(), openIgnored(), pickCandidate(), restoreDismissed(), showError(), syncArtists(), syncPlaylists() (+4 more)

### Community 77 - "Paths"
Cohesion: 0.20
Nodes (3): Paths, _prepare_home(), paths()

### Community 78 - "_now"
Cohesion: 0.29
Nodes (3): _now(), reset_password(), test_reset_password_cli_helper()

### Community 79 - "is_close"
Cohesion: 0.09
Nodes (25): 6. Download Pipeline & Fallback Strategy, Problem, Related Issues, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms, What Didn't Work, Why This Works, Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output (+17 more)

### Community 80 - "cookies.py"
Cohesion: 0.20
Nodes (3): live_probe(), _Logger, _youtube_dl()

### Community 82 - "AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)"
Cohesion: 0.25
Nodes (7): 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 83 - "yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`"
Cohesion: 0.25
Nodes (5): Prevention, Problem, Solution, Why This Works, yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`

### Community 85 - "spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL"
Cohesion: 0.40
Nodes (5): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works

### Community 92 - "checkHistoryNow"
Cohesion: 0.67
Nodes (3): checkHistoryNow(), startPolling(), stopPolling()

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 664 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `apiPostJson()` connect `Frontend JSON API Helpers` to `Setup Wizard UI`, `Library Page UI`, `SpotdlSettings`, `TrashPage.vue`, `Activity Page UI`, `Review Page UI`, `showError`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `api.ts`, `OrganizePreviewPage.vue`, `Song List & Browse UI`, `checkHistoryNow`, `loadReview`?**
  _High betweenness centrality (0.130) - this node is a cross-community bridge._
- **Are the 44 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 44 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02539464653397392 - nodes in this community are weakly interconnected._
- **Why does `Library` connect `Library SQLite & FTS Internals` to `scan.py`, `.add_to_library`, `Library Queue & Ownership`, `SpotdlSettings`, `Download Worker & Backoff`, `app.py`, `build_app`, `conftest.py`, `deps.py`, `test_web_settings.py`, `test_first_run_setup.py`, `Setup Wizard UI`, `test_history.py`, `test_library.py`, `.list_followed_artists`, `auth.py`, `.audio_path`, `History Pull Progress Tracker`, `HistoryItem`, `Review Queue & Dismissal Tests`, `jobs.py`, `_now`, `Background Scheduler Loop`, `test_web_auth_api.py`, `main.py`, `CookieGate`, `._process`, `history.py`, `plan_organize`, `recycle.py`, `_now`, `AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)`?**
  _High betweenness centrality (0.101) - this node is a cross-community bridge._
- **Are the 70 inferred relationships involving `SpotdlSettings` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`SpotdlSettings` has 70 INFERRED edges - model-reasoned connections that need verification._
- **Should `scan.py` be split into smaller, more focused modules?**
  _Cohesion score 0.053728949478749 - nodes in this community are weakly interconnected._