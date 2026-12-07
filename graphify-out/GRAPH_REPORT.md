# Graph Report - music_project  (2026-12-07)

## Corpus Check
- 110 files · ~85,178 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 4, .lock 3, .example 1)

## Summary
- 1992 nodes · 5275 edges · 90 communities (81 shown, 9 thin omitted)
- Extraction: 76% EXTRACTED · 24% INFERRED · 0% AMBIGUOUS · INFERRED: 1278 edges (avg confidence: 0.89)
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
- test_spotdl_cmd.py
- routes_settings.py
- app.py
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
- .list_songs
- Activity Page UI
- History Pull Progress Tracker
- HistoryItem
- Review Queue & Dismissal Tests
- SongRow
- Frontend TypeScript Config
- catalog.py
- FakeYTMusic
- _now
- Background Scheduler Loop
- api.ts
- apiPostJson
- Playwright E2E Tests
- test_web_auth_api.py
- AudioView
- CookieGate
- PlaylistRef
- ._process
- Kéo (`music_project`) — Complete Project Overview
- api_setup
- load
- Plan: Fix 4 Windows Path Failures in Baseline Pytest
- history.py
- plan_organize
- sync_album_from_deezer
- itemKey
- Unconfigured YTM Artist Check Test
- routes_search.py
- recycle.py
- Python Package Manifest
- TrashPage.vue
- .list_tasks
- Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`
- syncQueryAndReload
- Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded
- keo
- match.py
- cookies.py
- test_web_browse.py
- CookieGate
- yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`
- Windows sandbox hangs `uv run pytest` and blocks Docker or network commands
- run_health_checks
- SetupAlreadyCompleteError
- virtualWindow
- _json_safe
- test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses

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
- `Filesystem, Media Info, Recycle Bin & System` --references--> `AudioView`  [INFERRED]
  docs/project-overview.md → src/keo/audio_info.py
- `1. Knowledge base first: graphify` --references--> `Spotdl`  [INFERRED]
  AGENTS.md → src/keo/spotdl_cmd.py
- `Entrypoints & Core Records` --references--> `Spotdl`  [INFERRED]
  docs/project-overview.md → src/keo/spotdl_cmd.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (90 total, 9 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.03
Nodes (65): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, allVisibleAlbums, allVisibleRows (+57 more)

### Community 1 - "scan.py"
Cohesion: 0.16
Nodes (18): cover_bytes(), cover_from_audio(), _cache_song(), EasyTags, _fallback_artist_title(), _first_tag(), _has_cover(), _parse_int_pair() (+10 more)

### Community 2 - "routes_api.py"
Cohesion: 0.08
Nodes (66): edition_flags(), get_services(), api_activity(), api_auth_status(), api_check_cookie(), api_check_updates(), api_dashboard(), api_library() (+58 more)

### Community 3 - "Catalog"
Cohesion: 0.14
Nodes (18): Surprising Connections, Catalog, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_mood_playlists(), test_moods() (+10 more)

### Community 4 - ".add_to_library"
Cohesion: 0.11
Nodes (25): Prevention / Guardrail, Prevention / Guardrail, _row_to_song(), test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_inserts_and_deduplicates(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_mark_owned_updates_bookmarked_song_in_place(), test_scanned_song_cache_and_missing_cleanup() (+17 more)

### Community 5 - "Library Queue & Ownership"
Cohesion: 0.12
Nodes (46): test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_plan_organize_prefers_embedded_tags_over_stale_db_artist(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(), test_external_api_cover_library_trash_review_and_tasks(), test_dashboard_counts_review_and_jobs(), test_add_to_library_tracks_and_albums_without_queuing_jobs() (+38 more)

### Community 6 - "routes_library.py"
Cohesion: 0.08
Nodes (46): synthetic_mb_id(), inside_music(), Job, Song, _dashboard_stats(), add_library_album(), add_library_track(), AddAlbumRequest (+38 more)

### Community 7 - "SpotdlSettings"
Cohesion: 0.23
Nodes (16): 1. Knowledge base first: graphify, apply_choice(), _check_spotdl(), ConfigError, _one_of(), _some_of(), SpotdlSettings, _toggle() (+8 more)

### Community 8 - "Download Worker & Backoff"
Cohesion: 0.10
Nodes (39): Prevention, Worker, candidate(), submit(), test_a_premium_job_fails_before_lookup_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned() (+31 more)

### Community 9 - "deezer.py"
Cohesion: 0.06
Nodes (20): Music Catalogs, _album_to_rg(), Deezer, DeezerError, _default_fetch(), MBTrack, ReleaseGroup, FakeMusicBrainz (+12 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (71): apiDelete(), syncSidebar(), useSidebarState(), refreshSidebar(), setReviewCount(), activeJobs, allFilteredSelected, applyReviewResponse() (+63 more)

### Community 11 - "test_spotdl_cmd.py"
Cohesion: 0.06
Nodes (45): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, build_args(), Candidate, _candidate() (+37 more)

### Community 12 - "routes_settings.py"
Cohesion: 0.11
Nodes (26): Diagnosis (Verified on Current Tree), _blank(), _coerce(), _is_oauth(), is_premium(), _load_file(), _render(), _replace_assignment() (+18 more)

### Community 13 - "app.py"
Cohesion: 0.11
Nodes (8): create_app(), spa_index(), LoginRequired, require_api(), require_page(), Services, _sidebar_status(), _start_thread()

### Community 14 - "main.py"
Cohesion: 0.11
Nodes (12): 4. Backend Modules Reference (`src/keo/`), Entrypoints & Core Records, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success(), _is_discord() (+4 more)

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
Cohesion: 0.06
Nodes (22): Event, auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in() (+14 more)

### Community 19 - "test_youtube_dl.py"
Cohesion: 0.09
Nodes (28): Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap (+20 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.13
Nodes (24): Solution, CatalogError, require_download(), api_review_bulk_download(), api_download(), api_history_pull(), api_history_status(), api_jobs() (+16 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "library.py"
Cohesion: 0.19
Nodes (4): archive_ids(), drop_track(), track_id(), settings_are_premium()

### Community 24 - "Library SQLite & FTS Internals"
Cohesion: 0.08
Nodes (10): _artist_in_filename(), _artist_tokens(), _artists_overlap(), DismissedRow, Library, normalize(), reset_password(), test_reset_password_cli_helper() (+2 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.10
Nodes (17): format_job_time(), add_weak_row(), _cookie(), test_a_free_account_is_409(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_an_expired_cookie_is_409_and_the_next_tap_does_not_probe(), test_an_unknown_probe_is_409() (+9 more)

### Community 26 - "test_web_settings.py"
Cohesion: 0.12
Nodes (7): auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_writes_the_file_and_hides_the_bytes(), test_opus_is_saved_when_the_cookie_file_exists()

### Community 27 - "Song List & Browse UI"
Cohesion: 0.09
Nodes (22): added, adding, addToLibrary(), brokenCovers, download(), loading, queued, SongItem (+14 more)

### Community 28 - "json"
Cohesion: 0.22
Nodes (9): auth_gaps(), _latest_pypi_version(), env(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete(), test_oauth_auth_is_complete_when_the_client_is_set(), test_oauth_auth_names_missing_token_fields_and_client() (+1 more)

### Community 29 - "test_first_run_setup.py"
Cohesion: 0.17
Nodes (6): _make_request(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_v7_migrated_user_login_without_token_backfills_session_secret()

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.09
Nodes (27): @iconify-json/lucide, @nuxt/ui, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-router, vue-tsc (+19 more)

### Community 31 - "TOML & Env Config Loader"
Cohesion: 0.25
Nodes (18): load_settings(), test_bad_setting_is_named(), test_data_dir_browser_json_takes_precedence_over_ytm_auth(), test_defaults_suit_a_regular_account(), test_example_file_matches_the_defaults(), test_file_timezone_is_ignored(), test_generate_lrc_with_synced_lyrics_is_accepted(), test_invalid_toml_is_rejected() (+10 more)

### Community 32 - "Setup Wizard UI"
Cohesion: 0.10
Nodes (19): authFile, AuthStatusResponse, checking, confirmPassword, cookieFile, hasPremium, headersRaw, password (+11 more)

### Community 33 - "routes_browse.py"
Cohesion: 0.42
Nodes (6): song_json(), api_charts(), api_mood(), api_moods(), api_playlist(), api_radio()

### Community 34 - "test_history.py"
Cohesion: 0.21
Nodes (21): _now(), plays(), pull(), test_close_match_review_downloads_and_clears_review(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match(), test_multiple_unowned_songs_are_all_added_to_review() (+13 more)

### Community 35 - "test_library.py"
Cohesion: 0.10
Nodes (23): 6. Download Pipeline & Fallback Strategy, Why This Works, test_artists_overlap_avoids_false_positives(), test_claim_next_takes_the_oldest_queued_job(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome(), test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table() (+15 more)

### Community 36 - "sync_followed_artists"
Cohesion: 0.25
Nodes (4): sync_followed_artists(), FollowedArtist, test_migrate_v15_to_v16_adds_followed_artists_auto_queue(), test_review_follow_sync_and_unfollow_artist_routes()

### Community 37 - "GitHub CI Workflow"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - "auth.py"
Cohesion: 0.35
Nodes (6): _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized(), session_value(), test_auth_helpers_api_key_sources_rotation_and_session_isolation()

### Community 39 - "Frontend JSON API Helpers"
Cohesion: 0.23
Nodes (14): addReleaseGroupToLibrary(), addRgTrackToLibrary(), checkRowAlbum(), downloadAlbumMissing(), downloadAlbumTrack(), downloadRow(), libraryMenuItems, loadLibrary() (+6 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.12
Nodes (16): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+8 more)

### Community 41 - ".list_songs"
Cohesion: 0.22
Nodes (16): list_audio(), scan(), ScanResult, test_list_audio_finds_nested_artist_folders_and_skips_recycle(), test_organize_library_renames_audio_and_lrc_sidecar(), test_read_tags_and_organize_preserve_multiple_artists(), test_scan_clears_deleted_files_and_handles_corrupt_tags(), test_scan_extracts_album_artist_track_and_disc_numbers() (+8 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.14
Nodes (15): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+7 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "HistoryItem"
Cohesion: 0.17
Nodes (12): is_due(), HeardCount, HistoryItem, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_failed_history_call_changes_nothing(), test_not_due_after_an_ok_pull_today(), test_not_due_before_the_hour(), test_not_retried_the_same_day_after_an_attempt() (+4 more)

### Community 45 - "Review Queue & Dismissal Tests"
Cohesion: 0.11
Nodes (17): Prevention, sync_watched_playlists(), ReviewRow, WatchedPlaylist, test_add_review_keeps_or_replaces(), test_add_review_supports_close_match_reason_and_migrates_old_table(), test_add_review_supports_pending_reason(), test_mark_owned_clears_the_review_row() (+9 more)

### Community 46 - "SongRow"
Cohesion: 0.27
Nodes (4): _add(), _songs(), SongRow, test_unconfigured_catalog_raises_and_hot_reloads_with_use()

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "catalog.py"
Cohesion: 0.21
Nodes (3): _parse_duration(), _song(), MoodRef

### Community 50 - "_now"
Cohesion: 0.19
Nodes (9): 8. Authentication, Onboarding & Security, AuthUser, hash_password(), _row_to_auth_user(), _validate_credentials(), test_token_free_auth_helpers_sessions_and_lockout_reset(), test_create_app_reset_password_env_preserves_api_key(), test_library_auth_user_seed_verify_update_and_rotate() (+1 more)

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.17
Nodes (7): Scheduler, HistoryPull, test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull()

### Community 52 - "api.ts"
Cohesion: 0.09
Nodes (18): vue, navItems, { reviewCount, activeJobsCount, settingsWarn, refreshSidebar }, route, router, signOut(), meta, props (+10 more)

### Community 53 - "apiPostJson"
Cohesion: 0.08
Nodes (31): 3. Project map, 10. Frontend SPA (`ui/src/`), apiGet(), apiPostForm(), apiPostJson(), handleResponse(), parseErrorDetail(), error (+23 more)

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.19
Nodes (6): readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "test_web_auth_api.py"
Cohesion: 0.18
Nodes (4): FakeSpotdl, _make_request(), test_library_migrates_v6_to_v7_with_auth_user(), test_run_health_checks_api_key_length()

### Community 56 - "AudioView"
Cohesion: 0.20
Nodes (8): AudioView, _Overall, fake_loader(), _file(), test_card_and_song_show_probed_audio(), test_missing_probe_leaves_the_labels_out(), test_song_api_uses_human_size(), test_song_page_shows_bit_depth_for_flac()

### Community 57 - "CookieGate"
Cohesion: 0.19
Nodes (19): classify(), ProbeResult, Clock, cookie(), gate(), premium_info(), Script, test_a_broken_probe_is_unknown() (+11 more)

### Community 58 - "PlaylistRef"
Cohesion: 0.27
Nodes (8): Prevention, Problem, Solution, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves, _mood_playlists_from_browse(), PlaylistRef, test_mood_playlists_from_browse_skips_non_playlist_sections(), _two_row()

### Community 59 - "._process"
Cohesion: 0.21
Nodes (9): Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, _is_provider_error() (+1 more)

### Community 60 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.22
Nodes (9): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 3. Knowledge Graph Structural Insights, 5. Data Model & SQLite Schema (`src/keo/library.py`), 9. Complete HTTP / REST API Surface (`src/keo/web/`), Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines) (+1 more)

### Community 61 - "api_setup"
Cohesion: 0.31
Nodes (9): api_logout(), api_setup(), api_update_credentials(), CredentialsRequest, _is_https(), _set_session_cookie(), SetupRequest, UpdateCredentialsRequest (+1 more)

### Community 62 - "load"
Cohesion: 0.14
Nodes (18): _library_missing(), load(), _number(), _parse(), reset_cache(), _text(), view_track(), _whole() (+10 more)

### Community 63 - "Plan: Fix 4 Windows Path Failures in Baseline Pytest"
Cohesion: 0.50
Nodes (3): Changes, Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification

### Community 64 - "history.py"
Cohesion: 0.20
Nodes (6): backup_data(), check_package_updates(), last_backup_date(), _run_backup(), test_backup_data_copies_db_archive_config_and_rotates(), test_check_package_updates_compares_pypi_versions()

### Community 66 - "sync_album_from_deezer"
Cohesion: 0.23
Nodes (11): Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Problem / Symptom, Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution (+3 more)

### Community 67 - "itemKey"
Cohesion: 0.22
Nodes (9): allVisibleSelected, isSelected(), itemKey(), openArtistCheck(), rowMenuItems(), selectedAlbumTracks, statusDotClass(), toggleAllVisible() (+1 more)

### Community 69 - "routes_search.py"
Cohesion: 0.36
Nodes (3): _annotate_search_results(), api_search(), api_suggestions()

### Community 70 - "recycle.py"
Cohesion: 0.27
Nodes (15): Filesystem, Media Info, Recycle Bin & System, cleanup_recycle(), delete_from_recycle(), empty_recycle(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem (+7 more)

### Community 73 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 74 - ".list_tasks"
Cohesion: 0.25
Nodes (5): ScheduledTask, test_history_pull_triggers_background_pull(), test_settings_runs_history_pull_task(), test_settings_runs_search_reindex_task(), test_settings_shows_scheduled_tasks_and_runs_one()

### Community 75 - "Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`"
Cohesion: 0.25
Nodes (7): Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`, Prevention, Problem, Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 76 - "syncQueryAndReload"
Cohesion: 0.25
Nodes (8): clearArtistFilter(), filterByArtist(), onSearchInput(), onSortChange(), primaryArtistName(), setFilter(), setLibraryView(), syncQueryAndReload()

### Community 77 - "Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded"
Cohesion: 0.29
Nodes (5): Problem, Related Issues, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms, What Didn't Work

### Community 78 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 79 - "match.py"
Cohesion: 0.25
Nodes (9): _artists_close(), is_close(), Name, test_artist_inside_a_longer_name_as_whole_words_is_close(), test_different_title_is_not_close(), test_empty_artist_is_not_close(), test_normalize(), test_part_of_a_word_is_not_close() (+1 more)

### Community 80 - "cookies.py"
Cohesion: 0.29
Nodes (3): live_probe(), _Logger, _youtube_dl()

### Community 82 - "CookieGate"
Cohesion: 0.11
Nodes (15): 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader), Configuration & Cookie Gate (+7 more)

### Community 83 - "yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`"
Cohesion: 0.25
Nodes (5): Prevention, Problem, Solution, Why This Works, yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`

### Community 84 - "Windows sandbox hangs `uv run pytest` and blocks Docker or network commands"
Cohesion: 0.50
Nodes (3): Context, Guidance, Windows sandbox hangs `uv run pytest` and blocks Docker or network commands

### Community 85 - "run_health_checks"
Cohesion: 0.67
Nodes (3): _pkg_version(), run_health_checks(), api_system_status()

### Community 87 - "virtualWindow"
Cohesion: 0.67
Nodes (3): albumWindow, rowWindow, virtualWindow()

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 669 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library SQLite & FTS Internals` to `scan.py`, `.add_to_library`, `Library Queue & Ownership`, `SpotdlSettings`, `Download Worker & Backoff`, `app.py`, `main.py`, `conftest.py`, `library.py`, `test_first_run_setup.py`, `test_history.py`, `test_library.py`, `sync_followed_artists`, `auth.py`, `.list_songs`, `History Pull Progress Tracker`, `HistoryItem`, `Review Queue & Dismissal Tests`, `_now`, `Background Scheduler Loop`, `apiPostJson`, `test_web_auth_api.py`, `._process`, `Kéo (`music_project`) — Complete Project Overview`, `history.py`, `plan_organize`, `recycle.py`, `.list_tasks`, `CookieGate`?**
  _High betweenness centrality (0.162) - this node is a cross-community bridge._
- **Are the 44 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 44 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02702702702702703 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `apiPostJson` to `Library Page UI`, `Setup Wizard UI`, `SpotdlSettings`, `Frontend JSON API Helpers`, `TrashPage.vue`, `Activity Page UI`, `Review Page UI`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `CookieGate`, `api.ts`, `Song List & Browse UI`?**
  _High betweenness centrality (0.117) - this node is a cross-community bridge._
- **Are the 70 inferred relationships involving `SpotdlSettings` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`SpotdlSettings` has 70 INFERRED edges - model-reasoned connections that need verification._
- **Should `routes_api.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07758907758907758 - nodes in this community are weakly interconnected._