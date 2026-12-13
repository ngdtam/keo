# Graph Report - music_project  (2026-12-12)

## Corpus Check
- 130 files · ~141,508 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 4, .lock 3, .ico 2)

## Summary
- 2430 nodes · 6202 edges · 107 communities (96 shown, 11 thin omitted)
- Extraction: 76% EXTRACTED · 24% INFERRED · 0% AMBIGUOUS · INFERRED: 1494 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `402a4e1a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- .add_to_library
- vue
- test_trigger_media_refresh_gets_url_and_swallows_errors
- SetupPage.vue
- .enqueue
- .run_once
- routes_settings.py
- test_jobs.py
- test_youtube_dl.py
- Review Page UI
- SongRow
- .list_songs
- HistoryItem
- test_youtube_resolves_synthetic_id_via_catalog_and_falls_back_on_weak_or_error
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- download_youtube_audio
- Catalog
- GitHub Publish Workflow
- Queue & History API Routes
- Project Docs & Feature Inventory
- GlobalSearchModal.vue
- Library
- Queue API Tests & Formatting
- .add_review
- SongList.vue
- SpotdlSettings
- ._process_youtube
- Frontend Vite & Build Tooling
- test_history.py
- recycle.py
- 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu
- syncQueryAndReload
- sync_followed_artists
- app.py
- on
- Kéo (`music_project`) — Complete Project Overview
- showError
- Docker Compose Runtime Config
- FakeCatalog
- Activity Page UI
- History Pull Progress Tracker
- json
- routes_library.py
- pytest
- Frontend TypeScript Config
- `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker
- test_web_home.py
- normalize
- Background Scheduler Loop
- Architecture decisions and invariants from Kéo audit Waves 1 to 3
- routes_browse.py
- Playwright E2E Tests
- test_web_auth_api.py
- Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode
- test_web_settings.py
- Library & Catalog
- is_close
- App.vue
- .create_initial_user
- findScrollParent
- test_library.py
- classify
- OrganizePreviewPage.vue
- DeezerTrack
- Viewbox
- Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)
- _song
- BrowsePage.vue
- Python Package Manifest
- TrashPage.vue
- code/KeoLogo.vue
- DownloadConfig
- 1. Knowledge base first: graphify
- routes_settings.py
- FakeYTMusic
- spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
- routes_api.py
- .submit
- test_web_browse.py
- MBTrack
- Worker
- Plan: Fix 4 Windows Path Failures in Baseline Pytest
- Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output
- test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success
- build_app
- test_embed_lyrics_supports_containers_and_ignores_blank_or_bad
- test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses
- .mood_playlists
- Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed
- test_web_library.py
- re
- keo
- sqlite-fts5-vietnamese-diacritics-and-d-stroke.md
- library.py
- run_health_checks
- test_first_run_setup.py
- test_embed_cover_art_supports_containers_and_guards_invalid_inputs
- is_authorized
- test_compilation_download_enriches_via_file_album_tag_and_syncs_canonical_metadata
- SetupAlreadyCompleteError
- KeoLogo.tsx
- Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)
- test_fetch_lrclib_lyrics_returns_synced_and_plain

## God Nodes (most connected - your core abstractions)
1. `Library` - 168 edges
2. `get_services()` - 90 edges
3. `SpotdlSettings` - 65 edges
4. `Worker` - 64 edges
5. `apiPostJson()` - 53 edges
6. `Catalog` - 51 edges
7. `normalize()` - 45 edges
8. `ConfigError` - 43 edges
9. `run_pull()` - 35 edges
10. `Job` - 32 edges

## Surprising Connections (you probably didn't know these)
- `1. Bản Chất & Triết Lý Sản Phẩm` --references--> `clean_title()`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/match.py
- `Prevention` --references--> `fold_diacritics()`  [INFERRED]
  docs/solutions/database-issues/sqlite-fts5-vietnamese-diacritics-and-d-stroke.md → src/keo/match.py
- `What Didn't Work` --references--> `normalize()`  [INFERRED]
  docs/solutions/logic-errors/mv-title-cleaning-without-breaking-editions-or-db-keys.md → src/keo/match.py
- `Solution` --references--> `is_synthetic_id()`  [INFERRED]
  docs/solutions/integration-issues/spotdl-needs-ytm-pipe-url-for-premium-256k.md → src/keo/match.py
- `Why This Works` --references--> `_artists_close()`  [INFERRED]
  docs/solutions/logic-errors/mv-title-cleaning-without-breaking-editions-or-db-keys.md → src/keo/match.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (107 total, 11 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.02
Nodes (91): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumCoverSrc(), albumDetailOpen, albumSections (+83 more)

### Community 1 - ".add_to_library"
Cohesion: 0.06
Nodes (45): Prevention / Guardrail, Prevention / Guardrail, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution, _row_to_song(), test_add_to_library_deduplicates_by_release_group_even_with_drifted_album() (+37 more)

### Community 2 - "vue"
Cohesion: 0.07
Nodes (26): vue, accentFill, cssHeight, grooveWidth, isTextVariant, markTransform, numericSize, Props (+18 more)

### Community 3 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.15
Nodes (5): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_ssrf_blocks_cloud_metadata_ips_but_allows_lan_urls(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 4 - "SetupPage.vue"
Cohesion: 0.09
Nodes (28): 3. Project map, 10. Frontend SPA (`ui/src/`), Settings, apiGet(), apiPostForm(), handleResponse(), parseErrorDetail(), authFile (+20 more)

### Community 5 - ".enqueue"
Cohesion: 0.11
Nodes (34): _now(), test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_finish_records_the_outcome(), test_housekeep_trims_old_history_and_finished_jobs(), test_requeue_running_after_a_restart(), test_retry_requeues_a_failed_job() (+26 more)

### Community 6 - ".run_once"
Cohesion: 0.17
Nodes (7): test_worker_run_once_downloads_missing_track_that_already_has_spotify_id(), test_worker_run_once_on_bookmarked_track_preserves_metadata_and_sets_audio(), fake_yt(), test_youtube_fallback_writes_lrclib_lrc_when_enabled(), test_youtube_source_job_downloads_via_youtube_and_marks_owned(), test_download_stores_nothing_when_no_file_appears(), test_download_stores_one_new_file()

### Community 7 - "routes_settings.py"
Cohesion: 0.18
Nodes (11): cookie_ready(), is_premium(), backup_data(), last_backup_date(), _check_cookie(), _context(), _group(), _label() (+3 more)

### Community 8 - "test_jobs.py"
Cohesion: 0.20
Nodes (15): submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned(), test_owned_song_is_not_queued(), test_started_worker_runs_the_queue(), test_submit_records_mp3_as_not_premium() (+7 more)

### Community 9 - "test_youtube_dl.py"
Cohesion: 0.16
Nodes (17): build_yt_dlp_args(), format_output_template(), resolve_yt_dlp_output(), sanitize_filename(), write_tags(), test_build_yt_dlp_args_default(), test_build_yt_dlp_args_prefers_native_m4a_and_honors_bitrate(), test_build_yt_dlp_args_supports_artist_subfolder_template() (+9 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (70): apiDelete(), syncSidebar(), refreshSidebar(), setReviewCount(), activeJobs, allFilteredSelected, applyReviewResponse(), artistAutoQueue (+62 more)

### Community 11 - "SongRow"
Cohesion: 0.19
Nodes (7): _add(), CatalogError, _songs(), SongRow, test_unconfigured_catalog_raises_and_hot_reloads_with_use(), search(), search()

### Community 12 - ".list_songs"
Cohesion: 0.05
Nodes (60): Filesystem, Media Info, Recycle Bin & System, AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall (+52 more)

### Community 13 - "HistoryItem"
Cohesion: 0.19
Nodes (12): Architecture Health & Open Questions, is_due(), HeardCount, HistoryItem, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_after_an_ok_pull_today(), test_not_due_before_the_hour(), test_not_retried_the_same_day_after_an_attempt() (+4 more)

### Community 14 - "test_youtube_resolves_synthetic_id_via_catalog_and_falls_back_on_weak_or_error"
Cohesion: 0.14
Nodes (5): test_edition_flagged_and_direct_youtube_skip_ytm_swap_and_deezer_enrichment(), test_youtube_embeds_cover_art_before_refresh_unless_skip_album_art(), test_youtube_fallback_embeds_plain_lyrics_before_refresh_when_no_synced(), fake_runner(), test_youtube_resolves_synthetic_id_via_catalog_and_falls_back_on_weak_or_error()

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.07
Nodes (38): accountUsername, activeSection, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea() (+30 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.05
Nodes (35): AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addedAlbum, addedTrackIds, addingAlbum (+27 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (32): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, data, downloadSong() (+24 more)

### Community 18 - "download_youtube_audio"
Cohesion: 0.11
Nodes (16): Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap (+8 more)

### Community 19 - "Catalog"
Cohesion: 0.19
Nodes (12): Catalog, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_mood_playlists(), test_moods(), test_playlist() (+4 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.14
Nodes (26): Solution, require_download(), require_page(), api_review_bulk_download(), api_download(), api_download_batch(), api_history_pull(), api_history_status() (+18 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "GlobalSearchModal.vue"
Cohesion: 0.06
Nodes (34): added, adding, addSong(), brokenCovers, catalogAlbums, catalogArtists, CatalogSearchResponse, catalogSongs (+26 more)

### Community 24 - "Library"
Cohesion: 0.05
Nodes (21): Solution, Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work (+13 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.09
Nodes (17): format_job_time(), add_weak_row(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_api_downloads_batch_queues_missing_skips_owned_and_caps_size(), test_job_time_uses_the_configured_zone(), test_jobs_api_hides_pull_facts_when_they_were_not_stored(), test_jobs_api_lists_newest_first() (+9 more)

### Community 26 - ".add_review"
Cohesion: 0.18
Nodes (15): Prevention, DismissedRow, ReviewRow, test_close_match_review_downloads_and_clears_review(), test_add_review_keeps_or_replaces(), test_add_review_supports_close_match_reason_and_migrates_old_table(), test_add_review_supports_pending_reason(), test_dismiss_removes_from_review_and_does_not_blacklist() (+7 more)

### Community 27 - "SongList.vue"
Cohesion: 0.21
Nodes (12): added, adding, addToLibrary(), brokenCovers, download(), loading, playingKey, queued (+4 more)

### Community 28 - "SpotdlSettings"
Cohesion: 0.13
Nodes (30): 3. Knowledge Graph Structural Insights, Hyperedges (Cross-Cutting Pipelines), Top 10 God Nodes (Most Connected Abstractions), SpotdlSettings, _cookie_mtime(), CookieGate, ProbeResult, Clock (+22 more)

### Community 29 - "._process_youtube"
Cohesion: 0.18
Nodes (11): 2. Worker Staging, Retries & Process Lifecycle (Wave 2 — Schema v19), 4. Real-Time & Playback UX (Wave 3), Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, When to Apply, Why This Matters (+3 more)

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.09
Nodes (27): @iconify-json/material-symbols, @nuxt/ui, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-router, vue-tsc (+19 more)

### Community 31 - "test_history.py"
Cohesion: 0.33
Nodes (14): plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing(), test_multiple_unowned_songs_are_all_added_to_review(), test_owned_song_is_skipped() (+6 more)

### Community 32 - "recycle.py"
Cohesion: 0.24
Nodes (17): cleanup_recycle(), delete_from_recycle(), empty_recycle(), _ensure_ignore_markers(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem (+9 more)

### Community 33 - "3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu"
Cohesion: 0.07
Nodes (26): 1. Bản Chất & Triết Lý Sản Phẩm, 1. Vì Sao "Cây Kéo Hướng Xuống" Là Ý Tưởng Cực Kỳ Đắt Giá?, 2. Quy Tắc Hình Học Bắt Buộc (Tránh Các Cạm Bẫy Khi Vẽ Kéo Dựng Đứng), 2. Toàn Bộ Tính Năng & Luồng Sử Dụng, 3. Kiến Trúc & Hệ Thống Giao Diện Hiện Tại, 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu, 4. Bảng So Sánh Chọn Lựa, 5. Quy Chuẩn Lockup, Màu Sắc & Biến Thể Kích Thước (+18 more)

### Community 34 - "syncQueryAndReload"
Cohesion: 0.15
Nodes (14): clearArtistFilter(), clearSearchFilter(), defaultSortOrder(), filterByArtist(), onArtistRowSelect(), onSortChange(), openArtistCheck(), openArtistFromList() (+6 more)

### Community 35 - "sync_followed_artists"
Cohesion: 0.16
Nodes (12): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists() (+4 more)

### Community 36 - "app.py"
Cohesion: 0.12
Nodes (4): create_app(), _make_icon_route(), spa_index(), LoginRequired

### Community 37 - "on"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.29
Nodes (7): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 5. Data Model & SQLite Schema (`src/keo/library.py`), 8. Authentication, Onboarding & Security, 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview

### Community 39 - "showError"
Cohesion: 0.13
Nodes (29): apiPostJson(), addAlbum(), addReleaseGroupToLibrary(), addRgTrackToLibrary(), allVisibleSelected, checkRowAlbum(), deleteSlideoverTrack(), downloadAlbumMissing() (+21 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.13
Nodes (15): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+7 more)

### Community 41 - "FakeCatalog"
Cohesion: 0.22
Nodes (3): MoodRef, PlaylistRef, FakeCatalog

### Community 42 - "Activity Page UI"
Cohesion: 0.13
Nodes (16): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+8 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "json"
Cohesion: 0.15
Nodes (17): apply_choice(), auth_gaps(), _latest_pypi_version(), test_a_normal_format_works_without_a_cookie_file(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete(), test_generate_lrc_can_be_toggled_directly() (+9 more)

### Community 45 - "routes_library.py"
Cohesion: 0.07
Nodes (66): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Problem / Symptom, Root Cause, Solution, synthetic_dz_id(), inside_music(), Job (+58 more)

### Community 46 - "pytest"
Cohesion: 0.15
Nodes (26): Diagnosis (Verified on Current Tree), ConfigError, _is_oauth(), load_settings(), _require(), _zone(), env(), test_bad_setting_is_named() (+18 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "`yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker"
Cohesion: 0.29
Nodes (6): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker, test_pyproject_declares_yt_dlp_default_extra_for_ejs()

### Community 49 - "test_web_home.py"
Cohesion: 0.07
Nodes (21): Event, auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in() (+13 more)

### Community 50 - "normalize"
Cohesion: 0.11
Nodes (26): Prevention / Guardrail, Problem, Root Cause, Solution, Unifying Deezer search, tracklist, and ownership matching across multi-artist, diacritic, and bilingual metadata, _deezer_artist_matches(), _looks_like_album_track(), match_deezer_track() (+18 more)

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.14
Nodes (8): Scheduler, HistoryPull, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull()

### Community 52 - "Architecture decisions and invariants from Kéo audit Waves 1 to 3"
Cohesion: 0.25
Nodes (3): Prevention, Problem, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves

### Community 53 - "routes_browse.py"
Cohesion: 0.15
Nodes (11): charts_country_label(), DeezerError, is_synthetic_id(), song_json(), api_charts(), api_mood(), api_moods(), api_playlist() (+3 more)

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
Cohesion: 0.10
Nodes (10): ScheduledTask, test_history_pull_triggers_background_pull(), auth_file(), config_file(), page(), test_cookie_upload_writes_the_file_and_hides_the_bytes(), test_opus_is_saved_when_the_cookie_file_exists(), test_settings_runs_history_pull_task() (+2 more)

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "is_close"
Cohesion: 0.14
Nodes (20): Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works, is_close() (+12 more)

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

### Community 61 - ".create_initial_user"
Cohesion: 0.15
Nodes (12): AuthUser, hash_password(), _row_to_auth_user(), _validate_credentials(), reset_password(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_reset_password_cli_helper(), test_v7_migrated_user_login_without_token_backfills_session_secret() (+4 more)

### Community 62 - "findScrollParent"
Cohesion: 0.50
Nodes (4): Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 63 - "test_library.py"
Cohesion: 0.18
Nodes (18): Why This Works, test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_is_owned_matches_diacritics_bilingual_and_stage_names(), test_is_owned_matches_mv_title_against_clean_song(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_old_database_leaves_pull_facts_null(), test_owned_by_artist_overlap() (+10 more)

### Community 64 - "classify"
Cohesion: 0.17
Nodes (9): classify(), live_probe(), _probe_one(), _youtube_dl(), test_a_broken_probe_is_unknown(), test_any_other_format_list_is_free(), test_format_141_or_774_is_premium(), test_live_probe_falls_back_across_probe_urls() (+1 more)

### Community 65 - "OrganizePreviewPage.vue"
Cohesion: 0.15
Nodes (11): applying, applyRenames(), columns, error, loading, moves, OrganizeMove, OrganizePreviewResponse (+3 more)

### Community 66 - "DeezerTrack"
Cohesion: 0.17
Nodes (8): DeezerTrack, test_match_deezer_track_falls_back_to_album_artist_for_compilation(), test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked(), release_group_tracks(), search_tracks(), test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match(), release_group_tracks(), search_tracks()

### Community 67 - "Viewbox"
Cohesion: 0.31
Nodes (10): OuterGrooveLoop, ScissorBladeLeft, ScissorBladeRight, SpindleCore, Viewbox, VinylGroove1, VinylGroove2, VinylGroove3 (+2 more)

### Community 68 - "Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)"
Cohesion: 0.15
Nodes (9): services, Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works (+1 more)

### Community 69 - "_song"
Cohesion: 0.21
Nodes (9): Prevention, Problem, Solution, What Didn't Work, Why This Works, `ytmusicapi` injects OMV/UGC view counts into item `artists`, _parse_duration(), _song() (+1 more)

### Community 70 - "BrowsePage.vue"
Cohesion: 0.15
Nodes (11): error, loading, Mode, mode, MoodRef, moodSections, PlaylistRef, playlists (+3 more)

### Community 73 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 74 - "code/KeoLogo.vue"
Cohesion: 0.22
Nodes (8): accentFill, cssHeight, grooveWidth, markTransform, numericSize, Props, props, viewBox

### Community 75 - "DownloadConfig"
Cohesion: 0.07
Nodes (10): 6. Download Pipeline & Fallback Strategy, DownloadConfig, _Logger, embed_cover_art(), embed_lyrics(), fetch_lrclib_lrc(), fetch_lrclib_lyrics(), read_audio_duration() (+2 more)

### Community 76 - "1. Knowledge base first: graphify"
Cohesion: 0.22
Nodes (8): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 77 - "routes_settings.py"
Cohesion: 0.19
Nodes (19): Configuration & Cookie Gate, Problem, atomic_write_bytes(), _blank(), _check_spotdl(), _coerce(), _load_file(), _one_of() (+11 more)

### Community 79 - "spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL"
Cohesion: 0.15
Nodes (10): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, Prevention, Problem, Solution (+2 more)

### Community 80 - "routes_api.py"
Cohesion: 0.06
Nodes (83): get_services(), _sidebar_status(), api_activity(), api_auth_status(), api_check_cookie(), api_check_updates(), api_dashboard(), api_events() (+75 more)

### Community 81 - ".submit"
Cohesion: 0.20
Nodes (7): Why This Works, test_submit_allow_missing_queues_bookmarked_song_but_skips_owned_with_audio(), test_worker_auto_retries_once_then_succeeds_on_second_attempt(), test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not(), ok_runner(), spy_runner(), test_youtube_source_job_records_failure()

### Community 83 - "MBTrack"
Cohesion: 0.07
Nodes (18): _album_to_rg(), Deezer, DeezerAlbum, DeezerArtist, _default_fetch(), FakeMusicBrainz, test_deezer_artist_picture_matches_and_filters_placeholders(), test_deezer_artist_release_groups_and_tracks() (+10 more)

### Community 84 - "Worker"
Cohesion: 0.31
Nodes (3): Worker, test_queue_error_does_not_kill_the_worker(), test_retry_requeues_job_and_succeeds()

### Community 85 - "Plan: Fix 4 Windows Path Failures in Baseline Pytest"
Cohesion: 0.50
Nodes (3): Changes, Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification

### Community 86 - "Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output"
Cohesion: 0.17
Nodes (10): Problem, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms, What Didn't Work, Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output, Prevention, Problem, Related Issues (+2 more)

### Community 87 - "test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success"
Cohesion: 0.22
Nodes (4): ok_yt(), test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success(), test_youtube_fallback_writes_bookmarked_album_tags_and_uses_printed_path(), test_ytdlp_stamps_canonical_db_tags_before_refresh()

### Community 88 - "build_app"
Cohesion: 0.10
Nodes (15): 4. Backend Modules Reference (`src/keo/`), Entrypoints & Core Records, Music Catalogs, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success() (+7 more)

### Community 91 - ".mood_playlists"
Cohesion: 0.50
Nodes (4): Solution, _mood_playlists_from_browse(), test_mood_playlists_from_browse_skips_non_playlist_sections(), _two_row()

### Community 92 - "Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed"
Cohesion: 0.07
Nodes (24): Hyphenated Iconify collections like `material-symbols` require colon syntax in Nuxt UI, Prevention, Problem, Root Cause, Solution, 1. Mobile-Safe Navbar, Toolbar, and Floating FAB Clearance, 2. Strict 2-Font Scope (`Roboto Flex` vs `JetBrains Mono`) & Vietnamese Subset Requirement, 3. Explicit `id` and `name` on Nuxt UI v4 Form Controls (+16 more)

### Community 93 - "test_web_library.py"
Cohesion: 0.11
Nodes (19): _file(), test_artist_check_unconfigured_ytm_when_musicbrainz_misses(), test_card_and_song_show_probed_audio(), test_delete_refuses_a_path_outside_the_music_folder(), test_download_of_a_queued_song_returns_that_job(), test_download_queues_a_succeeded_song_whose_file_is_gone(), test_download_retries_a_failed_job_and_clears_the_lock(), test_job_without_spotify_has_api_detail() (+11 more)

### Community 94 - "re"
Cohesion: 0.38
Nodes (3): find_invalid_icon_classes(), test_find_invalid_icon_classes_catches_defects(), test_ui_uses_colon_material_symbols_only()

### Community 95 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 96 - "sqlite-fts5-vietnamese-diacritics-and-d-stroke.md"
Cohesion: 0.33
Nodes (5): Prevention, Problem, Related, Root Cause, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search

### Community 97 - "library.py"
Cohesion: 0.13
Nodes (5): settings_are_premium(), check_package_updates(), Services, _start_thread(), test_check_package_updates_compares_pypi_versions()

### Community 98 - "run_health_checks"
Cohesion: 0.67
Nodes (3): _pkg_version(), run_health_checks(), api_system_status()

### Community 99 - "test_first_run_setup.py"
Cohesion: 0.19
Nodes (11): Surprising Connections, _make_request(), test_create_initial_user_and_verify(), test_first_run_setup_api_and_ytm_hot_reload(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_setup_remember_false_omits_max_age(), test_setup_spa_redirects() (+3 more)

### Community 101 - "is_authorized"
Cohesion: 0.25
Nodes (8): 3. Security Controls (Wave 2 — Schema v19), _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized(), session_value(), require_api(), test_auth_helpers_api_key_sources_rotation_and_session_isolation()

### Community 108 - "Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)"
Cohesion: 0.50
Nodes (3): Folder Structure, Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove), Quick Integration into Kéo

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 901 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `.add_to_library`, `SetupPage.vue`, `.enqueue`, `.run_once`, `routes_settings.py`, `test_jobs.py`, `.list_songs`, `HistoryItem`, `.add_review`, `SpotdlSettings`, `._process_youtube`, `recycle.py`, `sync_followed_artists`, `History Pull Progress Tracker`, `test_web_home.py`, `normalize`, `Background Scheduler Loop`, `test_web_auth_api.py`, `test_web_settings.py`, `.create_initial_user`, `test_library.py`, `DownloadConfig`, `1. Knowledge base first: graphify`, `test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success`, `build_app`, `test_web_library.py`, `library.py`, `test_first_run_setup.py`, `is_authorized`?**
  _High betweenness centrality (0.169) - this node is a cross-community bridge._
- **Are the 50 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 50 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.020146520146520148 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `showError` to `Library Page UI`, `OrganizePreviewPage.vue`, `vue`, `SetupPage.vue`, `TrashPage.vue`, `Activity Page UI`, `Review Page UI`, `1. Knowledge base first: graphify`, `App.vue`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `GlobalSearchModal.vue`, `SongList.vue`, `SpotdlSettings`?**
  _High betweenness centrality (0.095) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `.add_to_library` be split into smaller, more focused modules?**
  _Cohesion score 0.05807622504537205 - nodes in this community are weakly interconnected._