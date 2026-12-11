# Graph Report - music_project  (2026-12-11)

## Corpus Check
- 128 files · ~132,053 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 4, .lock 3, .ico 2)

## Summary
- 2326 nodes · 5868 edges · 108 communities (93 shown, 15 thin omitted)
- Extraction: 76% EXTRACTED · 24% INFERRED · 0% AMBIGUOUS · INFERRED: 1398 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `29ede891`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- .add_to_library
- vue
- SongRow
- SetupPage.vue
- .mark_owned
- FakeCatalog
- test_web_auth_api.py
- Worker
- audio_info.py
- Review Page UI
- Catalog
- config.py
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
- app.py
- Frontend Vite & Build Tooling
- youtube_dl.py
- system.py
- 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu
- syncQueryAndReload
- useSidebarState.ts
- synthetic_mb_id
- on
- .add_review
- showError
- Docker Compose Runtime Config
- test_web_home.py
- Activity Page UI
- History Pull Progress Tracker
- SpotdlSettings
- routes_library.py
- pytest
- Frontend TypeScript Config
- `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker
- .mood_playlists
- Request
- Background Scheduler Loop
- test_history.py
- routes_browse.py
- Playwright E2E Tests
- fakes.py
- test_web_auth_api.py
- test_web_settings.py
- Library & Catalog
- normalize
- App.vue
- library.py
- scan.py
- test_library.py
- conftest.py
- api_login
- CookieGate
- Viewbox
- test_embed_cover_art_supports_containers_and_guards_invalid_inputs
- sync_followed_artists
- recycle.py
- Python Package Manifest
- TrashPage.vue
- _song
- findScrollParent
- DownloadConfig
- is_authorized
- Top 10 God Nodes (Most Connected Abstractions)
- Kéo (`music_project`) — Complete Project Overview
- routes_api.py
- FakeYTMusic
- Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)
- Architecture decisions and invariants from Kéo audit Waves 1 to 3
- .audio_path
- OrganizePreviewPage.vue
- spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
- _library_page_data
- .create_initial_user
- test_web_search.py
- scan.py
- delete
- Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed
- require_api
- SpotdlSettings
- test_artist_check_unconfigured_ytm_when_musicbrainz_misses
- get_services
- test_web_ui_icons.py
- test_web_browse.py
- ReleaseGroup
- .record_event
- keo
- Plan: Fix 4 Windows Path Failures in Baseline Pytest
- SourceBadge.vue
- open_ytmusic
- reset_password
- KeoLogo.tsx
- Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)

## God Nodes (most connected - your core abstractions)
1. `Library` - 165 edges
2. `get_services()` - 89 edges
3. `SpotdlSettings` - 66 edges
4. `Worker` - 65 edges
5. `Catalog` - 53 edges
6. `apiPostJson()` - 53 edges
7. `ConfigError` - 43 edges
8. `normalize()` - 38 edges
9. `run_pull()` - 36 edges
10. `CookieGate` - 35 edges

## Surprising Connections (you probably didn't know these)
- `E. Lịch Tự Động, Tích Hợp & Bảo Mật` --references--> `Scheduler`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/history.py
- `Why This Works` --references--> `download_youtube_audio()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-m4a-transcodes-opus-at-453kbps-without-format-selector.md → src/keo/youtube_dl.py
- `Why This Works` --references--> `resolve_yt_dlp_output()`  [INFERRED]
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

## Communities (108 total, 15 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.02
Nodes (88): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumCoverSrc(), albumDetailOpen, albumSections (+80 more)

### Community 1 - ".add_to_library"
Cohesion: 0.07
Nodes (42): Prevention / Guardrail, Prevention / Guardrail, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution, MBTrack, _row_to_song() (+34 more)

### Community 2 - "vue"
Cohesion: 0.06
Nodes (29): accentFill, cssHeight, grooveWidth, markTransform, numericSize, Props, props, viewBox (+21 more)

### Community 3 - "SongRow"
Cohesion: 0.24
Nodes (5): _add(), _songs(), SongRow, test_unconfigured_catalog_raises_and_hot_reloads_with_use(), search()

### Community 4 - "SetupPage.vue"
Cohesion: 0.09
Nodes (27): 3. Project map, 10. Frontend SPA (`ui/src/`), apiGet(), apiPostForm(), handleResponse(), parseErrorDetail(), authFile, AuthStatusResponse (+19 more)

### Community 5 - ".mark_owned"
Cohesion: 0.10
Nodes (48): test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_retry_requeues_a_failed_job(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(), test_external_api_cover_library_trash_review_and_tasks(), test_dashboard_counts_review_and_jobs() (+40 more)

### Community 6 - "FakeCatalog"
Cohesion: 0.19
Nodes (3): CatalogError, MoodRef, FakeCatalog

### Community 7 - "test_web_auth_api.py"
Cohesion: 0.19
Nodes (7): hash_password(), _make_request(), test_auth_helpers_api_key_sources_rotation_and_session_isolation(), test_create_app_reset_password_env_preserves_api_key(), test_library_auth_user_seed_verify_update_and_rotate(), test_library_migrates_v6_to_v7_with_auth_user(), test_run_health_checks_api_key_length()

### Community 8 - "Worker"
Cohesion: 0.08
Nodes (36): Worker, submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned(), test_owned_song_is_not_queued(), test_retry_requeues_job_and_succeeds() (+28 more)

### Community 9 - "audio_info.py"
Cohesion: 0.13
Nodes (19): _library_missing(), load(), _number(), _Overall, _parse(), reset_cache(), _text(), view_track() (+11 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (66): apiDelete(), activeJobs, allFilteredSelected, applyReviewResponse(), artistAutoQueue, artistInput, brokenThumbs, bulkDismiss() (+58 more)

### Community 11 - "Catalog"
Cohesion: 0.14
Nodes (21): Surprising Connections, Catalog, PlaylistRef, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_mood_playlists() (+13 more)

### Community 12 - "config.py"
Cohesion: 0.13
Nodes (27): Configuration & Cookie Gate, Problem, atomic_write_bytes(), _blank(), _check_spotdl(), _coerce(), cookie_ready(), is_premium() (+19 more)

### Community 13 - "HistoryItem"
Cohesion: 0.18
Nodes (5): HeardCount, HistoryItem, test_count_recent_counts_today_yesterday_and_this_week(), test_count_today_counts_only_today(), test_failed_pull_is_not_an_ok_pull()

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.07
Nodes (38): accountUsername, activeSection, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea() (+30 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.06
Nodes (33): AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addedAlbum, addedTrackIds, addingAlbum (+25 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (32): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, data, downloadSong() (+24 more)

### Community 18 - "Deezer"
Cohesion: 0.18
Nodes (9): _album_to_rg(), Deezer, _default_fetch(), test_deezer_artist_release_groups_and_tracks(), fake_fetch(), test_deezer_captures_preview_urls_on_tracks(), test_deezer_rate_limits_bursts(), test_deezer_search_and_error_wrapping() (+1 more)

### Community 19 - "test_youtube_dl.py"
Cohesion: 0.07
Nodes (25): Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap (+17 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.19
Nodes (21): Solution, require_download(), api_review_bulk_download(), api_download(), api_download_batch(), api_history_pull(), api_history_status(), api_jobs() (+13 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "GlobalSearchModal.vue"
Cohesion: 0.07
Nodes (30): added, adding, addSong(), brokenCovers, catalogAlbums, CatalogSearchResponse, catalogSongs, downloading (+22 more)

### Community 24 - "Library"
Cohesion: 0.07
Nodes (6): DismissedRow, HistoryPull, Library, _now(), test_migrate_v18_to_v19_sessions_retries_and_list_audio_ignores_tmp(), test_old_jobs_table_can_queue_a_library_download()

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.09
Nodes (17): format_job_time(), add_weak_row(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_api_downloads_batch_queues_missing_skips_owned_and_caps_size(), test_job_time_uses_the_configured_zone(), test_jobs_api_hides_pull_facts_when_they_were_not_stored(), test_jobs_api_lists_newest_first() (+9 more)

### Community 26 - "._process_youtube"
Cohesion: 0.19
Nodes (7): 2. Worker Staging, Retries & Process Lifecycle (Wave 2 — Schema v19), Symptoms, Solution, Why This Works, _is_provider_error(), test_queue_error_does_not_kill_the_worker(), test_owned_by_spotify_id_in_songs()

### Community 27 - "SongList.vue"
Cohesion: 0.21
Nodes (12): added, adding, addToLibrary(), brokenCovers, download(), loading, playingKey, queued (+4 more)

### Community 28 - "test_cookies.py"
Cohesion: 0.10
Nodes (36): SpotdlSettings, classify(), _cookie_mtime(), CookieGate, live_probe(), _probe_one(), ProbeResult, _youtube_dl() (+28 more)

### Community 29 - "app.py"
Cohesion: 0.12
Nodes (5): create_app(), _make_icon_route(), spa_index(), LoginRequired, Services

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.09
Nodes (27): @iconify-json/material-symbols, @nuxt/ui, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-router, vue-tsc (+19 more)

### Community 31 - "youtube_dl.py"
Cohesion: 0.08
Nodes (17): download_youtube_audio(), DownloadResult, embed_cover_art(), embed_lyrics(), fetch_lrclib_lrc(), fetch_lrclib_lyrics(), format_output_template(), read_audio_duration() (+9 more)

### Community 32 - "system.py"
Cohesion: 0.17
Nodes (7): backup_data(), check_package_updates(), last_backup_date(), _latest_pypi_version(), _run_backup(), test_backup_data_copies_db_config_and_rotates(), test_check_package_updates_compares_pypi_versions()

### Community 33 - "3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu"
Cohesion: 0.07
Nodes (26): 1. Bản Chất & Triết Lý Sản Phẩm, 1. Vì Sao "Cây Kéo Hướng Xuống" Là Ý Tưởng Cực Kỳ Đắt Giá?, 2. Quy Tắc Hình Học Bắt Buộc (Tránh Các Cạm Bẫy Khi Vẽ Kéo Dựng Đứng), 2. Toàn Bộ Tính Năng & Luồng Sử Dụng, 3. Kiến Trúc & Hệ Thống Giao Diện Hiện Tại, 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu, 4. Bảng So Sánh Chọn Lựa, 5. Quy Chuẩn Lockup, Màu Sắc & Biến Thể Kích Thước (+18 more)

### Community 34 - "syncQueryAndReload"
Cohesion: 0.17
Nodes (13): clearArtistFilter(), clearSearchFilter(), defaultSortOrder(), filterByArtist(), onArtistRowSelect(), onSortChange(), openArtistCheck(), openArtistFromList() (+5 more)

### Community 35 - "useSidebarState.ts"
Cohesion: 0.10
Nodes (22): activeJobsCount, connectEvents(), disconnectEvents(), jobsVersion, reviewCount, searchOpen, settingsWarn, SidebarDashboard (+14 more)

### Community 36 - "synthetic_mb_id"
Cohesion: 0.17
Nodes (13): Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Problem / Symptom, Root Cause, Solution, synthetic_mb_id(), add_library_album(), add_library_track(), AddAlbumRequest (+5 more)

### Community 37 - "on"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - ".add_review"
Cohesion: 0.21
Nodes (14): Prevention, ReviewRow, test_close_match_review_downloads_and_clears_review(), test_add_review_keeps_or_replaces(), test_add_review_supports_close_match_reason_and_migrates_old_table(), test_add_review_supports_pending_reason(), test_dismiss_removes_from_review_and_does_not_blacklist(), test_mark_owned_clears_the_review_row() (+6 more)

### Community 39 - "showError"
Cohesion: 0.12
Nodes (30): apiPostJson(), addAlbum(), addReleaseGroupToLibrary(), addRgTrackToLibrary(), allVisibleSelected, checkRowAlbum(), deleteSlideoverTrack(), downloadAlbumMissing() (+22 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.13
Nodes (15): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+7 more)

### Community 41 - "test_web_home.py"
Cohesion: 0.16
Nodes (5): _open(), test_auth_gap_shows_the_settings_sentence(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning(), test_api_library_detail_handles_spotify_and_404()

### Community 42 - "Activity Page UI"
Cohesion: 0.13
Nodes (16): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+8 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "SpotdlSettings"
Cohesion: 0.14
Nodes (16): apply_choice(), auth_gaps(), test_a_normal_format_works_without_a_cookie_file(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete(), test_generate_lrc_can_be_toggled_directly(), test_m4a_and_disable_need_a_cookie_file_that_exists() (+8 more)

### Community 45 - "routes_library.py"
Cohesion: 0.19
Nodes (21): inside_music(), Job, _bulk_library_items(), _cached_cover(), _collect_rows(), _delete_song_item(), _groups(), _indicator() (+13 more)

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
Cohesion: 0.20
Nodes (5): Prevention, Problem, Solution, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves, _mood_playlists_from_browse()

### Community 50 - "Request"
Cohesion: 0.23
Nodes (9): _catalog_http_error(), check_artist_releases(), check_song_album(), download_spotify(), download_video(), _matching_jobs(), release_group_tracks_route(), song_cover() (+1 more)

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.18
Nodes (7): Scheduler, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull()

### Community 52 - "test_history.py"
Cohesion: 0.23
Nodes (19): is_due(), plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing() (+11 more)

### Community 53 - "routes_browse.py"
Cohesion: 0.15
Nodes (13): charts_country_label(), DeezerError, is_synthetic_id(), annotate_songs(), song_json(), api_charts(), api_mood(), api_moods() (+5 more)

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.17
Nodes (8): readToken(), signIn(), readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 56 - "test_web_auth_api.py"
Cohesion: 0.30
Nodes (8): _make_request(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_reset_password_cli_helper(), test_token_free_auth_helpers_sessions_and_lockout_reset(), test_v7_migrated_user_login_without_token_backfills_session_secret()

### Community 57 - "test_web_settings.py"
Cohesion: 0.10
Nodes (10): ScheduledTask, test_history_pull_triggers_background_pull(), auth_file(), config_file(), page(), test_cookie_upload_writes_the_file_and_hides_the_bytes(), test_opus_is_saved_when_the_cookie_file_exists(), test_settings_runs_history_pull_task() (+2 more)

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "normalize"
Cohesion: 0.14
Nodes (24): Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works, _artist_tokens() (+16 more)

### Community 60 - "App.vue"
Cohesion: 0.09
Nodes (22): appearance, AppearanceMode, applyAppearance(), displayUsername, footerNavItems, isAuthScreen, navItems, {
  reviewCount,
  activeJobsCount,
  settingsWarn,
  username,
  searchOpen,
  openSearch,
  refreshSidebar,
  disconnectEvents,
} (+14 more)

### Community 62 - "scan.py"
Cohesion: 0.05
Nodes (47): Filesystem, Media Info, Recycle Bin & System, Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work (+39 more)

### Community 63 - "test_library.py"
Cohesion: 0.11
Nodes (22): Solution, Why This Works, _artist_in_filename(), test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome(), test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table() (+14 more)

### Community 64 - "conftest.py"
Cohesion: 0.20
Nodes (12): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+4 more)

### Community 65 - "api_login"
Cohesion: 0.23
Nodes (12): api_login(), api_setup(), api_update_credentials(), CredentialsRequest, _login_failures(), LoginRequest, _recent_failures(), _record_failure() (+4 more)

### Community 66 - "CookieGate"
Cohesion: 0.08
Nodes (17): Entrypoints & Core Records, build_app(), lifespan(), _on_failure(), _on_success(), _is_blocked_ip(), _is_blocked_metadata_url(), _is_discord() (+9 more)

### Community 67 - "Viewbox"
Cohesion: 0.31
Nodes (10): OuterGrooveLoop, ScissorBladeLeft, ScissorBladeRight, SpindleCore, Viewbox, VinylGroove1, VinylGroove2, VinylGroove3 (+2 more)

### Community 69 - "sync_followed_artists"
Cohesion: 0.16
Nodes (12): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists() (+4 more)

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

### Community 77 - "is_authorized"
Cohesion: 0.20
Nodes (8): 3. Security Controls (Wave 2 — Schema v19), AuthUser, _row_to_auth_user(), _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized(), session_value()

### Community 78 - "Top 10 God Nodes (Most Connected Abstractions)"
Cohesion: 0.40
Nodes (5): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), Top 10 God Nodes (Most Connected Abstractions), Settings

### Community 79 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.17
Nodes (11): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 4. Backend Modules Reference (`src/keo/`), 5. Data Model & SQLite Schema (`src/keo/library.py`), 6. Download Pipeline & Fallback Strategy, 8. Authentication, Onboarding & Security, 9. Complete HTTP / REST API Surface (`src/keo/web/`) (+3 more)

### Community 80 - "routes_api.py"
Cohesion: 0.08
Nodes (34): _pkg_version(), run_health_checks(), api_check_updates(), api_library_link_song(), api_library_organize(), api_library_organize_preview(), api_library_trash_restore(), api_review_bulk_dismiss() (+26 more)

### Community 82 - "Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)"
Cohesion: 0.15
Nodes (9): services, Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works (+1 more)

### Community 83 - "Architecture decisions and invariants from Kéo audit Waves 1 to 3"
Cohesion: 0.29
Nodes (7): 4. Real-Time & Playback UX (Wave 3), Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, When to Apply, Why This Matters

### Community 84 - ".audio_path"
Cohesion: 0.40
Nodes (3): 4. Invariants (do not break), test_download_stores_nothing_when_no_file_appears(), test_download_stores_one_new_file()

### Community 85 - "OrganizePreviewPage.vue"
Cohesion: 0.15
Nodes (11): applying, applyRenames(), columns, error, loading, moves, OrganizeMove, OrganizePreviewResponse (+3 more)

### Community 86 - "spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL"
Cohesion: 0.08
Nodes (20): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, Prevention, Problem, Solution (+12 more)

### Community 87 - "_library_page_data"
Cohesion: 0.13
Nodes (19): Prevention, Problem, Related, Root Cause, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search, fold_diacritics(), _dashboard_stats(), _artist_group_key() (+11 more)

### Community 88 - ".create_initial_user"
Cohesion: 0.25
Nodes (4): SetupAlreadyCompleteError, _validate_credentials(), test_login_rate_limit_and_https_secure_cookie(), test_logout_revokes_session_spray_limit_query_toggle_and_origin_csrf()

### Community 90 - "scan.py"
Cohesion: 0.31
Nodes (6): cover_bytes(), cover_from_audio(), _has_cover(), _read_raw_meta(), read_spotify_id_tag(), _spotify_id_from_audio()

### Community 91 - "delete"
Cohesion: 0.22
Nodes (8): api_library_delete(), api_library_trash_delete(), api_library_trash_empty(), api_review_undismiss(), api_review_unfollow_artist(), api_review_unwatch_playlist(), _delete_trash_item(), _empty_trash()

### Community 92 - "Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed"
Cohesion: 0.07
Nodes (24): Hyphenated Iconify collections like `material-symbols` require colon syntax in Nuxt UI, Prevention, Problem, Root Cause, Solution, 1. Mobile-Safe Navbar, Toolbar, and Floating FAB Clearance, 2. Strict 2-Font Scope (`Funnel Sans` vs `JetBrains Mono`), 3. Explicit `id` and `name` on Nuxt UI v4 Form Controls (+16 more)

### Community 93 - "require_api"
Cohesion: 0.18
Nodes (8): require_api(), require_page(), _sidebar_status(), api_events(), event_stream(), api_nav_counts(), _json_safe(), _sse_snapshot()

### Community 94 - "SpotdlSettings"
Cohesion: 0.25
Nodes (7): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 96 - "get_services"
Cohesion: 0.14
Nodes (31): get_services(), api_activity(), api_auth_status(), api_check_cookie(), api_dashboard(), api_library(), api_library_bulk(), api_library_cover() (+23 more)

### Community 97 - "test_web_ui_icons.py"
Cohesion: 0.25
Nodes (7): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), _is_upgradable(), _quality_tier(), _target_kbps(), find_invalid_icon_classes(), test_find_invalid_icon_classes_catches_defects(), test_ui_uses_colon_material_symbols_only()

### Community 100 - ".record_event"
Cohesion: 0.33
Nodes (4): Event, test_record_and_list_events(), test_activity_api_lists_recorded_events(), test_api_dashboard_library_review_activity_and_settings()

### Community 101 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 102 - "Plan: Fix 4 Windows Path Failures in Baseline Pytest"
Cohesion: 0.50
Nodes (3): Changes, Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification

### Community 103 - "SourceBadge.vue"
Cohesion: 0.50
Nodes (3): meta, props, sourceKind

### Community 108 - "Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)"
Cohesion: 0.50
Nodes (3): Folder Structure, Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove), Quick Integration into Kéo

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 860 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `.add_to_library`, `SetupPage.vue`, `.mark_owned`, `test_web_auth_api.py`, `Worker`, `HistoryItem`, `._process_youtube`, `app.py`, `system.py`, `.add_review`, `History Pull Progress Tracker`, `Background Scheduler Loop`, `test_history.py`, `fakes.py`, `test_web_auth_api.py`, `test_web_settings.py`, `normalize`, `library.py`, `scan.py`, `test_library.py`, `conftest.py`, `CookieGate`, `sync_followed_artists`, `recycle.py`, `DownloadConfig`, `is_authorized`, `Top 10 God Nodes (Most Connected Abstractions)`, `.audio_path`, `.create_initial_user`, `scan.py`, `SpotdlSettings`, `.record_event`, `reset_password`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Are the 55 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 55 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.020792079207920793 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `showError` to `Library Page UI`, `vue`, `SetupPage.vue`, `TrashPage.vue`, `Activity Page UI`, `Review Page UI`, `Top 10 God Nodes (Most Connected Abstractions)`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `OrganizePreviewPage.vue`, `GlobalSearchModal.vue`, `SongList.vue`, `App.vue`, `SpotdlSettings`?**
  _High betweenness centrality (0.106) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `.add_to_library` be split into smaller, more focused modules?**
  _Cohesion score 0.07184325108853411 - nodes in this community are weakly interconnected._