# Graph Report - music_project  (2026-12-10)

## Corpus Check
- 117 files · ~106,348 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 4, .lock 3, .example 1)

## Summary
- 2203 nodes · 5940 edges · 100 communities (86 shown, 14 thin omitted)
- Extraction: 73% EXTRACTED · 27% INFERRED · 0% AMBIGUOUS · INFERRED: 1582 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `60b3ea8c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- scan.py
- routes_api.py
- SongRow
- .add_to_library
- Library Queue & Ownership
- routes_library.py
- CookieGate
- Download Worker & Backoff
- parse_save_output
- Review Page UI
- Spotdl
- config.py
- app.py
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
- _now
- pytest
- Frontend TypeScript Config
- ConfigError
- sync_album_from_deezer
- test_web_auth_api.py
- Background Scheduler Loop
- vue
- .list_songs
- Playwright E2E Tests
- loadReview
- Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded
- test_web_settings.py
- Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)
- Catalog
- reset_password
- SetupAlreadyCompleteError
- load
- .submit
- system.py
- test_web_ui_api.py
- useSidebarState
- test_trigger_media_refresh_gets_url_and_swallows_errors
- plan_organize
- 4.2. Điểm nghẽn hiệu năng khi Scale (Performance & Scalability Bottlenecks)
- recycle.py
- Python Package Manifest
- TrashPage.vue
- .history
- Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`
- test_web_library.py
- sqlite3
- keo
- normalize
- ProbeResult
- BrowsePage.vue
- FakeYTMusic
- test_web_search.py
- Windows sandbox hangs `uv run pytest` and blocks Docker or network commands
- library.py
- PlaylistRef
- AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)
- _Logger
- Architecture decisions and invariants from Kéo audit Waves 1 to 3
- `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves
- test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses
- test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success
- test_web_browse.py
- Clock
- Script
- backup_data
- checkHistoryNow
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
9. `normalize()` - 37 edges
10. `CookieGate` - 36 edges

## Surprising Connections (you probably didn't know these)
- `What Didn't Work` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `Prevention` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `5.2. Pipeline Tải xuống & Độ tin cậy (Download Reliability)` --references--> `CookieGate`  [INFERRED]
  DEEP_AUDIT_BENCHMARK.md → src/keo/cookies.py
- `Why This Works` --references--> `resolve_yt_dlp_output()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Solution` --references--> `build_yt_dlp_args()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (100 total, 14 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.03
Nodes (86): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, albumWindow, allVisibleAlbums (+78 more)

### Community 1 - "scan.py"
Cohesion: 0.17
Nodes (18): cover_bytes(), cover_from_audio(), _cache_song(), EasyTags, _fallback_artist_title(), _first_tag(), _has_cover(), _parse_int_pair() (+10 more)

### Community 2 - "routes_api.py"
Cohesion: 0.06
Nodes (83): 5.3. Bảo mật & Vận hành Self-Hosted, edition_flags(), _pkg_version(), get_services(), api_activity(), api_auth_status(), api_check_cookie(), api_check_updates() (+75 more)

### Community 3 - "SongRow"
Cohesion: 0.24
Nodes (4): _add(), _songs(), SongRow, test_unconfigured_catalog_raises_and_hot_reloads_with_use()

### Community 4 - ".add_to_library"
Cohesion: 0.17
Nodes (18): _row_to_song(), Song, test_scanned_song_cache_and_missing_cleanup(), test_set_audio_cache_preserves_release_group_album_and_track(), test_album_grouping_uses_album_artist_and_trims_payload_with_fts(), test_cover_etag_304_and_local_cache(), test_delete_scope_file_keeps_song_row_as_missing_for_all_kinds(), test_group_albums_merges_local_tracks_into_bookmarked_release_group_and_keeps_small_local_eps() (+10 more)

### Community 5 - "Library Queue & Ownership"
Cohesion: 0.15
Nodes (34): test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(), test_external_api_cover_library_trash_review_and_tasks(), test_dashboard_counts_review_and_jobs(), test_dashboard_links_a_failed_song(), test_delete_clears_the_file_and_the_lock() (+26 more)

### Community 6 - "routes_library.py"
Cohesion: 0.08
Nodes (50): 3.6. Web API & Authentication (`src/keo/web/app.py`, `auth.py`, `deps.py`, `routes_*.py`), 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), DeezerError, synthetic_mb_id(), inside_music(), Job, _dashboard_stats(), add_library_album() (+42 more)

### Community 7 - "CookieGate"
Cohesion: 0.23
Nodes (10): 2.3. Các ràng buộc bất biến (System Invariants — Không được phép phá vỡ), 3.3. Cấu hình & CookieGate (`src/keo/config.py`, `src/keo/cookies.py`), 3. Knowledge Graph Structural Insights, Hyperedges (Cross-Cutting Pipelines), Top 10 God Nodes (Most Connected Abstractions), _cookie_mtime(), CookieGate, test_a_raised_probe_is_unknown_and_keeps_the_old_verdict() (+2 more)

### Community 8 - "Download Worker & Backoff"
Cohesion: 0.16
Nodes (27): Prevention, candidate(), submit(), test_a_premium_job_fails_before_lookup_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned(), test_job_with_a_spotify_url_skips_the_lookup() (+19 more)

### Community 9 - "parse_save_output"
Cohesion: 0.29
Nodes (5): Candidate, _candidate(), parse_save_output(), test_parse_save_output_reads_the_first_song_after_log_lines(), test_parse_save_output_without_a_song()

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (42): activeJobs, allFilteredSelected, artistAutoQueue, artistInput, brokenThumbs, busy, CandidatesResponse, dismissed (+34 more)

### Community 11 - "Spotdl"
Cohesion: 0.08
Nodes (38): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, SpotdlSettings, build_args(), _flag() (+30 more)

### Community 12 - "config.py"
Cohesion: 0.09
Nodes (33): Changes, Diagnosis (Verified on Current Tree), Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification, Configuration & Cookie Gate, Problem, atomic_write_bytes(), _blank() (+25 more)

### Community 13 - "app.py"
Cohesion: 0.15
Nodes (6): LoginRequired, Services, _open(), test_auth_gap_shows_the_settings_sentence(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning()

### Community 14 - "main.py"
Cohesion: 0.12
Nodes (13): Entrypoints & Core Records, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success(), _is_blocked_ip(), _is_blocked_metadata_url() (+5 more)

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.08
Nodes (34): accountUsername, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea(), currentPassword (+26 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.06
Nodes (35): AlbumSlideoverTrack, coverBroken, emit, props, SongItem, activeSource, addedAlbum, addedTrackIds (+27 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (31): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, data, downloadSong() (+23 more)

### Community 18 - "Deezer"
Cohesion: 0.06
Nodes (33): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 4. Backend Modules Reference (`src/keo/`), 5. Data Model & SQLite Schema (`src/keo/library.py`), 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview, Music Catalogs (+25 more)

### Community 19 - "test_youtube_dl.py"
Cohesion: 0.07
Nodes (31): Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap (+23 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.15
Nodes (25): Solution, require_download(), api_review_bulk_download(), api_download(), api_download_batch(), api_history_pull(), api_history_status(), api_jobs() (+17 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "library.py"
Cohesion: 0.13
Nodes (4): _validate_charts_country(), settings_are_premium(), MoodRef, _start_thread()

### Community 24 - "Library"
Cohesion: 0.05
Nodes (12): Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work, Why This Works (+4 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.09
Nodes (20): format_job_time(), add_weak_row(), _cookie(), test_a_free_account_is_409(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_an_expired_cookie_is_409_and_the_next_tap_does_not_probe(), test_an_unknown_probe_is_409() (+12 more)

### Community 26 - "Worker"
Cohesion: 0.15
Nodes (11): 3.2. Download Worker, spotDL & yt-dlp Pipeline (`src/keo/jobs.py`, `spotdl_cmd.py`, `youtube_dl.py`, `match.py`, `archive.py`), Luồng B: Tìm kiếm, Bookmark Album & Tải xuống (`SearchPage.vue` / `LibraryPage.vue` → `routes_search.py` / `routes_library.py` / `routes_queue.py` → `Worker` → `Spotdl` / `yt-dlp` → `Library`), 6. Download Pipeline & Fallback Strategy, 2. Worker Staging, Retries & Process Lifecycle (Wave 2 — Schema v19), Symptoms, Solution, Why This Works, _is_provider_error() (+3 more)

### Community 27 - "SongList.vue"
Cohesion: 0.21
Nodes (12): added, adding, addToLibrary(), brokenCovers, download(), loading, playingKey, queued (+4 more)

### Community 28 - "test_cookies.py"
Cohesion: 0.27
Nodes (17): classify(), cookie(), gate(), premium_info(), test_a_broken_probe_is_unknown(), test_any_other_format_list_is_free(), test_bitrate_disable_is_premium(), test_cookie_mtime_change_invalidates_expired_cache() (+9 more)

### Community 29 - "is_authorized"
Cohesion: 0.13
Nodes (13): Luồng A: Onboarding & Xác thực phiên (`SetupPage.vue` / `LoginPage.vue` → `routes_api.py` → `auth.py` → `library.py`), 8. Authentication, Onboarding & Security, 3. Security Controls (Wave 2 — Schema v19), create_app(), spa_index(), _app_services(), ensure_services_auth_user(), extract_api_key() (+5 more)

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.08
Nodes (30): @iconify-json/lucide, @nuxt/ui, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-router, vue-tsc (+22 more)

### Community 31 - "test_history.py"
Cohesion: 0.33
Nodes (14): plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing(), test_multiple_unowned_songs_are_all_added_to_review(), test_owned_song_is_skipped() (+6 more)

### Community 32 - "Setup Wizard UI"
Cohesion: 0.07
Nodes (34): 3. Project map, 10. Frontend SPA (`ui/src/`), Settings, apiGet(), apiPostForm(), handleResponse(), parseErrorDetail(), activeJobsCount (+26 more)

### Community 33 - "routes_browse.py"
Cohesion: 0.13
Nodes (14): require_page(), _sidebar_status(), song_json(), event_stream(), _json_safe(), _sse_snapshot(), api_charts(), api_mood() (+6 more)

### Community 35 - "test_library.py"
Cohesion: 0.14
Nodes (16): test_artists_overlap_avoids_false_positives(), test_claim_next_takes_the_oldest_queued_job(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome(), test_is_owned_matches_mv_title_against_clean_song(), test_old_database_leaves_pull_facts_null(), test_owned_by_artist_overlap(), test_owned_by_audio_path_filename_artist() (+8 more)

### Community 36 - "**2\. Đánh giá lại các nút thắt kỹ thuật & kiến trúc**"
Cohesion: 0.10
Nodes (19): **1.1. Lưu trữ, Đồng bộ thư viện & Định danh đa nguồn**, **1.2. Download Pipeline, Chống Bot & Quality Profiles**, **1.3. Bảo mật & Vận hành Self-Hosted**, **1.4. Trải nghiệm người dùng (UX & Music Workflows)**, **1\. Phân tích khoảng trống (Gap Analysis) theo từng phân hệ**, **2.1. SQLite Store & Search Index (src/keo/library.py)**, **2.2. Download Worker, spotDL & yt-dlp Pipeline (jobs.py, spotdl\_cmd.py, youtube\_dl.py, archive.py)**, **2.3. Cấu hình & CookieGate (config.py, cookies.py)** (+11 more)

### Community 37 - "GitHub CI Workflow"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - ".get_review"
Cohesion: 0.21
Nodes (14): Prevention, ReviewRow, test_close_match_review_downloads_and_clears_review(), test_add_review_keeps_or_replaces(), test_add_review_supports_close_match_reason_and_migrates_old_table(), test_add_review_supports_pending_reason(), test_dismiss_removes_from_review_and_does_not_blacklist(), test_mark_owned_clears_the_review_row() (+6 more)

### Community 39 - "showError"
Cohesion: 0.15
Nodes (23): 3.7. Frontend SPA (`ui/src/**`), 3. Kiểm toán từng phân hệ (Module-by-Module Audit), 4.3. Danh sách Edge Cases & Lỗi đồng bộ dữ liệu thực tế, apiPostJson(), addReleaseGroupToLibrary(), addRgTrackToLibrary(), checkRowAlbum(), downloadAlbumMissing() (+15 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.13
Nodes (15): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+7 more)

### Community 41 - "AuthUser"
Cohesion: 0.21
Nodes (9): AuthUser, hash_password(), _now(), _row_to_auth_user(), _validate_credentials(), test_create_app_reset_password_env_preserves_api_key(), test_library_auth_user_seed_verify_update_and_rotate(), test_login_rate_limit_and_https_secure_cookie() (+1 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.13
Nodes (16): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+8 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.23
Nodes (6): 3.4. Catalogs & Discovery (`src/keo/catalog.py`, `src/keo/deezer.py`, `src/keo/history.py`), 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "HistoryItem"
Cohesion: 0.16
Nodes (13): Architecture Health & Open Questions, is_due(), HeardCount, HistoryItem, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_after_an_ok_pull_today(), test_not_due_before_the_hour(), test_not_retried_the_same_day_after_an_attempt() (+5 more)

### Community 46 - "pytest"
Cohesion: 0.13
Nodes (27): _check_spotdl(), _coerce(), ConfigError, _load_file(), load_settings(), _one_of(), _require(), _some_of() (+19 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "ConfigError"
Cohesion: 0.16
Nodes (18): apply_choice(), auth_gaps(), _latest_pypi_version(), test_a_normal_format_works_without_a_cookie_file(), test_an_audio_source_can_be_added_and_removed(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete() (+10 more)

### Community 49 - "sync_album_from_deezer"
Cohesion: 0.13
Nodes (16): Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows (+8 more)

### Community 50 - "test_web_auth_api.py"
Cohesion: 0.09
Nodes (14): Surprising Connections, _make_request(), test_create_initial_user_and_verify(), test_first_run_setup_api_and_ytm_hot_reload(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_setup_remember_false_omits_max_age() (+6 more)

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.18
Nodes (8): Luồng C: Lịch sử nghe & Tự động hóa hàng ngày (`Scheduler` trong `history.py` → `ReviewPage.vue`), Scheduler, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull()

### Community 52 - "vue"
Cohesion: 0.07
Nodes (28): vue, vue@^3.5.0, meta, props, app, router, AttentionItem, DashboardData (+20 more)

### Community 53 - ".list_songs"
Cohesion: 0.20
Nodes (17): _move_staged_audio(), list_audio(), scan(), ScanResult, test_list_audio_finds_nested_artist_folders_and_skips_recycle(), test_organize_library_renames_audio_and_lrc_sidecar(), test_read_tags_and_organize_preserve_multiple_artists(), test_scan_clears_deleted_files_and_handles_corrupt_tags() (+9 more)

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.19
Nodes (6): readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "loadReview"
Cohesion: 0.17
Nodes (20): apiDelete(), applyReviewResponse(), bulkDismiss(), bulkDownload(), clearSelection(), followArtist(), hasPendingReviewJobs(), loadReview() (+12 more)

### Community 56 - "Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded"
Cohesion: 0.10
Nodes (16): Prevention, Problem, Solution, Why This Works, yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`, Problem, Related Issues, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded (+8 more)

### Community 57 - "test_web_settings.py"
Cohesion: 0.11
Nodes (7): ScheduledTask, auth_file(), config_file(), page(), test_opus_is_saved_when_the_cookie_file_exists(), test_settings_runs_history_pull_task(), test_settings_shows_scheduled_tasks_and_runs_one()

### Community 58 - "Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)"
Cohesion: 0.20
Nodes (8): Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, test_atomic_write_bytes_falls_back_in_place_for_single_file_bind_mounts()

### Community 59 - "Catalog"
Cohesion: 0.21
Nodes (12): Catalog, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_mood_playlists(), test_moods(), test_playlist() (+4 more)

### Community 62 - "load"
Cohesion: 0.12
Nodes (21): AudioView, _library_missing(), load(), _number(), _Overall, _parse(), reset_cache(), _text() (+13 more)

### Community 63 - ".submit"
Cohesion: 0.15
Nodes (11): fake_download(), test_submit_allow_missing_queues_bookmarked_song_but_skips_owned_with_audio(), test_worker_derives_spotify_url_from_spotify_id_without_youtube_fallback(), test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not(), ok_runner(), spy_runner(), test_worker_run_once_downloads_missing_track_that_already_has_spotify_id(), test_worker_run_once_on_bookmarked_track_preserves_metadata_and_sets_audio() (+3 more)

### Community 65 - "test_web_ui_api.py"
Cohesion: 0.15
Nodes (5): Event, test_record_and_list_events(), test_activity_api_lists_recorded_events(), test_api_dashboard_library_review_activity_and_settings(), test_api_library_detail_handles_spotify_and_404()

### Community 66 - "useSidebarState"
Cohesion: 0.28
Nodes (9): signOut(), syncSidebar(), connectEvents(), disconnectEvents(), useSidebarState(), refreshSidebar(), setReviewCount(), dismissItem() (+1 more)

### Community 67 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.15
Nodes (5): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_ssrf_blocks_cloud_metadata_ips_but_allows_lan_urls(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 68 - "plan_organize"
Cohesion: 0.29
Nodes (6): Luồng D: Quét đĩa, Sắp xếp thư mục & Thùng rác (`scan.py`, `recycle.py`, `routes_library.py`), Filesystem, Media Info, Recycle Bin & System, organize_library(), plan_organize(), format_output_template(), test_plan_organize_prefers_embedded_tags_over_stale_db_artist()

### Community 69 - "4.2. Điểm nghẽn hiệu năng khi Scale (Performance & Scalability Bottlenecks)"
Cohesion: 0.13
Nodes (14): 1.1. Bản chất nghiệp vụ (Domain Identity), 1.2. Các luồng dữ liệu End-to-End cốt lõi, 1. Bản chất nghiệp vụ & Luồng dữ liệu End-to-End, 2.1. Tech Stack & Phiên bản thực tế, 2.2. Kiến trúc dữ liệu SQLite (`data/keo.db`, `LATEST_VERSION = 17`), 2. Kiến trúc kỹ thuật & Ràng buộc bất biến, 4.1. Rủi ro bảo mật (Security Audit), 4.2. Điểm nghẽn hiệu năng khi Scale (Performance & Scalability Bottlenecks) (+6 more)

### Community 70 - "recycle.py"
Cohesion: 0.26
Nodes (16): 3.5. Filesystem Scanner, Audio Info & Recycle Bin (`src/keo/scan.py`, `audio_info.py`, `recycle.py`), cleanup_recycle(), delete_from_recycle(), empty_recycle(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem (+8 more)

### Community 73 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 74 - ".history"
Cohesion: 0.19
Nodes (9): Prevention, Problem, Solution, What Didn't Work, Why This Works, `ytmusicapi` injects OMV/UGC view counts into item `artists`, _parse_duration(), _song() (+1 more)

### Community 75 - "Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`"
Cohesion: 0.33
Nodes (5): Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`, Prevention, Problem, Solution, findScrollParent()

### Community 76 - "test_web_library.py"
Cohesion: 0.08
Nodes (29): Prevention / Guardrail, MBTrack, test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_inserts_and_deduplicates(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_mark_owned_updates_bookmarked_song_in_place(), test_radio_api_resolves_mb_synthetic_id(), _file() (+21 more)

### Community 77 - "sqlite3"
Cohesion: 0.18
Nodes (7): test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_migrate_v16_to_v17_deduplicates_and_restores_album(), test_migrate_v17_to_v18_backfills_file_state_indexes_and_fts_triggers(), test_migrates_v0_db_preserving_rows(), test_migrates_v9_db_to_v10_preserving_rows(), test_settings_runs_search_reindex_task()

### Community 78 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 79 - "normalize"
Cohesion: 0.16
Nodes (20): Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works, _artists_close() (+12 more)

### Community 80 - "ProbeResult"
Cohesion: 0.17
Nodes (8): live_probe(), _probe_one(), ProbeResult, _youtube_dl(), test_live_probe_falls_back_across_probe_urls(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_writes_the_file_and_hides_the_bytes()

### Community 81 - "BrowsePage.vue"
Cohesion: 0.15
Nodes (11): error, loading, Mode, mode, MoodRef, moodSections, PlaylistRef, playlists (+3 more)

### Community 83 - "test_web_search.py"
Cohesion: 0.17
Nodes (3): test_download_api_reports_an_owned_song(), test_search_annotates_library_and_owned_status(), test_search_musicbrainz_returns_albums_and_songs()

### Community 84 - "Windows sandbox hangs `uv run pytest` and blocks Docker or network commands"
Cohesion: 0.50
Nodes (3): Context, Guidance, Windows sandbox hangs `uv run pytest` and blocks Docker or network commands

### Community 85 - "library.py"
Cohesion: 0.20
Nodes (4): services, archive_ids(), drop_track(), track_id()

### Community 86 - "PlaylistRef"
Cohesion: 0.43
Nodes (5): Solution, _mood_playlists_from_browse(), PlaylistRef, test_mood_playlists_from_browse_skips_non_playlist_sections(), _two_row()

### Community 87 - "AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)"
Cohesion: 0.22
Nodes (8): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 89 - "Architecture decisions and invariants from Kéo audit Waves 1 to 3"
Cohesion: 0.29
Nodes (7): 4. Real-Time & Playback UX (Wave 3), Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, When to Apply, Why This Matters

### Community 90 - "`ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves"
Cohesion: 0.33
Nodes (3): Prevention, Problem, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves

### Community 96 - "backup_data"
Cohesion: 0.36
Nodes (5): backup_data(), last_backup_date(), _run_backup(), _run_scheduled_task(), test_backup_data_copies_db_archive_config_and_rotates()

### Community 97 - "checkHistoryNow"
Cohesion: 0.67
Nodes (3): checkHistoryNow(), startPolling(), stopPolling()

### Community 99 - "DownloadResult"
Cohesion: 0.29
Nodes (6): 3.1. SQLite Store & Search Index (`src/keo/library.py`), DownloadResult, test_download_stores_nothing_when_no_file_appears(), test_download_stores_one_new_file(), download(), test_two_title_matches_are_not_saved()

### Community 101 - "sync_watched_playlists"
Cohesion: 0.15
Nodes (13): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists() (+5 more)

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 732 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `apiPostJson()` connect `showError` to `Setup Wizard UI`, `Library Page UI`, `useSidebarState`, `checkHistoryNow`, `CookieGate`, `TrashPage.vue`, `Activity Page UI`, `Review Page UI`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `vue`, `loadReview`, `AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)`, `SongList.vue`, `Frontend Vite & Build Tooling`?**
  _High betweenness centrality (0.131) - this node is a cross-community bridge._
- **Are the 55 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 55 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.025083986562150055 - nodes in this community are weakly interconnected._
- **Why does `Library` connect `Library` to `scan.py`, `.add_to_library`, `Library Queue & Ownership`, `CookieGate`, `Download Worker & Backoff`, `Spotdl`, `config.py`, `app.py`, `main.py`, `Deezer`, `library.py`, `Worker`, `is_authorized`, `Setup Wizard UI`, `test_library.py`, `.get_review`, `AuthUser`, `History Pull Progress Tracker`, `HistoryItem`, `_now`, `sync_album_from_deezer`, `test_web_auth_api.py`, `Background Scheduler Loop`, `.list_songs`, `test_web_settings.py`, `reset_password`, `test_web_ui_api.py`, `plan_organize`, `recycle.py`, `test_web_library.py`, `sqlite3`, `library.py`, `AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)`, `backup_data`, `DownloadResult`, `sync_watched_playlists`?**
  _High betweenness centrality (0.121) - this node is a cross-community bridge._
- **Are the 74 inferred relationships involving `SpotdlSettings` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`SpotdlSettings` has 74 INFERRED edges - model-reasoned connections that need verification._
- **Should `routes_api.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0627147766323024 - nodes in this community are weakly interconnected._