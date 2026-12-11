# Graph Report - music_project  (2026-12-11)

## Corpus Check
- 118 files · ~103,705 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: (none) 4, .lock 3, .example 1)

## Summary
- 2227 nodes · 5745 edges · 105 communities (92 shown, 13 thin omitted)
- Extraction: 75% EXTRACTED · 25% INFERRED · 0% AMBIGUOUS · INFERRED: 1426 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b165808e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- .add_to_library
- routes_api.py
- SongRow
- apiPostJson
- .mark_owned
- routes_library.py
- itemKey
- Worker
- library.py
- Review Page UI
- SpotdlSettings
- routes_settings.py
- HistoryItem
- _Logger
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- Deezer
- test_youtube_dl.py
- GitHub Publish Workflow
- Queue & History API Routes
- Project Docs & Feature Inventory
- GlobalSearchModal.vue
- Library
- Queue API Tests & Formatting
- ._process_youtube
- SongList.vue
- test_cookies.py
- is_authorized
- Frontend Vite & Build Tooling
- youtube_dl.py
- main.py
- 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu
- syncQueryAndReload
- test_history.py
- download_youtube_audio
- on
- .add_review
- showError
- Docker Compose Runtime Config
- routes_browse.py
- Activity Page UI
- History Pull Progress Tracker
- SpotdlSettings
- _collect_rows
- pytest
- Frontend TypeScript Config
- `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker
- PlaylistRef
- virtualWindow
- Background Scheduler Loop
- vue
- get
- Playwright E2E Tests
- ._migrate
- test_web_auth_api.py
- test_web_settings.py
- Library & Catalog
- Catalog
- App.vue
- library.py
- scan.py
- test_library.py
- CatalogError
- conftest.py
- test_trigger_media_refresh_gets_url_and_swallows_errors
- Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)
- test_embed_cover_art_supports_containers_and_guards_invalid_inputs
- .list_followed_artists
- recycle.py
- Python Package Manifest
- TrashPage.vue
- _song
- Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`
- _now
- test_web_auth_api.py
- song_json
- Kéo (`music_project`) — Complete Project Overview
- routes_api.py
- FakeYTMusic
- keo
- Architecture decisions and invariants from Kéo audit Waves 1 to 3
- yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap
- test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses
- spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
- _row
- Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output
- `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves
- Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded
- Hyphenated Iconify collections like `material-symbols` require colon syntax in Nuxt UI
- test_web_browse.py
- SpotdlSettings
- test_artist_check_unconfigured_ytm_when_musicbrainz_misses
- jobs.py
- test_web_ui_icons.py
- audit-waves-1-to-3-architecture-and-tradeoffs.md
- keo
- test_fetch_lrclib_lyrics_returns_synced_and_plain
- AlbumDetailSlideover.vue
- Plan: Fix 4 Windows Path Failures in Baseline Pytest
- sanitize_filename
- test_embed_lyrics_supports_containers_and_ignores_blank_or_bad

## God Nodes (most connected - your core abstractions)
1. `Library` - 165 edges
2. `get_services()` - 89 edges
3. `SpotdlSettings` - 66 edges
4. `Worker` - 65 edges
5. `Catalog` - 53 edges
6. `apiPostJson()` - 52 edges
7. `ConfigError` - 44 edges
8. `normalize()` - 37 edges
9. `run_pull()` - 36 edges
10. `CookieGate` - 35 edges

## Surprising Connections (you probably didn't know these)
- `E. Lịch Tự Động, Tích Hợp & Bảo Mật` --references--> `Scheduler`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/history.py
- `Why This Works` --references--> `resolve_yt_dlp_output()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Prevention` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `What Didn't Work` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `Solution` --references--> `build_yt_dlp_args()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (105 total, 13 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.03
Nodes (65): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, allVisibleAlbums, allVisibleRows (+57 more)

### Community 1 - ".add_to_library"
Cohesion: 0.07
Nodes (49): Prevention / Guardrail, MBTrack, _row_to_song(), Song, _song_key(), test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_inserts_and_deduplicates(), test_mark_owned_matches_by_video_id_when_artist_differs() (+41 more)

### Community 2 - "routes_api.py"
Cohesion: 0.16
Nodes (29): get_services(), api_auth_status(), api_check_cookie(), api_check_updates(), api_library_delete(), api_library_organize(), api_library_redownload_missing(), api_library_rescan() (+21 more)

### Community 3 - "SongRow"
Cohesion: 0.25
Nodes (5): _add(), _songs(), SongRow, test_unconfigured_catalog_raises_and_hot_reloads_with_use(), search()

### Community 4 - "apiPostJson"
Cohesion: 0.08
Nodes (29): 3. Project map, 10. Frontend SPA (`ui/src/`), Settings, apiGet(), apiPostForm(), handleResponse(), parseErrorDetail(), runUnifiedSearch() (+21 more)

### Community 5 - ".mark_owned"
Cohesion: 0.12
Nodes (41): test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_requeue_running_after_a_restart(), test_retry_requeues_a_failed_job(), test_plan_organize_prefers_embedded_tags_over_stale_db_artist(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags() (+33 more)

### Community 6 - "routes_library.py"
Cohesion: 0.07
Nodes (23): CatalogError, synthetic_mb_id(), inside_music(), plan_organize(), create_app(), spa_index(), LoginRequired, require_page() (+15 more)

### Community 7 - "itemKey"
Cohesion: 0.22
Nodes (10): allVisibleSelected, checkRowAlbum(), downloadRow(), isSelected(), itemKey(), rowMenuItems(), selectedAlbumTracks, statusDotClass() (+2 more)

### Community 8 - "Worker"
Cohesion: 0.08
Nodes (39): Worker, test_close_match_review_downloads_and_clears_review(), submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned(), test_owned_song_is_not_queued() (+31 more)

### Community 9 - "library.py"
Cohesion: 0.11
Nodes (28): 6. Download Pipeline & Fallback Strategy, Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works (+20 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (65): apiDelete(), activeJobs, allFilteredSelected, applyReviewResponse(), artistAutoQueue, artistInput, brokenThumbs, bulkDismiss() (+57 more)

### Community 11 - "SpotdlSettings"
Cohesion: 0.15
Nodes (14): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), Top 10 God Nodes (Most Connected Abstractions), SpotdlSettings, _cookie_mtime(), CookieGate, test_a_raised_probe_is_unknown_and_keeps_the_old_verdict() (+6 more)

### Community 12 - "routes_settings.py"
Cohesion: 0.18
Nodes (20): Configuration & Cookie Gate, Problem, atomic_write_bytes(), cookie_ready(), is_premium(), _render(), _replace_assignment(), save_charts_country() (+12 more)

### Community 13 - "HistoryItem"
Cohesion: 0.36
Nodes (6): HeardCount, HistoryItem, test_count_recent_counts_today_yesterday_and_this_week(), test_count_today_counts_only_today(), test_failed_pull_is_not_an_ok_pull(), test_run_health_checks_reports_music_tools_and_pull()

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.07
Nodes (38): accountUsername, activeSection, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea() (+30 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.06
Nodes (29): activeSource, addedAlbum, addedTrackIds, addingAlbum, addingTrackId, albumModalOpen, albums, brokenCovers (+21 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (31): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, data, downloadSong() (+23 more)

### Community 18 - "Deezer"
Cohesion: 0.06
Nodes (26): Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows (+18 more)

### Community 19 - "test_youtube_dl.py"
Cohesion: 0.22
Nodes (11): build_yt_dlp_args(), test_build_yt_dlp_args_default(), test_build_yt_dlp_args_prefers_native_m4a_and_honors_bitrate(), test_build_yt_dlp_args_supports_artist_subfolder_template(), test_build_yt_dlp_args_uses_music_youtube_with_cookies_and_honors_skip_album_art(), test_build_yt_dlp_args_uses_output_template_and_max_length(), test_build_yt_dlp_args_uses_ytsearch_for_synthetic_mb_id(), test_build_yt_dlp_args_wires_sponsorblock_restrict_proxy_ffmpeg_and_extra_args() (+3 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.16
Nodes (21): Solution, require_download(), api_review_bulk_download(), api_download(), api_download_batch(), api_history_pull(), api_history_status(), api_jobs() (+13 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "GlobalSearchModal.vue"
Cohesion: 0.07
Nodes (32): apiPostJson(), addAlbum(), added, adding, addSong(), brokenCovers, catalogAlbums, catalogSongs (+24 more)

### Community 24 - "Library"
Cohesion: 0.07
Nodes (5): DismissedRow, HistoryPull, Library, test_migrate_v13_to_v15_adds_dismissed_and_review_columns(), test_migrate_v18_to_v19_sessions_retries_and_list_audio_ignores_tmp()

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.09
Nodes (18): format_job_time(), add_weak_row(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_api_downloads_batch_queues_missing_skips_owned_and_caps_size(), test_dismiss_review_removes_item(), test_job_time_uses_the_configured_zone(), test_jobs_api_hides_pull_facts_when_they_were_not_stored() (+10 more)

### Community 26 - "._process_youtube"
Cohesion: 0.13
Nodes (9): 1. Knowledge base first: graphify, 2. Worker Staging, Retries & Process Lifecycle (Wave 2 — Schema v19), Symptoms, Solution, Why This Works, _is_provider_error(), Job, test_queue_error_does_not_kill_the_worker() (+1 more)

### Community 27 - "SongList.vue"
Cohesion: 0.08
Nodes (26): CatalogSearchResponse, added, adding, addToLibrary(), brokenCovers, download(), loading, playingKey (+18 more)

### Community 28 - "test_cookies.py"
Cohesion: 0.13
Nodes (24): classify(), live_probe(), _probe_one(), ProbeResult, _youtube_dl(), Clock, cookie(), gate() (+16 more)

### Community 29 - "is_authorized"
Cohesion: 0.29
Nodes (7): 3. Security Controls (Wave 2 — Schema v19), _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized(), session_value(), test_auth_helpers_api_key_sources_rotation_and_session_isolation()

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.09
Nodes (27): @iconify-json/material-symbols, @nuxt/ui, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-router, vue-tsc (+19 more)

### Community 31 - "youtube_dl.py"
Cohesion: 0.11
Nodes (10): is_synthetic_id(), embed_cover_art(), embed_lyrics(), fetch_lrclib_lrc(), fetch_lrclib_lyrics(), format_output_template(), read_audio_duration(), resolve_yt_dlp_output() (+2 more)

### Community 32 - "main.py"
Cohesion: 0.12
Nodes (15): 4. Backend Modules Reference (`src/keo/`), Entrypoints & Core Records, Music Catalogs, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success() (+7 more)

### Community 33 - "3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu"
Cohesion: 0.07
Nodes (26): 1. Bản Chất & Triết Lý Sản Phẩm, 1. Vì Sao "Cây Kéo Hướng Xuống" Là Ý Tưởng Cực Kỳ Đắt Giá?, 2. Quy Tắc Hình Học Bắt Buộc (Tránh Các Cạm Bẫy Khi Vẽ Kéo Dựng Đứng), 2. Toàn Bộ Tính Năng & Luồng Sử Dụng, 3. Kiến Trúc & Hệ Thống Giao Diện Hiện Tại, 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu, 4. Bảng So Sánh Chọn Lựa, 5. Quy Chuẩn Lockup, Màu Sắc & Biến Thể Kích Thước (+18 more)

### Community 34 - "syncQueryAndReload"
Cohesion: 0.22
Nodes (9): clearArtistFilter(), clearSearchFilter(), filterByArtist(), onSortChange(), openArtistCheck(), primaryArtistName(), setFilter(), setLibraryView() (+1 more)

### Community 35 - "test_history.py"
Cohesion: 0.25
Nodes (19): is_due(), plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing() (+11 more)

### Community 36 - "download_youtube_audio"
Cohesion: 0.16
Nodes (10): Solution, Why This Works, download_youtube_audio(), DownloadResult, run_tracked_subprocess(), _set_active_yt_proc(), test_download_youtube_audio_failure(), test_download_youtube_audio_success() (+2 more)

### Community 37 - "on"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - ".add_review"
Cohesion: 0.13
Nodes (18): sync_followed_artists(), sync_watched_playlists(), ReviewRow, WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists() (+10 more)

### Community 39 - "showError"
Cohesion: 0.26
Nodes (12): addReleaseGroupToLibrary(), addRgTrackToLibrary(), downloadAlbumMissing(), downloadAlbumTrack(), libraryMenuItems, loadLibrary(), queueArtistTrack(), queueRgTrack() (+4 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.22
Nodes (9): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+1 more)

### Community 41 - "routes_browse.py"
Cohesion: 0.17
Nodes (7): charts_country_label(), DeezerError, annotate_songs(), require_api(), _annotate_search_results(), api_search(), api_suggestions()

### Community 42 - "Activity Page UI"
Cohesion: 0.13
Nodes (16): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+8 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "SpotdlSettings"
Cohesion: 0.13
Nodes (17): apply_choice(), auth_gaps(), _latest_pypi_version(), test_a_normal_format_works_without_a_cookie_file(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete(), test_generate_lrc_can_be_toggled_directly() (+9 more)

### Community 45 - "_collect_rows"
Cohesion: 0.13
Nodes (21): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), Prevention, Problem, Related, Root Cause, Solution, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search, fold_diacritics() (+13 more)

### Community 46 - "pytest"
Cohesion: 0.12
Nodes (31): Diagnosis (Verified on Current Tree), _blank(), _check_spotdl(), _coerce(), ConfigError, _is_oauth(), _load_file(), load_settings() (+23 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "`yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker"
Cohesion: 0.29
Nodes (6): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker, test_pyproject_declares_yt_dlp_default_extra_for_ejs()

### Community 49 - "PlaylistRef"
Cohesion: 0.53
Nodes (5): Solution, _mood_playlists_from_browse(), PlaylistRef, test_mood_playlists_from_browse_skips_non_playlist_sections(), _two_row()

### Community 50 - "virtualWindow"
Cohesion: 0.67
Nodes (3): albumWindow, rowWindow, virtualWindow()

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.16
Nodes (7): Scheduler, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull()

### Community 52 - "vue"
Cohesion: 0.06
Nodes (31): vue, meta, props, sourceKind, app, router, AttentionItem, DashboardData (+23 more)

### Community 53 - "get"
Cohesion: 0.11
Nodes (18): _pkg_version(), run_health_checks(), _sidebar_status(), api_activity(), api_dashboard(), api_events(), event_stream(), api_library_trash() (+10 more)

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.19
Nodes (6): readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "._migrate"
Cohesion: 0.13
Nodes (8): Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work, Why This Works

### Community 56 - "test_web_auth_api.py"
Cohesion: 0.17
Nodes (13): hash_password(), SetupAlreadyCompleteError, _make_request(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_reset_password_cli_helper() (+5 more)

### Community 57 - "test_web_settings.py"
Cohesion: 0.09
Nodes (12): ScheduledTask, test_history_pull_triggers_background_pull(), auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_writes_the_file_and_hides_the_bytes() (+4 more)

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "Catalog"
Cohesion: 0.14
Nodes (18): Surprising Connections, Catalog, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_mood_playlists(), test_moods() (+10 more)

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

### Community 61 - "library.py"
Cohesion: 0.11
Nodes (3): DownloadConfig, Services, _start_thread()

### Community 62 - "scan.py"
Cohesion: 0.06
Nodes (56): AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall, _parse() (+48 more)

### Community 63 - "test_library.py"
Cohesion: 0.13
Nodes (19): Why This Works, test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome(), test_fresh_db_sets_user_version_and_columns(), test_is_owned_matches_mv_title_against_clean_song(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_migrate_v16_to_v17_deduplicates_and_restores_album() (+11 more)

### Community 65 - "conftest.py"
Cohesion: 0.08
Nodes (21): Event, auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in() (+13 more)

### Community 66 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.15
Nodes (5): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_ssrf_blocks_cloud_metadata_ips_but_allows_lan_urls(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 67 - "Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)"
Cohesion: 0.20
Nodes (8): Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, test_atomic_write_bytes_falls_back_in_place_for_single_file_bind_mounts()

### Community 69 - ".list_followed_artists"
Cohesion: 0.50
Nodes (3): FollowedArtist, test_migrate_v15_to_v16_adds_followed_artists_auto_queue(), test_review_follow_sync_and_unfollow_artist_routes()

### Community 70 - "recycle.py"
Cohesion: 0.25
Nodes (16): Filesystem, Media Info, Recycle Bin & System, cleanup_recycle(), delete_from_recycle(), empty_recycle(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem (+8 more)

### Community 73 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 74 - "_song"
Cohesion: 0.21
Nodes (9): Prevention, Problem, Solution, What Didn't Work, Why This Works, `ytmusicapi` injects OMV/UGC view counts into item `artists`, _parse_duration(), _song() (+1 more)

### Community 75 - "Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`"
Cohesion: 0.25
Nodes (7): Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`, Prevention, Problem, Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 76 - "_now"
Cohesion: 0.19
Nodes (6): AuthUser, _now(), _row_to_auth_user(), _validate_credentials(), reset_password(), test_create_app_reset_password_env_preserves_api_key()

### Community 77 - "test_web_auth_api.py"
Cohesion: 0.18
Nodes (4): FakeSpotdl, _make_request(), test_library_migrates_v6_to_v7_with_auth_user(), test_run_health_checks_api_key_length()

### Community 78 - "song_json"
Cohesion: 0.31
Nodes (7): song_json(), api_review_candidates(), api_charts(), api_mood(), api_moods(), api_playlist(), api_radio()

### Community 79 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.29
Nodes (7): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 5. Data Model & SQLite Schema (`src/keo/library.py`), 8. Authentication, Onboarding & Security, 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview

### Community 80 - "routes_api.py"
Cohesion: 0.07
Nodes (42): api_library_bulk(), api_library_link_song(), api_library_organize_preview(), api_library_trash_restore(), api_login(), api_save_integrations(), api_setup(), api_update_credentials() (+34 more)

### Community 82 - "keo"
Cohesion: 0.33
Nodes (6): image, ports, restart, user, volumes, keo

### Community 83 - "Architecture decisions and invariants from Kéo audit Waves 1 to 3"
Cohesion: 0.29
Nodes (7): 4. Real-Time & Playback UX (Wave 3), Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, When to Apply, Why This Matters

### Community 84 - "yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap"
Cohesion: 0.33
Nodes (6): Prevention, Problem, Related Issues, Symptoms, What Didn't Work, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap

### Community 86 - "spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL"
Cohesion: 0.15
Nodes (10): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, Prevention, Problem, Solution (+2 more)

### Community 88 - "_row"
Cohesion: 0.13
Nodes (17): api_library_cover(), api_library_detail(), api_library_stream(), _delete_song_item(), download_spotify(), download_video(), _indicator(), _known_file() (+9 more)

### Community 89 - "Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output"
Cohesion: 0.25
Nodes (6): Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output, Prevention, Problem, Related Issues, Symptoms, What Didn't Work

### Community 90 - "`ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves"
Cohesion: 0.33
Nodes (3): Prevention, Problem, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves

### Community 91 - "Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded"
Cohesion: 0.33
Nodes (6): Prevention, Problem, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms, What Didn't Work, test_review_bulk_download_queues_bookmarked_and_clears_owned_with_audio()

### Community 92 - "Hyphenated Iconify collections like `material-symbols` require colon syntax in Nuxt UI"
Cohesion: 0.33
Nodes (5): Hyphenated Iconify collections like `material-symbols` require colon syntax in Nuxt UI, Prevention, Problem, Root Cause, Solution

### Community 93 - "test_web_browse.py"
Cohesion: 0.17
Nodes (4): test_browse_api_needs_the_token(), test_radio_and_playlist_annotate_library_ownership_and_active_jobs(), test_radio_api_resolves_mb_synthetic_id(), test_search_annotates_library_and_owned_status()

### Community 94 - "SpotdlSettings"
Cohesion: 0.25
Nodes (7): 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 96 - "jobs.py"
Cohesion: 0.17
Nodes (6): backup_data(), check_package_updates(), last_backup_date(), _run_backup(), test_backup_data_copies_db_config_and_rotates(), test_check_package_updates_compares_pypi_versions()

### Community 97 - "test_web_ui_icons.py"
Cohesion: 0.47
Nodes (3): find_invalid_icon_classes(), test_find_invalid_icon_classes_catches_defects(), test_ui_uses_colon_material_symbols_only()

### Community 99 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 101 - "AlbumDetailSlideover.vue"
Cohesion: 0.40
Nodes (4): AlbumSlideoverTrack, coverBroken, emit, props

### Community 102 - "Plan: Fix 4 Windows Path Failures in Baseline Pytest"
Cohesion: 0.50
Nodes (3): Changes, Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 805 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `.add_to_library`, `apiPostJson`, `.mark_owned`, `routes_library.py`, `Worker`, `SpotdlSettings`, `HistoryItem`, `._process_youtube`, `is_authorized`, `main.py`, `test_history.py`, `.add_review`, `History Pull Progress Tracker`, `Background Scheduler Loop`, `._migrate`, `test_web_auth_api.py`, `test_web_settings.py`, `library.py`, `scan.py`, `test_library.py`, `conftest.py`, `.list_followed_artists`, `recycle.py`, `_now`, `test_web_auth_api.py`, `.__init__`, `test_web_browse.py`, `SpotdlSettings`, `jobs.py`?**
  _High betweenness centrality (0.157) - this node is a cross-community bridge._
- **Are the 55 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 55 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02702702702702703 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `GlobalSearchModal.vue` to `Library Page UI`, `apiPostJson`, `showError`, `itemKey`, `TrashPage.vue`, `Activity Page UI`, `SpotdlSettings`, `Review Page UI`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `vue`, `._process_youtube`, `SongList.vue`, `App.vue`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `.add_to_library` be split into smaller, more focused modules?**
  _Cohesion score 0.0701484895033282 - nodes in this community are weakly interconnected._