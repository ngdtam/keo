# Graph Report - music_project  (2026-12-18)

## Corpus Check
- 110 files · ~133,959 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 5, .lock 3, .ico 2)

## Summary
- 2587 nodes · 6589 edges · 111 communities (101 shown, 10 thin omitted)
- Extraction: 76% EXTRACTED · 24% INFERRED · 0% AMBIGUOUS · INFERRED: 1568 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c841fe81`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- _now
- TrashPage.vue
- .get_review
- SetupPage.vue
- test_web_library.py
- ._process_youtube
- DeezerTrack
- test_jobs.py
- recycle.py
- Review Page UI
- test_unconfigured_catalog_raises_and_hot_reloads_with_use
- scan.py
- HistoryItem
- syncQueryAndReload
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- is_authorized
- config.py
- GitHub Publish Workflow
- Queue & History API Routes
- Project Docs & Feature Inventory
- GlobalSearchModal.vue
- Library
- Queue API Tests & Formatting
- test_history.py
- SongList.vue
- SpotdlSettings
- run_pull
- Frontend Vite & Build Tooling
- test_trigger_media_refresh_gets_url_and_swallows_errors
- .mark_owned
- 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu
- .submit
- api.ts
- ._process_youtube
- on
- api_login
- showError
- keo
- conftest.py
- Activity Page UI
- run_pull
- json
- routes_library.py
- pytest
- Frontend TypeScript Config
- classify
- youtube_dl.py
- library.py
- BrowsePage.vue
- Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)
- deps.py
- Playwright E2E Tests
- test_web_auth_api.py
- Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode
- test_web_settings.py
- Library & Catalog
- Request
- App.vue
- test_web_browse.py
- Kéo (`music_project`) — Complete Project Overview
- Worker
- get_services
- test_catalog.py
- .create_initial_user
- Viewbox
- backup_data
- test_worker_persistent_retry_survives_restart_and_honors_job_format
- vue
- Python Package Manifest
- sqlite-fts5-vietnamese-diacritics-and-d-stroke.md
- code/KeoLogo.vue
- test_youtube_dl.py
- AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)
- Catalog
- .record_event
- AuthUser
- routes_api.py
- main.py
- .history
- Deezer
- test_web_home.py
- normalize
- sync_album_from_deezer
- .run_once
- fetch_lrclib_lrc
- download_youtube_audio
- Plan: Fix 4 Windows Path Failures in Baseline Pytest
- findScrollParent
- Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed
- .set_audio_cache
- test_web_library.py
- keo
- app.py
- FakeYTMusic
- delete
- audit-waves-1-to-3-architecture-and-tradeoffs.md
- test_embed_cover_art_supports_containers_and_guards_invalid_inputs
- test_token_free_auth_helpers_sessions_and_lockout_reset
- CatalogError
- test_ytmusicapi_errors_become_catalog_errors
- inside_music
- KeoLogo.tsx
- Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)
- virtualWindow
- loadDetail
- test_match_deezer_track_falls_back_to_album_artist_for_compilation

## God Nodes (most connected - your core abstractions)
1. `Library` - 178 edges
2. `get_services()` - 97 edges
3. `Worker` - 72 edges
4. `SpotdlSettings` - 65 edges
5. `apiPostJson()` - 55 edges
6. `Catalog` - 51 edges
7. `normalize()` - 47 edges
8. `ConfigError` - 44 edges
9. `run_pull()` - 36 edges
10. `CookieGate` - 32 edges

## Surprising Connections (you probably didn't know these)
- `E. Lịch Tự Động, Tích Hợp & Bảo Mật` --references--> `Scheduler`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/history.py
- `Prevention` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `What Didn't Work` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `1. Bản Chất & Triết Lý Sản Phẩm` --references--> `clean_title()`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/match.py
- `Why This Works` --references--> `_artists_close()`  [INFERRED]
  docs/solutions/logic-errors/mv-title-cleaning-without-breaking-editions-or-db-keys.md → src/keo/match.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (111 total, 10 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.02
Nodes (85): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumCoverSrc(), albumDetailOpen, albumSections (+77 more)

### Community 1 - "_now"
Cohesion: 0.18
Nodes (5): _now(), test_migrate_v20_to_v21_creates_artist_covers_and_upserts(), test_requeue_running_after_a_restart(), test_collect_rows_merges_mid_download_spotify_candidate_with_bookmarked_song(), test_queued_and_running_jobs_not_counted_as_missing_and_detail_keeps_jobs()

### Community 2 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 3 - ".get_review"
Cohesion: 0.11
Nodes (26): sync_followed_artists(), sync_watched_playlists(), ReviewRow, SongRow, test_close_match_review_downloads_and_clears_review(), test_run_pull_skips_and_clears_owned_compilation_subsequence_track(), test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue() (+18 more)

### Community 4 - "SetupPage.vue"
Cohesion: 0.09
Nodes (21): authFile, AuthStatusResponse, checking, confirmPassword, cookieFile, createAccount(), hasPremium, headersRaw (+13 more)

### Community 5 - "test_web_library.py"
Cohesion: 0.11
Nodes (36): test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_retry_requeues_a_failed_job(), test_plan_organize_prefers_embedded_tags_over_stale_db_artist(), test_external_api_cover_library_trash_review_and_tasks() (+28 more)

### Community 6 - "._process_youtube"
Cohesion: 0.13
Nodes (23): Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works, clean_title() (+15 more)

### Community 7 - "DeezerTrack"
Cohesion: 0.06
Nodes (33): Prevention / Guardrail, DeezerAlbum, DeezerTrack, release_group_tracks(), search_tracks(), test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_deduplicates_deezer_single_onto_owned_album_track(), test_add_to_library_inserts_and_deduplicates() (+25 more)

### Community 8 - "test_jobs.py"
Cohesion: 0.17
Nodes (16): submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned(), test_owned_song_is_not_queued(), test_retry_requeues_job_and_succeeds(), test_started_worker_runs_the_queue() (+8 more)

### Community 9 - "recycle.py"
Cohesion: 0.06
Nodes (32): main(), _read_embedded_lyrics(), sync_lrc_to_audio(), cleanup_recycle(), delete_from_recycle(), empty_recycle(), _ensure_ignore_markers(), list_recycle() (+24 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (64): syncSidebar(), refreshSidebar(), activeJobs, allFilteredSelected, applyReviewResponse(), artistAutoQueue, artistInput, brokenThumbs (+56 more)

### Community 11 - "test_unconfigured_catalog_raises_and_hot_reloads_with_use"
Cohesion: 0.18
Nodes (8): _add(), _songs(), test_moods(), test_playlist(), test_radio(), test_search_returns_songs_with_a_video(), test_suggestions(), test_unconfigured_catalog_raises_and_hot_reloads_with_use()

### Community 12 - "scan.py"
Cohesion: 0.05
Nodes (60): Filesystem, Media Info, Recycle Bin & System, AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall (+52 more)

### Community 13 - "HistoryItem"
Cohesion: 0.20
Nodes (10): HeardCount, ScheduledTask, HistoryItem, test_count_recent_counts_today_yesterday_and_this_week(), test_count_today_counts_only_today(), test_failed_pull_is_not_an_ok_pull(), test_run_health_checks_reports_music_tools_and_pull(), test_history_pull_triggers_background_pull() (+2 more)

### Community 14 - "syncQueryAndReload"
Cohesion: 0.17
Nodes (13): clearArtistFilter(), clearSearchFilter(), defaultSortOrder(), filterByArtist(), onArtistRowSelect(), onSortChange(), openArtistCheck(), openArtistFromList() (+5 more)

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.07
Nodes (40): apiPostJson(), accountUsername, activeSection, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey() (+32 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.05
Nodes (38): AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addAlbumToLibrary(), addedAlbum, addedTrackIds (+30 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.04
Nodes (41): audioEl, breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, currentTime (+33 more)

### Community 18 - "is_authorized"
Cohesion: 0.21
Nodes (8): 3. Security Controls (Wave 2 — Schema v19), _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized(), session_value(), require_api(), test_auth_helpers_api_key_sources_rotation_and_session_isolation()

### Community 19 - "config.py"
Cohesion: 0.13
Nodes (27): Configuration & Cookie Gate, Problem, atomic_write_bytes(), _blank(), _check_spotdl(), _coerce(), cookie_ready(), is_premium() (+19 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.06
Nodes (34): GH_TOKEN, jobs, publish, test, name, on, push, permissions (+26 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.15
Nodes (27): require_download(), api_cancel_job(), api_clear_failed_jobs(), api_download(), api_download_batch(), api_history_pull(), api_history_status(), api_jobs() (+19 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "GlobalSearchModal.vue"
Cohesion: 0.06
Nodes (34): addAlbum(), added, adding, addSong(), brokenCovers, catalogAlbums, catalogArtists, CatalogSearchResponse (+26 more)

### Community 24 - "Library"
Cohesion: 0.05
Nodes (15): Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work, Why This Works (+7 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.08
Nodes (17): WatchedPlaylist, format_job_time(), add_weak_row(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_api_downloads_batch_queues_missing_skips_owned_and_caps_size(), test_job_time_uses_the_configured_zone(), test_jobs_api_hides_pull_facts_when_they_were_not_stored() (+9 more)

### Community 26 - "test_history.py"
Cohesion: 0.23
Nodes (19): is_due(), plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing() (+11 more)

### Community 27 - "SongList.vue"
Cohesion: 0.13
Nodes (17): Detaching HTMLAudioElement handlers before teardown and avoiding retrying Playwright assertions for transient toasts, Prevention / Guardrail, Problem, Root Cause, Solution, added, adding, addToLibrary() (+9 more)

### Community 28 - "SpotdlSettings"
Cohesion: 0.13
Nodes (30): Top 10 God Nodes (Most Connected Abstractions), SpotdlSettings, _cookie_mtime(), CookieGate, ProbeResult, Clock, cookie(), gate() (+22 more)

### Community 29 - "run_pull"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.10
Nodes (25): @iconify-json/material-symbols, @nuxt/ui, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-tsc, dependencies (+17 more)

### Community 31 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.15
Nodes (5): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_ssrf_blocks_cloud_metadata_ips_but_allows_lan_urls(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 32 - ".mark_owned"
Cohesion: 0.11
Nodes (29): Problem, _artist_in_filename(), test_add_to_library_and_mark_owned_prune_matching_review_rows(), test_artists_overlap_avoids_false_positives(), test_finish_records_the_outcome(), test_fresh_db_sets_user_version_and_columns(), test_is_owned_matches_diacritics_bilingual_and_stage_names(), test_is_owned_matches_mv_title_against_clean_song() (+21 more)

### Community 33 - "3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu"
Cohesion: 0.07
Nodes (26): 1. Bản Chất & Triết Lý Sản Phẩm, 1. Vì Sao "Cây Kéo Hướng Xuống" Là Ý Tưởng Cực Kỳ Đắt Giá?, 2. Quy Tắc Hình Học Bắt Buộc (Tránh Các Cạm Bẫy Khi Vẽ Kéo Dựng Đứng), 2. Toàn Bộ Tính Năng & Luồng Sử Dụng, 3. Kiến Trúc & Hệ Thống Giao Diện Hiện Tại, 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu, 4. Bảng So Sánh Chọn Lựa, 5. Quy Chuẩn Lockup, Màu Sắc & Biến Thể Kích Thước (+18 more)

### Community 34 - ".submit"
Cohesion: 0.08
Nodes (12): test_compilation_download_enriches_via_file_album_tag_and_syncs_canonical_metadata(), test_edition_flagged_and_direct_youtube_skip_ytm_swap_and_deezer_enrichment(), test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match(), release_group_tracks(), search_tracks(), test_submit_allow_missing_queues_bookmarked_song_but_skips_owned_with_audio(), test_youtube_embeds_cover_art_before_refresh_unless_skip_album_art(), test_youtube_fallback_embeds_plain_lyrics_before_refresh_when_no_synced() (+4 more)

### Community 35 - "api.ts"
Cohesion: 0.12
Nodes (23): 3. Project map, 10. Frontend SPA (`ui/src/`), Settings, apiDelete(), apiGet(), apiPostForm(), handleResponse(), parseErrorDetail() (+15 more)

### Community 36 - "._process_youtube"
Cohesion: 0.15
Nodes (10): 2. Worker Retries, Backoff & Process Lifecycle (Wave 2 — Schema v19; updated for yt-dlp-only Worker), 4. Real-Time & Playback UX (Wave 3), Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, When to Apply, Why This Matters (+2 more)

### Community 37 - "on"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - "api_login"
Cohesion: 0.19
Nodes (14): api_login(), api_setup(), api_update_credentials(), CredentialsRequest, _is_https(), _login_failures(), LoginRequest, _recent_failures() (+6 more)

### Community 39 - "showError"
Cohesion: 0.12
Nodes (27): addReleaseGroupToLibrary(), addRgTrackToLibrary(), allVisibleSelected, checkRowAlbum(), deleteSlideoverTrack(), downloadAlbumMissing(), downloadAlbumTrack(), downloadRow() (+19 more)

### Community 40 - "keo"
Cohesion: 0.22
Nodes (9): path, required, env_file, image, ports, restart, user, volumes (+1 more)

### Community 41 - "conftest.py"
Cohesion: 0.08
Nodes (14): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+6 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.10
Nodes (24): ActivityResponse, cancelJob(), cancellingId, clearFailedJobs(), clearingFailed, error, hasFailedJobs, history (+16 more)

### Community 43 - "run_pull"
Cohesion: 0.12
Nodes (11): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), Scheduler, HistoryPull, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day() (+3 more)

### Community 44 - "json"
Cohesion: 0.14
Nodes (17): apply_choice(), auth_gaps(), _latest_pypi_version(), test_a_normal_format_works_without_a_cookie_file(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete(), test_generate_lrc_can_be_toggled_directly() (+9 more)

### Community 45 - "routes_library.py"
Cohesion: 0.09
Nodes (44): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), synthetic_dz_id(), add_library_album(), add_library_track(), AddAlbumRequest, AddAlbumTrack, AddTrackRequest, _artist_group_key() (+36 more)

### Community 46 - "pytest"
Cohesion: 0.15
Nodes (26): Diagnosis (Verified on Current Tree), ConfigError, _is_oauth(), load_settings(), _require(), _zone(), env(), test_bad_setting_is_named() (+18 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "classify"
Cohesion: 0.08
Nodes (16): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker, classify(), live_probe(), _Logger (+8 more)

### Community 49 - "youtube_dl.py"
Cohesion: 0.08
Nodes (13): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, clear_embedded_lyrics(), embed_cover_art(), embed_lyrics(), is_synced_lrc() (+5 more)

### Community 50 - "library.py"
Cohesion: 0.11
Nodes (6): DownloadConfig, ChartArtistRef, MoodRef, check_package_updates(), _start_thread(), test_check_package_updates_compares_pypi_versions()

### Community 51 - "BrowsePage.vue"
Cohesion: 0.10
Nodes (15): artists, brokenThumbs, ChartArtistRef, error, isMoodDetail, loading, Mode, mode (+7 more)

### Community 52 - "Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)"
Cohesion: 0.15
Nodes (9): services, Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works (+1 more)

### Community 53 - "deps.py"
Cohesion: 0.18
Nodes (10): charts_country_label(), is_synthetic_id(), song_json(), api_charts(), api_mood(), api_moods(), api_playlist(), api_radio() (+2 more)

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.17
Nodes (8): readToken(), signIn(), readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "test_web_auth_api.py"
Cohesion: 0.18
Nodes (4): FakeSpotdl, _make_request(), test_library_migrates_v6_to_v7_with_auth_user(), test_run_health_checks_api_key_length()

### Community 56 - "Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode"
Cohesion: 0.33
Nodes (5): Prevention, Problem, Root Cause, Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode, Solution

### Community 57 - "test_web_settings.py"
Cohesion: 0.09
Nodes (6): auth_file(), config_file(), page(), test_current_premium_choice_without_a_cookie_file_is_shown(), test_opus_is_saved_when_the_cookie_file_exists(), test_api_library_detail_handles_spotify_and_404()

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "Request"
Cohesion: 0.13
Nodes (22): _pkg_version(), run_health_checks(), _sidebar_status(), api_activity(), api_auth_status(), api_dashboard(), api_events(), event_stream() (+14 more)

### Community 60 - "App.vue"
Cohesion: 0.06
Nodes (34): appearance, AppearanceMode, applyAppearance(), displayUsername, footerNavItems, isAuthScreen, navItems, {
  reviewCount,
  activeJobsCount,
  settingsWarn,
  username,
  searchOpen,
  openSearch,
  refreshSidebar,
  disconnectEvents,
} (+26 more)

### Community 62 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.33
Nodes (6): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 5. Data Model & SQLite Schema (`src/keo/library.py`), 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview

### Community 63 - "Worker"
Cohesion: 0.18
Nodes (5): 6. Download Pipeline & Fallback Strategy, Worker, terminate_active_youtube(), test_queue_error_does_not_kill_the_worker(), test_worker_pause_resume_and_cancel_queued_job()

### Community 64 - "get_services"
Cohesion: 0.14
Nodes (21): browser_json_from_cookies_txt(), get_services(), require_page(), api_check_cookie(), api_library_bulk(), api_library_redownload_missing(), api_library_save_lyrics(), api_library_upgrade_all() (+13 more)

### Community 65 - "test_catalog.py"
Cohesion: 0.24
Nodes (10): Solution, _best_thumb(), _mood_playlists_from_browse(), PlaylistRef, test_charts_are_vietnam_playlists(), test_charts_full_extracts_thumbnails_and_artists(), test_mood_playlists(), test_mood_playlists_from_browse_extracts_thumbnail_and_subtitle() (+2 more)

### Community 66 - ".create_initial_user"
Cohesion: 0.29
Nodes (3): SetupAlreadyCompleteError, test_login_rate_limit_and_https_secure_cookie(), test_logout_revokes_session_spray_limit_query_toggle_and_origin_csrf()

### Community 67 - "Viewbox"
Cohesion: 0.31
Nodes (10): OuterGrooveLoop, ScissorBladeLeft, ScissorBladeRight, SpindleCore, Viewbox, VinylGroove1, VinylGroove2, VinylGroove3 (+2 more)

### Community 68 - "backup_data"
Cohesion: 0.47
Nodes (3): backup_data(), last_backup_date(), test_backup_data_copies_db_config_and_rotates()

### Community 69 - "test_worker_persistent_retry_survives_restart_and_honors_job_format"
Cohesion: 0.20
Nodes (5): test_synced_lrc_download_also_embeds_plain_lyrics(), test_worker_persistent_retry_survives_restart_and_honors_job_format(), ok_yt(), test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success(), fail_yt()

### Community 70 - "vue"
Cohesion: 0.06
Nodes (31): vue, vue-router, vue-router@^4.5.0, meta, props, sourceKind, app, router (+23 more)

### Community 73 - "sqlite-fts5-vietnamese-diacritics-and-d-stroke.md"
Cohesion: 0.22
Nodes (8): Prevention, Problem, Related, Root Cause, Solution, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search, _matches(), _matches_scope()

### Community 74 - "code/KeoLogo.vue"
Cohesion: 0.22
Nodes (8): accentFill, cssHeight, grooveWidth, markTransform, numericSize, Props, props, viewBox

### Community 75 - "test_youtube_dl.py"
Cohesion: 0.10
Nodes (23): Prevention, Problem, Solution, Why This Works, yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`, build_yt_dlp_args(), format_output_template(), resolve_yt_dlp_output() (+15 more)

### Community 76 - "AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)"
Cohesion: 0.25
Nodes (7): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 77 - "Catalog"
Cohesion: 0.18
Nodes (13): Surprising Connections, Catalog, test_catalog_serializes_concurrent_calls(), test_browser_json_from_cookies_txt_parses_httponly_and_validates(), test_create_initial_user_and_verify(), test_first_run_setup_api_and_ytm_hot_reload(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret() (+5 more)

### Community 78 - ".record_event"
Cohesion: 0.20
Nodes (8): Event, test_worker_cancel_running_job_skips_retry_and_failure_callback(), test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not(), ok_runner(), spy_runner(), test_record_and_list_events(), test_activity_api_lists_recorded_events(), test_api_dashboard_library_review_activity_and_settings()

### Community 79 - "AuthUser"
Cohesion: 0.26
Nodes (7): AuthUser, hash_password(), _row_to_auth_user(), _validate_credentials(), test_v7_migrated_user_login_without_token_backfills_session_secret(), test_create_app_reset_password_env_preserves_api_key(), test_library_auth_user_seed_verify_update_and_rotate()

### Community 80 - "routes_api.py"
Cohesion: 0.09
Nodes (30): api_check_updates(), api_library_link_song(), api_library_organize(), api_library_organize_preview(), api_library_rescan(), api_library_trash_restore(), api_review_bulk_dismiss(), api_review_bulk_download() (+22 more)

### Community 81 - "main.py"
Cohesion: 0.09
Nodes (18): 4. Backend Modules Reference (`src/keo/`), Entrypoints & Core Records, Music Catalogs, open_ytmusic(), Deezer, build_app(), lifespan(), _on_failure() (+10 more)

### Community 82 - ".history"
Cohesion: 0.15
Nodes (12): Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works, `ytmusicapi` injects OMV/UGC view counts into item `artists`, _parse_duration() (+4 more)

### Community 83 - "Deezer"
Cohesion: 0.09
Nodes (14): _album_to_rg(), DeezerArtist, DeezerError, _default_fetch(), test_deezer_artist_picture_matches_and_filters_placeholders(), test_deezer_artist_release_groups_and_tracks(), fake_fetch(), test_deezer_captures_preview_urls_on_tracks() (+6 more)

### Community 84 - "test_web_home.py"
Cohesion: 0.43
Nodes (4): _open(), test_auth_gap_shows_the_settings_sentence(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning()

### Community 85 - "normalize"
Cohesion: 0.12
Nodes (24): Prevention / Guardrail, Root Cause, Solution, Unifying Deezer search, tracklist, and ownership matching across multi-artist, diacritic, and bilingual metadata, _deezer_artist_matches(), _looks_like_album_track(), match_deezer_track(), album_base() (+16 more)

### Community 86 - "sync_album_from_deezer"
Cohesion: 0.26
Nodes (10): Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Problem / Symptom, Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution (+2 more)

### Community 87 - ".run_once"
Cohesion: 0.18
Nodes (6): test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked(), test_worker_run_once_downloads_missing_track_that_already_has_spotify_id(), test_worker_run_once_on_bookmarked_track_preserves_metadata_and_sets_audio(), fake_yt(), test_youtube_fallback_writes_bookmarked_album_tags_and_uses_printed_path(), test_ytdlp_stamps_canonical_db_tags_before_refresh()

### Community 88 - "fetch_lrclib_lrc"
Cohesion: 0.14
Nodes (4): fetch_lrclib_lrc(), fetch_lrclib_lyrics(), test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses(), test_fetch_lrclib_lyrics_returns_synced_and_plain()

### Community 89 - "download_youtube_audio"
Cohesion: 0.11
Nodes (17): Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap (+9 more)

### Community 90 - "Plan: Fix 4 Windows Path Failures in Baseline Pytest"
Cohesion: 0.50
Nodes (3): Changes, Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification

### Community 91 - "findScrollParent"
Cohesion: 0.50
Nodes (4): Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 92 - "Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed"
Cohesion: 0.06
Nodes (27): Hyphenated Iconify collections like `material-symbols` require colon syntax in Nuxt UI, Prevention, Problem, Root Cause, Solution, 1. Mobile-Safe Navbar, Toolbar, and Floating FAB Clearance, 2. Strict 2-Font Scope (`Archivo` + `Roboto`, Zero Monospace) & Vietnamese Subset Requirement, 3. Explicit `id` and `name` on Nuxt UI v4 Form Controls (+19 more)

### Community 93 - ".set_audio_cache"
Cohesion: 0.11
Nodes (23): _row_to_song(), Song, test_migrate_v17_to_v18_backfills_file_state_indexes_and_fts_triggers(), test_scanned_song_cache_and_missing_cleanup(), test_set_audio_cache_preserves_release_group_album_and_track(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(), test_refresh_song_cache_preserves_artist_and_title_for_release_group_song(), test_album_grouping_uses_album_artist_and_trims_payload_with_fts() (+15 more)

### Community 94 - "test_web_library.py"
Cohesion: 0.09
Nodes (18): 4. Invariants (do not break), Prevention / Guardrail, _file(), test_artist_check_unconfigured_ytm_when_musicbrainz_misses(), test_artist_covers_cache_resolve_fallback_and_stage_header(), test_card_and_song_show_probed_audio(), test_download_stores_nothing_when_no_file_appears(), test_download_stores_one_new_file() (+10 more)

### Community 95 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 96 - "app.py"
Cohesion: 0.12
Nodes (5): create_app(), _make_icon_route(), spa_index(), LoginRequired, Services

### Community 98 - "delete"
Cohesion: 0.25
Nodes (7): api_library_trash_delete(), api_library_trash_empty(), api_review_undismiss(), api_review_unfollow_artist(), api_review_unwatch_playlist(), _delete_trash_item(), _empty_trash()

### Community 99 - "audit-waves-1-to-3-architecture-and-tradeoffs.md"
Cohesion: 0.25
Nodes (3): Prevention, Problem, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves

### Community 101 - "test_token_free_auth_helpers_sessions_and_lockout_reset"
Cohesion: 0.33
Nodes (3): 8. Authentication, Onboarding & Security, _make_request(), test_token_free_auth_helpers_sessions_and_lockout_reset()

### Community 106 - "inside_music"
Cohesion: 0.17
Nodes (13): inside_music(), api_library_delete(), api_library_detail(), api_library_fetch_lyrics(), _bulk_library_items(), _delete_song_item(), _known_file(), _matching_jobs() (+5 more)

### Community 108 - "Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)"
Cohesion: 0.50
Nodes (3): Folder Structure, Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove), Quick Integration into Kéo

### Community 111 - "virtualWindow"
Cohesion: 0.50
Nodes (4): albumWindow, artistWindow, rowWindow, virtualWindow()

### Community 112 - "loadDetail"
Cohesion: 0.50
Nodes (4): downloadSong(), loadDetail(), retryJob(), searchCandidates()

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 975 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `apiPostJson()` connect `Settings & Setup UI Forms` to `Library Page UI`, `TrashPage.vue`, `api.ts`, `SetupPage.vue`, `vue`, `showError`, `Activity Page UI`, `Review Page UI`, `AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)`, `App.vue`, `Search Page & Album Slideover`, `Song Detail Page UI`, `loadDetail`, `GlobalSearchModal.vue`, `SongList.vue`, `SpotdlSettings`?**
  _High betweenness centrality (0.117) - this node is a cross-community bridge._
- **Are the 55 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 55 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02061430632859204 - nodes in this community are weakly interconnected._
- **Why does `Library` connect `Library` to `_now`, `.get_review`, `test_web_library.py`, `DeezerTrack`, `test_jobs.py`, `recycle.py`, `scan.py`, `HistoryItem`, `is_authorized`, `Queue API Tests & Formatting`, `test_history.py`, `SpotdlSettings`, `run_pull`, `.mark_owned`, `api.ts`, `._process_youtube`, `conftest.py`, `run_pull`, `youtube_dl.py`, `library.py`, `test_web_auth_api.py`, `Worker`, `.create_initial_user`, `backup_data`, `AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)`, `Catalog`, `.record_event`, `AuthUser`, `main.py`, `normalize`, `.run_once`, `.set_audio_cache`, `test_web_library.py`, `app.py`, `test_token_free_auth_helpers_sessions_and_lockout_reset`?**
  _High betweenness centrality (0.113) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `.get_review` be split into smaller, more focused modules?**
  _Cohesion score 0.11282051282051282 - nodes in this community are weakly interconnected._