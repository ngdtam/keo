# Graph Report - music_project  (2026-12-10)

## Corpus Check
- 115 files · ~104,793 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 4, .lock 3, .example 1)

## Summary
- 2180 nodes · 5863 edges · 91 communities (83 shown, 8 thin omitted)
- Extraction: 74% EXTRACTED · 26% INFERRED · 0% AMBIGUOUS · INFERRED: 1534 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `60b3ea8c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- _read_raw_meta
- routes_api.py
- Catalog
- .add_to_library
- Library Queue & Ownership
- routes_library.py
- CookieGate
- Download Worker & Backoff
- json
- Review Page UI
- Spotdl
- config.py
- deps.py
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
- routes_api.py
- BrowsePage.vue
- test_cookies.py
- is_authorized
- Frontend Vite & Build Tooling
- test_history.py
- Setup Wizard UI
- routes_search.py
- conftest.py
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
- _now
- pytest
- Frontend TypeScript Config
- ConfigError
- sync_album_from_deezer
- test_first_run_setup.py
- Background Scheduler Loop
- vue
- syncQueryAndReload
- Playwright E2E Tests
- itemKey
- ._process
- .list_tasks
- `atomic_write_bytes()` fails on single-file Docker bind mounts (`keo.toml`)
- test_web_home.py
- reset_password
- api_setup
- load
- run_health_checks
- check_package_updates
- test_web_ui_api.py
- useSidebarState.ts
- test_trigger_media_refresh_gets_url_and_swallows_errors
- 3.6. Web API & Authentication (`src/keo/web/app.py`, `auth.py`, `deps.py`, `routes_*.py`)
- sanitize_filename
- .list_songs
- Python Package Manifest
- TrashPage.vue
- Kéo (`music_project`) — Complete Project Overview
- Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`
- test_artist_check_unconfigured_ytm_when_musicbrainz_misses
- normalize
- keo
- normalize
- virtualWindow
- Windows sandbox hangs `uv run pytest` and blocks Docker or network commands
- spotdl_cmd.py
- DeezerError
- AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)
- require_page
- synthetic_mb_id
- test_web_browse.py
- backup_data
- DownloadResult
- sync_watched_playlists

## God Nodes (most connected - your core abstractions)
1. `Library` - 165 edges
2. `SpotdlSettings` - 91 edges
3. `get_services()` - 89 edges
4. `Worker` - 59 edges
5. `ConfigError` - 50 edges
6. `Catalog` - 49 edges
7. `apiPostJson()` - 48 edges
8. `run_pull()` - 37 edges
9. `CookieGate` - 36 edges
10. `normalize()` - 36 edges

## Surprising Connections (you probably didn't know these)
- `Solution` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `5.2. Pipeline Tải xuống & Độ tin cậy (Download Reliability)` --references--> `CookieGate`  [INFERRED]
  DEEP_AUDIT_BENCHMARK.md → src/keo/cookies.py
- `Solution` --references--> `build_yt_dlp_args()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `5.1. Kiến trúc dữ liệu, Lưu trữ & Đồng bộ thư viện` --references--> `normalize()`  [INFERRED]
  DEEP_AUDIT_BENCHMARK.md → src/keo/match.py
- `What Didn't Work` --references--> `normalize()`  [INFERRED]
  docs/solutions/logic-errors/mv-title-cleaning-without-breaking-editions-or-db-keys.md → src/keo/match.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (91 total, 8 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.03
Nodes (65): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, allVisibleAlbums, allVisibleRows (+57 more)

### Community 1 - "_read_raw_meta"
Cohesion: 0.33
Nodes (4): cover_from_audio(), _read_raw_meta(), read_spotify_id_tag(), _spotify_id_from_audio()

### Community 2 - "routes_api.py"
Cohesion: 0.11
Nodes (40): get_services(), api_activity(), api_auth_status(), api_dashboard(), api_library(), api_library_bulk(), api_library_cover(), api_library_delete() (+32 more)

### Community 3 - "Catalog"
Cohesion: 0.05
Nodes (41): Surprising Connections, Prevention, Problem, Solution, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves, Prevention, Problem, Solution (+33 more)

### Community 4 - ".add_to_library"
Cohesion: 0.11
Nodes (24): Prevention / Guardrail, Prevention / Guardrail, _row_to_song(), test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_inserts_and_deduplicates(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_mark_owned_updates_bookmarked_song_in_place(), test_scanned_song_cache_and_missing_cleanup() (+16 more)

### Community 5 - "Library Queue & Ownership"
Cohesion: 0.09
Nodes (55): test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_requeue_running_after_a_restart(), test_retry_requeues_a_failed_job(), test_plan_organize_prefers_embedded_tags_over_stale_db_artist(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags() (+47 more)

### Community 6 - "routes_library.py"
Cohesion: 0.16
Nodes (26): cover_bytes(), Job, Song, _dashboard_stats(), _cached_cover(), _collect_rows(), _format_bytes(), _groups() (+18 more)

### Community 7 - "CookieGate"
Cohesion: 0.10
Nodes (10): 3.3. Cấu hình & CookieGate (`src/keo/config.py`, `src/keo/cookies.py`), 3. Kiểm toán từng phân hệ (Module-by-Module Audit), CookieGate, Lookup, FakeSpotdl, _make_request(), test_library_migrates_v6_to_v7_with_auth_user(), test_login_rate_limit_and_https_secure_cookie() (+2 more)

### Community 8 - "Download Worker & Backoff"
Cohesion: 0.09
Nodes (41): Prevention, Worker, candidate(), submit(), test_a_premium_job_fails_before_lookup_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned() (+33 more)

### Community 9 - "json"
Cohesion: 0.14
Nodes (12): auth_gaps(), Candidate, _candidate(), parse_save_output(), _latest_pypi_version(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete() (+4 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (67): apiDelete(), setReviewCount(), activeJobs, allFilteredSelected, applyReviewResponse(), artistAutoQueue, artistInput, brokenThumbs (+59 more)

### Community 11 - "Spotdl"
Cohesion: 0.08
Nodes (40): 1. Knowledge base first: graphify, Top 10 God Nodes (Most Connected Abstractions), Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, SpotdlSettings (+32 more)

### Community 12 - "config.py"
Cohesion: 0.13
Nodes (25): Configuration & Cookie Gate, atomic_write_bytes(), _blank(), _coerce(), cookie_ready(), _is_oauth(), is_premium(), _load_file() (+17 more)

### Community 13 - "deps.py"
Cohesion: 0.11
Nodes (4): create_app(), LoginRequired, Services, _start_thread()

### Community 14 - "main.py"
Cohesion: 0.11
Nodes (13): Entrypoints & Core Records, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success(), _is_blocked_ip(), _is_blocked_metadata_url() (+5 more)

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.08
Nodes (34): accountUsername, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea(), currentPassword (+26 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.06
Nodes (33): AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addedAlbum, addedTrackIds, addingAlbum (+25 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (31): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, data, downloadSong() (+23 more)

### Community 18 - "Deezer"
Cohesion: 0.08
Nodes (19): Music Catalogs, _album_to_rg(), Deezer, _default_fetch(), MBTrack, ReleaseGroup, FakeMusicBrainz, test_deezer_artist_release_groups_and_tracks() (+11 more)

### Community 19 - "test_youtube_dl.py"
Cohesion: 0.07
Nodes (28): Changes, Diagnosis (Verified on Current Tree), Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification, Prevention, Problem, Related Issues, Solution (+20 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.17
Nodes (23): Solution, require_download(), api_review_bulk_download(), api_download(), api_download_batch(), api_history_pull(), api_history_status(), api_jobs() (+15 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "library.py"
Cohesion: 0.13
Nodes (5): _move_staged_audio(), list_audio(), MoodRef, format_output_template(), terminate_active_youtube()

### Community 24 - "Library"
Cohesion: 0.08
Nodes (6): 4. Invariants (do not break), 3.1. SQLite Store & Search Index (`src/keo/library.py`), DismissedRow, HistoryPull, Library, test_old_jobs_table_can_queue_a_library_download()

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.10
Nodes (15): format_job_time(), add_weak_row(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_api_downloads_batch_queues_missing_skips_owned_and_caps_size(), test_job_time_uses_the_configured_zone(), test_jobs_api_hides_pull_facts_when_they_were_not_stored(), test_jobs_api_shows_a_new_pull() (+7 more)

### Community 26 - "routes_api.py"
Cohesion: 0.09
Nodes (26): edition_flags(), api_check_cookie(), api_check_updates(), api_library_link_song(), api_library_organize(), api_library_trash_restore(), api_review_follow_artist(), api_run_task() (+18 more)

### Community 27 - "BrowsePage.vue"
Cohesion: 0.08
Nodes (25): added, adding, addToLibrary(), brokenCovers, download(), loading, playingKey, queued (+17 more)

### Community 28 - "test_cookies.py"
Cohesion: 0.05
Nodes (40): classify(), _cookie_mtime(), live_probe(), _Logger, _probe_one(), ProbeResult, _youtube_dl(), Clock (+32 more)

### Community 29 - "is_authorized"
Cohesion: 0.19
Nodes (11): Luồng A: Onboarding & Xác thực phiên (`SetupPage.vue` / `LoginPage.vue` → `routes_api.py` → `auth.py` → `library.py`), 8. Authentication, Onboarding & Security, spa_index(), _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized(), session_value() (+3 more)

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.09
Nodes (27): @iconify-json/lucide, @nuxt/ui, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-router, vue-tsc (+19 more)

### Community 31 - "test_history.py"
Cohesion: 0.30
Nodes (15): Prevention, plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing(), test_multiple_unowned_songs_are_all_added_to_review() (+7 more)

### Community 32 - "Setup Wizard UI"
Cohesion: 0.08
Nodes (33): 3. Project map, 10. Frontend SPA (`ui/src/`), Settings, apiGet(), apiPostForm(), apiPostJson(), handleResponse(), parseErrorDetail() (+25 more)

### Community 33 - "routes_search.py"
Cohesion: 0.33
Nodes (7): is_synthetic_id(), song_json(), api_charts(), api_mood(), api_moods(), api_playlist(), api_radio()

### Community 34 - "conftest.py"
Cohesion: 0.11
Nodes (13): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+5 more)

### Community 35 - "test_library.py"
Cohesion: 0.11
Nodes (20): test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome(), test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_migrate_v16_to_v17_deduplicates_and_restores_album(), test_migrate_v17_to_v18_backfills_file_state_indexes_and_fts_triggers(), test_migrates_v0_db_preserving_rows() (+12 more)

### Community 36 - "**2\. Đánh giá lại các nút thắt kỹ thuật & kiến trúc**"
Cohesion: 0.10
Nodes (19): **1.1. Lưu trữ, Đồng bộ thư viện & Định danh đa nguồn**, **1.2. Download Pipeline, Chống Bot & Quality Profiles**, **1.3. Bảo mật & Vận hành Self-Hosted**, **1.4. Trải nghiệm người dùng (UX & Music Workflows)**, **1\. Phân tích khoảng trống (Gap Analysis) theo từng phân hệ**, **2.1. SQLite Store & Search Index (src/keo/library.py)**, **2.2. Download Worker, spotDL & yt-dlp Pipeline (jobs.py, spotdl\_cmd.py, youtube\_dl.py, archive.py)**, **2.3. Cấu hình & CookieGate (config.py, cookies.py)** (+11 more)

### Community 37 - "GitHub CI Workflow"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - ".get_review"
Cohesion: 0.20
Nodes (14): ReviewRow, test_close_match_review_downloads_and_clears_review(), test_youtube_source_job_downloads_via_youtube_and_marks_owned(), test_add_review_keeps_or_replaces(), test_add_review_supports_close_match_reason_and_migrates_old_table(), test_add_review_supports_pending_reason(), test_dismiss_removes_from_review_and_does_not_blacklist(), test_mark_owned_clears_the_review_row() (+6 more)

### Community 39 - "showError"
Cohesion: 0.23
Nodes (14): addReleaseGroupToLibrary(), addRgTrackToLibrary(), checkRowAlbum(), downloadAlbumMissing(), downloadAlbumTrack(), downloadRow(), libraryMenuItems, loadLibrary() (+6 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.12
Nodes (16): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+8 more)

### Community 41 - "AuthUser"
Cohesion: 0.24
Nodes (6): AuthUser, hash_password(), _row_to_auth_user(), _validate_credentials(), test_create_app_reset_password_env_preserves_api_key(), test_library_auth_user_seed_verify_update_and_rotate()

### Community 42 - "Activity Page UI"
Cohesion: 0.13
Nodes (16): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+8 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.23
Nodes (6): 3.4. Catalogs & Discovery (`src/keo/catalog.py`, `src/keo/deezer.py`, `src/keo/history.py`), 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "HistoryItem"
Cohesion: 0.16
Nodes (14): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), is_due(), HeardCount, HistoryItem, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_after_an_ok_pull_today() (+6 more)

### Community 46 - "pytest"
Cohesion: 0.15
Nodes (23): load_settings(), _require(), _zone(), env(), test_bad_setting_is_named(), test_charts_country_validation_and_persistence(), test_concurrent_config_writes_preserve_all_updates(), test_data_dir_browser_json_takes_precedence_over_ytm_auth() (+15 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "ConfigError"
Cohesion: 0.19
Nodes (18): apply_choice(), _check_spotdl(), ConfigError, _one_of(), _some_of(), _toggle(), test_a_normal_format_works_without_a_cookie_file(), test_an_audio_source_can_be_added_and_removed() (+10 more)

### Community 49 - "sync_album_from_deezer"
Cohesion: 0.23
Nodes (11): Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Problem / Symptom, Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution (+3 more)

### Community 50 - "test_first_run_setup.py"
Cohesion: 0.20
Nodes (6): _make_request(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_v7_migrated_user_login_without_token_backfills_session_secret()

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.17
Nodes (8): Luồng C: Lịch sử nghe & Tự động hóa hàng ngày (`Scheduler` trong `history.py` → `ReviewPage.vue`), Scheduler, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull()

### Community 52 - "vue"
Cohesion: 0.07
Nodes (27): vue, meta, props, app, router, AttentionItem, DashboardData, data (+19 more)

### Community 53 - "syncQueryAndReload"
Cohesion: 0.20
Nodes (10): clearArtistFilter(), filterByArtist(), onSearchInput(), onSortChange(), openArtistCheck(), primaryArtistName(), rowMenuItems(), setFilter() (+2 more)

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.19
Nodes (6): readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "itemKey"
Cohesion: 0.22
Nodes (9): 3.7. Frontend SPA (`ui/src/**`), 4.3. Danh sách Edge Cases & Lỗi đồng bộ dữ liệu thực tế, allVisibleSelected, isSelected(), itemKey(), selectedAlbumTracks, statusDotClass(), toggleAllVisible() (+1 more)

### Community 56 - "._process"
Cohesion: 0.07
Nodes (29): 2.3. Các ràng buộc bất biến (System Invariants — Không được phép phá vỡ), 3.2. Download Worker, spotDL & yt-dlp Pipeline (`src/keo/jobs.py`, `spotdl_cmd.py`, `youtube_dl.py`, `match.py`, `archive.py`), Luồng B: Tìm kiếm, Bookmark Album & Tải xuống (`SearchPage.vue` / `LibraryPage.vue` → `routes_search.py` / `routes_library.py` / `routes_queue.py` → `Worker` → `Spotdl` / `yt-dlp` → `Library`), 6. Download Pipeline & Fallback Strategy, Prevention, Problem, Solution, Why This Works (+21 more)

### Community 57 - ".list_tasks"
Cohesion: 0.40
Nodes (4): ScheduledTask, test_history_pull_triggers_background_pull(), test_settings_runs_history_pull_task(), test_settings_shows_scheduled_tasks_and_runs_one()

### Community 58 - "`atomic_write_bytes()` fails on single-file Docker bind mounts (`keo.toml`)"
Cohesion: 0.22
Nodes (6): `atomic_write_bytes()` fails on single-file Docker bind mounts (`keo.toml`), Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, test_atomic_write_bytes_falls_back_in_place_for_single_file_bind_mounts()

### Community 59 - "test_web_home.py"
Cohesion: 0.43
Nodes (4): _open(), test_auth_gap_shows_the_settings_sentence(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning()

### Community 61 - "api_setup"
Cohesion: 0.14
Nodes (16): 5.3. Bảo mật & Vận hành Self-Hosted, SetupAlreadyCompleteError, api_login(), api_setup(), api_update_credentials(), CredentialsRequest, _is_https(), _login_failures() (+8 more)

### Community 62 - "load"
Cohesion: 0.11
Nodes (21): AudioView, _library_missing(), load(), _number(), _Overall, _parse(), reset_cache(), _text() (+13 more)

### Community 63 - "run_health_checks"
Cohesion: 0.67
Nodes (3): _pkg_version(), run_health_checks(), api_system_status()

### Community 65 - "test_web_ui_api.py"
Cohesion: 0.15
Nodes (5): Event, test_record_and_list_events(), test_activity_api_lists_recorded_events(), test_api_dashboard_library_review_activity_and_settings(), test_api_library_detail_handles_spotify_and_404()

### Community 66 - "useSidebarState.ts"
Cohesion: 0.14
Nodes (17): navItems, { reviewCount, activeJobsCount, settingsWarn, refreshSidebar, disconnectEvents }, route, router, signOut(), syncSidebar(), activeJobsCount, connectEvents() (+9 more)

### Community 67 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.15
Nodes (5): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_ssrf_blocks_cloud_metadata_ips_but_allows_lan_urls(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 68 - "3.6. Web API & Authentication (`src/keo/web/app.py`, `auth.py`, `deps.py`, `routes_*.py`)"
Cohesion: 0.23
Nodes (11): 3.6. Web API & Authentication (`src/keo/web/app.py`, `auth.py`, `deps.py`, `routes_*.py`), inside_music(), plan_organize(), _bulk_library_items(), _delete_song_item(), download_spotify(), download_video(), _matching_jobs() (+3 more)

### Community 70 - ".list_songs"
Cohesion: 0.05
Nodes (60): 1.1. Bản chất nghiệp vụ (Domain Identity), 1.2. Các luồng dữ liệu End-to-End cốt lõi, 1. Bản chất nghiệp vụ & Luồng dữ liệu End-to-End, 2.1. Tech Stack & Phiên bản thực tế, 2.2. Kiến trúc dữ liệu SQLite (`data/keo.db`, `LATEST_VERSION = 17`), 2. Kiến trúc kỹ thuật & Ràng buộc bất biến, 3.5. Filesystem Scanner, Audio Info & Recycle Bin (`src/keo/scan.py`, `audio_info.py`, `recycle.py`), 4.1. Rủi ro bảo mật (Security Audit) (+52 more)

### Community 73 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 74 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.29
Nodes (7): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 4. Backend Modules Reference (`src/keo/`), 5. Data Model & SQLite Schema (`src/keo/library.py`), 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview

### Community 75 - "Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`"
Cohesion: 0.25
Nodes (7): Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`, Prevention, Problem, Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 77 - "normalize"
Cohesion: 0.14
Nodes (9): _artist_in_filename(), _artist_tokens(), _artists_overlap(), normalize(), _is_single_release(), _annotate_search_results(), api_search(), api_suggestions() (+1 more)

### Community 78 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 79 - "normalize"
Cohesion: 0.17
Nodes (20): Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works, _artists_close() (+12 more)

### Community 80 - "virtualWindow"
Cohesion: 0.67
Nodes (3): albumWindow, rowWindow, virtualWindow()

### Community 84 - "Windows sandbox hangs `uv run pytest` and blocks Docker or network commands"
Cohesion: 0.50
Nodes (3): Context, Guidance, Windows sandbox hangs `uv run pytest` and blocks Docker or network commands

### Community 85 - "spotdl_cmd.py"
Cohesion: 0.19
Nodes (5): archive_ids(), drop_track(), track_id(), run_tracked_subprocess(), terminate_proc()

### Community 86 - "DeezerError"
Cohesion: 0.18
Nodes (8): CatalogError, DeezerError, _catalog_http_error(), check_artist_releases(), check_song_album(), release_group_tracks_route(), song_cover(), _song_cover_response()

### Community 87 - "AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)"
Cohesion: 0.29
Nodes (6): 2. Ponytail mode (always on, level: full), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 88 - "require_page"
Cohesion: 0.20
Nodes (7): require_page(), _sidebar_status(), api_events(), event_stream(), api_nav_counts(), _json_safe(), _sse_snapshot()

### Community 89 - "synthetic_mb_id"
Cohesion: 0.24
Nodes (8): synthetic_mb_id(), add_library_album(), add_library_track(), AddAlbumRequest, AddAlbumTrack, AddTrackRequest, _bookmark_deezer_tracks(), SyncAlbumRequest

### Community 96 - "backup_data"
Cohesion: 0.43
Nodes (4): backup_data(), last_backup_date(), _run_backup(), test_backup_data_copies_db_archive_config_and_rotates()

### Community 99 - "DownloadResult"
Cohesion: 0.40
Nodes (4): DownloadResult, test_download_stores_nothing_when_no_file_appears(), test_download_stores_one_new_file(), download()

### Community 101 - "sync_watched_playlists"
Cohesion: 0.16
Nodes (13): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists() (+5 more)

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 726 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `.add_to_library`, `Library Queue & Ownership`, `CookieGate`, `Download Worker & Backoff`, `Spotdl`, `deps.py`, `main.py`, `Deezer`, `library.py`, `is_authorized`, `Setup Wizard UI`, `conftest.py`, `test_library.py`, `.get_review`, `AuthUser`, `History Pull Progress Tracker`, `HistoryItem`, `_now`, `test_first_run_setup.py`, `Background Scheduler Loop`, `._process`, `.list_tasks`, `reset_password`, `test_web_ui_api.py`, `3.6. Web API & Authentication (`src/keo/web/app.py`, `auth.py`, `deps.py`, `routes_*.py`)`, `.list_songs`, `normalize`, `normalize`, `spotdl_cmd.py`, `backup_data`, `sync_watched_playlists`?**
  _High betweenness centrality (0.148) - this node is a cross-community bridge._
- **Are the 55 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 55 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02702702702702703 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `Setup Wizard UI` to `Library Page UI`, `useSidebarState.ts`, `showError`, `TrashPage.vue`, `Activity Page UI`, `Spotdl`, `Review Page UI`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `vue`, `BrowsePage.vue`?**
  _High betweenness centrality (0.111) - this node is a cross-community bridge._
- **Are the 74 inferred relationships involving `SpotdlSettings` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`SpotdlSettings` has 74 INFERRED edges - model-reasoned connections that need verification._
- **Should `routes_api.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11212121212121212 - nodes in this community are weakly interconnected._