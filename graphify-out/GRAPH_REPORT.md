# Graph Report - music_project  (2026-12-18)

## Corpus Check
- 133 files · ~148,900 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 5, .lock 3, .ico 2)

## Summary
- 2573 nodes · 6587 edges · 111 communities (98 shown, 13 thin omitted)
- Extraction: 76% EXTRACTED · 24% INFERRED · 0% AMBIGUOUS · INFERRED: 1587 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6eb50054`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- .enqueue
- TrashPage.vue
- .get_review
- SetupPage.vue
- test_web_library.py
- jobs.py
- recycle.py
- test_jobs.py
- recycle.py
- Review Page UI
- Catalog
- scan.py
- HistoryItem
- syncQueryAndReload
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- app.py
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
- main.py
- test_library.py
- 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu
- test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked
- .submit
- app.py
- on
- routes_api.py
- showError
- Docker Compose Runtime Config
- conftest.py
- Activity Page UI
- run_pull
- json
- routes_library.py
- pytest
- Frontend TypeScript Config
- `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker
- youtube_dl.py
- history.py
- BrowsePage.vue
- Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)
- deps.py
- Playwright E2E Tests
- test_web_auth_api.py
- Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode
- test_web_settings.py
- Library & Catalog
- get
- App.vue
- test_web_browse.py
- Kéo (`music_project`) — Complete Project Overview
- Worker
- test_lyrics_helpers_read_save_and_clear
- download_youtube_audio
- DeezerTrack
- Viewbox
- _collect_rows
- test_worker_persistent_retry_survives_restart_and_honors_job_format
- vue
- Python Package Manifest
- ._process_youtube
- code/KeoLogo.vue
- test_youtube_dl.py
- AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)
- test_first_run_setup.py
- .record_event
- yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`
- get_services
- sync_lrc_to_audio.py
- test_web_ui_api.py
- Deezer
- test_web_home.py
- library.py
- FakeCatalog
- test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match
- fetch_lrclib_lyrics
- OrganizePreviewPage.vue
- Plan: Fix 4 Windows Path Failures in Baseline Pytest
- findScrollParent
- Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed
- test_web_library.py
- .run_once
- keo
- sqlite-fts5-vietnamese-diacritics-and-d-stroke.md
- test_match_deezer_track_falls_back_to_album_artist_for_compilation
- test_artist_check_unconfigured_ytm_when_musicbrainz_misses
- FakeYTMusic
- ._finalize_audio_file
- `ytmusicapi` injects OMV/UGC view counts into item `artists`
- AuthUser
- DuplicatesPage.vue
- song_json
- fakes.py
- KeoLogo.tsx
- Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)
- test_edition_flagged_and_direct_youtube_skip_ytm_swap_and_deezer_enrichment
- loadDetail

## God Nodes (most connected - your core abstractions)
1. `Library` - 178 edges
2. `get_services()` - 97 edges
3. `Worker` - 72 edges
4. `SpotdlSettings` - 65 edges
5. `Catalog` - 55 edges
6. `apiPostJson()` - 54 edges
7. `normalize()` - 47 edges
8. `ConfigError` - 44 edges
9. `run_pull()` - 36 edges
10. `CookieGate` - 32 edges

## Surprising Connections (you probably didn't know these)
- `Why This Works` --references--> `resolve_yt_dlp_output()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Solution` --references--> `build_yt_dlp_args()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `E. Lịch Tự Động, Tích Hợp & Bảo Mật` --references--> `Scheduler`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/history.py
- `Problem / Symptom` --references--> `live_probe()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-needs-default-extra-for-ejs-challenge-solver.md → src/keo/cookies.py
- `Prevention` --references--> `_song()`  [INFERRED]
  docs/solutions/integration-issues/ytmusicapi-omv-view-count-in-artists.md → src/keo/catalog.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (111 total, 13 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.02
Nodes (89): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumCoverSrc(), albumDetailOpen, albumSections (+81 more)

### Community 1 - ".enqueue"
Cohesion: 0.11
Nodes (29): _now(), test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome(), test_housekeep_trims_old_history_and_finished_jobs(), test_owned_by_job_linked_to_spotify_song() (+21 more)

### Community 2 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 3 - ".get_review"
Cohesion: 0.12
Nodes (25): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, ReviewRow, test_close_match_review_downloads_and_clears_review(), test_run_pull_skips_and_clears_owned_compilation_subsequence_track(), test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue() (+17 more)

### Community 4 - "SetupPage.vue"
Cohesion: 0.09
Nodes (28): 3. Project map, 10. Frontend SPA (`ui/src/`), Settings, apiGet(), apiPostForm(), handleResponse(), parseErrorDetail(), authFile (+20 more)

### Community 5 - "test_web_library.py"
Cohesion: 0.11
Nodes (28): test_owned_by_audio_path_filename_artist(), test_owned_by_normalized_name(), test_owned_by_spotify_id_in_songs(), test_owned_by_video_id(), test_plan_and_organize_use_album_track_tags_and_db_fallbacks(), test_plan_organize_prefers_embedded_tags_over_stale_db_artist(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(), test_external_api_cover_library_trash_review_and_tasks() (+20 more)

### Community 6 - "jobs.py"
Cohesion: 0.13
Nodes (23): Solution, Symptoms, _deezer_artist_matches(), _looks_like_album_track(), match_deezer_track(), artist_tokens(), _artists_close(), artists_overlap() (+15 more)

### Community 7 - "recycle.py"
Cohesion: 0.13
Nodes (11): backfill_replaygain(), has_replaygain_tags(), measure_loudness(), parse_ebur128_output(), tag_replaygain(), write_replaygain_tags(), _run_scheduled_task(), _run_rg_backfill() (+3 more)

### Community 8 - "test_jobs.py"
Cohesion: 0.19
Nodes (15): submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned(), test_owned_song_is_not_queued(), test_retry_requeues_job_and_succeeds(), test_started_worker_runs_the_queue() (+7 more)

### Community 9 - "recycle.py"
Cohesion: 0.24
Nodes (17): cleanup_recycle(), delete_from_recycle(), empty_recycle(), _ensure_ignore_markers(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem (+9 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (71): apiDelete(), syncSidebar(), refreshSidebar(), setReviewCount(), moveToTrash(), activeJobs, allFilteredSelected, applyReviewResponse() (+63 more)

### Community 11 - "Catalog"
Cohesion: 0.09
Nodes (31): Solution, Solution, _best_thumb(), Catalog, _add(), CatalogError, _mood_playlists_from_browse(), _parse_duration() (+23 more)

### Community 12 - "scan.py"
Cohesion: 0.05
Nodes (59): Filesystem, Media Info, Recycle Bin & System, AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall (+51 more)

### Community 13 - "HistoryItem"
Cohesion: 0.31
Nodes (7): HeardCount, HistoryItem, test_count_recent_counts_today_yesterday_and_this_week(), test_count_today_counts_only_today(), test_failed_pull_is_not_an_ok_pull(), test_run_health_checks_reports_music_tools_and_pull(), test_history_pull_triggers_background_pull()

### Community 14 - "syncQueryAndReload"
Cohesion: 0.17
Nodes (13): clearArtistFilter(), clearSearchFilter(), defaultSortOrder(), filterByArtist(), onArtistRowSelect(), onSortChange(), openArtistCheck(), openArtistFromList() (+5 more)

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.07
Nodes (38): accountUsername, activeSection, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea() (+30 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.05
Nodes (35): AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addedAlbum, addedTrackIds, addingAlbum (+27 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.04
Nodes (41): audioEl, breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, currentTime (+33 more)

### Community 18 - "app.py"
Cohesion: 0.12
Nodes (4): create_app(), _make_icon_route(), spa_index(), LoginRequired

### Community 19 - "config.py"
Cohesion: 0.12
Nodes (31): Diagnosis (Verified on Current Tree), Configuration & Cookie Gate, Problem, atomic_write_bytes(), _blank(), _check_spotdl(), _coerce(), ConfigError (+23 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.15
Nodes (27): require_download(), api_cancel_job(), api_clear_failed_jobs(), api_download(), api_download_batch(), api_history_pull(), api_history_status(), api_jobs() (+19 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "GlobalSearchModal.vue"
Cohesion: 0.06
Nodes (34): added, adding, addSong(), brokenCovers, catalogAlbums, catalogArtists, CatalogSearchResponse, catalogSongs (+26 more)

### Community 24 - "Library"
Cohesion: 0.05
Nodes (13): Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work, Why This Works (+5 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.09
Nodes (17): format_job_time(), add_weak_row(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_api_downloads_batch_queues_missing_skips_owned_and_caps_size(), test_job_time_uses_the_configured_zone(), test_jobs_api_hides_pull_facts_when_they_were_not_stored(), test_jobs_api_lists_newest_first() (+9 more)

### Community 26 - "test_history.py"
Cohesion: 0.23
Nodes (19): is_due(), plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing() (+11 more)

### Community 27 - "SongList.vue"
Cohesion: 0.13
Nodes (17): Detaching HTMLAudioElement handlers before teardown and avoiding retrying Playwright assertions for transient toasts, Prevention / Guardrail, Problem, Root Cause, Solution, added, adding, addToLibrary() (+9 more)

### Community 28 - "SpotdlSettings"
Cohesion: 0.09
Nodes (30): classify(), _cookie_mtime(), CookieGate, live_probe(), _Logger, _probe_one(), ProbeResult, _youtube_dl() (+22 more)

### Community 29 - "run_pull"
Cohesion: 0.20
Nodes (10): 1. Knowledge base first: graphify, 3. Knowledge Graph Structural Insights, 7. Background Automation & Scheduling (`src/keo/history.py`), Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), Top 10 God Nodes (Most Connected Abstractions), HistoryProgress, run_pull() (+2 more)

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.09
Nodes (27): @iconify-json/material-symbols, @nuxt/ui, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-router, vue-tsc (+19 more)

### Community 31 - "main.py"
Cohesion: 0.08
Nodes (16): 4. Backend Modules Reference (`src/keo/`), Entrypoints & Core Records, Music Catalogs, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success() (+8 more)

### Community 32 - "test_library.py"
Cohesion: 0.12
Nodes (15): test_artists_overlap_avoids_false_positives(), test_fresh_db_sets_user_version_and_columns(), test_is_owned_matches_diacritics_bilingual_and_stage_names(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_migrate_v16_to_v17_deduplicates_and_restores_album(), test_migrate_v17_to_v18_backfills_file_state_indexes_and_fts_triggers(), test_migrate_v19_to_v20_rebuilds_fts_remove_diacritics_2(), test_migrate_v20_to_v21_creates_artist_covers_and_upserts() (+7 more)

### Community 33 - "3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu"
Cohesion: 0.07
Nodes (26): 1. Bản Chất & Triết Lý Sản Phẩm, 1. Vì Sao "Cây Kéo Hướng Xuống" Là Ý Tưởng Cực Kỳ Đắt Giá?, 2. Quy Tắc Hình Học Bắt Buộc (Tránh Các Cạm Bẫy Khi Vẽ Kéo Dựng Đứng), 2. Toàn Bộ Tính Năng & Luồng Sử Dụng, 3. Kiến Trúc & Hệ Thống Giao Diện Hiện Tại, 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu, 4. Bảng So Sánh Chọn Lựa, 5. Quy Chuẩn Lockup, Màu Sắc & Biến Thể Kích Thước (+18 more)

### Community 34 - "test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked"
Cohesion: 0.11
Nodes (10): test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked(), release_group_tracks(), search(), search_tracks(), test_youtube_embeds_cover_art_before_refresh_unless_skip_album_art(), test_youtube_fallback_embeds_plain_lyrics_before_refresh_when_no_synced(), fake_runner(), test_youtube_fallback_writes_lrclib_lrc_when_enabled() (+2 more)

### Community 35 - ".submit"
Cohesion: 0.16
Nodes (7): test_submit_allow_missing_queues_bookmarked_song_but_skips_owned_with_audio(), test_worker_auto_retries_once_then_succeeds_on_second_attempt(), test_youtube_fallback_writes_bookmarked_album_tags_and_uses_printed_path(), test_youtube_source_job_downloads_via_youtube_and_marks_owned(), test_ytdlp_stamps_canonical_db_tags_before_refresh(), test_download_stores_nothing_when_no_file_appears(), test_download_stores_one_new_file()

### Community 36 - "app.py"
Cohesion: 0.25
Nodes (8): 3. Security Controls (Wave 2 — Schema v19), _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized(), session_value(), require_api(), test_auth_helpers_api_key_sources_rotation_and_session_isolation()

### Community 37 - "on"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - "routes_api.py"
Cohesion: 0.09
Nodes (35): api_activity(), api_library_link_song(), api_library_organize_preview(), api_library_trash_restore(), api_login(), api_setup(), api_update_credentials(), BulkLibraryRequest (+27 more)

### Community 39 - "showError"
Cohesion: 0.11
Nodes (32): apiPostJson(), addAlbum(), addReleaseGroupToLibrary(), addRgTrackToLibrary(), allVisibleSelected, checkRowAlbum(), deleteSlideoverTrack(), downloadAlbumMissing() (+24 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.13
Nodes (15): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+7 more)

### Community 41 - "conftest.py"
Cohesion: 0.20
Nodes (12): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+4 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.10
Nodes (24): ActivityResponse, cancelJob(), cancellingId, clearFailedJobs(), clearingFailed, error, hasFailedJobs, history (+16 more)

### Community 43 - "run_pull"
Cohesion: 0.13
Nodes (9): Scheduler, WatchedPlaylist, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull() (+1 more)

### Community 44 - "json"
Cohesion: 0.11
Nodes (24): apply_choice(), auth_gaps(), cookie_ready(), DownloadConfig, SpotdlSettings, _check_cookie(), test_a_normal_format_works_without_a_cookie_file(), test_blank_browser_header_counts_as_missing() (+16 more)

### Community 45 - "routes_library.py"
Cohesion: 0.09
Nodes (46): synthetic_dz_id(), inside_music(), Job, Song, _dashboard_stats(), add_library_album(), add_library_track(), AddAlbumRequest (+38 more)

### Community 46 - "pytest"
Cohesion: 0.17
Nodes (20): load_settings(), _require(), _zone(), env(), test_bad_setting_is_named(), test_data_dir_browser_json_takes_precedence_over_ytm_auth(), test_defaults_suit_a_regular_account(), test_example_file_matches_the_defaults() (+12 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "`yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker"
Cohesion: 0.29
Nodes (6): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker, test_pyproject_declares_yt_dlp_default_extra_for_ejs()

### Community 49 - "youtube_dl.py"
Cohesion: 0.13
Nodes (7): clear_embedded_lyrics(), embed_lyrics(), is_synced_lrc(), read_audio_duration(), save_lyrics(), _touch_parent_dir(), test_embed_lyrics_supports_containers_and_ignores_blank_or_bad()

### Community 50 - "history.py"
Cohesion: 0.11
Nodes (8): services, backup_data(), check_package_updates(), last_backup_date(), _latest_pypi_version(), _run_backup(), test_backup_data_copies_db_config_and_rotates(), test_check_package_updates_compares_pypi_versions()

### Community 51 - "BrowsePage.vue"
Cohesion: 0.10
Nodes (15): artists, brokenThumbs, ChartArtistRef, error, isMoodDetail, loading, Mode, mode (+7 more)

### Community 52 - "Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)"
Cohesion: 0.20
Nodes (8): Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, test_atomic_write_bytes_falls_back_in_place_for_single_file_bind_mounts()

### Community 53 - "deps.py"
Cohesion: 0.17
Nodes (10): charts_country_label(), annotate_songs(), Services, _start_thread(), api_charts(), api_mood(), api_moods(), api_playlist() (+2 more)

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.17
Nodes (8): readToken(), signIn(), readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "test_web_auth_api.py"
Cohesion: 0.14
Nodes (5): SetupAlreadyCompleteError, _make_request(), test_library_migrates_v6_to_v7_with_auth_user(), test_login_rate_limit_and_https_secure_cookie(), test_logout_revokes_session_spray_limit_query_toggle_and_origin_csrf()

### Community 56 - "Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode"
Cohesion: 0.33
Nodes (5): Prevention, Problem, Root Cause, Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode, Solution

### Community 57 - "test_web_settings.py"
Cohesion: 0.09
Nodes (11): ScheduledTask, auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_writes_the_file_and_hides_the_bytes(), test_opus_is_saved_when_the_cookie_file_exists() (+3 more)

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "get"
Cohesion: 0.09
Nodes (21): _pkg_version(), run_health_checks(), require_page(), _sidebar_status(), api_auth_status(), api_dashboard(), api_events(), event_stream() (+13 more)

### Community 60 - "App.vue"
Cohesion: 0.09
Nodes (25): appearance, AppearanceMode, applyAppearance(), displayUsername, footerNavItems, isAuthScreen, navItems, {
  reviewCount,
  activeJobsCount,
  settingsWarn,
  username,
  searchOpen,
  openSearch,
  refreshSidebar,
  disconnectEvents,
} (+17 more)

### Community 62 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.29
Nodes (7): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 5. Data Model & SQLite Schema (`src/keo/library.py`), 8. Authentication, Onboarding & Security, 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview

### Community 63 - "Worker"
Cohesion: 0.20
Nodes (4): 6. Download Pipeline & Fallback Strategy, Worker, test_queue_error_does_not_kill_the_worker(), test_worker_pause_resume_and_cancel_queued_job()

### Community 64 - "test_lyrics_helpers_read_save_and_clear"
Cohesion: 0.20
Nodes (6): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, strip_lrc_timestamps(), test_lyrics_helpers_read_save_and_clear()

### Community 65 - "download_youtube_audio"
Cohesion: 0.10
Nodes (18): Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap (+10 more)

### Community 66 - "DeezerTrack"
Cohesion: 0.11
Nodes (14): DeezerAlbum, DeezerTrack, test_add_to_library_deduplicates_deezer_single_onto_owned_album_track(), test_radio_and_playlist_annotate_library_ownership_and_active_jobs(), test_add_to_library_tracks_and_albums_without_queuing_jobs(), test_artist_check_musicbrainz_and_release_group_tracks(), test_bookmark_track_and_album_assign_synthetic_dz_id_and_download_bookmarked_video(), test_release_group_tracks_matches_multi_artist_owned_song() (+6 more)

### Community 67 - "Viewbox"
Cohesion: 0.31
Nodes (10): OuterGrooveLoop, ScissorBladeLeft, ScissorBladeRight, SpindleCore, Viewbox, VinylGroove1, VinylGroove2, VinylGroove3 (+2 more)

### Community 68 - "_collect_rows"
Cohesion: 0.14
Nodes (22): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution, _collect_rows() (+14 more)

### Community 69 - "test_worker_persistent_retry_survives_restart_and_honors_job_format"
Cohesion: 0.20
Nodes (5): test_synced_lrc_download_also_embeds_plain_lyrics(), test_worker_persistent_retry_survives_restart_and_honors_job_format(), ok_yt(), test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success(), fail_yt()

### Community 70 - "vue"
Cohesion: 0.07
Nodes (26): vue, accentFill, cssHeight, grooveWidth, isTextVariant, markTransform, numericSize, Props (+18 more)

### Community 73 - "._process_youtube"
Cohesion: 0.15
Nodes (11): 2. Worker Retries, Backoff & Process Lifecycle (Wave 2 — Schema v19; updated for yt-dlp-only Worker), 4. Real-Time & Playback UX (Wave 3), Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, When to Apply, Why This Matters (+3 more)

### Community 74 - "code/KeoLogo.vue"
Cohesion: 0.22
Nodes (8): accentFill, cssHeight, grooveWidth, markTransform, numericSize, Props, props, viewBox

### Community 75 - "test_youtube_dl.py"
Cohesion: 0.14
Nodes (17): build_yt_dlp_args(), format_output_template(), resolve_yt_dlp_output(), sanitize_filename(), test_build_yt_dlp_args_default(), test_build_yt_dlp_args_prefers_native_m4a_and_honors_bitrate(), test_build_yt_dlp_args_supports_artist_subfolder_template(), test_build_yt_dlp_args_uses_music_youtube_with_cookies_and_honors_skip_album_art() (+9 more)

### Community 76 - "AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)"
Cohesion: 0.25
Nodes (7): 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 77 - "test_first_run_setup.py"
Cohesion: 0.15
Nodes (12): Surprising Connections, _make_request(), test_create_initial_user_and_verify(), test_first_run_setup_api_and_ytm_hot_reload(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_setup_remember_false_omits_max_age() (+4 more)

### Community 78 - ".record_event"
Cohesion: 0.20
Nodes (8): Event, test_worker_cancel_running_job_skips_retry_and_failure_callback(), test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not(), ok_runner(), spy_runner(), test_record_and_list_events(), test_activity_api_lists_recorded_events(), test_api_dashboard_library_review_activity_and_settings()

### Community 79 - "yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`"
Cohesion: 0.29
Nodes (5): Prevention, Problem, Solution, Why This Works, yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`

### Community 80 - "get_services"
Cohesion: 0.14
Nodes (34): get_services(), api_check_cookie(), api_check_updates(), api_library_bulk(), api_library_delete(), api_library_fetch_lyrics(), api_library_organize(), api_library_redownload_missing() (+26 more)

### Community 81 - "sync_lrc_to_audio.py"
Cohesion: 0.13
Nodes (4): main(), _read_embedded_lyrics(), sync_lrc_to_audio(), test_measure_loudness_handles_success_and_failure()

### Community 83 - "Deezer"
Cohesion: 0.05
Nodes (23): Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Prevention / Guardrail, Problem / Symptom, _album_to_rg(), Deezer, DeezerArtist, DeezerError, _default_fetch() (+15 more)

### Community 84 - "test_web_home.py"
Cohesion: 0.43
Nodes (4): _open(), test_auth_gap_shows_the_settings_sentence(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning()

### Community 85 - "library.py"
Cohesion: 0.09
Nodes (21): Prevention / Guardrail, Problem, Root Cause, Solution, Unifying Deezer search, tracklist, and ownership matching across multi-artist, diacritic, and bilingual metadata, Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention, Problem (+13 more)

### Community 87 - "test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match"
Cohesion: 0.33
Nodes (3): test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match(), release_group_tracks(), search_tracks()

### Community 88 - "fetch_lrclib_lyrics"
Cohesion: 0.14
Nodes (4): fetch_lrclib_lrc(), fetch_lrclib_lyrics(), test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses(), test_fetch_lrclib_lyrics_returns_synced_and_plain()

### Community 89 - "OrganizePreviewPage.vue"
Cohesion: 0.15
Nodes (11): applying, applyRenames(), columns, error, loading, moves, OrganizeMove, OrganizePreviewResponse (+3 more)

### Community 90 - "Plan: Fix 4 Windows Path Failures in Baseline Pytest"
Cohesion: 0.50
Nodes (3): Changes, Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification

### Community 91 - "findScrollParent"
Cohesion: 0.50
Nodes (4): Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 92 - "Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed"
Cohesion: 0.06
Nodes (27): Hyphenated Iconify collections like `material-symbols` require colon syntax in Nuxt UI, Prevention, Problem, Root Cause, Solution, 1. Mobile-Safe Navbar, Toolbar, and Floating FAB Clearance, 2. Strict 2-Font Scope (`Archivo` + `Roboto`, Zero Monospace) & Vietnamese Subset Requirement, 3. Explicit `id` and `name` on Nuxt UI v4 Form Controls (+19 more)

### Community 93 - "test_web_library.py"
Cohesion: 0.07
Nodes (47): Prevention / Guardrail, _row_to_song(), test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_inserts_and_deduplicates(), test_add_to_library_merges_subtitle_variant_album_and_replaces_bookmark(), test_is_owned_matches_subsequence_title_and_compilation_album_hint(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_mark_owned_updates_bookmarked_song_in_place() (+39 more)

### Community 94 - ".run_once"
Cohesion: 0.20
Nodes (4): test_compilation_download_enriches_via_file_album_tag_and_syncs_canonical_metadata(), test_worker_run_once_downloads_missing_track_that_already_has_spotify_id(), test_worker_run_once_on_bookmarked_track_preserves_metadata_and_sets_audio(), fake_yt()

### Community 95 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 96 - "sqlite-fts5-vietnamese-diacritics-and-d-stroke.md"
Cohesion: 0.22
Nodes (10): Prevention, Problem, Related, Root Cause, Solution, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search, fold_diacritics(), _library_page_data() (+2 more)

### Community 101 - "`ytmusicapi` injects OMV/UGC view counts into item `artists`"
Cohesion: 0.18
Nodes (8): Prevention, Problem, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves, Prevention, Problem, What Didn't Work, Why This Works, `ytmusicapi` injects OMV/UGC view counts into item `artists`

### Community 102 - "AuthUser"
Cohesion: 0.25
Nodes (8): AuthUser, hash_password(), _row_to_auth_user(), _validate_credentials(), test_reset_password_cli_helper(), test_v7_migrated_user_login_without_token_backfills_session_secret(), test_create_app_reset_password_env_preserves_api_key(), test_library_auth_user_seed_verify_update_and_rotate()

### Community 104 - "DuplicatesPage.vue"
Cohesion: 0.18
Nodes (9): busyKey, DuplicateGroup, DuplicateItem, DuplicatesResponse, error, extraCount, groups, loading (+1 more)

### Community 105 - "song_json"
Cohesion: 0.25
Nodes (6): song_json(), api_library_detail(), api_review_candidates(), api_search(), api_suggestions(), read_lyrics()

### Community 108 - "Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)"
Cohesion: 0.50
Nodes (3): Folder Structure, Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove), Quick Integration into Kéo

### Community 110 - "loadDetail"
Cohesion: 0.50
Nodes (4): downloadSong(), loadDetail(), retryJob(), searchCandidates()

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 973 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `.enqueue`, `.get_review`, `SetupPage.vue`, `test_web_library.py`, `jobs.py`, `recycle.py`, `test_jobs.py`, `recycle.py`, `scan.py`, `HistoryItem`, `test_history.py`, `run_pull`, `main.py`, `test_library.py`, `.submit`, `app.py`, `conftest.py`, `run_pull`, `json`, `history.py`, `deps.py`, `test_web_auth_api.py`, `test_web_settings.py`, `DeezerTrack`, `._process_youtube`, `AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)`, `test_first_run_setup.py`, `.record_event`, `library.py`, `test_web_library.py`, `._finalize_audio_file`, `AuthUser`, `fakes.py`?**
  _High betweenness centrality (0.153) - this node is a cross-community bridge._
- **Are the 55 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 55 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02036931277365315 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `showError` to `Library Page UI`, `TrashPage.vue`, `SetupPage.vue`, `vue`, `Activity Page UI`, `Review Page UI`, `loadDetail`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `GlobalSearchModal.vue`, `OrganizePreviewPage.vue`, `SongList.vue`, `App.vue`, `run_pull`?**
  _High betweenness centrality (0.087) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `.enqueue` be split into smaller, more focused modules?**
  _Cohesion score 0.1106612685560054 - nodes in this community are weakly interconnected._