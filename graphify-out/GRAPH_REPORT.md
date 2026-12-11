# Graph Report - music_project  (2026-12-11)

## Corpus Check
- 126 files · ~127,448 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 4, .lock 3, .ico 2)

## Summary
- 2276 nodes · 5794 edges · 111 communities (94 shown, 17 thin omitted)
- Extraction: 75% EXTRACTED · 25% INFERRED · 0% AMBIGUOUS · INFERRED: 1423 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9e24111f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- .add_to_library
- get_services
- SongRow
- SetupPage.vue
- .mark_owned
- routes_library.py
- itemKey
- Worker
- library.py
- Review Page UI
- .claim_next
- config.py
- HistoryItem
- classify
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
- 6. Download Pipeline & Fallback Strategy
- build_app
- 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu
- syncQueryAndReload
- test_history.py
- download_youtube_audio
- on
- .add_review
- showError
- Docker Compose Runtime Config
- deps.py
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
- apiPostJson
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
- test_web_ui_api.py
- test_trigger_media_refresh_gets_url_and_swallows_errors
- Viewbox
- test_embed_cover_art_supports_containers_and_guards_invalid_inputs
- .list_followed_artists
- recycle.py
- Python Package Manifest
- TrashPage.vue
- _song
- findScrollParent
- _row_to_auth_user
- test_web_auth_api.py
- api_setup
- Kéo (`music_project`) — Complete Project Overview
- routes_api.py
- FakeYTMusic
- delete
- Architecture decisions and invariants from Kéo audit Waves 1 to 3
- yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap
- test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses
- spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
- DownloadConfig
- notify.py
- Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output
- code/KeoLogo.vue
- test_main.py
- Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed
- test_web_browse.py
- SpotdlSettings
- test_artist_check_unconfigured_ytm_when_musicbrainz_misses
- routes_settings.py
- test_web_ui_icons.py
- test_web_home.py
- keo
- test_fetch_lrclib_lyrics_returns_synced_and_plain
- open_ytmusic
- Plan: Fix 4 Windows Path Failures in Baseline Pytest
- sanitize_filename
- test_embed_lyrics_supports_containers_and_ignores_blank_or_bad
- .list_tasks
- reset_password
- KeoLogo.tsx
- Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)
- test_ssrf_blocks_cloud_metadata_ips_but_allows_lan_urls
- SourceBadge.vue

## God Nodes (most connected - your core abstractions)
1. `Library` - 165 edges
2. `get_services()` - 89 edges
3. `SpotdlSettings` - 66 edges
4. `Worker` - 65 edges
5. `Catalog` - 53 edges
6. `apiPostJson()` - 52 edges
7. `ConfigError` - 43 edges
8. `normalize()` - 37 edges
9. `run_pull()` - 36 edges
10. `CookieGate` - 35 edges

## Surprising Connections (you probably didn't know these)
- `E. Lịch Tự Động, Tích Hợp & Bảo Mật` --references--> `Scheduler`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/history.py
- `Why This Works` --references--> `download_youtube_audio()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-m4a-transcodes-opus-at-453kbps-without-format-selector.md → src/keo/youtube_dl.py
- `Why This Works` --references--> `resolve_yt_dlp_output()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Solution` --references--> `build_yt_dlp_args()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Solution` --references--> `is_synthetic_id()`  [INFERRED]
  docs/solutions/integration-issues/spotdl-needs-ytm-pipe-url-for-premium-256k.md → src/keo/match.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (111 total, 17 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.03
Nodes (65): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, allVisibleAlbums, allVisibleRows (+57 more)

### Community 1 - ".add_to_library"
Cohesion: 0.09
Nodes (30): Prevention / Guardrail, _row_to_song(), test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_inserts_and_deduplicates(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_mark_owned_updates_bookmarked_song_in_place(), test_scanned_song_cache_and_missing_cleanup(), test_set_audio_cache_preserves_release_group_album_and_track() (+22 more)

### Community 2 - "get_services"
Cohesion: 0.20
Nodes (16): get_services(), api_check_cookie(), api_library_bulk(), api_library_organize(), api_library_redownload_missing(), api_library_rescan(), api_library_upgrade_all(), api_logout() (+8 more)

### Community 3 - "SongRow"
Cohesion: 0.25
Nodes (5): _add(), _songs(), SongRow, test_unconfigured_catalog_raises_and_hot_reloads_with_use(), search()

### Community 4 - "SetupPage.vue"
Cohesion: 0.05
Nodes (39): @nuxt/ui, vue-router, dependencies, @nuxt/ui@^4.0.0, vue@^3.5.0, vue-router@^4.5.0, app, router (+31 more)

### Community 5 - ".mark_owned"
Cohesion: 0.10
Nodes (53): test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_plan_organize_prefers_embedded_tags_over_stale_db_artist(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(), test_external_api_cover_library_trash_review_and_tasks(), test_dashboard_counts_review_and_jobs(), _file() (+45 more)

### Community 6 - "routes_library.py"
Cohesion: 0.10
Nodes (35): CatalogError, DeezerError, synthetic_mb_id(), inside_music(), Job, Song, add_library_album(), add_library_track() (+27 more)

### Community 7 - "itemKey"
Cohesion: 0.22
Nodes (9): allVisibleSelected, isSelected(), itemKey(), openArtistCheck(), rowMenuItems(), selectedAlbumTracks, statusDotClass(), toggleAllVisible() (+1 more)

### Community 8 - "Worker"
Cohesion: 0.08
Nodes (38): Worker, submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned(), test_owned_song_is_not_queued(), test_retry_requeues_job_and_succeeds() (+30 more)

### Community 9 - "library.py"
Cohesion: 0.10
Nodes (24): Prevention, Problem, Related, Root Cause, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search, Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Problem, Solution (+16 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (68): apiDelete(), setReviewCount(), activeJobs, allFilteredSelected, applyReviewResponse(), artistAutoQueue, artistInput, brokenThumbs (+60 more)

### Community 11 - ".claim_next"
Cohesion: 0.17
Nodes (7): test_claim_next_takes_the_oldest_queued_job(), test_finish_records_the_outcome(), test_requeue_running_after_a_restart(), test_retry_requeues_a_failed_job(), test_collect_rows_merges_mid_download_spotify_candidate_with_bookmarked_song(), test_queued_and_running_jobs_not_counted_as_missing_and_detail_keeps_jobs(), test_retry_a_failed_job()

### Community 12 - "config.py"
Cohesion: 0.11
Nodes (27): services, Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work (+19 more)

### Community 13 - "HistoryItem"
Cohesion: 0.16
Nodes (14): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), is_due(), HeardCount, HistoryItem, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_after_an_ok_pull_today() (+6 more)

### Community 14 - "classify"
Cohesion: 0.11
Nodes (10): classify(), live_probe(), _Logger, _probe_one(), _youtube_dl(), test_a_broken_probe_is_unknown(), test_any_other_format_list_is_free(), test_format_141_or_774_is_premium() (+2 more)

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.07
Nodes (40): apiPostForm(), accountUsername, activeSection, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey() (+32 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.06
Nodes (34): vue, AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addedAlbum, addedTrackIds (+26 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (31): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, data, downloadSong() (+23 more)

### Community 18 - "Deezer"
Cohesion: 0.05
Nodes (31): Music Catalogs, Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Prevention / Guardrail, Problem / Symptom, _album_to_rg(), Deezer, _default_fetch(), MBTrack (+23 more)

### Community 19 - "test_youtube_dl.py"
Cohesion: 0.22
Nodes (11): build_yt_dlp_args(), test_build_yt_dlp_args_default(), test_build_yt_dlp_args_prefers_native_m4a_and_honors_bitrate(), test_build_yt_dlp_args_supports_artist_subfolder_template(), test_build_yt_dlp_args_uses_music_youtube_with_cookies_and_honors_skip_album_art(), test_build_yt_dlp_args_uses_output_template_and_max_length(), test_build_yt_dlp_args_uses_ytsearch_for_synthetic_mb_id(), test_build_yt_dlp_args_wires_sponsorblock_restrict_proxy_ffmpeg_and_extra_args() (+3 more)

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
Nodes (27): addAlbum(), added, adding, addSong(), brokenCovers, catalogAlbums, catalogSongs, downloading (+19 more)

### Community 24 - "Library"
Cohesion: 0.07
Nodes (4): DismissedRow, HistoryPull, Library, test_migrate_v18_to_v19_sessions_retries_and_list_audio_ignores_tmp()

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.09
Nodes (17): format_job_time(), add_weak_row(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_api_downloads_batch_queues_missing_skips_owned_and_caps_size(), test_job_time_uses_the_configured_zone(), test_jobs_api_hides_pull_facts_when_they_were_not_stored(), test_jobs_api_lists_newest_first() (+9 more)

### Community 26 - "._process_youtube"
Cohesion: 0.19
Nodes (6): 2. Worker Staging, Retries & Process Lifecycle (Wave 2 — Schema v19), Symptoms, Solution, _is_provider_error(), test_queue_error_does_not_kill_the_worker(), test_owned_by_spotify_id_in_songs()

### Community 27 - "SongList.vue"
Cohesion: 0.08
Nodes (26): CatalogSearchResponse, added, adding, addToLibrary(), brokenCovers, download(), loading, playingKey (+18 more)

### Community 28 - "test_cookies.py"
Cohesion: 0.14
Nodes (28): SpotdlSettings, _cookie_mtime(), CookieGate, ProbeResult, settings_are_premium(), Clock, cookie(), gate() (+20 more)

### Community 29 - "is_authorized"
Cohesion: 0.15
Nodes (10): 3. Security Controls (Wave 2 — Schema v19), AuthUser, create_app(), _make_icon_route(), spa_index(), _app_services(), ensure_services_auth_user(), extract_api_key() (+2 more)

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.11
Nodes (21): @iconify-json/material-symbols, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-tsc, @iconify-json/material-symbols@^1.2.102, devDependencies (+13 more)

### Community 31 - "6. Download Pipeline & Fallback Strategy"
Cohesion: 0.29
Nodes (4): 6. Download Pipeline & Fallback Strategy, embed_cover_art(), fetch_lrclib_lrc(), fetch_lrclib_lyrics()

### Community 32 - "build_app"
Cohesion: 0.33
Nodes (6): Entrypoints & Core Records, build_app(), lifespan(), _on_failure(), _on_success(), trigger_media_refresh()

### Community 33 - "3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu"
Cohesion: 0.07
Nodes (26): 1. Bản Chất & Triết Lý Sản Phẩm, 1. Vì Sao "Cây Kéo Hướng Xuống" Là Ý Tưởng Cực Kỳ Đắt Giá?, 2. Quy Tắc Hình Học Bắt Buộc (Tránh Các Cạm Bẫy Khi Vẽ Kéo Dựng Đứng), 2. Toàn Bộ Tính Năng & Luồng Sử Dụng, 3. Kiến Trúc & Hệ Thống Giao Diện Hiện Tại, 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu, 4. Bảng So Sánh Chọn Lựa, 5. Quy Chuẩn Lockup, Màu Sắc & Biến Thể Kích Thước (+18 more)

### Community 34 - "syncQueryAndReload"
Cohesion: 0.25
Nodes (8): clearArtistFilter(), clearSearchFilter(), filterByArtist(), onSortChange(), primaryArtistName(), setFilter(), setLibraryView(), syncQueryAndReload()

### Community 35 - "test_history.py"
Cohesion: 0.33
Nodes (14): plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing(), test_multiple_unowned_songs_are_all_added_to_review(), test_owned_song_is_skipped() (+6 more)

### Community 36 - "download_youtube_audio"
Cohesion: 0.19
Nodes (8): download_youtube_audio(), DownloadResult, run_tracked_subprocess(), _set_active_yt_proc(), test_download_youtube_audio_failure(), test_download_youtube_audio_success(), fake_runner(), test_download_youtube_audio_timeout()

### Community 37 - "on"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - ".add_review"
Cohesion: 0.15
Nodes (21): Prevention, sync_followed_artists(), sync_watched_playlists(), ReviewRow, test_close_match_review_downloads_and_clears_review(), test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues() (+13 more)

### Community 39 - "showError"
Cohesion: 0.23
Nodes (14): addReleaseGroupToLibrary(), addRgTrackToLibrary(), checkRowAlbum(), downloadAlbumMissing(), downloadAlbumTrack(), downloadRow(), libraryMenuItems, loadLibrary() (+6 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.13
Nodes (15): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+7 more)

### Community 41 - "deps.py"
Cohesion: 0.09
Nodes (22): Prevention, charts_country_label(), _artist_tokens(), _artists_overlap(), clean_title(), is_synthetic_id(), normalize(), annotate_songs() (+14 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.13
Nodes (16): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+8 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "SpotdlSettings"
Cohesion: 0.15
Nodes (20): Configuration & Cookie Gate, apply_choice(), auth_gaps(), cookie_ready(), _latest_pypi_version(), _check_cookie(), test_a_normal_format_works_without_a_cookie_file(), test_blank_browser_header_counts_as_missing() (+12 more)

### Community 45 - "_collect_rows"
Cohesion: 0.13
Nodes (23): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution, _collect_rows() (+15 more)

### Community 46 - "pytest"
Cohesion: 0.15
Nodes (26): Diagnosis (Verified on Current Tree), ConfigError, _is_oauth(), load_settings(), _require(), _zone(), env(), test_bad_setting_is_named() (+18 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "`yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker"
Cohesion: 0.29
Nodes (6): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker, test_pyproject_declares_yt_dlp_default_extra_for_ejs()

### Community 49 - "PlaylistRef"
Cohesion: 0.21
Nodes (8): Prevention, Problem, Solution, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves, _mood_playlists_from_browse(), PlaylistRef, test_mood_playlists_from_browse_skips_non_playlist_sections(), _two_row()

### Community 50 - "virtualWindow"
Cohesion: 0.67
Nodes (3): albumWindow, rowWindow, virtualWindow()

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.13
Nodes (9): Scheduler, WatchedPlaylist, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull() (+1 more)

### Community 52 - "apiPostJson"
Cohesion: 0.14
Nodes (20): 3. Project map, 10. Frontend SPA (`ui/src/`), Top 10 God Nodes (Most Connected Abstractions), Settings, apiGet(), apiPostJson(), handleResponse(), parseErrorDetail() (+12 more)

### Community 53 - "get"
Cohesion: 0.10
Nodes (26): edition_flags(), _pkg_version(), _sidebar_status(), api_activity(), api_auth_status(), api_dashboard(), api_events(), event_stream() (+18 more)

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.19
Nodes (6): readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "._migrate"
Cohesion: 0.13
Nodes (8): Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work, Why This Works

### Community 56 - "test_web_auth_api.py"
Cohesion: 0.17
Nodes (12): SetupAlreadyCompleteError, _validate_credentials(), _make_request(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_reset_password_cli_helper() (+4 more)

### Community 57 - "test_web_settings.py"
Cohesion: 0.12
Nodes (5): auth_file(), config_file(), page(), test_cookie_upload_writes_the_file_and_hides_the_bytes(), test_opus_is_saved_when_the_cookie_file_exists()

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "Catalog"
Cohesion: 0.14
Nodes (18): Surprising Connections, Catalog, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_mood_playlists(), test_moods() (+10 more)

### Community 60 - "App.vue"
Cohesion: 0.05
Nodes (42): appearance, AppearanceMode, applyAppearance(), displayUsername, footerNavItems, isAuthScreen, navItems, {
  reviewCount,
  activeJobsCount,
  settingsWarn,
  username,
  searchOpen,
  openSearch,
  refreshSidebar,
  disconnectEvents,
} (+34 more)

### Community 61 - "library.py"
Cohesion: 0.08
Nodes (8): _artist_in_filename(), check_package_updates(), embed_lyrics(), read_audio_duration(), resolve_yt_dlp_output(), terminate_active_youtube(), terminate_proc(), test_check_package_updates_compares_pypi_versions()

### Community 62 - "scan.py"
Cohesion: 0.06
Nodes (59): Filesystem, Media Info, Recycle Bin & System, AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall (+51 more)

### Community 63 - "test_library.py"
Cohesion: 0.13
Nodes (20): Solution, Why This Works, test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_fresh_db_sets_user_version_and_columns(), test_is_owned_matches_mv_title_against_clean_song(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_migrate_v16_to_v17_deduplicates_and_restores_album() (+12 more)

### Community 65 - "test_web_ui_api.py"
Cohesion: 0.14
Nodes (5): Event, test_record_and_list_events(), test_activity_api_lists_recorded_events(), test_api_dashboard_library_review_activity_and_settings(), test_api_library_detail_handles_spotify_and_404()

### Community 66 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.20
Nodes (4): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 67 - "Viewbox"
Cohesion: 0.31
Nodes (10): OuterGrooveLoop, ScissorBladeLeft, ScissorBladeRight, SpindleCore, Viewbox, VinylGroove1, VinylGroove2, VinylGroove3 (+2 more)

### Community 69 - ".list_followed_artists"
Cohesion: 0.50
Nodes (3): FollowedArtist, test_migrate_v15_to_v16_adds_followed_artists_auto_queue(), test_review_follow_sync_and_unfollow_artist_routes()

### Community 70 - "recycle.py"
Cohesion: 0.27
Nodes (15): cleanup_recycle(), delete_from_recycle(), empty_recycle(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem, restore_from_recycle() (+7 more)

### Community 73 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 74 - "_song"
Cohesion: 0.21
Nodes (9): Prevention, Problem, Solution, What Didn't Work, Why This Works, `ytmusicapi` injects OMV/UGC view counts into item `artists`, _parse_duration(), _song() (+1 more)

### Community 75 - "findScrollParent"
Cohesion: 0.50
Nodes (4): Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 77 - "test_web_auth_api.py"
Cohesion: 0.17
Nodes (9): hash_password(), _now(), FakeSpotdl, _make_request(), test_auth_helpers_api_key_sources_rotation_and_session_isolation(), test_create_app_reset_password_env_preserves_api_key(), test_library_auth_user_seed_verify_update_and_rotate(), test_library_migrates_v6_to_v7_with_auth_user() (+1 more)

### Community 78 - "api_setup"
Cohesion: 0.31
Nodes (9): api_setup(), api_update_credentials(), CredentialsRequest, _is_https(), _set_session_cookie(), SetupRequest, _trusted_proxies(), UpdateCredentialsRequest (+1 more)

### Community 79 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.25
Nodes (8): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 4. Backend Modules Reference (`src/keo/`), 5. Data Model & SQLite Schema (`src/keo/library.py`), 8. Authentication, Onboarding & Security, 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview

### Community 80 - "routes_api.py"
Cohesion: 0.09
Nodes (31): api_check_updates(), api_library_link_song(), api_library_trash_restore(), api_login(), api_review_bulk_dismiss(), api_review_follow_artist(), api_review_pick(), api_review_watch_playlist() (+23 more)

### Community 82 - "delete"
Cohesion: 0.22
Nodes (8): api_library_delete(), api_library_trash_delete(), api_library_trash_empty(), api_review_undismiss(), api_review_unfollow_artist(), api_review_unwatch_playlist(), _delete_trash_item(), _empty_trash()

### Community 83 - "Architecture decisions and invariants from Kéo audit Waves 1 to 3"
Cohesion: 0.22
Nodes (7): 4. Real-Time & Playback UX (Wave 3), Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, When to Apply, Why This Matters

### Community 84 - "yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap"
Cohesion: 0.25
Nodes (8): Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap

### Community 86 - "spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL"
Cohesion: 0.15
Nodes (10): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, Prevention, Problem, Solution (+2 more)

### Community 88 - "notify.py"
Cohesion: 0.36
Nodes (4): _is_blocked_ip(), _is_blocked_metadata_url(), _is_discord(), send_notification()

### Community 89 - "Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output"
Cohesion: 0.15
Nodes (11): Problem, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms, What Didn't Work, Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output, Prevention, Problem, Related Issues (+3 more)

### Community 90 - "code/KeoLogo.vue"
Cohesion: 0.22
Nodes (8): accentFill, cssHeight, grooveWidth, markTransform, numericSize, Props, props, viewBox

### Community 92 - "Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed"
Cohesion: 0.11
Nodes (16): Hyphenated Iconify collections like `material-symbols` require colon syntax in Nuxt UI, Prevention, Problem, Root Cause, Solution, Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`, Prevention, Problem (+8 more)

### Community 94 - "SpotdlSettings"
Cohesion: 0.22
Nodes (8): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 96 - "routes_settings.py"
Cohesion: 0.16
Nodes (11): is_premium(), backup_data(), last_backup_date(), run_health_checks(), _context(), _group(), _label(), _run_backup() (+3 more)

### Community 97 - "test_web_ui_icons.py"
Cohesion: 0.47
Nodes (3): find_invalid_icon_classes(), test_find_invalid_icon_classes_catches_defects(), test_ui_uses_colon_material_symbols_only()

### Community 98 - "test_web_home.py"
Cohesion: 0.43
Nodes (4): _open(), test_auth_gap_shows_the_settings_sentence(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning()

### Community 99 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 101 - "open_ytmusic"
Cohesion: 0.40
Nodes (3): open_ytmusic(), api_settings_ytm(), _parse_ytm_auth_json()

### Community 102 - "Plan: Fix 4 Windows Path Failures in Baseline Pytest"
Cohesion: 0.50
Nodes (3): Changes, Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification

### Community 105 - ".list_tasks"
Cohesion: 0.40
Nodes (4): ScheduledTask, test_history_pull_triggers_background_pull(), test_settings_runs_history_pull_task(), test_settings_shows_scheduled_tasks_and_runs_one()

### Community 108 - "Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)"
Cohesion: 0.50
Nodes (3): Folder Structure, Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove), Quick Integration into Kéo

### Community 110 - "SourceBadge.vue"
Cohesion: 0.50
Nodes (3): meta, props, sourceKind

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 835 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `.add_to_library`, `.mark_owned`, `routes_library.py`, `Worker`, `.claim_next`, `HistoryItem`, `Deezer`, `._process_youtube`, `build_app`, `.add_review`, `deps.py`, `History Pull Progress Tracker`, `Background Scheduler Loop`, `apiPostJson`, `._migrate`, `test_web_auth_api.py`, `library.py`, `scan.py`, `test_library.py`, `test_web_ui_api.py`, `.list_followed_artists`, `recycle.py`, `_row_to_auth_user`, `test_web_auth_api.py`, `DownloadConfig`, `SpotdlSettings`, `routes_settings.py`, `.list_tasks`, `reset_password`?**
  _High betweenness centrality (0.171) - this node is a cross-community bridge._
- **Are the 55 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 55 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02702702702702703 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `apiPostJson` to `Library Page UI`, `SetupPage.vue`, `showError`, `TrashPage.vue`, `Activity Page UI`, `Review Page UI`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `GlobalSearchModal.vue`, `SongList.vue`, `App.vue`, `SpotdlSettings`?**
  _High betweenness centrality (0.131) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `.add_to_library` be split into smaller, more focused modules?**
  _Cohesion score 0.0945945945945946 - nodes in this community are weakly interconnected._