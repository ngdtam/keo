# Graph Report - music_project  (2026-12-05)

## Corpus Check
- 107 files · ~83,684 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 4, .lock 3, .example 1)

## Summary
- 1968 nodes · 5227 edges · 82 communities (73 shown, 9 thin omitted)
- Extraction: 76% EXTRACTED · 24% INFERRED · 0% AMBIGUOUS · INFERRED: 1269 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `902960b7`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- audio_info.py
- Core Web API Routes
- SongRow
- .add_to_library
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
- scan.py
- Frontend JSON API Helpers
- Docker Compose Runtime Config
- .audio_path
- Activity Page UI
- History Pull Progress Tracker
- History Pull Scheduling & Counts
- Review Queue & Dismissal Tests
- History Review & Dismissal Flow
- Frontend TypeScript Config
- .list_songs
- Catalog
- library.py
- Background Scheduler Loop
- apiPostJson
- .download
- Playwright E2E Tests
- FakeYTMusic
- parse_save_output
- PlaylistRef
- Browse API Tests
- ._process
- 1. Knowledge base first: graphify
- Cookie Live Probe Logger
- .list_jobs
- test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses
- Docker Compose Dev Override
- test_trigger_media_refresh_gets_url_and_swallows_errors
- get
- itemKey
- Unconfigured YTM Artist Check Test
- syncQueryAndReload
- recycle.py
- Python Package Manifest
- TrashPage.vue
- backup_data
- Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`
- Plan: Fix 4 Windows Path Failures in Baseline Pytest
- _Overall
- test_main.py
- is_close
- virtualWindow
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
10. `Spotdl` - 30 edges

## Surprising Connections (you probably didn't know these)
- `Solution` --references--> `build_yt_dlp_args()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Root Cause` --references--> `_group_albums()`  [INFERRED]
  docs/solutions/logic-errors/single-tag-overwrite-and-deezer-sync-duplication.md → src/keo/web/routes_library.py
- `Solution` --references--> `_group_albums()`  [INFERRED]
  docs/solutions/logic-errors/single-tag-overwrite-and-deezer-sync-duplication.md → src/keo/web/routes_library.py
- `Root Cause` --references--> `sync_album_from_deezer()`  [INFERRED]
  docs/solutions/logic-errors/single-tag-overwrite-and-deezer-sync-duplication.md → src/keo/web/routes_library.py
- `Solution` --references--> `sync_album_from_deezer()`  [INFERRED]
  docs/solutions/logic-errors/single-tag-overwrite-and-deezer-sync-duplication.md → src/keo/web/routes_library.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (82 total, 9 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.03
Nodes (65): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, allVisibleAlbums, allVisibleRows (+57 more)

### Community 1 - "audio_info.py"
Cohesion: 0.12
Nodes (22): AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _parse(), reset_cache() (+14 more)

### Community 2 - "Core Web API Routes"
Cohesion: 0.08
Nodes (64): _pkg_version(), get_services(), api_check_cookie(), api_check_updates(), api_library_bulk(), api_library_delete(), api_library_link_song(), api_library_organize() (+56 more)

### Community 3 - "SongRow"
Cohesion: 0.20
Nodes (6): _add(), _parse_duration(), _song(), _songs(), SongRow, test_unconfigured_catalog_raises_and_hot_reloads_with_use()

### Community 4 - ".add_to_library"
Cohesion: 0.07
Nodes (24): Music Catalogs, Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, MBTrack, ReleaseGroup, test_add_to_library_deduplicates_by_release_group_even_with_drifted_album() (+16 more)

### Community 5 - "Library Queue & Ownership"
Cohesion: 0.13
Nodes (42): test_claim_next_takes_the_oldest_queued_job(), test_retry_requeues_a_failed_job(), _file(), test_album_type_routing_bookmarked_badge_and_track_order(), test_card_and_song_show_probed_audio(), test_collect_rows_merges_finished_job_under_different_video_id(), test_dashboard_links_a_failed_song(), test_delete_clears_the_file_and_the_lock() (+34 more)

### Community 6 - "routes_library.py"
Cohesion: 0.08
Nodes (47): synthetic_mb_id(), inside_music(), Job, api_library_cover(), api_library_detail(), add_library_album(), add_library_track(), AddAlbumRequest (+39 more)

### Community 7 - "Vue Frontend Shell & Dependencies"
Cohesion: 0.07
Nodes (26): @nuxt/ui, vue, vue-router, dependencies, @nuxt/ui@^4.0.0, vue@^3.5.0, vue-router@^4.5.0, meta (+18 more)

### Community 8 - "Download Worker & Backoff"
Cohesion: 0.08
Nodes (46): 6. Download Pipeline & Fallback Strategy, Problem, Related Issues, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms, What Didn't Work, Why This Works, Prevention (+38 more)

### Community 9 - "Deezer"
Cohesion: 0.15
Nodes (8): _album_to_rg(), Deezer, DeezerError, _default_fetch(), test_deezer_artist_release_groups_and_tracks(), fake_fetch(), test_deezer_rate_limits_bursts(), test_deezer_search_and_error_wrapping()

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (71): apiDelete(), syncSidebar(), useSidebarState(), refreshSidebar(), setReviewCount(), activeJobs, allFilteredSelected, applyReviewResponse() (+63 more)

### Community 11 - "spotDL Command Builder"
Cohesion: 0.12
Nodes (29): SpotdlSettings, settings_are_premium(), build_args(), _flag(), _value(), _button_settings(), _parse_spotdl(), paths() (+21 more)

### Community 12 - "routes_settings.py"
Cohesion: 0.12
Nodes (30): Configuration & Cookie Gate, _blank(), _check_spotdl(), _coerce(), ConfigError, cookie_ready(), _is_oauth(), is_premium() (+22 more)

### Community 13 - "library.py"
Cohesion: 0.12
Nodes (8): live_probe(), _youtube_dl(), HistoryItem, check_package_updates(), _start_thread(), FakeSpotdl, test_check_package_updates_compares_pypi_versions(), test_run_health_checks_reports_music_tools_and_pull()

### Community 14 - "main.py"
Cohesion: 0.09
Nodes (16): Entrypoints & Core Records, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success(), _is_discord(), send_notification() (+8 more)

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
Nodes (20): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+12 more)

### Community 19 - "youtube_dl.py"
Cohesion: 0.12
Nodes (17): build_yt_dlp_args(), download_youtube_audio(), DownloadResult, read_audio_duration(), sanitize_filename(), write_tags(), test_build_yt_dlp_args_default(), test_build_yt_dlp_args_supports_artist_subfolder_template() (+9 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.20
Nodes (17): Solution, require_download(), api_review_bulk_download(), api_download(), api_history_pull(), api_history_status(), api_jobs(), api_retry() (+9 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "Library Bookmarking & Upsert"
Cohesion: 0.17
Nodes (16): _row_to_song(), Song, test_scanned_song_cache_and_missing_cleanup(), test_set_audio_cache_preserves_release_group_album_and_track(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(), test_album_grouping_uses_album_artist_and_trims_payload_with_fts(), test_cover_etag_304_and_local_cache(), test_group_albums_merges_local_tracks_into_bookmarked_release_group_and_keeps_small_local_eps() (+8 more)

### Community 24 - "Library SQLite & FTS Internals"
Cohesion: 0.11
Nodes (5): _artist_tokens(), _artists_overlap(), Library, normalize(), test_old_jobs_table_can_queue_a_library_download()

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.10
Nodes (17): format_job_time(), add_weak_row(), _cookie(), test_a_free_account_is_409(), test_an_expired_cookie_is_409_and_the_next_tap_does_not_probe(), test_an_unknown_probe_is_409(), test_job_time_uses_the_configured_zone(), test_jobs_api_hides_pull_facts_when_they_were_not_stored() (+9 more)

### Community 26 - "test_cookies.py"
Cohesion: 0.06
Nodes (33): classify(), ProbeResult, ScheduledTask, Clock, cookie(), gate(), premium_info(), Script (+25 more)

### Community 27 - "Song List & Browse UI"
Cohesion: 0.09
Nodes (22): added, adding, addToLibrary(), brokenCovers, download(), loading, queued, SongItem (+14 more)

### Community 28 - "Auth Gaps & Settings Choices"
Cohesion: 0.13
Nodes (21): apply_choice(), auth_gaps(), _latest_pypi_version(), env(), test_a_normal_format_works_without_a_cookie_file(), test_an_audio_source_can_be_added_and_removed(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header() (+13 more)

### Community 29 - "test_first_run_setup.py"
Cohesion: 0.13
Nodes (12): Surprising Connections, _make_request(), test_create_initial_user_and_verify(), test_first_run_setup_api_and_ytm_hot_reload(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_setup_remember_false_omits_max_age() (+4 more)

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.11
Nodes (21): @iconify-json/lucide, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-tsc, @iconify-json/lucide@^1.2.0, devDependencies (+13 more)

### Community 31 - "TOML & Env Config Loader"
Cohesion: 0.22
Nodes (20): Diagnosis (Verified on Current Tree), load_settings(), test_bad_setting_is_named(), test_concurrent_config_writes_preserve_all_updates(), test_data_dir_browser_json_takes_precedence_over_ytm_auth(), test_defaults_suit_a_regular_account(), test_example_file_matches_the_defaults(), test_file_timezone_is_ignored() (+12 more)

### Community 32 - "Setup Wizard UI"
Cohesion: 0.09
Nodes (20): authFile, AuthStatusResponse, checking, confirmPassword, cookieFile, createAccount(), hasPremium, headersRaw (+12 more)

### Community 33 - "Auth Dependencies & Browse/Search Routes"
Cohesion: 0.16
Nodes (12): edition_flags(), require_api(), require_page(), _sidebar_status(), song_json(), api_review_candidates(), api_charts(), api_mood() (+4 more)

### Community 34 - "CookieGate"
Cohesion: 0.13
Nodes (11): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 3. Knowledge Graph Structural Insights, 4. Backend Modules Reference (`src/keo/`), 5. Data Model & SQLite Schema (`src/keo/library.py`), 9. Complete HTTP / REST API Surface (`src/keo/web/`), Hyperedges (Cross-Cutting Pipelines) (+3 more)

### Community 35 - "test_library.py"
Cohesion: 0.12
Nodes (19): _artist_in_filename(), test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome(), test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_mark_owned_clears_the_review_row(), test_migrate_v16_to_v17_deduplicates_and_restores_album() (+11 more)

### Community 36 - "sync_followed_artists"
Cohesion: 0.15
Nodes (10): sync_followed_artists(), sync_watched_playlists(), WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists(), test_sync_watched_playlists_falls_back_to_review_when_cookie_missing() (+2 more)

### Community 37 - "GitHub CI Workflow"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - "scan.py"
Cohesion: 0.13
Nodes (20): _cache_song(), EasyTags, _fallback_artist_title(), _first_tag(), _has_cover(), organize_library(), _parse_int_pair(), plan_organize() (+12 more)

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
Cohesion: 0.31
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "History Pull Scheduling & Counts"
Cohesion: 0.18
Nodes (10): Architecture Health & Open Questions, is_due(), HeardCount, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_after_an_ok_pull_today(), test_not_due_before_the_hour(), test_not_retried_the_same_day_after_an_attempt(), test_count_recent_counts_today_yesterday_and_this_week() (+2 more)

### Community 45 - "Review Queue & Dismissal Tests"
Cohesion: 0.22
Nodes (13): Prevention, ReviewRow, test_close_match_review_downloads_and_clears_review(), test_add_review_keeps_or_replaces(), test_add_review_supports_close_match_reason_and_migrates_old_table(), test_add_review_supports_pending_reason(), test_dismiss_removes_from_review_and_does_not_blacklist(), test_migrate_v13_to_v15_adds_dismissed_and_review_columns() (+5 more)

### Community 46 - "History Review & Dismissal Flow"
Cohesion: 0.33
Nodes (14): plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing(), test_multiple_unowned_songs_are_all_added_to_review(), test_owned_song_is_skipped() (+6 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - ".list_songs"
Cohesion: 0.22
Nodes (16): list_audio(), scan(), ScanResult, test_list_audio_finds_nested_artist_folders_and_skips_recycle(), test_organize_library_renames_audio_and_lrc_sidecar(), test_read_tags_and_organize_preserve_multiple_artists(), test_scan_clears_deleted_files_and_handles_corrupt_tags(), test_scan_extracts_album_artist_track_and_disc_numbers() (+8 more)

### Community 49 - "Catalog"
Cohesion: 0.19
Nodes (13): Catalog, MoodRef, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_mood_playlists(), test_moods() (+5 more)

### Community 50 - "library.py"
Cohesion: 0.06
Nodes (26): 8. Authentication, Onboarding & Security, archive_ids(), drop_track(), track_id(), AuthUser, DismissedRow, hash_password(), HistoryPull (+18 more)

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.19
Nodes (9): Scheduler, FollowedArtist, test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull(), test_migrate_v15_to_v16_adds_followed_artists_auto_queue() (+1 more)

### Community 52 - "apiPostJson"
Cohesion: 0.09
Nodes (29): 3. Project map, 10. Frontend SPA (`ui/src/`), Settings, apiGet(), apiPostForm(), apiPostJson(), handleResponse(), parseErrorDetail() (+21 more)

### Community 53 - ".download"
Cohesion: 0.16
Nodes (8): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, Lookup, tail(), test_tail_keeps_the_last_40_lines()

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.19
Nodes (6): readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 56 - "parse_save_output"
Cohesion: 0.29
Nodes (5): Candidate, _candidate(), parse_save_output(), test_parse_save_output_reads_the_first_song_after_log_lines(), test_parse_save_output_without_a_song()

### Community 57 - "PlaylistRef"
Cohesion: 0.27
Nodes (8): Prevention, Problem, Solution, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves, _mood_playlists_from_browse(), PlaylistRef, test_mood_playlists_from_browse_skips_non_playlist_sections(), _two_row()

### Community 59 - "._process"
Cohesion: 0.10
Nodes (19): Prevention, Problem, Solution, Why This Works, yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`, Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output, Problem, Related Issues (+11 more)

### Community 60 - "1. Knowledge base first: graphify"
Cohesion: 0.22
Nodes (8): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 62 - ".list_jobs"
Cohesion: 0.22
Nodes (5): test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409()

### Community 64 - "Docker Compose Dev Override"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 65 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.20
Nodes (4): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 66 - "get"
Cohesion: 0.11
Nodes (16): api_activity(), api_auth_status(), api_dashboard(), api_library(), api_library_organize_preview(), api_library_trash(), api_review_dismissed(), api_review_full() (+8 more)

### Community 67 - "itemKey"
Cohesion: 0.22
Nodes (9): allVisibleSelected, isSelected(), itemKey(), openArtistCheck(), rowMenuItems(), selectedAlbumTracks, statusDotClass(), toggleAllVisible() (+1 more)

### Community 69 - "syncQueryAndReload"
Cohesion: 0.25
Nodes (8): clearArtistFilter(), filterByArtist(), onSearchInput(), onSortChange(), primaryArtistName(), setFilter(), setLibraryView(), syncQueryAndReload()

### Community 70 - "recycle.py"
Cohesion: 0.27
Nodes (15): Filesystem, Media Info, Recycle Bin & System, cleanup_recycle(), delete_from_recycle(), empty_recycle(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem (+7 more)

### Community 73 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 74 - "backup_data"
Cohesion: 0.47
Nodes (3): backup_data(), last_backup_date(), test_backup_data_copies_db_archive_config_and_rotates()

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

### Community 84 - "app.py"
Cohesion: 0.09
Nodes (8): CatalogError, create_app(), spa_index(), LoginRequired, DownloadRequest, _annotate_search_results(), api_search(), api_suggestions()

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 661 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library SQLite & FTS Internals` to `.add_to_library`, `Library Queue & Ownership`, `Download Worker & Backoff`, `library.py`, `main.py`, `conftest.py`, `Library Bookmarking & Upsert`, `test_cookies.py`, `test_first_run_setup.py`, `CookieGate`, `test_library.py`, `sync_followed_artists`, `scan.py`, `.audio_path`, `History Pull Progress Tracker`, `History Pull Scheduling & Counts`, `Review Queue & Dismissal Tests`, `.list_songs`, `library.py`, `Background Scheduler Loop`, `apiPostJson`, `._process`, `1. Knowledge base first: graphify`, `.list_jobs`, `recycle.py`, `backup_data`?**
  _High betweenness centrality (0.141) - this node is a cross-community bridge._
- **Are the 45 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 45 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02702702702702703 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `apiPostJson` to `Library Page UI`, `Setup Wizard UI`, `CookieGate`, `Frontend JSON API Helpers`, `Vue Frontend Shell & Dependencies`, `TrashPage.vue`, `Activity Page UI`, `Review Page UI`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `Song List & Browse UI`, `1. Knowledge base first: graphify`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Are the 72 inferred relationships involving `SpotdlSettings` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`SpotdlSettings` has 72 INFERRED edges - model-reasoned connections that need verification._
- **Should `audio_info.py` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._