# Graph Report - music_project  (2026-12-10)

## Corpus Check
- 118 files · ~108,313 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: (none) 4, .lock 3, .example 1)

## Summary
- 2225 nodes · 5990 edges · 106 communities (94 shown, 12 thin omitted)
- Extraction: 74% EXTRACTED · 26% INFERRED · 0% AMBIGUOUS · INFERRED: 1580 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e4c4ee95`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- test_web_library.py
- routes_api.py
- SongRow
- .add_to_library
- .enqueue
- Job
- CookieGate
- Download Worker & Backoff
- spotdl_cmd.py
- Review Page UI
- SpotdlSettings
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
- .mark_owned
- Library
- Queue API Tests & Formatting
- Worker
- BrowsePage.vue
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
- is_due
- Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)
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
- Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output
- test_web_settings.py
- Library & Catalog
- Catalog
- 3. Security Controls (Wave 2 — Schema v19)
- api_login
- scan.py
- FakeSpotdl
- run_tracked_subprocess
- conftest.py
- App.vue
- test_trigger_media_refresh_gets_url_and_swallows_errors
- test_web_home.py
- 4.2. Điểm nghẽn hiệu năng khi Scale (Performance & Scalability Bottlenecks)
- recycle.py
- Python Package Manifest
- TrashPage.vue
- catalog.py
- Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`
- MBTrack
- run_tracked_subprocess
- keo
- normalize
- itemKey
- routes_library.py
- FakeYTMusic
- test_web_search.py
- fold_diacritics
- test_spotdl_cmd.py
- 6. Download Pipeline & Fallback Strategy
- classify
- _Logger
- .record_event
- `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves
- syncQueryAndReload
- Kéo (`music_project`) — Complete Project Overview
- test_web_browse.py
- is_synthetic_id
- Job
- backup_data
- test_artist_check_unconfigured_ytm_when_musicbrainz_misses
- SourceBadge.vue
- library.py
- virtualWindow
- sync_watched_playlists
- _sidebar_status
- CatalogError
- test_main.py
- Clock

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
- `5.2. Pipeline Tải xuống & Độ tin cậy (Download Reliability)` --references--> `CookieGate`  [INFERRED]
  DEEP_AUDIT_BENCHMARK.md → src/keo/cookies.py
- `Why This Works` --references--> `resolve_yt_dlp_output()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Prevention` --references--> `_song()`  [INFERRED]
  docs/solutions/integration-issues/ytmusicapi-omv-view-count-in-artists.md → src/keo/catalog.py
- `Prevention` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `What Didn't Work` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (106 total, 12 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.03
Nodes (65): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, allVisibleAlbums, allVisibleRows (+57 more)

### Community 1 - "test_web_library.py"
Cohesion: 0.12
Nodes (25): _file(), test_album_grouping_uses_album_artist_and_trims_payload_with_fts(), test_artist_check_musicbrainz_and_release_group_tracks(), test_card_and_song_show_probed_audio(), test_cover_etag_304_and_local_cache(), test_delete_scope_file_keeps_song_row_as_missing_for_all_kinds(), test_group_albums_merges_local_tracks_into_bookmarked_release_group_and_keeps_small_local_eps(), test_library_album_filters_artist_filter_and_ytm_checks() (+17 more)

### Community 2 - "routes_api.py"
Cohesion: 0.09
Nodes (29): api_library_delete(), api_library_link_song(), api_library_trash(), api_library_trash_delete(), api_library_trash_empty(), api_library_trash_restore(), api_review_undismiss(), api_review_unfollow_artist() (+21 more)

### Community 4 - ".add_to_library"
Cohesion: 0.11
Nodes (17): Prevention / Guardrail, test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_inserts_and_deduplicates(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_mark_owned_updates_bookmarked_song_in_place(), test_scanned_song_cache_and_missing_cleanup(), test_set_audio_cache_preserves_release_group_album_and_track(), test_collect_rows_merges_finished_job_under_different_video_id() (+9 more)

### Community 5 - ".enqueue"
Cohesion: 0.14
Nodes (27): test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_finish_records_the_outcome(), test_housekeep_trims_old_history_and_finished_jobs(), test_requeue_running_after_a_restart(), test_retry_requeues_a_failed_job(), test_dashboard_counts_review_and_jobs() (+19 more)

### Community 6 - "Job"
Cohesion: 0.22
Nodes (11): inside_music(), _bulk_library_items(), _cached_cover(), _delete_song_item(), _indicator(), _known_file(), _live(), _redownload() (+3 more)

### Community 7 - "CookieGate"
Cohesion: 0.14
Nodes (13): 2. Ponytail mode (always on, level: full), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader), 3.3. Cấu hình & CookieGate (`src/keo/config.py`, `src/keo/cookies.py`), 3. Kiểm toán từng phân hệ (Module-by-Module Audit) (+5 more)

### Community 8 - "Download Worker & Backoff"
Cohesion: 0.11
Nodes (37): Prevention, Worker, candidate(), submit(), test_a_premium_job_fails_before_lookup_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned() (+29 more)

### Community 9 - "spotdl_cmd.py"
Cohesion: 0.13
Nodes (11): archive_ids(), drop_track(), track_id(), settings_are_premium(), Candidate, _candidate(), _flag(), parse_save_output() (+3 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (69): apiDelete(), syncSidebar(), refreshSidebar(), activeJobs, allFilteredSelected, applyReviewResponse(), artistAutoQueue, artistInput (+61 more)

### Community 11 - "SpotdlSettings"
Cohesion: 0.23
Nodes (15): 1. Knowledge base first: graphify, Top 10 God Nodes (Most Connected Abstractions), SpotdlSettings, Spotdl, runner(), test_download_exit_zero_without_an_archive_entry_is_not_finished(), test_download_is_finished_when_the_archive_has_the_song(), add_to_archive() (+7 more)

### Community 12 - "routes_settings.py"
Cohesion: 0.19
Nodes (21): Configuration & Cookie Gate, Problem, atomic_write_bytes(), cookie_ready(), is_premium(), _render(), _replace_assignment(), save_charts_country() (+13 more)

### Community 13 - "get_services"
Cohesion: 0.12
Nodes (36): get_services(), api_activity(), api_auth_status(), api_check_cookie(), api_check_updates(), api_library(), api_library_bulk(), api_library_cover() (+28 more)

### Community 14 - "main.py"
Cohesion: 0.09
Nodes (11): Entrypoints & Core Records, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success(), _is_blocked_ip(), _is_blocked_metadata_url() (+3 more)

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
Cohesion: 0.19
Nodes (8): _album_to_rg(), Deezer, test_deezer_artist_release_groups_and_tracks(), fake_fetch(), test_deezer_captures_preview_urls_on_tracks(), test_deezer_rate_limits_bursts(), test_deezer_search_and_error_wrapping(), test_release_group_tracks_promotes_mistagged_multi_track_single()

### Community 19 - "test_youtube_dl.py"
Cohesion: 0.07
Nodes (30): Changes, Diagnosis (Verified on Current Tree), Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification, Prevention, Problem, Related Issues, Solution (+22 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.16
Nodes (25): Solution, require_download(), api_review_bulk_download(), api_download(), api_download_batch(), api_history_pull(), api_history_status(), api_jobs() (+17 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - ".mark_owned"
Cohesion: 0.21
Nodes (16): test_owned_by_audio_path_filename_artist(), test_plan_organize_prefers_embedded_tags_over_stale_db_artist(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(), test_external_api_cover_library_trash_review_and_tasks(), test_delete_refuses_a_path_outside_the_music_folder(), test_delete_video_song_scope_file(), test_delete_video_song_scope_library(), test_download_of_a_song_on_disk_is_409() (+8 more)

### Community 24 - "Library"
Cohesion: 0.05
Nodes (16): 4. Invariants (do not break), 3.1. SQLite Store & Search Index (`src/keo/library.py`), Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms (+8 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.09
Nodes (20): format_job_time(), add_weak_row(), _cookie(), test_a_free_account_is_409(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_an_expired_cookie_is_409_and_the_next_tap_does_not_probe(), test_an_unknown_probe_is_409() (+12 more)

### Community 26 - "Worker"
Cohesion: 0.19
Nodes (11): Luồng B: Tìm kiếm, Bookmark Album & Tải xuống (`SearchPage.vue` / `LibraryPage.vue` → `routes_search.py` / `routes_library.py` / `routes_queue.py` → `Worker` → `Spotdl` / `yt-dlp` → `Library`), 2. Worker Staging, Retries & Process Lifecycle (Wave 2 — Schema v19), Symptoms, Solution, _is_provider_error(), _move_staged_audio(), list_audio(), fetch_lrclib_lrc() (+3 more)

### Community 27 - "BrowsePage.vue"
Cohesion: 0.08
Nodes (25): added, adding, addToLibrary(), brokenCovers, download(), loading, playingKey, queued (+17 more)

### Community 28 - "test_cookies.py"
Cohesion: 0.33
Nodes (14): ProbeResult, cookie(), gate(), premium_info(), Script, test_bitrate_disable_is_premium(), test_cookie_mtime_change_invalidates_expired_cache(), test_expired_sticks_until_check() (+6 more)

### Community 29 - "is_authorized"
Cohesion: 0.09
Nodes (13): Luồng A: Onboarding & Xác thực phiên (`SetupPage.vue` / `LoginPage.vue` → `routes_api.py` → `auth.py` → `library.py`), 8. Authentication, Onboarding & Security, create_app(), spa_index(), _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized() (+5 more)

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.10
Nodes (26): @iconify-json/lucide, @nuxt/ui, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-router, vue-tsc (+18 more)

### Community 31 - "test_history.py"
Cohesion: 0.33
Nodes (14): plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing(), test_multiple_unowned_songs_are_all_added_to_review(), test_owned_song_is_skipped() (+6 more)

### Community 32 - "Setup Wizard UI"
Cohesion: 0.08
Nodes (33): 3. Project map, 10. Frontend SPA (`ui/src/`), Settings, apiGet(), apiPostForm(), apiPostJson(), handleResponse(), parseErrorDetail() (+25 more)

### Community 33 - "routes_browse.py"
Cohesion: 0.17
Nodes (13): charts_country_label(), edition_flags(), annotate_songs(), song_json(), api_review_candidates(), api_charts(), api_mood(), api_moods() (+5 more)

### Community 34 - "CatalogError"
Cohesion: 0.23
Nodes (3): MoodRef, FakeCatalog, test_moods()

### Community 35 - "test_library.py"
Cohesion: 0.13
Nodes (16): test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_migrate_v16_to_v17_deduplicates_and_restores_album(), test_migrate_v17_to_v18_backfills_file_state_indexes_and_fts_triggers(), test_migrate_v19_to_v20_rebuilds_fts_remove_diacritics_2(), test_migrates_v0_db_preserving_rows() (+8 more)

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
Cohesion: 0.21
Nodes (15): 3.7. Frontend SPA (`ui/src/**`), addReleaseGroupToLibrary(), addRgTrackToLibrary(), checkRowAlbum(), downloadAlbumMissing(), downloadAlbumTrack(), downloadRow(), libraryMenuItems (+7 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.13
Nodes (15): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+7 more)

### Community 41 - "AuthUser"
Cohesion: 0.13
Nodes (14): AuthUser, hash_password(), _now(), _row_to_auth_user(), _validate_credentials(), session_value(), test_token_free_auth_helpers_sessions_and_lockout_reset(), _make_request() (+6 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.13
Nodes (16): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+8 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.30
Nodes (6): 3.4. Catalogs & Discovery (`src/keo/catalog.py`, `src/keo/deezer.py`, `src/keo/history.py`), 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "is_due"
Cohesion: 0.13
Nodes (12): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), is_due(), HeardCount, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_after_an_ok_pull_today(), test_not_due_before_the_hour() (+4 more)

### Community 45 - "Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)"
Cohesion: 0.15
Nodes (9): services, Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works (+1 more)

### Community 46 - "pytest"
Cohesion: 0.17
Nodes (21): load_settings(), env(), test_bad_setting_is_named(), test_charts_country_validation_and_persistence(), test_concurrent_config_writes_preserve_all_updates(), test_data_dir_browser_json_takes_precedence_over_ytm_auth(), test_defaults_suit_a_regular_account(), test_example_file_matches_the_defaults() (+13 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "SpotdlSettings"
Cohesion: 0.12
Nodes (24): apply_choice(), _blank(), _check_spotdl(), _coerce(), ConfigError, _load_file(), _one_of(), _require() (+16 more)

### Community 49 - "sync_album_from_deezer"
Cohesion: 0.17
Nodes (15): Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows (+7 more)

### Community 50 - "test_web_auth_api.py"
Cohesion: 0.16
Nodes (11): Surprising Connections, _make_request(), test_create_initial_user_and_verify(), test_first_run_setup_api_and_ytm_hot_reload(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_setup_remember_false_omits_max_age() (+3 more)

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.21
Nodes (7): Scheduler, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull()

### Community 52 - "vue"
Cohesion: 0.07
Nodes (26): vue, vue@^3.5.0, app, router, AttentionItem, DashboardData, data, error (+18 more)

### Community 53 - "3.6. Web API & Authentication (`src/keo/web/app.py`, `auth.py`, `deps.py`, `routes_*.py`)"
Cohesion: 0.27
Nodes (10): 3.6. Web API & Authentication (`src/keo/web/app.py`, `auth.py`, `deps.py`, `routes_*.py`), add_library_track(), _catalog_http_error(), check_artist_releases(), check_song_album(), download_spotify(), download_video(), _matching_jobs() (+2 more)

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.19
Nodes (6): readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "json"
Cohesion: 0.13
Nodes (14): auth_gaps(), _is_oauth(), _default_fetch(), check_package_updates(), _latest_pypi_version(), _pkg_version(), run_health_checks(), test_blank_browser_header_counts_as_missing() (+6 more)

### Community 56 - "Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output"
Cohesion: 0.12
Nodes (11): Prevention, Problem, Solution, Why This Works, yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`, Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output, Problem, Related Issues (+3 more)

### Community 57 - "test_web_settings.py"
Cohesion: 0.09
Nodes (12): ScheduledTask, test_history_pull_triggers_background_pull(), auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_writes_the_file_and_hides_the_bytes() (+4 more)

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "Catalog"
Cohesion: 0.13
Nodes (13): HistoryItem, PlaylistRef, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_mood_playlists(), test_mood_playlists_from_browse_skips_non_playlist_sections() (+5 more)

### Community 60 - "3. Security Controls (Wave 2 — Schema v19)"
Cohesion: 0.15
Nodes (9): 3. Security Controls (Wave 2 — Schema v19), Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, When to Apply, Why This Matters, reset_password() (+1 more)

### Community 61 - "api_login"
Cohesion: 0.14
Nodes (16): 4.1. Rủi ro bảo mật (Security Audit), SetupAlreadyCompleteError, api_login(), api_setup(), api_update_credentials(), CredentialsRequest, _is_https(), _login_failures() (+8 more)

### Community 62 - "scan.py"
Cohesion: 0.05
Nodes (59): Luồng D: Quét đĩa, Sắp xếp thư mục & Thùng rác (`scan.py`, `recycle.py`, `routes_library.py`), Filesystem, Media Info, Recycle Bin & System, AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number() (+51 more)

### Community 63 - "FakeSpotdl"
Cohesion: 0.17
Nodes (7): DownloadResult, Lookup, tail(), FakeSpotdl, test_tail_keeps_the_last_40_lines(), test_run_health_checks_api_key_length(), test_download_stores_nothing_when_no_file_appears()

### Community 64 - "run_tracked_subprocess"
Cohesion: 0.18
Nodes (4): Paths, _prepare_home(), run_tracked_subprocess(), paths()

### Community 65 - "conftest.py"
Cohesion: 0.20
Nodes (12): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+4 more)

### Community 66 - "App.vue"
Cohesion: 0.13
Nodes (16): 4. Real-Time & Playback UX (Wave 3), navItems, { reviewCount, activeJobsCount, settingsWarn, refreshSidebar, disconnectEvents }, route, router, signOut(), activeJobsCount, connectEvents() (+8 more)

### Community 67 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.15
Nodes (5): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_ssrf_blocks_cloud_metadata_ips_but_allows_lan_urls(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 68 - "test_web_home.py"
Cohesion: 0.18
Nodes (5): _open(), test_auth_gap_shows_the_settings_sentence(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning(), test_api_library_detail_handles_spotify_and_404()

### Community 69 - "4.2. Điểm nghẽn hiệu năng khi Scale (Performance & Scalability Bottlenecks)"
Cohesion: 0.14
Nodes (13): 1.1. Bản chất nghiệp vụ (Domain Identity), 1.2. Các luồng dữ liệu End-to-End cốt lõi, 1. Bản chất nghiệp vụ & Luồng dữ liệu End-to-End, 2.1. Tech Stack & Phiên bản thực tế, 2.2. Kiến trúc dữ liệu SQLite (`data/keo.db`, `LATEST_VERSION = 17`), 2.3. Các ràng buộc bất biến (System Invariants — Không được phép phá vỡ), 2. Kiến trúc kỹ thuật & Ràng buộc bất biến, 5.1. Kiến trúc dữ liệu, Lưu trữ & Đồng bộ thư viện (+5 more)

### Community 70 - "recycle.py"
Cohesion: 0.26
Nodes (16): 3.5. Filesystem Scanner, Audio Info & Recycle Bin (`src/keo/scan.py`, `audio_info.py`, `recycle.py`), cleanup_recycle(), delete_from_recycle(), empty_recycle(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem (+8 more)

### Community 73 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 74 - "catalog.py"
Cohesion: 0.20
Nodes (7): Solution, _add(), _parse_duration(), _song(), _songs(), SongRow, test_song_filters_ytmusic_view_counts_from_artists()

### Community 75 - "Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`"
Cohesion: 0.25
Nodes (7): Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`, Prevention, Problem, Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 76 - "MBTrack"
Cohesion: 0.22
Nodes (8): 4. Backend Modules Reference (`src/keo/`), Music Catalogs, DeezerError, MBTrack, ReleaseGroup, FakeMusicBrainz, test_bookmark_track_and_album_assign_synthetic_mb_id_and_download_bookmarked_video(), test_sync_album_from_deezer_matches_local_album_and_avoids_featured_artist_dupes()

### Community 78 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 79 - "normalize"
Cohesion: 0.14
Nodes (21): Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works, _artists_close() (+13 more)

### Community 80 - "itemKey"
Cohesion: 0.33
Nodes (6): allVisibleSelected, isSelected(), itemKey(), selectedAlbumTracks, statusDotClass(), toggleSelected()

### Community 81 - "routes_library.py"
Cohesion: 0.16
Nodes (20): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), AddAlbumRequest, AddAlbumTrack, AddTrackRequest, _collect_rows(), _groups(), _is_single_release(), _is_upgradable() (+12 more)

### Community 83 - "test_web_search.py"
Cohesion: 0.15
Nodes (3): test_download_api_reports_an_owned_song(), test_search_annotates_library_and_owned_status(), test_search_musicbrainz_returns_albums_and_songs()

### Community 84 - "fold_diacritics"
Cohesion: 0.20
Nodes (8): Prevention, Problem, Related, Root Cause, Solution, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search, fold_diacritics(), _matches()

### Community 85 - "test_spotdl_cmd.py"
Cohesion: 0.31
Nodes (13): build_args(), _button_settings(), _parse_spotdl(), test_a_free_format_omits_the_cookie_file(), test_bitrate_disable_passes_the_cookie_file(), test_download_args_always_keep_the_library_rules(), test_operator_choices_are_passed(), test_optional_flags_are_left_out_by_default() (+5 more)

### Community 86 - "6. Download Pipeline & Fallback Strategy"
Cohesion: 0.15
Nodes (8): 3.2. Download Worker, spotDL & yt-dlp Pipeline (`src/keo/jobs.py`, `spotdl_cmd.py`, `youtube_dl.py`, `match.py`, `archive.py`), 6. Download Pipeline & Fallback Strategy, Problem, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms, What Didn't Work, Why This Works, test_queue_error_does_not_kill_the_worker()

### Community 87 - "classify"
Cohesion: 0.17
Nodes (9): classify(), live_probe(), _probe_one(), _youtube_dl(), test_a_broken_probe_is_unknown(), test_any_other_format_list_is_free(), test_format_141_or_774_is_premium(), test_live_probe_falls_back_across_probe_urls() (+1 more)

### Community 89 - ".record_event"
Cohesion: 0.25
Nodes (7): Event, test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not(), ok_runner(), spy_runner(), test_record_and_list_events(), test_activity_api_lists_recorded_events(), test_api_dashboard_library_review_activity_and_settings()

### Community 90 - "`ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves"
Cohesion: 0.13
Nodes (10): Prevention, Problem, Solution, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves, Prevention, Problem, What Didn't Work, Why This Works (+2 more)

### Community 91 - "syncQueryAndReload"
Cohesion: 0.20
Nodes (10): clearArtistFilter(), filterByArtist(), onSearchInput(), onSortChange(), openArtistCheck(), primaryArtistName(), rowMenuItems(), setFilter() (+2 more)

### Community 92 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.33
Nodes (6): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 5. Data Model & SQLite Schema (`src/keo/library.py`), 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview

### Community 93 - "test_web_browse.py"
Cohesion: 0.20
Nodes (3): test_browse_api_needs_the_token(), test_radio_and_playlist_annotate_library_ownership_and_active_jobs(), test_radio_api_resolves_mb_synthetic_id()

### Community 94 - "is_synthetic_id"
Cohesion: 0.29
Nodes (6): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, is_synthetic_id()

### Community 96 - "backup_data"
Cohesion: 0.43
Nodes (4): backup_data(), last_backup_date(), _run_backup(), test_backup_data_copies_db_archive_config_and_rotates()

### Community 99 - "library.py"
Cohesion: 0.14
Nodes (10): 4.2. Điểm nghẽn hiệu năng khi Scale (Performance & Scalability Bottlenecks), 4.3. Danh sách Edge Cases & Lỗi đồng bộ dữ liệu thực tế, 4. Rủi ro bảo mật, hiệu năng & Edge cases, _artist_in_filename(), _artist_tokens(), _artists_overlap(), _row_to_song(), Song (+2 more)

### Community 100 - "virtualWindow"
Cohesion: 0.67
Nodes (3): albumWindow, rowWindow, virtualWindow()

### Community 101 - "sync_watched_playlists"
Cohesion: 0.15
Nodes (14): Luồng C: Lịch sử nghe & Tự động hóa hàng ngày (`Scheduler` trong `history.py` → `ReviewPage.vue`), sync_followed_artists(), sync_watched_playlists(), FollowedArtist, WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues() (+6 more)

### Community 102 - "_sidebar_status"
Cohesion: 0.22
Nodes (8): _sidebar_status(), api_dashboard(), api_events(), event_stream(), api_nav_counts(), api_settings(), _json_safe(), _sse_snapshot()

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 741 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `test_web_library.py`, `.add_to_library`, `.enqueue`, `Download Worker & Backoff`, `spotdl_cmd.py`, `SpotdlSettings`, `main.py`, `.mark_owned`, `Worker`, `is_authorized`, `Setup Wizard UI`, `test_library.py`, `.get_review`, `AuthUser`, `History Pull Progress Tracker`, `is_due`, `test_web_auth_api.py`, `Background Scheduler Loop`, `json`, `test_web_settings.py`, `3. Security Controls (Wave 2 — Schema v19)`, `scan.py`, `FakeSpotdl`, `conftest.py`, `recycle.py`, `normalize`, `test_web_search.py`, `.record_event`, `Job`, `backup_data`, `library.py`, `sync_watched_playlists`?**
  _High betweenness centrality (0.134) - this node is a cross-community bridge._
- **Are the 56 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 56 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02702702702702703 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `Setup Wizard UI` to `Library Page UI`, `App.vue`, `showError`, `TrashPage.vue`, `Activity Page UI`, `SpotdlSettings`, `Review Page UI`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `vue`, `BrowsePage.vue`?**
  _High betweenness centrality (0.119) - this node is a cross-community bridge._
- **Are the 74 inferred relationships involving `SpotdlSettings` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`SpotdlSettings` has 74 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_web_library.py` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._