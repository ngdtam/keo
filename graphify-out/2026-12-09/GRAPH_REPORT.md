# Graph Report - music_project  (2026-12-07)

## Corpus Check
- 110 files · ~85,288 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 4, .lock 3, .example 1)

## Summary
- 1995 nodes · 5278 edges · 87 communities (79 shown, 8 thin omitted)
- Extraction: 76% EXTRACTED · 24% INFERRED · 0% AMBIGUOUS · INFERRED: 1275 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `60b3ea8c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- .list_songs
- get_services
- Catalog
- .add_to_library
- Library Queue & Ownership
- routes_library.py
- SpotdlSettings
- Download Worker & Backoff
- Deezer
- Review Page UI
- test_spotdl_cmd.py
- routes_settings.py
- routes_queue.py
- main.py
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- conftest.py
- test_youtube_dl.py
- GitHub Publish Workflow
- Queue & History API Routes
- Project Docs & Feature Inventory
- library.py
- Library SQLite & FTS Internals
- Queue API Tests & Formatting
- test_web_settings.py
- Song List & Browse UI
- json
- test_first_run_setup.py
- Frontend Vite & Build Tooling
- TOML & Env Config Loader
- Setup Wizard UI
- routes_browse.py
- test_history.py
- test_library.py
- sync_followed_artists
- GitHub CI Workflow
- auth.py
- Frontend JSON API Helpers
- Docker Compose Runtime Config
- Job
- Activity Page UI
- History Pull Progress Tracker
- HistoryItem
- jobs.py
- MBTrack
- Frontend TypeScript Config
- loadReview
- test_trigger_media_refresh_gets_url_and_swallows_errors
- _now
- Background Scheduler Loop
- api.ts
- OrganizePreviewPage.vue
- Playwright E2E Tests
- test_web_auth_api.py
- showError
- CookieGate
- delete
- ._process
- Kéo (`music_project`) — Complete Project Overview
- api_setup
- load
- Plan: Fix 4 Windows Path Failures in Baseline Pytest
- routes_settings.py
- test_web_ui_api.py
- sync_album_from_deezer
- test_web_home.py
- Unconfigured YTM Artist Check Test
- test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not
- recycle.py
- Python Package Manifest
- TrashPage.vue
- reset_password
- Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`
- api_upload_cookie
- checkHistoryNow
- keo
- match.py
- cookies.py
- test_web_browse.py
- 1. Knowledge base first: graphify
- Windows sandbox hangs `uv run pytest` and blocks Docker or network commands
- routes_api.py
- .create_initial_user
- _json_safe

## God Nodes (most connected - your core abstractions)
1. `Library` - 138 edges
2. `SpotdlSettings` - 87 edges
3. `get_services()` - 85 edges
4. `Worker` - 50 edges
5. `apiPostJson()` - 49 edges
6. `Catalog` - 48 edges
7. `ConfigError` - 38 edges
8. `run_pull()` - 35 edges
9. `CookieGate` - 32 edges
10. `normalize()` - 30 edges

## Surprising Connections (you probably didn't know these)
- `Why This Works` --references--> `resolve_yt_dlp_output()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Music Catalogs` --references--> `open_ytmusic()`  [INFERRED]
  docs/project-overview.md → src/keo/catalog.py
- `1. Knowledge base first: graphify` --references--> `Catalog`  [INFERRED]
  AGENTS.md → src/keo/catalog.py
- `3. Project map` --references--> `Catalog`  [INFERRED]
  AGENTS.md → src/keo/catalog.py
- `Entrypoints & Core Records` --references--> `Catalog`  [INFERRED]
  docs/project-overview.md → src/keo/catalog.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (87 total, 8 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.03
Nodes (85): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, albumWindow, allVisibleAlbums (+77 more)

### Community 1 - ".list_songs"
Cohesion: 0.07
Nodes (41): AudioView, _cache_song(), EasyTags, _fallback_artist_title(), _first_tag(), organize_library(), _parse_int_pair(), plan_organize() (+33 more)

### Community 2 - "get_services"
Cohesion: 0.17
Nodes (27): get_services(), api_activity(), api_auth_status(), api_dashboard(), api_library(), api_library_bulk(), api_library_cover(), api_library_detail() (+19 more)

### Community 3 - "Catalog"
Cohesion: 0.06
Nodes (35): Surprising Connections, Prevention, Problem, Solution, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves, Catalog, _add(), _mood_playlists_from_browse() (+27 more)

### Community 4 - ".add_to_library"
Cohesion: 0.11
Nodes (26): Prevention / Guardrail, _row_to_song(), test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_migrate_v16_to_v17_deduplicates_and_restores_album(), test_scanned_song_cache_and_missing_cleanup(), test_set_audio_cache_preserves_release_group_album_and_track(), test_radio_api_resolves_mb_synthetic_id(), test_album_grouping_uses_album_artist_and_trims_payload_with_fts() (+18 more)

### Community 5 - "Library Queue & Ownership"
Cohesion: 0.12
Nodes (46): test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_retry_requeues_a_failed_job(), test_plan_organize_prefers_embedded_tags_over_stale_db_artist(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(), test_external_api_cover_library_trash_review_and_tasks() (+38 more)

### Community 6 - "routes_library.py"
Cohesion: 0.14
Nodes (20): synthetic_mb_id(), inside_music(), add_library_album(), add_library_track(), AddAlbumRequest, AddAlbumTrack, AddTrackRequest, _bookmark_deezer_tracks() (+12 more)

### Community 7 - "SpotdlSettings"
Cohesion: 0.16
Nodes (25): apply_choice(), SpotdlSettings, build_args(), _flag(), _value(), test_a_normal_format_works_without_a_cookie_file(), test_an_audio_source_can_be_added_and_removed(), test_m4a_and_disable_need_a_cookie_file_that_exists() (+17 more)

### Community 8 - "Download Worker & Backoff"
Cohesion: 0.11
Nodes (38): 6. Download Pipeline & Fallback Strategy, Why This Works, Prevention, Worker, candidate(), submit(), test_a_premium_job_fails_before_lookup_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium() (+30 more)

### Community 9 - "Deezer"
Cohesion: 0.15
Nodes (9): _album_to_rg(), Deezer, DeezerError, _default_fetch(), test_deezer_artist_release_groups_and_tracks(), fake_fetch(), test_deezer_rate_limits_bursts(), test_deezer_search_and_error_wrapping() (+1 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (42): activeJobs, allFilteredSelected, artistAutoQueue, artistInput, brokenThumbs, busy, CandidatesResponse, dismissed (+34 more)

### Community 11 - "test_spotdl_cmd.py"
Cohesion: 0.08
Nodes (28): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, DownloadResult, Lookup, Paths (+20 more)

### Community 12 - "routes_settings.py"
Cohesion: 0.16
Nodes (24): Diagnosis (Verified on Current Tree), Configuration & Cookie Gate, Top 10 God Nodes (Most Connected Abstractions), _blank(), _check_spotdl(), _coerce(), ConfigError, _is_oauth() (+16 more)

### Community 13 - "routes_queue.py"
Cohesion: 0.10
Nodes (8): CatalogError, LoginRequired, require_api(), require_page(), _start_thread(), _annotate_search_results(), api_search(), api_suggestions()

### Community 14 - "main.py"
Cohesion: 0.15
Nodes (12): 4. Backend Modules Reference (`src/keo/`), Entrypoints & Core Records, Filesystem, Media Info, Recycle Bin & System, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success() (+4 more)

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
Cohesion: 0.11
Nodes (13): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+5 more)

### Community 19 - "test_youtube_dl.py"
Cohesion: 0.05
Nodes (35): Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap (+27 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.17
Nodes (18): Solution, require_download(), api_review_bulk_download(), api_download(), api_history_pull(), api_history_status(), api_jobs(), api_retry() (+10 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "library.py"
Cohesion: 0.13
Nodes (8): archive_ids(), drop_track(), track_id(), cover_bytes(), cover_from_audio(), list_audio(), MoodRef, _has_cover()

### Community 24 - "Library SQLite & FTS Internals"
Cohesion: 0.10
Nodes (8): _artist_in_filename(), _artist_tokens(), _artists_overlap(), DismissedRow, Library, normalize(), test_migrate_v13_to_v15_adds_dismissed_and_review_columns(), test_old_jobs_table_can_queue_a_library_download()

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.10
Nodes (18): format_job_time(), add_weak_row(), _cookie(), test_a_free_account_is_409(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_activity_api_lists_recorded_events(), test_an_expired_cookie_is_409_and_the_next_tap_does_not_probe() (+10 more)

### Community 26 - "test_web_settings.py"
Cohesion: 0.09
Nodes (12): ScheduledTask, test_history_pull_triggers_background_pull(), auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_writes_the_file_and_hides_the_bytes() (+4 more)

### Community 27 - "Song List & Browse UI"
Cohesion: 0.09
Nodes (22): added, adding, addToLibrary(), brokenCovers, download(), loading, queued, SongItem (+14 more)

### Community 28 - "json"
Cohesion: 0.10
Nodes (16): auth_gaps(), main(), Candidate, _candidate(), parse_save_output(), _latest_pypi_version(), env(), test_build_app_wires_the_services() (+8 more)

### Community 29 - "test_first_run_setup.py"
Cohesion: 0.14
Nodes (8): 8. Authentication, Onboarding & Security, _make_request(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_token_free_auth_helpers_sessions_and_lockout_reset(), test_v7_migrated_user_login_without_token_backfills_session_secret()

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.09
Nodes (27): @iconify-json/lucide, @nuxt/ui, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-router, vue-tsc (+19 more)

### Community 31 - "TOML & Env Config Loader"
Cohesion: 0.25
Nodes (18): load_settings(), test_bad_setting_is_named(), test_data_dir_browser_json_takes_precedence_over_ytm_auth(), test_defaults_suit_a_regular_account(), test_example_file_matches_the_defaults(), test_file_timezone_is_ignored(), test_generate_lrc_with_synced_lyrics_is_accepted(), test_invalid_toml_is_rejected() (+10 more)

### Community 32 - "Setup Wizard UI"
Cohesion: 0.08
Nodes (28): 3. Project map, 10. Frontend SPA (`ui/src/`), apiGet(), apiPostForm(), handleResponse(), parseErrorDetail(), uploadCookie(), authFile (+20 more)

### Community 33 - "routes_browse.py"
Cohesion: 0.19
Nodes (10): edition_flags(), _sidebar_status(), song_json(), api_review_candidates(), api_charts(), api_mood(), api_moods(), api_playlist() (+2 more)

### Community 34 - "test_history.py"
Cohesion: 0.14
Nodes (31): Prevention, ReviewRow, plays(), pull(), test_close_match_review_downloads_and_clears_review(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match() (+23 more)

### Community 35 - "test_library.py"
Cohesion: 0.14
Nodes (17): test_add_to_library_inserts_and_deduplicates(), test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome(), test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_mark_owned_updates_bookmarked_song_in_place() (+9 more)

### Community 36 - "sync_followed_artists"
Cohesion: 0.12
Nodes (13): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, HistoryPull, WatchedPlaylist, test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_sync_followed_artists_adds_new_releases_to_review(), test_sync_watched_playlists_adds_to_review_or_auto_queues() (+5 more)

### Community 37 - "GitHub CI Workflow"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - "auth.py"
Cohesion: 0.17
Nodes (8): create_app(), spa_index(), _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized(), session_value(), test_auth_helpers_api_key_sources_rotation_and_session_isolation()

### Community 39 - "Frontend JSON API Helpers"
Cohesion: 0.29
Nodes (15): apiPostJson(), addReleaseGroupToLibrary(), addRgTrackToLibrary(), checkRowAlbum(), downloadAlbumMissing(), downloadAlbumTrack(), downloadRow(), libraryMenuItems (+7 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.12
Nodes (16): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+8 more)

### Community 41 - "Job"
Cohesion: 0.13
Nodes (23): Job, Song, _dashboard_stats(), _collect_rows(), _format_bytes(), _groups(), _indicator(), _is_single_release() (+15 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.14
Nodes (15): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+7 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "HistoryItem"
Cohesion: 0.19
Nodes (11): is_due(), HeardCount, HistoryItem, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_after_an_ok_pull_today(), test_not_due_before_the_hour(), test_not_retried_the_same_day_after_an_attempt(), test_count_recent_counts_today_yesterday_and_this_week() (+3 more)

### Community 45 - "jobs.py"
Cohesion: 0.14
Nodes (5): format_output_template(), read_audio_duration(), resolve_yt_dlp_output(), sanitize_filename(), write_tags()

### Community 46 - "MBTrack"
Cohesion: 0.13
Nodes (8): Music Catalogs, MBTrack, ReleaseGroup, FakeMusicBrainz, test_bookmark_track_and_album_assign_synthetic_mb_id_and_download_bookmarked_video(), test_download_api_reports_an_owned_song(), test_search_annotates_library_and_owned_status(), test_search_musicbrainz_returns_albums_and_songs()

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "loadReview"
Cohesion: 0.23
Nodes (14): syncSidebar(), useSidebarState(), refreshSidebar(), setReviewCount(), applyReviewResponse(), bulkDismiss(), bulkDownload(), clearSelection() (+6 more)

### Community 49 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.20
Nodes (4): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 50 - "_now"
Cohesion: 0.30
Nodes (5): AuthUser, hash_password(), _row_to_auth_user(), test_create_app_reset_password_env_preserves_api_key(), test_library_auth_user_seed_verify_update_and_rotate()

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.22
Nodes (5): Scheduler, test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull()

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
Cohesion: 0.17
Nodes (4): FakeSpotdl, _make_request(), test_library_migrates_v6_to_v7_with_auth_user(), test_run_health_checks_api_key_length()

### Community 56 - "showError"
Cohesion: 0.20
Nodes (12): apiDelete(), followArtist(), openIgnored(), pickCandidate(), restoreDismissed(), showError(), syncArtists(), syncPlaylists() (+4 more)

### Community 57 - "CookieGate"
Cohesion: 0.12
Nodes (23): classify(), CookieGate, ProbeResult, Clock, cookie(), gate(), premium_info(), Script (+15 more)

### Community 58 - "delete"
Cohesion: 0.22
Nodes (8): api_library_delete(), api_library_trash_delete(), api_library_trash_empty(), api_review_undismiss(), api_review_unfollow_artist(), api_review_unwatch_playlist(), _delete_trash_item(), _empty_trash()

### Community 59 - "._process"
Cohesion: 0.12
Nodes (12): Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, _is_provider_error() (+4 more)

### Community 60 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.22
Nodes (9): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 3. Knowledge Graph Structural Insights, 5. Data Model & SQLite Schema (`src/keo/library.py`), 9. Complete HTTP / REST API Surface (`src/keo/web/`), Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines) (+1 more)

### Community 61 - "api_setup"
Cohesion: 0.23
Nodes (12): api_login(), api_logout(), api_setup(), api_update_credentials(), CredentialsRequest, _is_https(), _login_failures(), LoginRequest (+4 more)

### Community 62 - "load"
Cohesion: 0.11
Nodes (19): _library_missing(), load(), _number(), _Overall, _parse(), reset_cache(), _text(), view_track() (+11 more)

### Community 63 - "Plan: Fix 4 Windows Path Failures in Baseline Pytest"
Cohesion: 0.50
Nodes (3): Changes, Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification

### Community 64 - "routes_settings.py"
Cohesion: 0.12
Nodes (14): cookie_ready(), is_premium(), settings_are_premium(), backup_data(), check_package_updates(), last_backup_date(), run_health_checks(), _context() (+6 more)

### Community 66 - "sync_album_from_deezer"
Cohesion: 0.22
Nodes (12): Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows (+4 more)

### Community 67 - "test_web_home.py"
Cohesion: 0.43
Nodes (4): _open(), test_auth_gap_shows_the_settings_sentence(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning()

### Community 69 - "test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not"
Cohesion: 0.40
Nodes (5): Event, test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not(), ok_runner(), spy_runner(), test_record_and_list_events()

### Community 70 - "recycle.py"
Cohesion: 0.29
Nodes (14): cleanup_recycle(), delete_from_recycle(), empty_recycle(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem, restore_from_recycle() (+6 more)

### Community 73 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 75 - "Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`"
Cohesion: 0.25
Nodes (7): Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`, Prevention, Problem, Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 77 - "checkHistoryNow"
Cohesion: 0.67
Nodes (3): checkHistoryNow(), startPolling(), stopPolling()

### Community 78 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 79 - "match.py"
Cohesion: 0.23
Nodes (11): _artists_close(), is_close(), Name, _catalog_http_error(), check_song_album(), test_artist_inside_a_longer_name_as_whole_words_is_close(), test_different_title_is_not_close(), test_empty_artist_is_not_close() (+3 more)

### Community 80 - "cookies.py"
Cohesion: 0.24
Nodes (3): live_probe(), _Logger, _youtube_dl()

### Community 82 - "1. Knowledge base first: graphify"
Cohesion: 0.22
Nodes (8): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 84 - "Windows sandbox hangs `uv run pytest` and blocks Docker or network commands"
Cohesion: 0.50
Nodes (3): Context, Guidance, Windows sandbox hangs `uv run pytest` and blocks Docker or network commands

### Community 85 - "routes_api.py"
Cohesion: 0.09
Nodes (32): _pkg_version(), api_check_cookie(), api_check_updates(), api_library_link_song(), api_library_trash_restore(), api_review_bulk_dismiss(), api_review_follow_artist(), api_review_watch_playlist() (+24 more)

### Community 86 - ".create_initial_user"
Cohesion: 0.29
Nodes (3): SetupAlreadyCompleteError, _validate_credentials(), test_login_rate_limit_and_https_secure_cookie()

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 670 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library SQLite & FTS Internals` to `.list_songs`, `.add_to_library`, `Library Queue & Ownership`, `Download Worker & Backoff`, `routes_settings.py`, `routes_queue.py`, `main.py`, `conftest.py`, `library.py`, `test_web_settings.py`, `test_first_run_setup.py`, `Setup Wizard UI`, `test_history.py`, `test_library.py`, `sync_followed_artists`, `auth.py`, `History Pull Progress Tracker`, `HistoryItem`, `jobs.py`, `_now`, `Background Scheduler Loop`, `test_web_auth_api.py`, `CookieGate`, `._process`, `Kéo (`music_project`) — Complete Project Overview`, `routes_settings.py`, `test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not`, `recycle.py`, `reset_password`, `1. Knowledge base first: graphify`, `.create_initial_user`?**
  _High betweenness centrality (0.151) - this node is a cross-community bridge._
- **Are the 44 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 44 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02539464653397392 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `Frontend JSON API Helpers` to `Setup Wizard UI`, `Library Page UI`, `TrashPage.vue`, `Activity Page UI`, `Review Page UI`, `routes_settings.py`, `checkHistoryNow`, `Settings & Setup UI Forms`, `loadReview`, `Search Page & Album Slideover`, `1. Knowledge base first: graphify`, `Song Detail Page UI`, `api.ts`, `OrganizePreviewPage.vue`, `showError`, `Song List & Browse UI`?**
  _High betweenness centrality (0.137) - this node is a cross-community bridge._
- **Are the 70 inferred relationships involving `SpotdlSettings` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`SpotdlSettings` has 70 INFERRED edges - model-reasoned connections that need verification._
- **Should `.list_songs` be split into smaller, more focused modules?**
  _Cohesion score 0.07077922077922078 - nodes in this community are weakly interconnected._