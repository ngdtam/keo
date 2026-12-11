# Graph Report - music_project  (2026-12-10)

## Corpus Check
- 117 files · ~107,834 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 4, .lock 3, .example 1)

## Summary
- 2218 nodes · 5974 edges · 103 communities (89 shown, 14 thin omitted)
- Extraction: 74% EXTRACTED · 26% INFERRED · 0% AMBIGUOUS · INFERRED: 1575 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e4c4ee95`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- scan.py
- routes_api.py
- SongRow
- .add_to_library
- Library Queue & Ownership
- Job
- CookieGate
- Download Worker & Backoff
- parse_save_output
- Review Page UI
- Spotdl
- routes_settings.py
- get_services
- main.py
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- Deezer
- test_youtube_dl.py
- GitHub Publish Workflow
- Queue & History API Routes
- Project Docs & Feature Inventory
- library.py
- Library
- Queue API Tests & Formatting
- Worker
- SongList.vue
- test_cookies.py
- is_authorized
- Frontend Vite & Build Tooling
- test_history.py
- Setup Wizard UI
- routes_browse.py
- CatalogError
- test_library.py
- **2\. Đánh giá lại các nút thắt kỹ thuật & kiến trúc**
- GitHub CI Workflow
- .get_review
- showError
- Docker Compose Runtime Config
- AuthUser
- Activity Page UI
- History Pull Progress Tracker
- HistoryItem
- config.py
- pytest
- Frontend TypeScript Config
- SpotdlSettings
- sync_album_from_deezer
- test_web_auth_api.py
- Background Scheduler Loop
- vue
- 3.6. Web API & Authentication (`src/keo/web/app.py`, `auth.py`, `deps.py`, `routes_*.py`)
- Playwright E2E Tests
- json
- routes_library.py
- test_web_settings.py
- Library & Catalog
- Catalog
- reset_password
- api_login
- load
- test_web_auth_api.py
- check_package_updates
- conftest.py
- App.vue
- test_trigger_media_refresh_gets_url_and_swallows_errors
- OrganizePreviewPage.vue
- 4.2. Điểm nghẽn hiệu năng khi Scale (Performance & Scalability Bottlenecks)
- .list_songs
- Python Package Manifest
- apiPostJson
- .history
- Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`
- MBTrack
- run_tracked_subprocess
- keo
- normalize
- itemKey
- _collect_rows
- FakeYTMusic
- test_web_search.py
- _library_page_data
- archive.py
- PlaylistRef
- delete
- _Logger
- Architecture decisions and invariants from Kéo audit Waves 1 to 3
- `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves
- syncQueryAndReload
- Kéo (`music_project`) — Complete Project Overview
- test_web_browse.py
- _album_to_rg
- backup_data
- test_artist_check_unconfigured_ytm_when_musicbrainz_misses
- SourceBadge.vue
- normalize
- virtualWindow
- sync_watched_playlists
- _json_safe

## God Nodes (most connected - your core abstractions)
1. `Library` - 166 edges
2. `SpotdlSettings` - 91 edges
3. `get_services()` - 89 edges
4. `Worker` - 58 edges
5. `ConfigError` - 50 edges
6. `Catalog` - 48 edges
7. `apiPostJson()` - 48 edges
8. `normalize()` - 39 edges
9. `run_pull()` - 37 edges
10. `CookieGate` - 36 edges

## Surprising Connections (you probably didn't know these)
- `5.1. Kiến trúc dữ liệu, Lưu trữ & Đồng bộ thư viện` --references--> `normalize()`  [INFERRED]
  DEEP_AUDIT_BENCHMARK.md → src/keo/match.py
- `What Didn't Work` --references--> `normalize()`  [INFERRED]
  docs/solutions/logic-errors/mv-title-cleaning-without-breaking-editions-or-db-keys.md → src/keo/match.py
- `5.3. Bảo mật & Vận hành Self-Hosted` --references--> `_is_https()`  [INFERRED]
  DEEP_AUDIT_BENCHMARK.md → src/keo/web/routes_api.py
- `5.2. Pipeline Tải xuống & Độ tin cậy (Download Reliability)` --references--> `CookieGate`  [INFERRED]
  DEEP_AUDIT_BENCHMARK.md → src/keo/cookies.py
- `Why This Works` --references--> `resolve_yt_dlp_output()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (103 total, 14 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.03
Nodes (65): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, allVisibleAlbums, allVisibleRows (+57 more)

### Community 1 - "scan.py"
Cohesion: 0.13
Nodes (18): _cache_song(), EasyTags, _fallback_artist_title(), _first_tag(), _has_cover(), _parse_int_pair(), plan_organize(), read_album_tag() (+10 more)

### Community 2 - "routes_api.py"
Cohesion: 0.07
Nodes (36): 4.1. Rủi ro bảo mật (Security Audit), edition_flags(), _pkg_version(), api_check_cookie(), api_check_updates(), api_library_link_song(), api_library_organize(), api_library_trash_restore() (+28 more)

### Community 3 - "SongRow"
Cohesion: 0.24
Nodes (4): _add(), _songs(), SongRow, test_unconfigured_catalog_raises_and_hot_reloads_with_use()

### Community 4 - ".add_to_library"
Cohesion: 0.10
Nodes (26): Prevention / Guardrail, Prevention / Guardrail, _row_to_song(), test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_inserts_and_deduplicates(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_mark_owned_updates_bookmarked_song_in_place(), test_scanned_song_cache_and_missing_cleanup() (+18 more)

### Community 5 - "Library Queue & Ownership"
Cohesion: 0.11
Nodes (50): test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_retry_requeues_a_failed_job(), test_plan_organize_prefers_embedded_tags_over_stale_db_artist(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(), test_external_api_cover_library_trash_review_and_tasks() (+42 more)

### Community 6 - "Job"
Cohesion: 0.23
Nodes (15): inside_music(), Job, Song, _bulk_library_items(), _delete_song_item(), _indicator(), _job_lines(), _known_file() (+7 more)

### Community 7 - "CookieGate"
Cohesion: 0.11
Nodes (22): 2. Ponytail mode (always on, level: full), 3. Project map, 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader) (+14 more)

### Community 8 - "Download Worker & Backoff"
Cohesion: 0.09
Nodes (46): 6. Download Pipeline & Fallback Strategy, Why This Works, Prevention, Worker, DownloadResult, candidate(), submit(), test_a_premium_job_fails_before_lookup_when_the_cookie_is_missing() (+38 more)

### Community 9 - "parse_save_output"
Cohesion: 0.29
Nodes (5): Candidate, _candidate(), parse_save_output(), test_parse_save_output_reads_the_first_song_after_log_lines(), test_parse_save_output_without_a_song()

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (66): syncSidebar(), refreshSidebar(), activeJobs, allFilteredSelected, artistAutoQueue, artistInput, brokenThumbs, bulkDismiss() (+58 more)

### Community 11 - "Spotdl"
Cohesion: 0.08
Nodes (36): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, is_synthetic_id(), build_args(), _flag() (+28 more)

### Community 12 - "routes_settings.py"
Cohesion: 0.16
Nodes (21): Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works (+13 more)

### Community 13 - "get_services"
Cohesion: 0.13
Nodes (35): get_services(), require_page(), _sidebar_status(), api_activity(), api_auth_status(), api_dashboard(), api_events(), event_stream() (+27 more)

### Community 14 - "main.py"
Cohesion: 0.11
Nodes (13): Entrypoints & Core Records, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success(), _is_blocked_ip(), _is_blocked_metadata_url() (+5 more)

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.08
Nodes (34): accountUsername, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea(), currentPassword (+26 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.06
Nodes (31): SongItem, activeSource, addedAlbum, addedTrackIds, addingAlbum, addingTrackId, albumModalOpen, albums (+23 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (31): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, data, downloadSong() (+23 more)

### Community 18 - "Deezer"
Cohesion: 0.22
Nodes (7): Deezer, test_deezer_artist_release_groups_and_tracks(), fake_fetch(), test_deezer_captures_preview_urls_on_tracks(), test_deezer_rate_limits_bursts(), test_deezer_search_and_error_wrapping(), test_release_group_tracks_promotes_mistagged_multi_track_single()

### Community 19 - "test_youtube_dl.py"
Cohesion: 0.05
Nodes (33): Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap (+25 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.17
Nodes (23): Solution, require_download(), api_review_bulk_download(), api_download(), api_download_batch(), api_history_pull(), api_history_status(), api_jobs() (+15 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 24 - "Library"
Cohesion: 0.05
Nodes (13): DismissedRow, HistoryPull, Library, test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_migrate_v13_to_v15_adds_dismissed_and_review_columns(), test_migrate_v16_to_v17_deduplicates_and_restores_album(), test_migrate_v17_to_v18_backfills_file_state_indexes_and_fts_triggers() (+5 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.09
Nodes (20): format_job_time(), add_weak_row(), _cookie(), test_a_free_account_is_409(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_an_expired_cookie_is_409_and_the_next_tap_does_not_probe(), test_an_unknown_probe_is_409() (+12 more)

### Community 26 - "Worker"
Cohesion: 0.11
Nodes (19): Luồng B: Tìm kiếm, Bookmark Album & Tải xuống (`SearchPage.vue` / `LibraryPage.vue` → `routes_search.py` / `routes_library.py` / `routes_queue.py` → `Worker` → `Spotdl` / `yt-dlp` → `Library`), 2. Worker Staging, Retries & Process Lifecycle (Wave 2 — Schema v19), Symptoms, Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output, Problem, Related Issues, Solution, Symptoms (+11 more)

### Community 27 - "SongList.vue"
Cohesion: 0.21
Nodes (12): added, adding, addToLibrary(), brokenCovers, download(), loading, playingKey, queued (+4 more)

### Community 28 - "test_cookies.py"
Cohesion: 0.13
Nodes (24): classify(), live_probe(), _probe_one(), ProbeResult, _youtube_dl(), Clock, cookie(), gate() (+16 more)

### Community 29 - "is_authorized"
Cohesion: 0.10
Nodes (12): Luồng A: Onboarding & Xác thực phiên (`SetupPage.vue` / `LoginPage.vue` → `routes_api.py` → `auth.py` → `library.py`), 8. Authentication, Onboarding & Security, 3. Security Controls (Wave 2 — Schema v19), create_app(), spa_index(), _app_services(), ensure_services_auth_user(), extract_api_key() (+4 more)

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.09
Nodes (27): @iconify-json/lucide, @nuxt/ui, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-router, vue-tsc (+19 more)

### Community 31 - "test_history.py"
Cohesion: 0.22
Nodes (19): Prevention, is_due(), plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_existing_review_row_is_kept_on_another_weak_match() (+11 more)

### Community 32 - "Setup Wizard UI"
Cohesion: 0.10
Nodes (19): authFile, AuthStatusResponse, checking, confirmPassword, cookieFile, hasPremium, headersRaw, password (+11 more)

### Community 33 - "routes_browse.py"
Cohesion: 0.20
Nodes (11): charts_country_label(), annotate_songs(), song_json(), api_charts(), api_mood(), api_moods(), api_playlist(), api_radio() (+3 more)

### Community 35 - "test_library.py"
Cohesion: 0.21
Nodes (13): test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome(), test_is_owned_matches_mv_title_against_clean_song(), test_old_database_leaves_pull_facts_null(), test_owned_by_artist_overlap(), test_owned_by_audio_path_filename_artist(), test_owned_by_job_linked_to_spotify_song() (+5 more)

### Community 36 - "**2\. Đánh giá lại các nút thắt kỹ thuật & kiến trúc**"
Cohesion: 0.10
Nodes (19): **1.1. Lưu trữ, Đồng bộ thư viện & Định danh đa nguồn**, **1.2. Download Pipeline, Chống Bot & Quality Profiles**, **1.3. Bảo mật & Vận hành Self-Hosted**, **1.4. Trải nghiệm người dùng (UX & Music Workflows)**, **1\. Phân tích khoảng trống (Gap Analysis) theo từng phân hệ**, **2.1. SQLite Store & Search Index (src/keo/library.py)**, **2.2. Download Worker, spotDL & yt-dlp Pipeline (jobs.py, spotdl\_cmd.py, youtube\_dl.py, archive.py)**, **2.3. Cấu hình & CookieGate (config.py, cookies.py)** (+11 more)

### Community 37 - "GitHub CI Workflow"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - ".get_review"
Cohesion: 0.23
Nodes (13): ReviewRow, test_close_match_review_downloads_and_clears_review(), test_failed_history_call_changes_nothing(), test_add_review_keeps_or_replaces(), test_add_review_supports_close_match_reason_and_migrates_old_table(), test_add_review_supports_pending_reason(), test_dismiss_removes_from_review_and_does_not_blacklist(), test_mark_owned_clears_the_review_row() (+5 more)

### Community 39 - "showError"
Cohesion: 0.23
Nodes (13): 3.7. Frontend SPA (`ui/src/**`), addReleaseGroupToLibrary(), addRgTrackToLibrary(), downloadAlbumMissing(), downloadAlbumTrack(), libraryMenuItems, loadLibrary(), queueArtistTrack() (+5 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.13
Nodes (15): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+7 more)

### Community 41 - "AuthUser"
Cohesion: 0.20
Nodes (11): AuthUser, hash_password(), _now(), _row_to_auth_user(), _validate_credentials(), test_token_free_auth_helpers_sessions_and_lockout_reset(), test_auth_helpers_api_key_sources_rotation_and_session_isolation(), test_create_app_reset_password_env_preserves_api_key() (+3 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.13
Nodes (16): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+8 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.22
Nodes (7): 3.4. Catalogs & Discovery (`src/keo/catalog.py`, `src/keo/deezer.py`, `src/keo/history.py`), 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), Services, test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "HistoryItem"
Cohesion: 0.20
Nodes (10): HeardCount, ScheduledTask, HistoryItem, test_count_recent_counts_today_yesterday_and_this_week(), test_count_today_counts_only_today(), test_failed_pull_is_not_an_ok_pull(), test_run_health_checks_reports_music_tools_and_pull(), test_history_pull_triggers_background_pull() (+2 more)

### Community 45 - "config.py"
Cohesion: 0.15
Nodes (10): services, _blank(), _check_spotdl(), _coerce(), _load_file(), _one_of(), _require(), _some_of() (+2 more)

### Community 46 - "pytest"
Cohesion: 0.13
Nodes (25): Changes, Diagnosis (Verified on Current Tree), Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification, load_settings(), env(), test_bad_setting_is_named(), test_charts_country_validation_and_persistence() (+17 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "SpotdlSettings"
Cohesion: 0.24
Nodes (18): 1. Knowledge base first: graphify, Top 10 God Nodes (Most Connected Abstractions), apply_choice(), ConfigError, SpotdlSettings, _toggle(), test_a_normal_format_works_without_a_cookie_file(), test_an_audio_source_can_be_added_and_removed() (+10 more)

### Community 49 - "sync_album_from_deezer"
Cohesion: 0.18
Nodes (12): Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Problem / Symptom, Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution (+4 more)

### Community 50 - "test_web_auth_api.py"
Cohesion: 0.16
Nodes (11): Surprising Connections, _make_request(), test_create_initial_user_and_verify(), test_first_run_setup_api_and_ytm_hot_reload(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_setup_remember_false_omits_max_age() (+3 more)

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.13
Nodes (11): Luồng C: Lịch sử nghe & Tự động hóa hàng ngày (`Scheduler` trong `history.py` → `ReviewPage.vue`), 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), Scheduler, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day() (+3 more)

### Community 52 - "vue"
Cohesion: 0.07
Nodes (29): vue, AlbumSlideoverTrack, coverBroken, emit, props, app, router, error (+21 more)

### Community 53 - "3.6. Web API & Authentication (`src/keo/web/app.py`, `auth.py`, `deps.py`, `routes_*.py`)"
Cohesion: 0.25
Nodes (10): 3.6. Web API & Authentication (`src/keo/web/app.py`, `auth.py`, `deps.py`, `routes_*.py`), _catalog_http_error(), check_artist_releases(), check_song_album(), download_spotify(), download_video(), _matching_jobs(), release_group_tracks_route() (+2 more)

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.19
Nodes (6): readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "json"
Cohesion: 0.18
Nodes (10): auth_gaps(), _is_oauth(), _latest_pypi_version(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete(), test_oauth_auth_is_complete_when_the_client_is_set(), test_oauth_auth_names_missing_token_fields_and_client() (+2 more)

### Community 56 - "routes_library.py"
Cohesion: 0.26
Nodes (9): synthetic_mb_id(), add_library_album(), add_library_track(), AddAlbumRequest, AddAlbumTrack, AddTrackRequest, _bookmark_deezer_tracks(), _cached_cover() (+1 more)

### Community 57 - "test_web_settings.py"
Cohesion: 0.10
Nodes (8): auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_writes_the_file_and_hides_the_bytes(), test_current_premium_choice_without_a_cookie_file_is_shown(), test_opus_is_saved_when_the_cookie_file_exists()

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "Catalog"
Cohesion: 0.21
Nodes (12): Catalog, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_mood_playlists(), test_moods(), test_playlist() (+4 more)

### Community 61 - "api_login"
Cohesion: 0.18
Nodes (13): SetupAlreadyCompleteError, api_login(), api_setup(), api_update_credentials(), CredentialsRequest, _login_failures(), LoginRequest, _recent_failures() (+5 more)

### Community 62 - "load"
Cohesion: 0.09
Nodes (28): AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall, _parse() (+20 more)

### Community 63 - "test_web_auth_api.py"
Cohesion: 0.17
Nodes (4): FakeSpotdl, _make_request(), test_library_migrates_v6_to_v7_with_auth_user(), test_run_health_checks_api_key_length()

### Community 65 - "conftest.py"
Cohesion: 0.08
Nodes (21): Event, auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in() (+13 more)

### Community 66 - "App.vue"
Cohesion: 0.13
Nodes (16): navItems, { reviewCount, activeJobsCount, settingsWarn, refreshSidebar, disconnectEvents }, route, router, signOut(), activeJobsCount, connectEvents(), disconnectEvents() (+8 more)

### Community 67 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.15
Nodes (5): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_ssrf_blocks_cloud_metadata_ips_but_allows_lan_urls(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 68 - "OrganizePreviewPage.vue"
Cohesion: 0.15
Nodes (11): applying, applyRenames(), columns, error, loading, moves, OrganizeMove, OrganizePreviewResponse (+3 more)

### Community 69 - "4.2. Điểm nghẽn hiệu năng khi Scale (Performance & Scalability Bottlenecks)"
Cohesion: 0.11
Nodes (17): 1.1. Bản chất nghiệp vụ (Domain Identity), 1.2. Các luồng dữ liệu End-to-End cốt lõi, 1. Bản chất nghiệp vụ & Luồng dữ liệu End-to-End, 2.1. Tech Stack & Phiên bản thực tế, 2.2. Kiến trúc dữ liệu SQLite (`data/keo.db`, `LATEST_VERSION = 17`), 2.3. Các ràng buộc bất biến (System Invariants — Không được phép phá vỡ), 2. Kiến trúc kỹ thuật & Ràng buộc bất biến, 3.2. Download Worker, spotDL & yt-dlp Pipeline (`src/keo/jobs.py`, `spotdl_cmd.py`, `youtube_dl.py`, `match.py`, `archive.py`) (+9 more)

### Community 70 - ".list_songs"
Cohesion: 0.11
Nodes (36): 3.5. Filesystem Scanner, Audio Info & Recycle Bin (`src/keo/scan.py`, `audio_info.py`, `recycle.py`), Luồng D: Quét đĩa, Sắp xếp thư mục & Thùng rác (`scan.py`, `recycle.py`, `routes_library.py`), Filesystem, Media Info, Recycle Bin & System, cleanup_recycle(), delete_from_recycle(), empty_recycle(), list_recycle(), move_to_recycle() (+28 more)

### Community 73 - "apiPostJson"
Cohesion: 0.11
Nodes (28): 10. Frontend SPA (`ui/src/`), apiDelete(), apiGet(), apiPostForm(), apiPostJson(), handleResponse(), parseErrorDetail(), addAlbumToLibrary() (+20 more)

### Community 74 - ".history"
Cohesion: 0.19
Nodes (9): Prevention, Problem, Solution, What Didn't Work, Why This Works, `ytmusicapi` injects OMV/UGC view counts into item `artists`, _parse_duration(), _song() (+1 more)

### Community 75 - "Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`"
Cohesion: 0.25
Nodes (7): Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`, Prevention, Problem, Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 76 - "MBTrack"
Cohesion: 0.22
Nodes (8): DeezerError, MBTrack, ReleaseGroup, FakeMusicBrainz, test_artist_check_musicbrainz_and_release_group_tracks(), test_bookmark_track_and_album_assign_synthetic_mb_id_and_download_bookmarked_video(), test_release_group_tracks_disc_number_and_json_library_actions(), test_sync_album_from_deezer_matches_local_album_and_avoids_featured_artist_dupes()

### Community 77 - "run_tracked_subprocess"
Cohesion: 0.22
Nodes (3): run_tracked_subprocess(), terminate_proc(), terminate_active_youtube()

### Community 78 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 79 - "normalize"
Cohesion: 0.14
Nodes (21): Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works, _artists_close() (+13 more)

### Community 80 - "itemKey"
Cohesion: 0.20
Nodes (11): 4.3. Danh sách Edge Cases & Lỗi đồng bộ dữ liệu thực tế, allVisibleSelected, checkRowAlbum(), downloadRow(), isSelected(), itemKey(), rowMenuItems(), selectedAlbumTracks (+3 more)

### Community 81 - "_collect_rows"
Cohesion: 0.31
Nodes (10): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), _collect_rows(), _groups(), _is_upgradable(), _quality_tier(), _redownload_missing(), _rescan_library(), _song_key() (+2 more)

### Community 84 - "_library_page_data"
Cohesion: 0.22
Nodes (7): fold_diacritics(), _dashboard_stats(), _format_bytes(), _library_page_data(), _matches(), _library_stats(), _sort_rows()

### Community 85 - "archive.py"
Cohesion: 0.53
Nodes (3): archive_ids(), drop_track(), track_id()

### Community 86 - "PlaylistRef"
Cohesion: 0.43
Nodes (5): Solution, _mood_playlists_from_browse(), PlaylistRef, test_mood_playlists_from_browse_skips_non_playlist_sections(), _two_row()

### Community 87 - "delete"
Cohesion: 0.22
Nodes (8): api_library_delete(), api_library_trash_delete(), api_library_trash_empty(), api_review_undismiss(), api_review_unfollow_artist(), api_review_unwatch_playlist(), _delete_trash_item(), _empty_trash()

### Community 89 - "Architecture decisions and invariants from Kéo audit Waves 1 to 3"
Cohesion: 0.29
Nodes (7): 4. Real-Time & Playback UX (Wave 3), Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, When to Apply, Why This Matters

### Community 90 - "`ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves"
Cohesion: 0.25
Nodes (3): Prevention, Problem, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves

### Community 91 - "syncQueryAndReload"
Cohesion: 0.22
Nodes (9): clearArtistFilter(), filterByArtist(), onSearchInput(), onSortChange(), openArtistCheck(), primaryArtistName(), setFilter(), setLibraryView() (+1 more)

### Community 92 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.25
Nodes (8): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 4. Backend Modules Reference (`src/keo/`), 5. Data Model & SQLite Schema (`src/keo/library.py`), 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview, Music Catalogs

### Community 93 - "test_web_browse.py"
Cohesion: 0.17
Nodes (4): test_browse_api_needs_the_token(), test_radio_and_playlist_annotate_library_ownership_and_active_jobs(), test_radio_api_resolves_mb_synthetic_id(), test_search_annotates_library_and_owned_status()

### Community 96 - "backup_data"
Cohesion: 0.43
Nodes (4): backup_data(), last_backup_date(), _run_backup(), test_backup_data_copies_db_archive_config_and_rotates()

### Community 99 - "normalize"
Cohesion: 0.11
Nodes (13): 3.1. SQLite Store & Search Index (`src/keo/library.py`), Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work (+5 more)

### Community 100 - "virtualWindow"
Cohesion: 0.67
Nodes (3): albumWindow, rowWindow, virtualWindow()

### Community 101 - "sync_watched_playlists"
Cohesion: 0.15
Nodes (13): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists() (+5 more)

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 738 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `scan.py`, `.add_to_library`, `Library Queue & Ownership`, `CookieGate`, `Download Worker & Backoff`, `main.py`, `library.py`, `Worker`, `is_authorized`, `test_history.py`, `test_library.py`, `.get_review`, `AuthUser`, `History Pull Progress Tracker`, `HistoryItem`, `SpotdlSettings`, `sync_album_from_deezer`, `test_web_auth_api.py`, `Background Scheduler Loop`, `reset_password`, `test_web_auth_api.py`, `conftest.py`, `.list_songs`, `test_web_browse.py`, `.retry`, `backup_data`, `normalize`, `sync_watched_playlists`?**
  _High betweenness centrality (0.143) - this node is a cross-community bridge._
- **Are the 56 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 56 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02702702702702703 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `apiPostJson` to `Library Page UI`, `Setup Wizard UI`, `App.vue`, `OrganizePreviewPage.vue`, `CookieGate`, `showError`, `Activity Page UI`, `Review Page UI`, `Settings & Setup UI Forms`, `SpotdlSettings`, `itemKey`, `Search Page & Album Slideover`, `Song Detail Page UI`, `vue`, `SongList.vue`?**
  _High betweenness centrality (0.134) - this node is a cross-community bridge._
- **Are the 74 inferred relationships involving `SpotdlSettings` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`SpotdlSettings` has 74 INFERRED edges - model-reasoned connections that need verification._
- **Should `scan.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12643678160919541 - nodes in this community are weakly interconnected._