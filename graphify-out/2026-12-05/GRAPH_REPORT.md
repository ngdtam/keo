# Graph Report - music_project  (2026-12-05)

## Corpus Check
- 107 files · ~83,573 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 4, .lock 3, .example 1)

## Summary
- 1967 nodes · 5227 edges · 80 communities (71 shown, 9 thin omitted)
- Extraction: 75% EXTRACTED · 25% INFERRED · 0% AMBIGUOUS · INFERRED: 1281 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `902960b7`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- scan.py
- Core Web API Routes
- YouTube Music Catalog
- test_web_settings.py
- Library Queue & Ownership
- routes_library.py
- Vue Frontend Shell & Dependencies
- Download Worker & Backoff
- Deezer
- Review Page UI
- spotDL Command Builder
- routes_settings.py
- library.py
- main.py
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- conftest.py
- test_youtube_dl.py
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
- .retry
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
- json
- routes_settings.py
- Browse API Tests
- ._process
- download_youtube_audio
- Cookie Live Probe Logger
- .record_event
- test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses
- Docker Compose Dev Override
- test_trigger_media_refresh_gets_url_and_swallows_errors
- _json_safe
- system.py
- Unconfigured YTM Artist Check Test
- Review Page History Polling
- recycle.py
- Python Package Manifest
- TrashPage.vue
- test_web_auth_api.py
- Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`
- Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded
- is_close
- api_setup
- app.py

## God Nodes (most connected - your core abstractions)
1. `Library` - 139 edges
2. `SpotdlSettings` - 88 edges
3. `get_services()` - 85 edges
4. `Worker` - 54 edges
5. `Catalog` - 52 edges
6. `apiPostJson()` - 49 edges
7. `ConfigError` - 38 edges
8. `run_pull()` - 35 edges
9. `CookieGate` - 33 edges
10. `Job` - 31 edges

## Surprising Connections (you probably didn't know these)
- `Solution` --references--> `build_yt_dlp_args()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Music Catalogs` --references--> `synthetic_mb_id()`  [INFERRED]
  docs/project-overview.md → src/keo/deezer.py
- `3. Project map` --references--> `Deezer`  [INFERRED]
  AGENTS.md → src/keo/deezer.py
- `Entrypoints & Core Records` --references--> `Deezer`  [INFERRED]
  docs/project-overview.md → src/keo/deezer.py
- `Top 10 God Nodes (Most Connected Abstractions)` --references--> `Deezer`  [INFERRED]
  docs/project-overview.md → src/keo/deezer.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (80 total, 9 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.03
Nodes (85): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, albumWindow, allVisibleAlbums (+77 more)

### Community 1 - "scan.py"
Cohesion: 0.05
Nodes (58): Filesystem, Media Info, Recycle Bin & System, AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall (+50 more)

### Community 2 - "Core Web API Routes"
Cohesion: 0.07
Nodes (68): edition_flags(), _pkg_version(), get_services(), api_activity(), api_auth_status(), api_check_cookie(), api_check_updates(), api_library() (+60 more)

### Community 3 - "YouTube Music Catalog"
Cohesion: 0.07
Nodes (33): Surprising Connections, Prevention, Problem, Solution, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves, Catalog, _add(), _mood_playlists_from_browse() (+25 more)

### Community 4 - "test_web_settings.py"
Cohesion: 0.06
Nodes (18): ScheduledTask, _open(), test_auth_gap_shows_the_settings_sentence(), test_dashboard_counts_review_and_jobs(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning(), test_history_pull_triggers_background_pull(), auth_file() (+10 more)

### Community 5 - "Library Queue & Ownership"
Cohesion: 0.08
Nodes (51): test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_finish_records_the_outcome(), test_requeue_running_after_a_restart(), test_plan_organize_prefers_embedded_tags_over_stale_db_artist(), _file(), test_add_to_library_tracks_and_albums_without_queuing_jobs() (+43 more)

### Community 6 - "routes_library.py"
Cohesion: 0.12
Nodes (32): inside_music(), Job, Song, _bulk_library_items(), _cached_cover(), _collect_rows(), _delete_song_item(), _format_bytes() (+24 more)

### Community 7 - "Vue Frontend Shell & Dependencies"
Cohesion: 0.06
Nodes (34): @nuxt/ui, vue, vue-router, dependencies, @nuxt/ui@^4.0.0, vue@^3.5.0, vue-router@^4.5.0, navItems (+26 more)

### Community 8 - "Download Worker & Backoff"
Cohesion: 0.10
Nodes (40): Why This Works, Prevention, Worker, candidate(), submit(), test_a_premium_job_fails_before_lookup_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker() (+32 more)

### Community 9 - "Deezer"
Cohesion: 0.20
Nodes (7): _album_to_rg(), Deezer, _default_fetch(), test_deezer_artist_release_groups_and_tracks(), fake_fetch(), test_deezer_rate_limits_bursts(), test_deezer_search_and_error_wrapping()

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (42): activeJobs, allFilteredSelected, artistAutoQueue, artistInput, brokenThumbs, busy, CandidatesResponse, dismissed (+34 more)

### Community 11 - "spotDL Command Builder"
Cohesion: 0.08
Nodes (35): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, build_args(), Paths, _prepare_home() (+27 more)

### Community 12 - "routes_settings.py"
Cohesion: 0.12
Nodes (24): 1. Knowledge base first: graphify, Changes, Diagnosis (Verified on Current Tree), Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification, _blank(), _check_spotdl(), _coerce() (+16 more)

### Community 13 - "library.py"
Cohesion: 0.12
Nodes (5): HistoryItem, _start_thread(), fetch_lrclib_lrc(), write_tags(), test_history_preserves_multiple_artists()

### Community 14 - "main.py"
Cohesion: 0.14
Nodes (10): Entrypoints & Core Records, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success(), _is_discord(), send_notification() (+2 more)

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.08
Nodes (33): accountUsername, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea(), currentPassword (+25 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.05
Nodes (36): AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addAlbumToLibrary(), addedAlbum, addedTrackIds (+28 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (31): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, data, downloadSong() (+23 more)

### Community 18 - "conftest.py"
Cohesion: 0.06
Nodes (21): Music Catalogs, MBTrack, ReleaseGroup, auth(), catalog(), client(), cookies(), fake_youtube_runner() (+13 more)

### Community 19 - "test_youtube_dl.py"
Cohesion: 0.23
Nodes (9): build_yt_dlp_args(), sanitize_filename(), test_build_yt_dlp_args_default(), test_build_yt_dlp_args_supports_artist_subfolder_template(), test_build_yt_dlp_args_uses_output_template_and_max_length(), test_build_yt_dlp_args_uses_ytsearch_for_synthetic_mb_id(), test_build_yt_dlp_args_with_cookies(), test_sanitize_filename() (+1 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.15
Nodes (22): Solution, require_download(), api_review_bulk_download(), api_download(), api_history_pull(), api_history_status(), api_jobs(), api_retry() (+14 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "Library Bookmarking & Upsert"
Cohesion: 0.09
Nodes (29): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, _row_to_song(), test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_mark_owned_updates_bookmarked_song_in_place() (+21 more)

### Community 24 - "Library SQLite & FTS Internals"
Cohesion: 0.09
Nodes (6): _artist_tokens(), _artists_overlap(), DismissedRow, HistoryPull, Library, normalize()

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.11
Nodes (14): format_job_time(), add_weak_row(), test_job_time_uses_the_configured_zone(), test_jobs_api_hides_pull_facts_when_they_were_not_stored(), test_jobs_api_lists_newest_first(), test_jobs_api_shows_a_new_pull(), test_queue_api_needs_the_token(), test_review_and_jobs_apis() (+6 more)

### Community 26 - "test_cookies.py"
Cohesion: 0.12
Nodes (26): classify(), ProbeResult, Clock, cookie(), gate(), premium_info(), Script, test_a_broken_probe_is_unknown() (+18 more)

### Community 27 - "Song List & Browse UI"
Cohesion: 0.09
Nodes (22): added, adding, addToLibrary(), brokenCovers, download(), loading, queued, SongItem (+14 more)

### Community 28 - "Auth Gaps & Settings Choices"
Cohesion: 0.16
Nodes (22): apply_choice(), auth_gaps(), save_choice(), SpotdlSettings, _toggle(), test_a_normal_format_works_without_a_cookie_file(), test_an_audio_source_can_be_added_and_removed(), test_blank_browser_header_counts_as_missing() (+14 more)

### Community 29 - "test_first_run_setup.py"
Cohesion: 0.14
Nodes (7): reset_password(), _make_request(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_reset_password_cli_helper()

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.11
Nodes (21): @iconify-json/lucide, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-tsc, @iconify-json/lucide@^1.2.0, devDependencies (+13 more)

### Community 31 - "TOML & Env Config Loader"
Cohesion: 0.20
Nodes (20): load_settings(), env(), test_bad_setting_is_named(), test_concurrent_config_writes_preserve_all_updates(), test_data_dir_browser_json_takes_precedence_over_ytm_auth(), test_defaults_suit_a_regular_account(), test_example_file_matches_the_defaults(), test_file_timezone_is_ignored() (+12 more)

### Community 32 - "Setup Wizard UI"
Cohesion: 0.09
Nodes (21): authFile, AuthStatusResponse, checking, confirmPassword, cookieFile, createAccount(), hasPremium, headersRaw (+13 more)

### Community 33 - "Auth Dependencies & Browse/Search Routes"
Cohesion: 0.18
Nodes (11): require_api(), require_page(), _sidebar_status(), song_json(), api_dashboard(), _dashboard_stats(), api_charts(), api_mood() (+3 more)

### Community 34 - "CookieGate"
Cohesion: 0.11
Nodes (13): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 3. Knowledge Graph Structural Insights, 4. Backend Modules Reference (`src/keo/`), 5. Data Model & SQLite Schema (`src/keo/library.py`), 6. Download Pipeline & Fallback Strategy, 9. Complete HTTP / REST API Surface (`src/keo/web/`) (+5 more)

### Community 35 - "test_library.py"
Cohesion: 0.18
Nodes (17): _artist_in_filename(), test_add_to_library_inserts_and_deduplicates(), test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_migrate_v16_to_v17_deduplicates_and_restores_album(), test_migrates_v0_db_preserving_rows() (+9 more)

### Community 36 - "sync_followed_artists"
Cohesion: 0.16
Nodes (12): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists() (+4 more)

### Community 37 - "GitHub CI Workflow"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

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
Cohesion: 0.31
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "History Pull Scheduling & Counts"
Cohesion: 0.13
Nodes (11): Architecture Health & Open Questions, is_due(), HeardCount, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_after_an_ok_pull_today(), test_not_due_before_the_hour(), test_not_retried_the_same_day_after_an_attempt(), test_count_recent_counts_today_yesterday_and_this_week() (+3 more)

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
Cohesion: 0.11
Nodes (19): DeezerError, synthetic_mb_id(), add_library_album(), add_library_track(), AddAlbumRequest, AddAlbumTrack, AddTrackRequest, _bookmark_deezer_tracks() (+11 more)

### Community 49 - "Session Auth & SPA Fallback"
Cohesion: 0.22
Nodes (8): 8. Authentication, Onboarding & Security, _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized(), session_value(), test_token_free_auth_helpers_sessions_and_lockout_reset(), test_auth_helpers_api_key_sources_rotation_and_session_isolation()

### Community 50 - "Auth User & Password Hashing"
Cohesion: 0.16
Nodes (11): AuthUser, hash_password(), _now(), _row_to_auth_user(), _validate_credentials(), test_v7_migrated_user_login_without_token_backfills_session_secret(), test_create_app_reset_password_env_preserves_api_key(), test_external_api_cover_library_trash_review_and_tasks() (+3 more)

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.18
Nodes (9): Scheduler, backup_data(), last_backup_date(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull() (+1 more)

### Community 52 - "api.ts"
Cohesion: 0.17
Nodes (15): 3. Project map, 10. Frontend SPA (`ui/src/`), Settings, apiGet(), apiPostForm(), handleResponse(), parseErrorDetail(), activeJobsCount (+7 more)

### Community 53 - "loadReview"
Cohesion: 0.23
Nodes (14): syncSidebar(), useSidebarState(), refreshSidebar(), setReviewCount(), applyReviewResponse(), bulkDismiss(), bulkDownload(), clearSelection() (+6 more)

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.19
Nodes (6): readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "Review & Detail API Actions"
Cohesion: 0.20
Nodes (12): apiDelete(), followArtist(), openIgnored(), pickCandidate(), restoreDismissed(), showError(), syncArtists(), syncPlaylists() (+4 more)

### Community 56 - "json"
Cohesion: 0.14
Nodes (10): archive_ids(), drop_track(), track_id(), Candidate, _candidate(), _flag(), parse_save_output(), _value() (+2 more)

### Community 57 - "routes_settings.py"
Cohesion: 0.16
Nodes (12): Configuration & Cookie Gate, cookie_ready(), is_premium(), live_probe(), settings_are_premium(), _youtube_dl(), run_health_checks(), _check_cookie() (+4 more)

### Community 59 - "._process"
Cohesion: 0.19
Nodes (10): Prevention, Problem, Solution, Why This Works, yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`, Solution, Why This Works, _is_provider_error() (+2 more)

### Community 60 - "download_youtube_audio"
Cohesion: 0.28
Nodes (6): download_youtube_audio(), DownloadResult, test_download_youtube_audio_failure(), test_download_youtube_audio_success(), fake_runner(), test_download_youtube_audio_timeout()

### Community 62 - ".record_event"
Cohesion: 0.33
Nodes (4): Event, test_record_and_list_events(), test_activity_api_lists_recorded_events(), test_api_dashboard_library_review_activity_and_settings()

### Community 64 - "Docker Compose Dev Override"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 65 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.20
Nodes (4): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 67 - "system.py"
Cohesion: 0.16
Nodes (6): check_package_updates(), _latest_pypi_version(), FakeSpotdl, test_check_package_updates_compares_pypi_versions(), test_run_health_checks_reports_music_tools_and_pull(), test_run_health_checks_api_key_length()

### Community 69 - "Review Page History Polling"
Cohesion: 0.67
Nodes (3): checkHistoryNow(), startPolling(), stopPolling()

### Community 70 - "recycle.py"
Cohesion: 0.17
Nodes (21): 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader), cleanup_recycle() (+13 more)

### Community 73 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 75 - "Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`"
Cohesion: 0.25
Nodes (7): Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`, Prevention, Problem, Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 78 - "Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded"
Cohesion: 0.17
Nodes (10): Problem, Related Issues, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms, What Didn't Work, Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output, Problem, Related Issues (+2 more)

### Community 79 - "is_close"
Cohesion: 0.30
Nodes (9): _artists_close(), is_close(), Name, test_artist_inside_a_longer_name_as_whole_words_is_close(), test_different_title_is_not_close(), test_empty_artist_is_not_close(), test_normalize(), test_part_of_a_word_is_not_close() (+1 more)

### Community 82 - "api_setup"
Cohesion: 0.22
Nodes (10): SetupAlreadyCompleteError, api_logout(), api_setup(), api_update_credentials(), CredentialsRequest, _is_https(), _set_session_cookie(), SetupRequest (+2 more)

### Community 84 - "app.py"
Cohesion: 0.12
Nodes (6): CatalogError, create_app(), spa_index(), LoginRequired, Services, test_ytmusicapi_errors_become_catalog_errors()

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 661 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library SQLite & FTS Internals` to `scan.py`, `test_web_settings.py`, `Library Queue & Ownership`, `Download Worker & Backoff`, `routes_settings.py`, `library.py`, `main.py`, `conftest.py`, `Library Bookmarking & Upsert`, `test_first_run_setup.py`, `CookieGate`, `test_library.py`, `sync_followed_artists`, `.retry`, `History Pull Progress Tracker`, `History Pull Scheduling & Counts`, `Review Queue & Dismissal Tests`, `Session Auth & SPA Fallback`, `Auth User & Password Hashing`, `Background Scheduler Loop`, `api.ts`, `json`, `._process`, `.record_event`, `system.py`, `recycle.py`, `app.py`?**
  _High betweenness centrality (0.141) - this node is a cross-community bridge._
- **Are the 45 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 45 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02539464653397392 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `Frontend JSON API Helpers` to `Library Page UI`, `Setup Wizard UI`, `CookieGate`, `Review Page History Polling`, `Vue Frontend Shell & Dependencies`, `TrashPage.vue`, `Activity Page UI`, `Review Page UI`, `routes_settings.py`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `api.ts`, `loadReview`, `Review & Detail API Actions`, `Song List & Browse UI`?**
  _High betweenness centrality (0.124) - this node is a cross-community bridge._
- **Are the 72 inferred relationships involving `SpotdlSettings` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`SpotdlSettings` has 72 INFERRED edges - model-reasoned connections that need verification._
- **Should `scan.py` be split into smaller, more focused modules?**
  _Cohesion score 0.050645007166746296 - nodes in this community are weakly interconnected._