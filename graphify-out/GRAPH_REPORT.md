# Graph Report - music_project  (2026-12-12)

## Corpus Check
- 131 files · ~141,924 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 4, .lock 3, .ico 2)

## Summary
- 2436 nodes · 6217 edges · 108 communities (94 shown, 14 thin omitted)
- Extraction: 76% EXTRACTED · 24% INFERRED · 0% AMBIGUOUS · INFERRED: 1504 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `402a4e1a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- .add_to_library
- vue
- scan.py
- SetupPage.vue
- test_web_library.py
- .claim_next
- run_health_checks
- Worker
- test_youtube_dl.py
- Review Page UI
- SongRow
- audio_info.py
- HistoryItem
- get_services
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- download_youtube_audio
- Catalog
- GitHub Publish Workflow
- Queue & History API Routes
- Project Docs & Feature Inventory
- GlobalSearchModal.vue
- Library
- Queue API Tests & Formatting
- .add_review
- SongList.vue
- SpotdlSettings
- Architecture decisions and invariants from Kéo audit Waves 1 to 3
- Frontend Vite & Build Tooling
- test_history.py
- recycle.py
- 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu
- CookieGate
- sync_followed_artists
- app.py
- on
- .list_songs
- showError
- Docker Compose Runtime Config
- FakeCatalog
- Activity Page UI
- History Pull Progress Tracker
- json
- routes_library.py
- pytest
- Frontend TypeScript Config
- `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker
- test_web_ui_api.py
- normalize
- Background Scheduler Loop
- Architecture decisions and invariants from Kéo audit Waves 1 to 3
- routes_browse.py
- Playwright E2E Tests
- test_web_auth_api.py
- Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode
- test_web_settings.py
- Library & Catalog
- is_close
- App.vue
- .create_initial_user
- ._migrate
- test_library.py
- loadReview
- ._process_youtube
- DeezerTrack
- Viewbox
- Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)
- _song
- BrowsePage.vue
- Python Package Manifest
- useSidebarState
- code/KeoLogo.vue
- DownloadConfig
- 1. Knowledge base first: graphify
- routes_settings.py
- FakeYTMusic
- spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
- routes_api.py
- api_setup
- test_web_browse.py
- MBTrack
- test_web_home.py
- _Logger
- Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output
- .list_tasks
- build_app
- test_embed_lyrics_supports_containers_and_ignores_blank_or_bad
- test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses
- test_download_youtube_audio_failure
- Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed
- test_artist_check_unconfigured_ytm_when_musicbrainz_misses
- re
- keo
- sqlite-fts5-vietnamese-diacritics-and-d-stroke.md
- library.py
- CatalogError
- test_first_run_setup.py
- test_embed_cover_art_supports_containers_and_guards_invalid_inputs
- ensure_services_auth_user
- open_ytmusic
- check_package_updates
- checkHistoryNow
- KeoLogo.tsx
- Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)
- test_fetch_lrclib_lyrics_returns_synced_and_plain

## God Nodes (most connected - your core abstractions)
1. `Library` - 168 edges
2. `get_services()` - 90 edges
3. `SpotdlSettings` - 65 edges
4. `Worker` - 64 edges
5. `apiPostJson()` - 53 edges
6. `Catalog` - 51 edges
7. `normalize()` - 45 edges
8. `ConfigError` - 43 edges
9. `run_pull()` - 35 edges
10. `CookieGate` - 32 edges

## Surprising Connections (you probably didn't know these)
- `E. Lịch Tự Động, Tích Hợp & Bảo Mật` --references--> `Scheduler`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/history.py
- `Why This Works` --references--> `resolve_yt_dlp_output()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Why This Works` --references--> `_artists_close()`  [INFERRED]
  docs/solutions/logic-errors/mv-title-cleaning-without-breaking-editions-or-db-keys.md → src/keo/match.py
- `1. Bản Chất & Triết Lý Sản Phẩm` --references--> `clean_title()`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/match.py
- `Prevention` --references--> `fold_diacritics()`  [INFERRED]
  docs/solutions/database-issues/sqlite-fts5-vietnamese-diacritics-and-d-stroke.md → src/keo/match.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (108 total, 14 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.02
Nodes (109): Solution, addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumCoverSrc(), albumDetailOpen (+101 more)

### Community 1 - ".add_to_library"
Cohesion: 0.05
Nodes (46): Prevention / Guardrail, Prevention / Guardrail, DeezerTrack, _row_to_song(), test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked(), release_group_tracks(), search_tracks(), test_add_to_library_deduplicates_by_release_group_even_with_drifted_album() (+38 more)

### Community 2 - "vue"
Cohesion: 0.05
Nodes (49): @nuxt/ui, vue, vue-router, dependencies, @nuxt/ui@^4.0.0, vue@^3.5.0, vue-router@^4.5.0, meta (+41 more)

### Community 3 - "scan.py"
Cohesion: 0.15
Nodes (19): Filesystem, Media Info, Recycle Bin & System, _cache_song(), EasyTags, _fallback_artist_title(), _first_tag(), _has_cover(), organize_library(), _parse_int_pair() (+11 more)

### Community 4 - "SetupPage.vue"
Cohesion: 0.08
Nodes (28): 3. Project map, 10. Frontend SPA (`ui/src/`), apiGet(), apiPostForm(), handleResponse(), parseErrorDetail(), runUnifiedSearch(), authFile (+20 more)

### Community 5 - "test_web_library.py"
Cohesion: 0.07
Nodes (65): Problem, test_artists_overlap_avoids_false_positives(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_finish_records_the_outcome(), test_housekeep_trims_old_history_and_finished_jobs(), test_is_owned_matches_diacritics_bilingual_and_stage_names(), test_is_owned_matches_mv_title_against_clean_song() (+57 more)

### Community 6 - ".claim_next"
Cohesion: 0.22
Nodes (6): test_claim_next_takes_the_oldest_queued_job(), test_requeue_running_after_a_restart(), test_retry_requeues_a_failed_job(), test_missing_audio_path_does_not_guess_by_title(), test_two_title_matches_are_not_saved(), test_retry_a_failed_job()

### Community 7 - "run_health_checks"
Cohesion: 0.16
Nodes (11): backup_data(), last_backup_date(), _pkg_version(), run_health_checks(), api_run_backup(), api_run_task(), api_system_status(), _context() (+3 more)

### Community 8 - "Worker"
Cohesion: 0.06
Nodes (43): 2. Worker Staging, Retries & Process Lifecycle (Wave 2 — Schema v19), _is_provider_error(), Worker, submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_compilation_download_enriches_via_file_album_tag_and_syncs_canonical_metadata(), test_crash_fails_the_job_instead_of_the_worker() (+35 more)

### Community 9 - "test_youtube_dl.py"
Cohesion: 0.18
Nodes (15): build_yt_dlp_args(), format_output_template(), sanitize_filename(), test_build_yt_dlp_args_default(), test_build_yt_dlp_args_prefers_native_m4a_and_honors_bitrate(), test_build_yt_dlp_args_supports_artist_subfolder_template(), test_build_yt_dlp_args_uses_music_youtube_with_cookies_and_honors_skip_album_art(), test_build_yt_dlp_args_uses_output_template_and_max_length() (+7 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (42): activeJobs, allFilteredSelected, artistAutoQueue, artistInput, brokenThumbs, busy, CandidatesResponse, dismissed (+34 more)

### Community 11 - "SongRow"
Cohesion: 0.23
Nodes (6): _add(), _songs(), SongRow, test_unconfigured_catalog_raises_and_hot_reloads_with_use(), search(), search()

### Community 12 - "audio_info.py"
Cohesion: 0.11
Nodes (23): AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall, _parse() (+15 more)

### Community 13 - "HistoryItem"
Cohesion: 0.19
Nodes (11): is_due(), HeardCount, HistoryItem, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_after_an_ok_pull_today(), test_not_due_before_the_hour(), test_not_retried_the_same_day_after_an_attempt(), test_count_recent_counts_today_yesterday_and_this_week() (+3 more)

### Community 14 - "get_services"
Cohesion: 0.15
Nodes (25): get_services(), _sidebar_status(), api_auth_status(), api_dashboard(), api_events(), event_stream(), api_library(), api_library_cover() (+17 more)

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.07
Nodes (38): accountUsername, activeSection, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea() (+30 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.05
Nodes (38): AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addAlbumToLibrary(), addedAlbum, addedTrackIds (+30 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (32): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, data, downloadSong() (+24 more)

### Community 18 - "download_youtube_audio"
Cohesion: 0.15
Nodes (12): Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap (+4 more)

### Community 19 - "Catalog"
Cohesion: 0.20
Nodes (14): Catalog, PlaylistRef, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_mood_playlists(), test_mood_playlists_from_browse_skips_non_playlist_sections() (+6 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.17
Nodes (20): Solution, require_download(), api_review_bulk_dismiss(), api_review_bulk_download(), BulkReviewDismissRequest, api_download(), api_download_batch(), api_history_pull() (+12 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "GlobalSearchModal.vue"
Cohesion: 0.06
Nodes (34): addAlbum(), added, adding, addSong(), brokenCovers, catalogAlbums, catalogArtists, CatalogSearchResponse (+26 more)

### Community 24 - "Library"
Cohesion: 0.06
Nodes (5): DismissedRow, HistoryPull, Library, _now(), test_migrate_v18_to_v19_sessions_retries_and_list_audio_ignores_tmp()

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.09
Nodes (17): format_job_time(), add_weak_row(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_api_downloads_batch_queues_missing_skips_owned_and_caps_size(), test_job_time_uses_the_configured_zone(), test_jobs_api_hides_pull_facts_when_they_were_not_stored(), test_jobs_api_lists_newest_first() (+9 more)

### Community 26 - ".add_review"
Cohesion: 0.22
Nodes (14): ReviewRow, test_close_match_review_downloads_and_clears_review(), test_failed_history_call_changes_nothing(), test_add_review_keeps_or_replaces(), test_add_review_supports_close_match_reason_and_migrates_old_table(), test_add_review_supports_pending_reason(), test_dismiss_removes_from_review_and_does_not_blacklist(), test_mark_owned_clears_the_review_row() (+6 more)

### Community 27 - "SongList.vue"
Cohesion: 0.11
Nodes (19): Detaching HTMLAudioElement handlers before teardown and avoiding retrying Playwright assertions for transient toasts, Prevention / Guardrail, Problem, Root Cause, Solution, added, adding, addToLibrary() (+11 more)

### Community 28 - "SpotdlSettings"
Cohesion: 0.11
Nodes (28): classify(), live_probe(), _probe_one(), ProbeResult, _youtube_dl(), Clock, cookie(), gate() (+20 more)

### Community 29 - "Architecture decisions and invariants from Kéo audit Waves 1 to 3"
Cohesion: 0.25
Nodes (6): 4. Real-Time & Playback UX (Wave 3), Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, Why This Matters

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.11
Nodes (21): @iconify-json/material-symbols, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-tsc, @iconify-json/material-symbols@^1.2.102, devDependencies (+13 more)

### Community 31 - "test_history.py"
Cohesion: 0.32
Nodes (14): Prevention, plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match(), test_multiple_unowned_songs_are_all_added_to_review(), test_owned_song_is_skipped() (+6 more)

### Community 32 - "recycle.py"
Cohesion: 0.19
Nodes (20): inside_music(), cleanup_recycle(), delete_from_recycle(), empty_recycle(), _ensure_ignore_markers(), list_recycle(), move_to_recycle(), recycle_root() (+12 more)

### Community 33 - "3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu"
Cohesion: 0.07
Nodes (26): 1. Bản Chất & Triết Lý Sản Phẩm, 1. Vì Sao "Cây Kéo Hướng Xuống" Là Ý Tưởng Cực Kỳ Đắt Giá?, 2. Quy Tắc Hình Học Bắt Buộc (Tránh Các Cạm Bẫy Khi Vẽ Kéo Dựng Đứng), 2. Toàn Bộ Tính Năng & Luồng Sử Dụng, 3. Kiến Trúc & Hệ Thống Giao Diện Hiện Tại, 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu, 4. Bảng So Sánh Chọn Lựa, 5. Quy Chuẩn Lockup, Màu Sắc & Biến Thể Kích Thước (+18 more)

### Community 34 - "CookieGate"
Cohesion: 0.16
Nodes (15): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Configuration & Cookie Gate, Hyperedges (Cross-Cutting Pipelines), Top 10 God Nodes (Most Connected Abstractions), cookie_ready(), is_premium(), Settings (+7 more)

### Community 35 - "sync_followed_artists"
Cohesion: 0.16
Nodes (12): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists() (+4 more)

### Community 36 - "app.py"
Cohesion: 0.09
Nodes (12): 3. Security Controls (Wave 2 — Schema v19), create_app(), _make_icon_route(), spa_index(), _app_services(), extract_api_key(), is_authorized(), session_value() (+4 more)

### Community 37 - "on"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - ".list_songs"
Cohesion: 0.20
Nodes (17): list_audio(), scan(), ScanResult, test_list_audio_finds_nested_artist_folders_and_skips_recycle(), test_organize_library_renames_audio_and_lrc_sidecar(), test_plan_and_organize_use_album_track_tags_and_db_fallbacks(), test_read_tags_and_organize_preserve_multiple_artists(), test_scan_clears_deleted_files_and_handles_corrupt_tags() (+9 more)

### Community 39 - "showError"
Cohesion: 0.17
Nodes (23): apiPostJson(), addReleaseGroupToLibrary(), addRgTrackToLibrary(), allVisibleSelected, checkRowAlbum(), deleteSlideoverTrack(), downloadAlbumMissing(), downloadAlbumTrack() (+15 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.13
Nodes (15): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+7 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.08
Nodes (24): activeJobsCount, jobsVersion, reviewCount, searchOpen, settingsWarn, SidebarDashboard, sseConnected, username (+16 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "json"
Cohesion: 0.17
Nodes (18): apply_choice(), auth_gaps(), SpotdlSettings, _latest_pypi_version(), test_a_normal_format_works_without_a_cookie_file(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete() (+10 more)

### Community 45 - "routes_library.py"
Cohesion: 0.06
Nodes (61): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Problem / Symptom, Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows (+53 more)

### Community 46 - "pytest"
Cohesion: 0.13
Nodes (25): Changes, Diagnosis (Verified on Current Tree), Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification, load_settings(), env(), test_bad_setting_is_named(), test_charts_country_validation_and_persistence() (+17 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "`yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker"
Cohesion: 0.29
Nodes (6): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker, test_pyproject_declares_yt_dlp_default_extra_for_ejs()

### Community 49 - "test_web_ui_api.py"
Cohesion: 0.14
Nodes (5): Event, test_record_and_list_events(), test_activity_api_lists_recorded_events(), test_api_dashboard_library_review_activity_and_settings(), test_api_library_detail_handles_spotify_and_404()

### Community 50 - "normalize"
Cohesion: 0.10
Nodes (28): 6. Download Pipeline & Fallback Strategy, Prevention / Guardrail, Root Cause, Solution, Unifying Deezer search, tracklist, and ownership matching across multi-artist, diacritic, and bilingual metadata, _deezer_artist_matches(), DeezerError, _looks_like_album_track() (+20 more)

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.19
Nodes (7): Scheduler, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull()

### Community 52 - "Architecture decisions and invariants from Kéo audit Waves 1 to 3"
Cohesion: 0.25
Nodes (5): Prevention, Problem, Solution, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves, _mood_playlists_from_browse()

### Community 53 - "routes_browse.py"
Cohesion: 0.27
Nodes (8): charts_country_label(), is_synthetic_id(), song_json(), api_charts(), api_mood(), api_moods(), api_playlist(), api_radio()

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.17
Nodes (8): readToken(), signIn(), readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "test_web_auth_api.py"
Cohesion: 0.16
Nodes (9): hash_password(), FakeSpotdl, test_token_free_auth_helpers_sessions_and_lockout_reset(), _make_request(), test_auth_helpers_api_key_sources_rotation_and_session_isolation(), test_create_app_reset_password_env_preserves_api_key(), test_library_auth_user_seed_verify_update_and_rotate(), test_library_migrates_v6_to_v7_with_auth_user() (+1 more)

### Community 56 - "Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode"
Cohesion: 0.33
Nodes (5): Prevention, Problem, Root Cause, Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode, Solution

### Community 57 - "test_web_settings.py"
Cohesion: 0.10
Nodes (8): auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_writes_the_file_and_hides_the_bytes(), test_current_premium_choice_without_a_cookie_file_is_shown(), test_opus_is_saved_when_the_cookie_file_exists()

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "is_close"
Cohesion: 0.13
Nodes (22): Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works, clean_title() (+14 more)

### Community 60 - "App.vue"
Cohesion: 0.09
Nodes (21): appearance, AppearanceMode, applyAppearance(), displayUsername, footerNavItems, isAuthScreen, navItems, {
  reviewCount,
  activeJobsCount,
  settingsWarn,
  username,
  searchOpen,
  openSearch,
  refreshSidebar,
  disconnectEvents,
} (+13 more)

### Community 61 - ".create_initial_user"
Cohesion: 0.18
Nodes (6): AuthUser, _row_to_auth_user(), SetupAlreadyCompleteError, _validate_credentials(), test_login_rate_limit_and_https_secure_cookie(), test_logout_revokes_session_spray_limit_query_toggle_and_origin_csrf()

### Community 62 - "._migrate"
Cohesion: 0.13
Nodes (8): Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work, Why This Works

### Community 63 - "test_library.py"
Cohesion: 0.15
Nodes (14): Solution, Why This Works, test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_migrate_v16_to_v17_deduplicates_and_restores_album(), test_migrate_v17_to_v18_backfills_file_state_indexes_and_fts_triggers(), test_migrate_v19_to_v20_rebuilds_fts_remove_diacritics_2() (+6 more)

### Community 64 - "loadReview"
Cohesion: 0.19
Nodes (17): apiDelete(), applyReviewResponse(), followArtist(), hasPendingReviewJobs(), loadReview(), openIgnored(), pickCandidate(), restoreDismissed() (+9 more)

### Community 65 - "._process_youtube"
Cohesion: 0.24
Nodes (7): When to Apply, Symptoms, Solution, embed_lyrics(), read_audio_duration(), resolve_yt_dlp_output(), write_tags()

### Community 66 - "DeezerTrack"
Cohesion: 0.19
Nodes (4): test_match_deezer_track_falls_back_to_album_artist_for_compilation(), test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match(), release_group_tracks(), search_tracks()

### Community 67 - "Viewbox"
Cohesion: 0.31
Nodes (10): OuterGrooveLoop, ScissorBladeLeft, ScissorBladeRight, SpindleCore, Viewbox, VinylGroove1, VinylGroove2, VinylGroove3 (+2 more)

### Community 68 - "Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)"
Cohesion: 0.15
Nodes (9): services, Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works (+1 more)

### Community 69 - "_song"
Cohesion: 0.19
Nodes (9): Prevention, Problem, Solution, What Didn't Work, Why This Works, `ytmusicapi` injects OMV/UGC view counts into item `artists`, _parse_duration(), _song() (+1 more)

### Community 70 - "BrowsePage.vue"
Cohesion: 0.15
Nodes (11): error, loading, Mode, mode, MoodRef, moodSections, PlaylistRef, playlists (+3 more)

### Community 73 - "useSidebarState"
Cohesion: 0.21
Nodes (12): syncSidebar(), connectEvents(), disconnectEvents(), useSidebarState(), openSearch(), refreshSidebar(), setReviewCount(), bulkDismiss() (+4 more)

### Community 74 - "code/KeoLogo.vue"
Cohesion: 0.22
Nodes (8): accentFill, cssHeight, grooveWidth, markTransform, numericSize, Props, props, viewBox

### Community 76 - "1. Knowledge base first: graphify"
Cohesion: 0.22
Nodes (8): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 77 - "routes_settings.py"
Cohesion: 0.13
Nodes (26): Problem, atomic_write_bytes(), _blank(), _check_spotdl(), _coerce(), ConfigError, _is_oauth(), _load_file() (+18 more)

### Community 79 - "spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL"
Cohesion: 0.15
Nodes (10): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, Prevention, Problem, Solution (+2 more)

### Community 80 - "routes_api.py"
Cohesion: 0.07
Nodes (42): api_activity(), api_check_cookie(), api_check_updates(), api_library_bulk(), api_library_link_song(), api_library_organize(), api_library_organize_preview(), api_library_redownload_missing() (+34 more)

### Community 81 - "api_setup"
Cohesion: 0.27
Nodes (10): api_logout(), api_setup(), api_update_credentials(), CredentialsRequest, _is_https(), _set_session_cookie(), SetupRequest, _trusted_proxies() (+2 more)

### Community 82 - "test_web_browse.py"
Cohesion: 0.20
Nodes (3): test_browse_api_needs_the_token(), test_radio_and_playlist_annotate_library_ownership_and_active_jobs(), test_radio_api_resolves_mb_synthetic_id()

### Community 83 - "MBTrack"
Cohesion: 0.07
Nodes (26): _album_to_rg(), Deezer, DeezerAlbum, DeezerArtist, _default_fetch(), auth(), catalog(), client() (+18 more)

### Community 84 - "test_web_home.py"
Cohesion: 0.43
Nodes (4): _open(), test_auth_gap_shows_the_settings_sentence(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning()

### Community 86 - "Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output"
Cohesion: 0.15
Nodes (11): Problem, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms, What Didn't Work, Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output, Prevention, Problem, Related Issues (+3 more)

### Community 87 - ".list_tasks"
Cohesion: 0.33
Nodes (5): ScheduledTask, test_history_pull_triggers_background_pull(), test_settings_runs_history_pull_task(), test_settings_runs_search_reindex_task(), test_settings_shows_scheduled_tasks_and_runs_one()

### Community 88 - "build_app"
Cohesion: 0.06
Nodes (26): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 4. Backend Modules Reference (`src/keo/`), 5. Data Model & SQLite Schema (`src/keo/library.py`), 8. Authentication, Onboarding & Security, 9. Complete HTTP / REST API Surface (`src/keo/web/`), Entrypoints & Core Records (+18 more)

### Community 91 - "test_download_youtube_audio_failure"
Cohesion: 0.33
Nodes (4): test_download_youtube_audio_failure(), test_download_youtube_audio_success(), fake_runner(), test_download_youtube_audio_timeout()

### Community 92 - "Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed"
Cohesion: 0.07
Nodes (24): Hyphenated Iconify collections like `material-symbols` require colon syntax in Nuxt UI, Prevention, Problem, Root Cause, Solution, 1. Mobile-Safe Navbar, Toolbar, and Floating FAB Clearance, 2. Strict 2-Font Scope (`Roboto Flex` vs `JetBrains Mono`) & Vietnamese Subset Requirement, 3. Explicit `id` and `name` on Nuxt UI v4 Form Controls (+16 more)

### Community 94 - "re"
Cohesion: 0.47
Nodes (3): find_invalid_icon_classes(), test_find_invalid_icon_classes_catches_defects(), test_ui_uses_colon_material_symbols_only()

### Community 95 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 96 - "sqlite-fts5-vietnamese-diacritics-and-d-stroke.md"
Cohesion: 0.33
Nodes (5): Prevention, Problem, Related, Root Cause, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search

### Community 97 - "library.py"
Cohesion: 0.07
Nodes (10): _is_blocked_ip(), _start_thread(), BatchDownloadRequest, DownloadRequest, _submit_download_item(), embed_cover_art(), fetch_lrclib_lrc(), fetch_lrclib_lyrics() (+2 more)

### Community 99 - "test_first_run_setup.py"
Cohesion: 0.20
Nodes (12): Surprising Connections, _make_request(), test_create_initial_user_and_verify(), test_first_run_setup_api_and_ytm_hot_reload(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_reset_password_cli_helper() (+4 more)

### Community 101 - "ensure_services_auth_user"
Cohesion: 0.24
Nodes (7): ensure_services_auth_user(), api_login(), api_settings(), _json_safe(), _login_failures(), _recent_failures(), _record_failure()

### Community 102 - "open_ytmusic"
Cohesion: 0.40
Nodes (3): open_ytmusic(), api_settings_ytm(), _parse_ytm_auth_json()

### Community 104 - "checkHistoryNow"
Cohesion: 0.67
Nodes (3): checkHistoryNow(), startPolling(), stopPolling()

### Community 108 - "Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)"
Cohesion: 0.50
Nodes (3): Folder Structure, Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove), Quick Integration into Kéo

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 905 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `.add_to_library`, `scan.py`, `SetupPage.vue`, `test_web_library.py`, `.claim_next`, `run_health_checks`, `Worker`, `HistoryItem`, `.add_review`, `recycle.py`, `CookieGate`, `sync_followed_artists`, `.list_songs`, `History Pull Progress Tracker`, `routes_library.py`, `test_web_ui_api.py`, `normalize`, `Background Scheduler Loop`, `test_web_auth_api.py`, `.create_initial_user`, `._migrate`, `test_library.py`, `DownloadConfig`, `1. Knowledge base first: graphify`, `MBTrack`, `.list_tasks`, `build_app`, `library.py`, `test_first_run_setup.py`?**
  _High betweenness centrality (0.118) - this node is a cross-community bridge._
- **Are the 50 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 50 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.01919232307077169 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `showError` to `Library Page UI`, `loadReview`, `CookieGate`, `vue`, `SetupPage.vue`, `checkHistoryNow`, `useSidebarState`, `Activity Page UI`, `Review Page UI`, `1. Knowledge base first: graphify`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `GlobalSearchModal.vue`, `SongList.vue`, `App.vue`?**
  _High betweenness centrality (0.098) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `.add_to_library` be split into smaller, more focused modules?**
  _Cohesion score 0.05223880597014925 - nodes in this community are weakly interconnected._