# Graph Report - music_project  (2026-12-11)

## Corpus Check
- 129 files · ~135,494 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 4, .lock 3, .ico 2)

## Summary
- 2368 nodes · 6029 edges · 113 communities (97 shown, 16 thin omitted)
- Extraction: 76% EXTRACTED · 24% INFERRED · 0% AMBIGUOUS · INFERRED: 1451 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9c5c4269`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- .set_audio_cache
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
- config.py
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
- LoginRequired
- Frontend Vite & Build Tooling
- .get_review
- library.py
- 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu
- routes_library.py
- ._migrate
- routes_api.py
- on
- sync_followed_artists
- showError
- Docker Compose Runtime Config
- conftest.py
- Activity Page UI
- History Pull Progress Tracker
- SpotdlSettings
- inside_music
- pytest
- Frontend TypeScript Config
- `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker
- .mood_playlists
- loadReview
- Background Scheduler Loop
- code/KeoLogo.vue
- routes_browse.py
- Playwright E2E Tests
- test_first_run_setup.py
- test_first_run_setup.py
- test_web_settings.py
- Library & Catalog
- normalize
- App.vue
- test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match
- scan.py
- .mark_owned
- PlaylistRef
- load
- test_trigger_media_refresh_gets_url_and_swallows_errors
- Viewbox
- refreshSidebar
- sqlite-fts5-vietnamese-diacritics-and-d-stroke.md
- get
- Python Package Manifest
- apiPostJson
- _song
- .add_to_library
- CookieGate
- routes_settings.py
- test_web_library.py
- deezer.py
- get_services
- FakeYTMusic
- Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)
- MBTrack
- .submit
- checkHistoryNow
- spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
- test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked
- main.py
- test_library.py
- test_youtube_dl.py
- notify.py
- Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed
- Worker
- test_web_search.py
- DownloadConfig
- test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success
- test_web_ui_icons.py
- test_web_browse.py
- Kéo (`music_project`) — Complete Project Overview
- test_embed_cover_art_supports_containers_and_guards_invalid_inputs
- keo
- yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap
- _Logger
- spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
- reset_password
- test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses
- KeoLogo.tsx
- Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)
- test_fetch_lrclib_lyrics_returns_synced_and_plain
- sanitize_filename
- test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not
- test_embed_lyrics_supports_containers_and_ignores_blank_or_bad

## God Nodes (most connected - your core abstractions)
1. `Library` - 164 edges
2. `get_services()` - 89 edges
3. `SpotdlSettings` - 66 edges
4. `Worker` - 65 edges
5. `apiPostJson()` - 53 edges
6. `Catalog` - 51 edges
7. `ConfigError` - 43 edges
8. `normalize()` - 38 edges
9. `run_pull()` - 35 edges
10. `Job` - 33 edges

## Surprising Connections (you probably didn't know these)
- `E. Lịch Tự Động, Tích Hợp & Bảo Mật` --references--> `Scheduler`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/history.py
- `Why This Works` --references--> `resolve_yt_dlp_output()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Solution` --references--> `build_yt_dlp_args()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Prevention` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `What Didn't Work` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (113 total, 16 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.02
Nodes (106): Solution, addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumCoverSrc(), albumDetailOpen (+98 more)

### Community 1 - ".set_audio_cache"
Cohesion: 0.15
Nodes (19): _row_to_song(), Song, test_scanned_song_cache_and_missing_cleanup(), test_set_audio_cache_preserves_release_group_album_and_track(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(), test_album_grouping_uses_album_artist_and_trims_payload_with_fts(), test_cover_etag_304_and_local_cache(), test_delete_scope_file_keeps_song_row_as_missing_for_all_kinds() (+11 more)

### Community 2 - "BrowsePage.vue"
Cohesion: 0.05
Nodes (41): @nuxt/ui, vue, vue-router, dependencies, @nuxt/ui@^4.0.0, vue@^3.5.0, vue-router@^4.5.0, meta (+33 more)

### Community 3 - "SongRow"
Cohesion: 0.22
Nodes (6): _add(), _songs(), SongRow, test_unconfigured_catalog_raises_and_hot_reloads_with_use(), search(), search()

### Community 4 - "SetupPage.vue"
Cohesion: 0.09
Nodes (21): authFile, AuthStatusResponse, checking, confirmPassword, cookieFile, createAccount(), hasPremium, headersRaw (+13 more)

### Community 5 - ".enqueue"
Cohesion: 0.15
Nodes (22): _now(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_finish_records_the_outcome(), test_housekeep_trims_old_history_and_finished_jobs(), test_requeue_running_after_a_restart(), test_retry_requeues_a_failed_job(), test_dashboard_counts_review_and_jobs() (+14 more)

### Community 6 - "FakeCatalog"
Cohesion: 0.19
Nodes (3): CatalogError, MoodRef, FakeCatalog

### Community 7 - "app.py"
Cohesion: 0.10
Nodes (12): 3. Security Controls (Wave 2 — Schema v19), create_app(), _make_icon_route(), spa_index(), _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized() (+4 more)

### Community 8 - "test_jobs.py"
Cohesion: 0.18
Nodes (17): submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned(), test_owned_song_is_not_queued(), test_started_worker_runs_the_queue(), test_submit_records_mp3_as_not_premium() (+9 more)

### Community 9 - "youtube_dl.py"
Cohesion: 0.09
Nodes (12): synthetic_mb_id(), is_synthetic_id(), _bookmark_deezer_tracks(), embed_cover_art(), embed_lyrics(), fetch_lrclib_lrc(), fetch_lrclib_lyrics(), read_audio_duration() (+4 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (42): activeJobs, allFilteredSelected, artistAutoQueue, artistInput, brokenThumbs, busy, CandidatesResponse, dismissed (+34 more)

### Community 11 - "Catalog"
Cohesion: 0.21
Nodes (12): Catalog, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_mood_playlists(), test_moods(), test_playlist() (+4 more)

### Community 12 - "config.py"
Cohesion: 0.17
Nodes (12): Top 10 God Nodes (Most Connected Abstractions), _blank(), _check_spotdl(), _coerce(), ConfigError, _is_oauth(), _load_file(), _one_of() (+4 more)

### Community 13 - "HistoryItem"
Cohesion: 0.15
Nodes (15): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), is_due(), HeardCount, HistoryItem, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_failed_history_call_changes_nothing() (+7 more)

### Community 14 - "test_history.py"
Cohesion: 0.31
Nodes (16): Prevention, plays(), pull(), test_close_match_review_downloads_and_clears_review(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match(), test_multiple_unowned_songs_are_all_added_to_review() (+8 more)

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.07
Nodes (38): accountUsername, activeSection, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea() (+30 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.05
Nodes (36): AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addAlbumToLibrary(), addedAlbum, addedTrackIds (+28 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (32): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, data, downloadSong() (+24 more)

### Community 18 - "Deezer"
Cohesion: 0.18
Nodes (9): _album_to_rg(), Deezer, _default_fetch(), test_deezer_artist_release_groups_and_tracks(), fake_fetch(), test_deezer_captures_preview_urls_on_tracks(), test_deezer_rate_limits_bursts(), test_deezer_search_and_error_wrapping() (+1 more)

### Community 19 - "download_youtube_audio"
Cohesion: 0.16
Nodes (10): Solution, Why This Works, download_youtube_audio(), DownloadResult, run_tracked_subprocess(), _set_active_yt_proc(), test_download_youtube_audio_failure(), test_download_youtube_audio_success() (+2 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.14
Nodes (28): Solution, Job, require_download(), api_review_bulk_download(), _job_lines(), api_download(), api_download_batch(), api_history_pull() (+20 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "GlobalSearchModal.vue"
Cohesion: 0.07
Nodes (31): addAlbum(), added, adding, addSong(), brokenCovers, catalogAlbums, CatalogSearchResponse, catalogSongs (+23 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.11
Nodes (14): format_job_time(), add_weak_row(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_api_downloads_batch_queues_missing_skips_owned_and_caps_size(), test_job_time_uses_the_configured_zone(), test_jobs_api_hides_pull_facts_when_they_were_not_stored(), test_jobs_api_lists_newest_first() (+6 more)

### Community 26 - "._process_youtube"
Cohesion: 0.12
Nodes (18): 2. Worker Staging, Retries & Process Lifecycle (Wave 2 — Schema v19), 4. Real-Time & Playback UX (Wave 3), Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, When to Apply, Why This Matters (+10 more)

### Community 27 - "SongList.vue"
Cohesion: 0.21
Nodes (12): added, adding, addToLibrary(), brokenCovers, download(), loading, playingKey, queued (+4 more)

### Community 28 - "test_cookies.py"
Cohesion: 0.11
Nodes (28): classify(), live_probe(), _probe_one(), ProbeResult, _youtube_dl(), Clock, cookie(), gate() (+20 more)

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.11
Nodes (21): @iconify-json/material-symbols, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-tsc, @iconify-json/material-symbols@^1.2.102, devDependencies (+13 more)

### Community 31 - ".get_review"
Cohesion: 0.13
Nodes (15): DismissedRow, ReviewRow, test_add_review_keeps_or_replaces(), test_add_review_supports_close_match_reason_and_migrates_old_table(), test_add_review_supports_pending_reason(), test_dismiss_removes_from_review_and_does_not_blacklist(), test_mark_owned_clears_the_review_row(), test_migrate_v13_to_v15_adds_dismissed_and_review_columns() (+7 more)

### Community 32 - "library.py"
Cohesion: 0.08
Nodes (10): _artist_in_filename(), hash_password(), backup_data(), check_package_updates(), last_backup_date(), Services, _start_thread(), _cached_cover() (+2 more)

### Community 33 - "3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu"
Cohesion: 0.07
Nodes (26): 1. Bản Chất & Triết Lý Sản Phẩm, 1. Vì Sao "Cây Kéo Hướng Xuống" Là Ý Tưởng Cực Kỳ Đắt Giá?, 2. Quy Tắc Hình Học Bắt Buộc (Tránh Các Cạm Bẫy Khi Vẽ Kéo Dựng Đứng), 2. Toàn Bộ Tính Năng & Luồng Sử Dụng, 3. Kiến Trúc & Hệ Thống Giao Diện Hiện Tại, 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu, 4. Bảng So Sánh Chọn Lựa, 5. Quy Chuẩn Lockup, Màu Sắc & Biến Thể Kích Thước (+18 more)

### Community 34 - "routes_library.py"
Cohesion: 0.14
Nodes (24): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), AddAlbumRequest, AddAlbumTrack, AddTrackRequest, _artist_group_key(), _collect_rows(), _group_albums(), _group_artists() (+16 more)

### Community 35 - "._migrate"
Cohesion: 0.13
Nodes (8): Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work, Why This Works

### Community 36 - "routes_api.py"
Cohesion: 0.08
Nodes (34): api_activity(), api_library_link_song(), api_library_organize_preview(), api_library_trash_restore(), api_login(), BulkLibraryRequest, BulkReviewDismissRequest, BulkReviewDownloadRequest (+26 more)

### Community 37 - "on"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - "sync_followed_artists"
Cohesion: 0.16
Nodes (12): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists() (+4 more)

### Community 39 - "showError"
Cohesion: 0.16
Nodes (25): apiPostJson(), addReleaseGroupToLibrary(), addRgTrackToLibrary(), allVisibleSelected, checkRowAlbum(), deleteSlideoverTrack(), downloadAlbumMissing(), downloadAlbumTrack() (+17 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.13
Nodes (15): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+7 more)

### Community 41 - "conftest.py"
Cohesion: 0.07
Nodes (23): Event, auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in() (+15 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.13
Nodes (16): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+8 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "SpotdlSettings"
Cohesion: 0.17
Nodes (18): apply_choice(), auth_gaps(), SpotdlSettings, _latest_pypi_version(), test_a_normal_format_works_without_a_cookie_file(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete() (+10 more)

### Community 45 - "inside_music"
Cohesion: 0.09
Nodes (30): Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Problem / Symptom, Root Cause, Solution, inside_music(), api_library_cover(), api_library_delete(), api_library_detail() (+22 more)

### Community 46 - "pytest"
Cohesion: 0.13
Nodes (25): Changes, Diagnosis (Verified on Current Tree), Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification, load_settings(), env(), test_bad_setting_is_named(), test_charts_country_validation_and_persistence() (+17 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "`yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker"
Cohesion: 0.29
Nodes (6): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker, test_pyproject_declares_yt_dlp_default_extra_for_ejs()

### Community 49 - ".mood_playlists"
Cohesion: 0.25
Nodes (3): Prevention, Problem, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves

### Community 50 - "loadReview"
Cohesion: 0.19
Nodes (16): setReviewCount(), applyReviewResponse(), followArtist(), hasPendingReviewJobs(), loadReview(), openIgnored(), pickCandidate(), restoreDismissed() (+8 more)

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.14
Nodes (8): Scheduler, HistoryPull, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull()

### Community 52 - "code/KeoLogo.vue"
Cohesion: 0.22
Nodes (8): accentFill, cssHeight, grooveWidth, markTransform, numericSize, Props, props, viewBox

### Community 53 - "routes_browse.py"
Cohesion: 0.25
Nodes (9): charts_country_label(), song_json(), api_charts(), api_mood(), api_moods(), api_playlist(), api_radio(), api_search() (+1 more)

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.17
Nodes (8): readToken(), signIn(), readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "test_first_run_setup.py"
Cohesion: 0.24
Nodes (8): Surprising Connections, _make_request(), test_first_run_setup_api_and_ytm_hot_reload(), test_library_migrates_v7_to_v8_adds_session_secret(), test_setup_remember_false_omits_max_age(), test_setup_spa_redirects(), test_v7_migrated_user_login_without_token_backfills_session_secret(), test_ytm_oauth_requires_client_credentials_and_unconfigured_search_returns_502()

### Community 56 - "test_first_run_setup.py"
Cohesion: 0.14
Nodes (14): AuthUser, _row_to_auth_user(), SetupAlreadyCompleteError, _validate_credentials(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_reset_password_cli_helper() (+6 more)

### Community 57 - "test_web_settings.py"
Cohesion: 0.09
Nodes (12): ScheduledTask, test_history_pull_triggers_background_pull(), auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_writes_the_file_and_hides_the_bytes() (+4 more)

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "normalize"
Cohesion: 0.13
Nodes (22): Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works, clean_title() (+14 more)

### Community 60 - "App.vue"
Cohesion: 0.05
Nodes (40): appearance, AppearanceMode, applyAppearance(), displayUsername, footerNavItems, isAuthScreen, navItems, {
  reviewCount,
  activeJobsCount,
  settingsWarn,
  username,
  searchOpen,
  openSearch,
  refreshSidebar,
  disconnectEvents,
} (+32 more)

### Community 61 - "test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match"
Cohesion: 0.33
Nodes (3): test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match(), release_group_tracks(), search_tracks()

### Community 62 - "scan.py"
Cohesion: 0.07
Nodes (55): Filesystem, Media Info, Recycle Bin & System, AudioView, cover_bytes(), cover_from_audio(), list_audio(), cleanup_recycle(), delete_from_recycle(), empty_recycle() (+47 more)

### Community 63 - ".mark_owned"
Cohesion: 0.12
Nodes (26): test_artists_overlap_avoids_false_positives(), test_is_owned_matches_diacritics_bilingual_and_stage_names(), test_is_owned_matches_mv_title_against_clean_song(), test_owned_by_artist_overlap(), test_owned_by_audio_path_filename_artist(), test_owned_by_job_linked_to_spotify_song(), test_owned_by_normalized_name(), test_owned_by_spotify_id_in_songs() (+18 more)

### Community 64 - "PlaylistRef"
Cohesion: 0.29
Nodes (5): Solution, _mood_playlists_from_browse(), PlaylistRef, test_mood_playlists_from_browse_skips_non_playlist_sections(), _two_row()

### Community 65 - "load"
Cohesion: 0.11
Nodes (19): _library_missing(), load(), _number(), _Overall, _parse(), reset_cache(), _text(), view_track() (+11 more)

### Community 66 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.15
Nodes (5): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_ssrf_blocks_cloud_metadata_ips_but_allows_lan_urls(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 67 - "Viewbox"
Cohesion: 0.31
Nodes (10): OuterGrooveLoop, ScissorBladeLeft, ScissorBladeRight, SpindleCore, Viewbox, VinylGroove1, VinylGroove2, VinylGroove3 (+2 more)

### Community 68 - "refreshSidebar"
Cohesion: 0.33
Nodes (7): syncSidebar(), refreshSidebar(), bulkDismiss(), bulkDownload(), clearSelection(), dismissItem(), downloadReviewItem()

### Community 69 - "sqlite-fts5-vietnamese-diacritics-and-d-stroke.md"
Cohesion: 0.33
Nodes (5): Prevention, Problem, Related, Root Cause, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search

### Community 70 - "get"
Cohesion: 0.11
Nodes (18): _pkg_version(), run_health_checks(), require_page(), _sidebar_status(), api_dashboard(), api_events(), event_stream(), api_library_trash() (+10 more)

### Community 73 - "apiPostJson"
Cohesion: 0.13
Nodes (22): 3. Project map, 10. Frontend SPA (`ui/src/`), apiDelete(), apiGet(), apiPostForm(), handleResponse(), parseErrorDetail(), confirmDeleteSong() (+14 more)

### Community 74 - "_song"
Cohesion: 0.19
Nodes (9): Prevention, Problem, Solution, What Didn't Work, Why This Works, `ytmusicapi` injects OMV/UGC view counts into item `artists`, _parse_duration(), _song() (+1 more)

### Community 75 - ".add_to_library"
Cohesion: 0.08
Nodes (24): Prevention / Guardrail, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution, test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_deduplicates_deezer_single_onto_owned_album_track(), test_add_to_library_inserts_and_deduplicates() (+16 more)

### Community 76 - "CookieGate"
Cohesion: 0.14
Nodes (13): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader) (+5 more)

### Community 77 - "routes_settings.py"
Cohesion: 0.20
Nodes (21): Configuration & Cookie Gate, Problem, atomic_write_bytes(), cookie_ready(), is_premium(), _render(), _replace_assignment(), save_charts_country() (+13 more)

### Community 78 - "test_web_library.py"
Cohesion: 0.10
Nodes (17): Prevention / Guardrail, _file(), test_add_to_library_tracks_and_albums_without_queuing_jobs(), test_artist_check_unconfigured_ytm_when_musicbrainz_misses(), test_card_and_song_show_probed_audio(), test_dashboard_links_a_failed_song(), test_group_albums_promotes_mistagged_single_with_more_than_six_tracks(), test_job_without_spotify_has_api_detail() (+9 more)

### Community 79 - "deezer.py"
Cohesion: 0.14
Nodes (21): 6. Download Pipeline & Fallback Strategy, Prevention / Guardrail, Problem, Root Cause, Solution, Unifying Deezer search, tracklist, and ownership matching across multi-artist, diacritic, and bilingual metadata, _deezer_artist_matches(), DeezerError (+13 more)

### Community 80 - "get_services"
Cohesion: 0.12
Nodes (36): get_services(), api_auth_status(), api_check_cookie(), api_check_updates(), api_library(), api_library_bulk(), api_library_organize(), api_library_redownload_missing() (+28 more)

### Community 82 - "Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)"
Cohesion: 0.15
Nodes (9): services, Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works (+1 more)

### Community 83 - "MBTrack"
Cohesion: 0.19
Nodes (13): Music Catalogs, MBTrack, ReleaseGroup, FakeMusicBrainz, release_group_tracks(), search_tracks(), test_artist_check_musicbrainz_and_release_group_tracks(), test_bookmark_track_and_album_assign_synthetic_mb_id_and_download_bookmarked_video() (+5 more)

### Community 84 - ".submit"
Cohesion: 0.16
Nodes (8): Why This Works, test_submit_allow_missing_queues_bookmarked_song_but_skips_owned_with_audio(), test_worker_run_once_downloads_missing_track_that_already_has_spotify_id(), test_worker_run_once_on_bookmarked_track_preserves_metadata_and_sets_audio(), fake_yt(), test_youtube_source_job_downloads_via_youtube_and_marks_owned(), test_download_stores_nothing_when_no_file_appears(), test_download_stores_one_new_file()

### Community 85 - "checkHistoryNow"
Cohesion: 0.67
Nodes (3): checkHistoryNow(), startPolling(), stopPolling()

### Community 86 - "spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL"
Cohesion: 0.14
Nodes (9): Prevention, Problem, Solution, Why This Works, yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`, Problem, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms (+1 more)

### Community 87 - "test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked"
Cohesion: 0.11
Nodes (7): test_edition_flagged_and_direct_youtube_skip_ytm_swap_and_deezer_enrichment(), test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked(), test_youtube_embeds_cover_art_before_refresh_unless_skip_album_art(), test_youtube_fallback_embeds_plain_lyrics_before_refresh_when_no_synced(), fake_runner(), test_youtube_fallback_writes_lrclib_lrc_when_enabled(), test_youtube_resolves_synthetic_id_via_catalog_and_falls_back_on_weak_or_error()

### Community 88 - "main.py"
Cohesion: 0.17
Nodes (9): 4. Backend Modules Reference (`src/keo/`), Entrypoints & Core Records, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success(), main() (+1 more)

### Community 89 - "test_library.py"
Cohesion: 0.20
Nodes (12): Solution, test_claim_next_takes_the_oldest_queued_job(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_migrate_v16_to_v17_deduplicates_and_restores_album(), test_migrate_v17_to_v18_backfills_file_state_indexes_and_fts_triggers(), test_migrate_v19_to_v20_rebuilds_fts_remove_diacritics_2() (+4 more)

### Community 90 - "test_youtube_dl.py"
Cohesion: 0.22
Nodes (11): build_yt_dlp_args(), test_build_yt_dlp_args_default(), test_build_yt_dlp_args_prefers_native_m4a_and_honors_bitrate(), test_build_yt_dlp_args_supports_artist_subfolder_template(), test_build_yt_dlp_args_uses_music_youtube_with_cookies_and_honors_skip_album_art(), test_build_yt_dlp_args_uses_output_template_and_max_length(), test_build_yt_dlp_args_uses_ytsearch_for_synthetic_mb_id(), test_build_yt_dlp_args_wires_sponsorblock_restrict_proxy_ffmpeg_and_extra_args() (+3 more)

### Community 91 - "notify.py"
Cohesion: 0.29
Nodes (5): _is_blocked_ip(), _is_blocked_metadata_url(), _is_discord(), send_notification(), trigger_media_refresh()

### Community 92 - "Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed"
Cohesion: 0.07
Nodes (24): Hyphenated Iconify collections like `material-symbols` require colon syntax in Nuxt UI, Prevention, Problem, Root Cause, Solution, 1. Mobile-Safe Navbar, Toolbar, and Floating FAB Clearance, 2. Strict 2-Font Scope (`Funnel Sans` vs `JetBrains Mono`), 3. Explicit `id` and `name` on Nuxt UI v4 Form Controls (+16 more)

### Community 93 - "Worker"
Cohesion: 0.27
Nodes (3): Worker, test_queue_error_does_not_kill_the_worker(), test_retry_requeues_job_and_succeeds()

### Community 96 - "test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success"
Cohesion: 0.22
Nodes (4): ok_yt(), test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success(), test_youtube_fallback_writes_bookmarked_album_tags_and_uses_printed_path(), test_ytdlp_stamps_canonical_db_tags_before_refresh()

### Community 97 - "test_web_ui_icons.py"
Cohesion: 0.47
Nodes (3): find_invalid_icon_classes(), test_find_invalid_icon_classes_catches_defects(), test_ui_uses_colon_material_symbols_only()

### Community 99 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.29
Nodes (7): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 5. Data Model & SQLite Schema (`src/keo/library.py`), 8. Authentication, Onboarding & Security, 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview

### Community 101 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 102 - "yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap"
Cohesion: 0.33
Nodes (6): Prevention, Problem, Related Issues, Symptoms, What Didn't Work, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap

### Community 104 - "spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL"
Cohesion: 0.40
Nodes (5): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works

### Community 108 - "Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)"
Cohesion: 0.50
Nodes (3): Folder Structure, Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove), Quick Integration into Kéo

### Community 111 - "test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not"
Cohesion: 1.00
Nodes (3): test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not(), ok_runner(), spy_runner()

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 873 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `.set_audio_cache`, `.enqueue`, `app.py`, `test_jobs.py`, `config.py`, `HistoryItem`, `test_history.py`, `._process_youtube`, `.get_review`, `library.py`, `._migrate`, `sync_followed_artists`, `conftest.py`, `History Pull Progress Tracker`, `Background Scheduler Loop`, `test_first_run_setup.py`, `test_first_run_setup.py`, `test_web_settings.py`, `scan.py`, `.mark_owned`, `apiPostJson`, `.add_to_library`, `CookieGate`, `test_web_library.py`, `.submit`, `main.py`, `test_library.py`, `Worker`, `DownloadConfig`, `test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success`, `reset_password`?**
  _High betweenness centrality (0.156) - this node is a cross-community bridge._
- **Are the 54 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 54 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.019797749608317903 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `showError` to `Library Page UI`, `BrowsePage.vue`, `refreshSidebar`, `SetupPage.vue`, `apiPostJson`, `Activity Page UI`, `Review Page UI`, `CookieGate`, `config.py`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `loadReview`, `checkHistoryNow`, `GlobalSearchModal.vue`, `SongList.vue`, `App.vue`?**
  _High betweenness centrality (0.124) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `.set_audio_cache` be split into smaller, more focused modules?**
  _Cohesion score 0.1476923076923077 - nodes in this community are weakly interconnected._