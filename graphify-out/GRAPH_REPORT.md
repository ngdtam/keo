# Graph Report - music_project  (2026-12-12)

## Corpus Check
- 129 files · ~137,386 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 4, .lock 3, .ico 2)

## Summary
- 2389 nodes · 6076 edges · 121 communities (106 shown, 15 thin omitted)
- Extraction: 76% EXTRACTED · 24% INFERRED · 0% AMBIGUOUS · INFERRED: 1462 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a359bb33`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- .add_to_library
- BrowsePage.vue
- SongRow
- SetupPage.vue
- .enqueue
- FakeCatalog
- app.py
- test_jobs.py
- youtube_dl.py
- Review Page UI
- Catalog
- recycle.py
- HistoryItem
- test_history.py
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- Deezer
- download_youtube_audio
- GitHub Publish Workflow
- Queue & History API Routes
- Project Docs & Feature Inventory
- GlobalSearchModal.vue
- Library
- Queue API Tests & Formatting
- ._process_youtube
- SongList.vue
- test_cookies.py
- .list_songs
- Frontend Vite & Build Tooling
- .get_review
- json
- 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu
- routes_library.py
- ._migrate
- routes_api.py
- on
- .list_followed_artists
- showError
- Docker Compose Runtime Config
- conftest.py
- Activity Page UI
- History Pull Progress Tracker
- SpotdlSettings
- routes_library.py
- pytest
- Frontend TypeScript Config
- `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker
- .mood_playlists
- audio_info.py
- Background Scheduler Loop
- vue
- routes_browse.py
- Playwright E2E Tests
- test_web_auth_api.py
- test_first_run_setup.py
- test_web_settings.py
- Library & Catalog
- normalize
- App.vue
- api_login
- scan.py
- .mark_owned
- PlaylistRef
- load
- test_trigger_media_refresh_gets_url_and_swallows_errors
- Viewbox
- syncQueryAndReload
- sqlite-fts5-vietnamese-diacritics-and-d-stroke.md
- require_api
- Python Package Manifest
- apiPostJson
- _song
- catalog.py
- 1. Knowledge base first: graphify
- routes_settings.py
- test_web_library.py
- deezer.py
- get_services
- FakeYTMusic
- Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)
- MBTrack
- .audio_path
- run_tracked_subprocess
- spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
- test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked
- main.py
- Architecture decisions and invariants from Kéo audit Waves 1 to 3
- test_youtube_dl.py
- notify.py
- Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed
- Worker
- ._get
- history.py
- test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success
- library.py
- test_web_browse.py
- Kéo (`music_project`) — Complete Project Overview
- test_embed_cover_art_supports_containers_and_guards_invalid_inputs
- Unifying Deezer search, tracklist, and ownership matching across multi-artist, diacritic, and bilingual metadata
- yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap
- _Logger
- .list_tasks
- reset_password.py
- test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses
- KeoLogo.tsx
- Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)
- ._finalize_audio_file
- sanitize_filename
- test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not
- test_embed_lyrics_supports_containers_and_ignores_blank_or_bad
- plan_organize
- Plan: Fix 4 Windows Path Failures in Baseline Pytest
- findScrollParent
- run_health_checks
- test_worker_run_once_downloads_missing_track_that_already_has_spotify_id
- virtualWindow
- albumCoverSrc
- fetchMissingArtistCovers

## God Nodes (most connected - your core abstractions)
1. `Library` - 167 edges
2. `get_services()` - 90 edges
3. `SpotdlSettings` - 65 edges
4. `Worker` - 64 edges
5. `apiPostJson()` - 53 edges
6. `Catalog` - 51 edges
7. `ConfigError` - 43 edges
8. `normalize()` - 38 edges
9. `run_pull()` - 35 edges
10. `Job` - 33 edges

## Surprising Connections (you probably didn't know these)
- `E. Lịch Tự Động, Tích Hợp & Bảo Mật` --references--> `Scheduler`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/history.py
- `Why This Works` --references--> `download_youtube_audio()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-m4a-transcodes-opus-at-453kbps-without-format-selector.md → src/keo/youtube_dl.py
- `Prevention` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `What Didn't Work` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `Why This Works` --references--> `_artists_close()`  [INFERRED]
  docs/solutions/logic-errors/mv-title-cleaning-without-breaking-editions-or-db-keys.md → src/keo/match.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (121 total, 15 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.02
Nodes (81): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, albumSections, allVisibleAlbums (+73 more)

### Community 1 - ".add_to_library"
Cohesion: 0.11
Nodes (28): Prevention / Guardrail, _row_to_song(), Song, test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_inserts_and_deduplicates(), test_scanned_song_cache_and_missing_cleanup(), test_set_audio_cache_preserves_release_group_album_and_track(), test_refresh_song_cache_preserves_artist_and_title_for_release_group_song() (+20 more)

### Community 2 - "BrowsePage.vue"
Cohesion: 0.06
Nodes (36): @nuxt/ui, vue-router, dependencies, @nuxt/ui@^4.0.0, vue-router@^4.5.0, app, router, error (+28 more)

### Community 3 - "SongRow"
Cohesion: 0.19
Nodes (7): _add(), CatalogError, _songs(), SongRow, test_unconfigured_catalog_raises_and_hot_reloads_with_use(), search(), search()

### Community 4 - "SetupPage.vue"
Cohesion: 0.08
Nodes (35): 3. Project map, 10. Frontend SPA (`ui/src/`), Settings, apiGet(), apiPostForm(), apiPostJson(), handleResponse(), parseErrorDetail() (+27 more)

### Community 5 - ".enqueue"
Cohesion: 0.11
Nodes (36): _now(), test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_finish_records_the_outcome(), test_housekeep_trims_old_history_and_finished_jobs(), test_requeue_running_after_a_restart(), test_retry_requeues_a_failed_job() (+28 more)

### Community 7 - "app.py"
Cohesion: 0.14
Nodes (13): 3. Security Controls (Wave 2 — Schema v19), AuthUser, create_app(), _make_icon_route(), spa_index(), _app_services(), ensure_services_auth_user(), extract_api_key() (+5 more)

### Community 8 - "test_jobs.py"
Cohesion: 0.16
Nodes (19): submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned(), test_owned_song_is_not_queued(), test_retry_requeues_job_and_succeeds(), test_started_worker_runs_the_queue() (+11 more)

### Community 9 - "youtube_dl.py"
Cohesion: 0.16
Nodes (3): embed_lyrics(), read_audio_duration(), write_tags()

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (65): apiDelete(), activeJobs, allFilteredSelected, applyReviewResponse(), artistAutoQueue, artistInput, brokenThumbs, bulkDismiss() (+57 more)

### Community 11 - "Catalog"
Cohesion: 0.21
Nodes (12): Catalog, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_mood_playlists(), test_moods(), test_playlist() (+4 more)

### Community 12 - "recycle.py"
Cohesion: 0.27
Nodes (15): cleanup_recycle(), delete_from_recycle(), empty_recycle(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem, restore_from_recycle() (+7 more)

### Community 13 - "HistoryItem"
Cohesion: 0.36
Nodes (6): HeardCount, HistoryItem, test_count_recent_counts_today_yesterday_and_this_week(), test_count_today_counts_only_today(), test_failed_pull_is_not_an_ok_pull(), test_run_health_checks_reports_music_tools_and_pull()

### Community 14 - "test_history.py"
Cohesion: 0.21
Nodes (20): Architecture Health & Open Questions, is_due(), plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_existing_review_row_is_kept_on_another_weak_match() (+12 more)

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.07
Nodes (38): accountUsername, activeSection, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea() (+30 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.06
Nodes (33): AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addedAlbum, addedTrackIds, addingAlbum (+25 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (31): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, data, downloadSong() (+23 more)

### Community 18 - "Deezer"
Cohesion: 0.18
Nodes (8): Deezer, test_deezer_artist_picture_matches_and_filters_placeholders(), test_deezer_artist_release_groups_and_tracks(), fake_fetch(), test_deezer_captures_preview_urls_on_tracks(), test_deezer_rate_limits_bursts(), test_deezer_search_and_error_wrapping(), test_release_group_tracks_promotes_mistagged_multi_track_single()

### Community 19 - "download_youtube_audio"
Cohesion: 0.28
Nodes (7): Solution, download_youtube_audio(), DownloadResult, test_download_youtube_audio_failure(), test_download_youtube_audio_success(), fake_runner(), test_download_youtube_audio_timeout()

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.17
Nodes (23): Solution, require_download(), api_review_bulk_download(), api_download(), api_download_batch(), api_history_pull(), api_history_status(), api_jobs() (+15 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "GlobalSearchModal.vue"
Cohesion: 0.08
Nodes (29): added, adding, addSong(), brokenCovers, catalogAlbums, CatalogSearchResponse, catalogSongs, downloading (+21 more)

### Community 24 - "Library"
Cohesion: 0.05
Nodes (15): Solution, DismissedRow, HistoryPull, Library, test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_migrate_v16_to_v17_deduplicates_and_restores_album(), test_migrate_v17_to_v18_backfills_file_state_indexes_and_fts_triggers() (+7 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.09
Nodes (15): WatchedPlaylist, format_job_time(), add_weak_row(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_api_downloads_batch_queues_missing_skips_owned_and_caps_size(), test_job_time_uses_the_configured_zone(), test_jobs_api_hides_pull_facts_when_they_were_not_stored() (+7 more)

### Community 26 - "._process_youtube"
Cohesion: 0.14
Nodes (15): Prevention, Problem, Solution, Why This Works, yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`, Symptoms, Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output, Prevention (+7 more)

### Community 27 - "SongList.vue"
Cohesion: 0.21
Nodes (12): added, adding, addToLibrary(), brokenCovers, download(), loading, playingKey, queued (+4 more)

### Community 28 - "test_cookies.py"
Cohesion: 0.09
Nodes (32): 3. Knowledge Graph Structural Insights, Hyperedges (Cross-Cutting Pipelines), Top 10 God Nodes (Most Connected Abstractions), classify(), _cookie_mtime(), CookieGate, live_probe(), _probe_one() (+24 more)

### Community 29 - ".list_songs"
Cohesion: 0.22
Nodes (16): list_audio(), scan(), ScanResult, test_list_audio_finds_nested_artist_folders_and_skips_recycle(), test_organize_library_renames_audio_and_lrc_sidecar(), test_read_tags_and_organize_preserve_multiple_artists(), test_scan_clears_deleted_files_and_handles_corrupt_tags(), test_scan_extracts_album_artist_track_and_disc_numbers() (+8 more)

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.11
Nodes (21): @iconify-json/material-symbols, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-tsc, @iconify-json/material-symbols@^1.2.102, devDependencies (+13 more)

### Community 31 - ".get_review"
Cohesion: 0.12
Nodes (25): Prevention, sync_followed_artists(), sync_watched_playlists(), ReviewRow, test_close_match_review_downloads_and_clears_review(), test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues() (+17 more)

### Community 32 - "json"
Cohesion: 0.10
Nodes (13): auth_gaps(), backup_data(), check_package_updates(), last_backup_date(), _latest_pypi_version(), _run_backup(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header() (+5 more)

### Community 33 - "3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu"
Cohesion: 0.07
Nodes (26): 1. Bản Chất & Triết Lý Sản Phẩm, 1. Vì Sao "Cây Kéo Hướng Xuống" Là Ý Tưởng Cực Kỳ Đắt Giá?, 2. Quy Tắc Hình Học Bắt Buộc (Tránh Các Cạm Bẫy Khi Vẽ Kéo Dựng Đứng), 2. Toàn Bộ Tính Năng & Luồng Sử Dụng, 3. Kiến Trúc & Hệ Thống Giao Diện Hiện Tại, 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu, 4. Bảng So Sánh Chọn Lựa, 5. Quy Chuẩn Lockup, Màu Sắc & Biến Thể Kích Thước (+18 more)

### Community 34 - "routes_library.py"
Cohesion: 0.15
Nodes (23): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), Job, _dashboard_stats(), _collect_rows(), _format_bytes(), _groups(), _is_upgradable(), _job_lines() (+15 more)

### Community 35 - "._migrate"
Cohesion: 0.14
Nodes (8): Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work, Why This Works

### Community 36 - "routes_api.py"
Cohesion: 0.09
Nodes (29): api_activity(), api_check_updates(), api_library_link_song(), api_library_organize(), api_library_organize_preview(), api_library_trash_restore(), api_review_follow_artist(), api_review_watch_playlist() (+21 more)

### Community 37 - "on"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - ".list_followed_artists"
Cohesion: 0.50
Nodes (3): FollowedArtist, test_migrate_v15_to_v16_adds_followed_artists_auto_queue(), test_review_follow_sync_and_unfollow_artist_routes()

### Community 39 - "showError"
Cohesion: 0.12
Nodes (27): addReleaseGroupToLibrary(), addRgTrackToLibrary(), allVisibleSelected, checkRowAlbum(), deleteSlideoverTrack(), downloadAlbumMissing(), downloadAlbumTrack(), downloadRow() (+19 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.13
Nodes (15): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+7 more)

### Community 41 - "conftest.py"
Cohesion: 0.07
Nodes (21): Event, auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in() (+13 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.13
Nodes (16): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+8 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "SpotdlSettings"
Cohesion: 0.16
Nodes (22): Configuration & Cookie Gate, apply_choice(), cookie_ready(), is_premium(), SpotdlSettings, settings_are_premium(), _check_cookie(), _group() (+14 more)

### Community 45 - "routes_library.py"
Cohesion: 0.07
Nodes (47): Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Problem / Symptom, Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution (+39 more)

### Community 46 - "pytest"
Cohesion: 0.15
Nodes (26): Diagnosis (Verified on Current Tree), ConfigError, _is_oauth(), load_settings(), _require(), _zone(), env(), test_bad_setting_is_named() (+18 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "`yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker"
Cohesion: 0.29
Nodes (6): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker, test_pyproject_declares_yt_dlp_default_extra_for_ejs()

### Community 49 - ".mood_playlists"
Cohesion: 0.25
Nodes (3): Prevention, Problem, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves

### Community 50 - "audio_info.py"
Cohesion: 0.17
Nodes (13): AudioView, _number(), _Overall, _parse(), _text(), view_track(), _whole(), fake_loader() (+5 more)

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.16
Nodes (7): Scheduler, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull()

### Community 52 - "vue"
Cohesion: 0.06
Nodes (28): accentFill, cssHeight, grooveWidth, markTransform, numericSize, Props, props, viewBox (+20 more)

### Community 53 - "routes_browse.py"
Cohesion: 0.23
Nodes (9): charts_country_label(), song_json(), api_charts(), api_mood(), api_moods(), api_playlist(), api_radio(), api_search() (+1 more)

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.17
Nodes (8): readToken(), signIn(), readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "test_web_auth_api.py"
Cohesion: 0.11
Nodes (8): SetupAlreadyCompleteError, _validate_credentials(), FakeSpotdl, _make_request(), test_library_migrates_v6_to_v7_with_auth_user(), test_login_rate_limit_and_https_secure_cookie(), test_logout_revokes_session_spray_limit_query_toggle_and_origin_csrf(), test_run_health_checks_api_key_length()

### Community 56 - "test_first_run_setup.py"
Cohesion: 0.12
Nodes (16): Surprising Connections, hash_password(), _row_to_auth_user(), _make_request(), test_create_initial_user_and_verify(), test_first_run_setup_api_and_ytm_hot_reload(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret() (+8 more)

### Community 57 - "test_web_settings.py"
Cohesion: 0.11
Nodes (7): auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_writes_the_file_and_hides_the_bytes(), test_opus_is_saved_when_the_cookie_file_exists()

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "normalize"
Cohesion: 0.17
Nodes (18): Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Problem, Solution, Symptoms, What Didn't Work, Why This Works, is_close(), Name (+10 more)

### Community 60 - "App.vue"
Cohesion: 0.08
Nodes (30): appearance, AppearanceMode, applyAppearance(), displayUsername, footerNavItems, isAuthScreen, navItems, {
  reviewCount,
  activeJobsCount,
  settingsWarn,
  username,
  searchOpen,
  openSearch,
  refreshSidebar,
  disconnectEvents,
} (+22 more)

### Community 61 - "api_login"
Cohesion: 0.19
Nodes (14): api_login(), api_setup(), api_update_credentials(), CredentialsRequest, _is_https(), _login_failures(), LoginRequest, _recent_failures() (+6 more)

### Community 62 - "scan.py"
Cohesion: 0.17
Nodes (18): cover_bytes(), cover_from_audio(), _cache_song(), EasyTags, _fallback_artist_title(), _first_tag(), _has_cover(), _parse_int_pair() (+10 more)

### Community 63 - ".mark_owned"
Cohesion: 0.18
Nodes (19): test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_is_owned_matches_diacritics_bilingual_and_stage_names(), test_is_owned_matches_mv_title_against_clean_song(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_mark_owned_updates_bookmarked_song_in_place(), test_old_database_leaves_pull_facts_null(), test_owned_by_artist_overlap() (+11 more)

### Community 64 - "PlaylistRef"
Cohesion: 0.53
Nodes (5): Solution, _mood_playlists_from_browse(), PlaylistRef, test_mood_playlists_from_browse_skips_non_playlist_sections(), _two_row()

### Community 65 - "load"
Cohesion: 0.16
Nodes (13): _library_missing(), load(), reset_cache(), test_import_error_is_not_cached(), broken(), test_library_oserror_is_not_cached(), test_missing_file_is_not_cached(), test_mp3_profile_and_missing_bitrate_or_format() (+5 more)

### Community 66 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.16
Nodes (5): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_ssrf_blocks_cloud_metadata_ips_but_allows_lan_urls(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 67 - "Viewbox"
Cohesion: 0.31
Nodes (10): OuterGrooveLoop, ScissorBladeLeft, ScissorBladeRight, SpindleCore, Viewbox, VinylGroove1, VinylGroove2, VinylGroove3 (+2 more)

### Community 68 - "syncQueryAndReload"
Cohesion: 0.17
Nodes (13): clearArtistFilter(), clearSearchFilter(), defaultSortOrder(), filterByArtist(), onArtistRowSelect(), onSortChange(), openArtistCheck(), openArtistFromList() (+5 more)

### Community 69 - "sqlite-fts5-vietnamese-diacritics-and-d-stroke.md"
Cohesion: 0.33
Nodes (5): Prevention, Problem, Related, Root Cause, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search

### Community 70 - "require_api"
Cohesion: 0.17
Nodes (8): require_api(), require_page(), _sidebar_status(), api_events(), event_stream(), api_nav_counts(), _json_safe(), _sse_snapshot()

### Community 73 - "apiPostJson"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 74 - "_song"
Cohesion: 0.19
Nodes (9): Prevention, Problem, Solution, What Didn't Work, Why This Works, `ytmusicapi` injects OMV/UGC view counts into item `artists`, _parse_duration(), _song() (+1 more)

### Community 76 - "1. Knowledge base first: graphify"
Cohesion: 0.25
Nodes (7): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 77 - "routes_settings.py"
Cohesion: 0.16
Nodes (20): Problem, atomic_write_bytes(), _blank(), _check_spotdl(), _coerce(), _load_file(), _one_of(), _render() (+12 more)

### Community 78 - "test_web_library.py"
Cohesion: 0.10
Nodes (17): Prevention / Guardrail, test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(), test_artist_check_unconfigured_ytm_when_musicbrainz_misses(), test_artist_covers_cache_resolve_fallback_and_stage_header(), test_delete_refuses_a_path_outside_the_music_folder(), test_download_queues_a_succeeded_song_whose_file_is_gone(), test_download_retries_a_failed_job_and_clears_the_lock(), test_group_albums_promotes_mistagged_single_with_more_than_six_tracks() (+9 more)

### Community 79 - "deezer.py"
Cohesion: 0.16
Nodes (17): Solution, Prevention, _deezer_artist_matches(), _looks_like_album_track(), match_deezer_track(), artist_tokens(), _artists_close(), artists_overlap() (+9 more)

### Community 80 - "get_services"
Cohesion: 0.11
Nodes (38): get_services(), api_auth_status(), api_check_cookie(), api_dashboard(), api_library(), api_library_bulk(), api_library_cover(), api_library_delete() (+30 more)

### Community 82 - "Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)"
Cohesion: 0.15
Nodes (9): services, Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works (+1 more)

### Community 83 - "MBTrack"
Cohesion: 0.10
Nodes (15): Music Catalogs, MBTrack, ReleaseGroup, FakeMusicBrainz, release_group_tracks(), search_tracks(), test_add_to_library_deduplicates_deezer_single_onto_owned_album_track(), test_radio_and_playlist_annotate_library_ownership_and_active_jobs() (+7 more)

### Community 84 - ".audio_path"
Cohesion: 0.40
Nodes (3): 4. Invariants (do not break), test_download_stores_nothing_when_no_file_appears(), test_download_stores_one_new_file()

### Community 85 - "run_tracked_subprocess"
Cohesion: 0.25
Nodes (4): run_tracked_subprocess(), _set_active_yt_proc(), terminate_active_youtube(), terminate_proc()

### Community 86 - "spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL"
Cohesion: 0.12
Nodes (11): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, Problem, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms (+3 more)

### Community 87 - "test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked"
Cohesion: 0.09
Nodes (11): test_edition_flagged_and_direct_youtube_skip_ytm_swap_and_deezer_enrichment(), test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked(), test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match(), release_group_tracks(), search_tracks(), test_submit_allow_missing_queues_bookmarked_song_but_skips_owned_with_audio(), test_youtube_embeds_cover_art_before_refresh_unless_skip_album_art(), test_youtube_fallback_embeds_plain_lyrics_before_refresh_when_no_synced() (+3 more)

### Community 88 - "main.py"
Cohesion: 0.24
Nodes (9): 4. Backend Modules Reference (`src/keo/`), Entrypoints & Core Records, Filesystem, Media Info, Recycle Bin & System, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success() (+1 more)

### Community 89 - "Architecture decisions and invariants from Kéo audit Waves 1 to 3"
Cohesion: 0.29
Nodes (7): 4. Real-Time & Playback UX (Wave 3), Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, When to Apply, Why This Matters

### Community 90 - "test_youtube_dl.py"
Cohesion: 0.24
Nodes (11): build_yt_dlp_args(), test_build_yt_dlp_args_default(), test_build_yt_dlp_args_prefers_native_m4a_and_honors_bitrate(), test_build_yt_dlp_args_supports_artist_subfolder_template(), test_build_yt_dlp_args_uses_music_youtube_with_cookies_and_honors_skip_album_art(), test_build_yt_dlp_args_uses_output_template_and_max_length(), test_build_yt_dlp_args_uses_ytsearch_for_synthetic_mb_id(), test_build_yt_dlp_args_wires_sponsorblock_restrict_proxy_ffmpeg_and_extra_args() (+3 more)

### Community 91 - "notify.py"
Cohesion: 0.36
Nodes (4): _is_blocked_ip(), _is_blocked_metadata_url(), _is_discord(), send_notification()

### Community 92 - "Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed"
Cohesion: 0.07
Nodes (24): Hyphenated Iconify collections like `material-symbols` require colon syntax in Nuxt UI, Prevention, Problem, Root Cause, Solution, 1. Mobile-Safe Navbar, Toolbar, and Floating FAB Clearance, 2. Strict 2-Font Scope (`Funnel Sans` vs `JetBrains Mono`), 3. Explicit `id` and `name` on Nuxt UI v4 Form Controls (+16 more)

### Community 93 - "Worker"
Cohesion: 0.21
Nodes (5): 6. Download Pipeline & Fallback Strategy, 2. Worker Staging, Retries & Process Lifecycle (Wave 2 — Schema v19), _is_provider_error(), Worker, test_queue_error_does_not_kill_the_worker()

### Community 95 - "history.py"
Cohesion: 0.12
Nodes (5): build, image, services, keo, DownloadConfig

### Community 96 - "test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success"
Cohesion: 0.22
Nodes (4): ok_yt(), test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success(), test_youtube_fallback_writes_bookmarked_album_tags_and_uses_printed_path(), test_ytdlp_stamps_canonical_db_tags_before_refresh()

### Community 97 - "library.py"
Cohesion: 0.10
Nodes (7): _artist_in_filename(), LoginRequired, Services, _start_thread(), find_invalid_icon_classes(), test_find_invalid_icon_classes_catches_defects(), test_ui_uses_colon_material_symbols_only()

### Community 99 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.29
Nodes (7): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 5. Data Model & SQLite Schema (`src/keo/library.py`), 8. Authentication, Onboarding & Security, 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview

### Community 101 - "Unifying Deezer search, tracklist, and ownership matching across multi-artist, diacritic, and bilingual metadata"
Cohesion: 0.40
Nodes (4): Prevention / Guardrail, Problem, Root Cause, Unifying Deezer search, tracklist, and ownership matching across multi-artist, diacritic, and bilingual metadata

### Community 102 - "yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap"
Cohesion: 0.29
Nodes (7): Prevention, Problem, Related Issues, Symptoms, What Didn't Work, Why This Works, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap

### Community 104 - ".list_tasks"
Cohesion: 0.40
Nodes (4): ScheduledTask, test_history_pull_triggers_background_pull(), test_settings_runs_history_pull_task(), test_settings_shows_scheduled_tasks_and_runs_one()

### Community 105 - "reset_password.py"
Cohesion: 0.29
Nodes (3): main(), reset_password(), test_build_app_wires_the_services()

### Community 108 - "Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)"
Cohesion: 0.50
Nodes (3): Folder Structure, Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove), Quick Integration into Kéo

### Community 109 - "._finalize_audio_file"
Cohesion: 0.14
Nodes (4): embed_cover_art(), fetch_lrclib_lrc(), fetch_lrclib_lyrics(), test_fetch_lrclib_lyrics_returns_synced_and_plain()

### Community 111 - "test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not"
Cohesion: 1.00
Nodes (3): test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not(), ok_runner(), spy_runner()

### Community 113 - "plan_organize"
Cohesion: 0.40
Nodes (3): organize_library(), plan_organize(), format_output_template()

### Community 114 - "Plan: Fix 4 Windows Path Failures in Baseline Pytest"
Cohesion: 0.50
Nodes (3): Changes, Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification

### Community 115 - "findScrollParent"
Cohesion: 0.50
Nodes (4): Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 116 - "run_health_checks"
Cohesion: 0.67
Nodes (3): _pkg_version(), run_health_checks(), api_system_status()

### Community 117 - "test_worker_run_once_downloads_missing_track_that_already_has_spotify_id"
Cohesion: 0.50
Nodes (3): test_worker_run_once_downloads_missing_track_that_already_has_spotify_id(), test_worker_run_once_on_bookmarked_track_preserves_metadata_and_sets_audio(), fake_yt()

### Community 118 - "virtualWindow"
Cohesion: 0.50
Nodes (4): albumWindow, artistWindow, rowWindow, virtualWindow()

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 880 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `.add_to_library`, `SetupPage.vue`, `.enqueue`, `app.py`, `test_jobs.py`, `recycle.py`, `HistoryItem`, `test_history.py`, `Queue API Tests & Formatting`, `test_cookies.py`, `.list_songs`, `.get_review`, `json`, `._migrate`, `.list_followed_artists`, `conftest.py`, `History Pull Progress Tracker`, `Background Scheduler Loop`, `test_web_auth_api.py`, `test_first_run_setup.py`, `scan.py`, `.mark_owned`, `1. Knowledge base first: graphify`, `test_web_library.py`, `deezer.py`, `MBTrack`, `.audio_path`, `main.py`, `Worker`, `history.py`, `test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success`, `library.py`, `.list_tasks`, `reset_password.py`, `._finalize_audio_file`, `plan_organize`?**
  _High betweenness centrality (0.119) - this node is a cross-community bridge._
- **Are the 55 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 55 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.021052631578947368 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `SetupPage.vue` to `Library Page UI`, `BrowsePage.vue`, `showError`, `apiPostJson`, `Activity Page UI`, `Review Page UI`, `1. Knowledge base first: graphify`, `App.vue`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `vue`, `GlobalSearchModal.vue`, `SongList.vue`, `test_cookies.py`?**
  _High betweenness centrality (0.115) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `.add_to_library` be split into smaller, more focused modules?**
  _Cohesion score 0.1066066066066066 - nodes in this community are weakly interconnected._