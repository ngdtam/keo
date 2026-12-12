# Graph Report - music_project  (2026-12-11)

## Corpus Check
- 129 files · ~135,279 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 4, .lock 3, .ico 2)

## Summary
- 2367 nodes · 6016 edges · 94 communities (87 shown, 7 thin omitted)
- Extraction: 76% EXTRACTED · 24% INFERRED · 0% AMBIGUOUS · INFERRED: 1439 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9c5c4269`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- .add_to_library
- BrowsePage.vue
- SongRow
- SetupPage.vue
- .mark_owned
- FakeCatalog
- is_authorized
- Worker
- ._finalize_audio_file
- Review Page UI
- Catalog
- config.py
- HistoryItem
- test_history.py
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- conftest.py
- youtube_dl.py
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
- .get_review
- library.py
- 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu
- syncQueryAndReload
- ._migrate
- api_login
- on
- sync_followed_artists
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
- loadReview
- Background Scheduler Loop
- code/KeoLogo.vue
- routes_browse.py
- Playwright E2E Tests
- test_first_run_setup.py
- test_first_run_setup.py
- test_web_settings.py
- Library & Catalog
- normalize
- App.vue
- MBTrack
- scan.py
- test_library.py
- PlaylistRef
- test_web_auth_api.py
- CookieGate
- Viewbox
- refreshSidebar
- sqlite-fts5-vietnamese-diacritics-and-d-stroke.md
- recycle.py
- Python Package Manifest
- apiPostJson
- _song
- findScrollParent
- SpotdlSettings
- virtualWindow
- test_artist_check_unconfigured_ytm_when_musicbrainz_misses
- deezer.py
- routes_api.py
- FakeYTMusic
- Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)
- albumCoverSrc
- .audio_path
- checkHistoryNow
- spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
- Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed
- SpotdlSettings
- test_web_ui_icons.py
- test_web_browse.py
- keo
- KeoLogo.tsx
- Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)

## God Nodes (most connected - your core abstractions)
1. `Library` - 163 edges
2. `get_services()` - 89 edges
3. `SpotdlSettings` - 66 edges
4. `Worker` - 63 edges
5. `apiPostJson()` - 53 edges
6. `Catalog` - 51 edges
7. `ConfigError` - 43 edges
8. `normalize()` - 38 edges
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

## Communities (94 total, 7 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.02
Nodes (80): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, albumSections, allVisibleAlbums (+72 more)

### Community 1 - ".add_to_library"
Cohesion: 0.07
Nodes (46): Prevention / Guardrail, Prevention / Guardrail, _row_to_song(), Song, test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_inserts_and_deduplicates(), test_scanned_song_cache_and_missing_cleanup(), test_set_audio_cache_preserves_release_group_album_and_track() (+38 more)

### Community 2 - "BrowsePage.vue"
Cohesion: 0.07
Nodes (24): app, router, error, loading, Mode, mode, MoodRef, moodSections (+16 more)

### Community 3 - "SongRow"
Cohesion: 0.23
Nodes (6): _add(), _songs(), SongRow, test_unconfigured_catalog_raises_and_hot_reloads_with_use(), search(), search()

### Community 4 - "SetupPage.vue"
Cohesion: 0.10
Nodes (19): authFile, AuthStatusResponse, checking, confirmPassword, cookieFile, hasPremium, headersRaw, password (+11 more)

### Community 5 - ".mark_owned"
Cohesion: 0.11
Nodes (42): test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_owned_by_spotify_id_in_songs(), test_requeue_running_after_a_restart(), test_retry_requeues_a_failed_job(), test_plan_organize_prefers_embedded_tags_over_stale_db_artist() (+34 more)

### Community 6 - "FakeCatalog"
Cohesion: 0.19
Nodes (3): CatalogError, MoodRef, FakeCatalog

### Community 7 - "is_authorized"
Cohesion: 0.15
Nodes (15): 3. Security Controls (Wave 2 — Schema v19), 4. Real-Time & Playback UX (Wave 3), Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, When to Apply, Why This Matters (+7 more)

### Community 8 - "Worker"
Cohesion: 0.08
Nodes (36): Worker, submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_edition_flagged_and_direct_youtube_skip_ytm_swap_and_deezer_enrichment(), test_finished_download_marks_the_song_owned(), test_owned_song_is_not_queued() (+28 more)

### Community 9 - "._finalize_audio_file"
Cohesion: 0.06
Nodes (11): _Logger, embed_cover_art(), embed_lyrics(), fetch_lrclib_lyrics(), read_audio_duration(), write_tags(), test_embed_cover_art_supports_containers_and_guards_invalid_inputs(), test_embed_lyrics_supports_containers_and_ignores_blank_or_bad() (+3 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (42): activeJobs, allFilteredSelected, artistAutoQueue, artistInput, brokenThumbs, busy, CandidatesResponse, dismissed (+34 more)

### Community 11 - "Catalog"
Cohesion: 0.14
Nodes (18): Surprising Connections, Catalog, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_mood_playlists(), test_moods() (+10 more)

### Community 12 - "config.py"
Cohesion: 0.12
Nodes (25): atomic_write_bytes(), _blank(), _check_spotdl(), _coerce(), ConfigError, _is_oauth(), _load_file(), _one_of() (+17 more)

### Community 13 - "HistoryItem"
Cohesion: 0.20
Nodes (10): HeardCount, ScheduledTask, HistoryItem, test_count_recent_counts_today_yesterday_and_this_week(), test_count_today_counts_only_today(), test_failed_pull_is_not_an_ok_pull(), test_run_health_checks_reports_music_tools_and_pull(), test_history_pull_triggers_background_pull() (+2 more)

### Community 14 - "test_history.py"
Cohesion: 0.23
Nodes (19): is_due(), plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing() (+11 more)

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.07
Nodes (38): accountUsername, activeSection, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea() (+30 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.06
Nodes (33): AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addedAlbum, addedTrackIds, addingAlbum (+25 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (31): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, data, downloadSong() (+23 more)

### Community 18 - "conftest.py"
Cohesion: 0.05
Nodes (28): _album_to_rg(), Deezer, DeezerError, _default_fetch(), ReleaseGroup, auth(), catalog(), client() (+20 more)

### Community 19 - "youtube_dl.py"
Cohesion: 0.06
Nodes (31): Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap (+23 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.13
Nodes (27): Solution, require_download(), api_review_bulk_download(), _activity_events(), api_download(), api_download_batch(), api_history_pull(), api_history_status() (+19 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "GlobalSearchModal.vue"
Cohesion: 0.07
Nodes (30): added, adding, addSong(), brokenCovers, catalogAlbums, CatalogSearchResponse, catalogSongs, downloading (+22 more)

### Community 24 - "Library"
Cohesion: 0.06
Nodes (12): DismissedRow, HistoryPull, Library, test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_migrate_v16_to_v17_deduplicates_and_restores_album(), test_migrate_v17_to_v18_backfills_file_state_indexes_and_fts_triggers(), test_migrate_v18_to_v19_sessions_retries_and_list_audio_ignores_tmp() (+4 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.09
Nodes (15): add_weak_row(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_api_downloads_batch_queues_missing_skips_owned_and_caps_size(), test_job_time_uses_the_configured_zone(), test_jobs_api_hides_pull_facts_when_they_were_not_stored(), test_jobs_api_lists_newest_first(), test_jobs_api_shows_a_new_pull() (+7 more)

### Community 26 - "._process_youtube"
Cohesion: 0.16
Nodes (9): 6. Download Pipeline & Fallback Strategy, 2. Worker Staging, Retries & Process Lifecycle (Wave 2 — Schema v19), Symptoms, Solution, _is_provider_error(), fetch_lrclib_lrc(), resolve_yt_dlp_output(), test_queue_error_does_not_kill_the_worker() (+1 more)

### Community 27 - "SongList.vue"
Cohesion: 0.21
Nodes (12): added, adding, addToLibrary(), brokenCovers, download(), loading, playingKey, queued (+4 more)

### Community 28 - "test_cookies.py"
Cohesion: 0.12
Nodes (25): classify(), live_probe(), _probe_one(), ProbeResult, _youtube_dl(), Clock, cookie(), gate() (+17 more)

### Community 29 - "app.py"
Cohesion: 0.13
Nodes (5): create_app(), _make_icon_route(), spa_index(), LoginRequired, Services

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.10
Nodes (26): @iconify-json/material-symbols, @nuxt/ui, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-router, vue-tsc (+18 more)

### Community 31 - ".get_review"
Cohesion: 0.21
Nodes (14): Prevention, ReviewRow, test_close_match_review_downloads_and_clears_review(), test_add_review_keeps_or_replaces(), test_add_review_supports_close_match_reason_and_migrates_old_table(), test_add_review_supports_pending_reason(), test_dismiss_removes_from_review_and_does_not_blacklist(), test_mark_owned_clears_the_review_row() (+6 more)

### Community 33 - "3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu"
Cohesion: 0.07
Nodes (26): 1. Bản Chất & Triết Lý Sản Phẩm, 1. Vì Sao "Cây Kéo Hướng Xuống" Là Ý Tưởng Cực Kỳ Đắt Giá?, 2. Quy Tắc Hình Học Bắt Buộc (Tránh Các Cạm Bẫy Khi Vẽ Kéo Dựng Đứng), 2. Toàn Bộ Tính Năng & Luồng Sử Dụng, 3. Kiến Trúc & Hệ Thống Giao Diện Hiện Tại, 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu, 4. Bảng So Sánh Chọn Lựa, 5. Quy Chuẩn Lockup, Màu Sắc & Biến Thể Kích Thước (+18 more)

### Community 34 - "syncQueryAndReload"
Cohesion: 0.17
Nodes (13): clearArtistFilter(), clearSearchFilter(), defaultSortOrder(), filterByArtist(), onArtistRowSelect(), onSortChange(), openArtistCheck(), openArtistFromList() (+5 more)

### Community 35 - "._migrate"
Cohesion: 0.12
Nodes (10): Solution, Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work (+2 more)

### Community 36 - "api_login"
Cohesion: 0.19
Nodes (14): api_login(), api_setup(), api_update_credentials(), CredentialsRequest, _is_https(), _login_failures(), LoginRequest, _recent_failures() (+6 more)

### Community 37 - "on"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - "sync_followed_artists"
Cohesion: 0.15
Nodes (13): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists() (+5 more)

### Community 39 - "showError"
Cohesion: 0.12
Nodes (27): addReleaseGroupToLibrary(), addRgTrackToLibrary(), allVisibleSelected, checkRowAlbum(), deleteSlideoverTrack(), downloadAlbumMissing(), downloadAlbumTrack(), downloadRow() (+19 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.13
Nodes (15): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+7 more)

### Community 41 - "test_web_home.py"
Cohesion: 0.11
Nodes (9): Event, test_record_and_list_events(), _open(), test_auth_gap_shows_the_settings_sentence(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning(), test_activity_api_lists_recorded_events(), test_api_dashboard_library_review_activity_and_settings() (+1 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.13
Nodes (16): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+8 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "SpotdlSettings"
Cohesion: 0.15
Nodes (18): apply_choice(), auth_gaps(), save_choice(), _latest_pypi_version(), test_a_normal_format_works_without_a_cookie_file(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete() (+10 more)

### Community 45 - "routes_library.py"
Cohesion: 0.07
Nodes (63): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Problem / Symptom, Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows (+55 more)

### Community 46 - "pytest"
Cohesion: 0.18
Nodes (20): load_settings(), env(), test_bad_setting_is_named(), test_concurrent_config_writes_preserve_all_updates(), worker(), test_data_dir_browser_json_takes_precedence_over_ytm_auth(), test_defaults_suit_a_regular_account(), test_example_file_matches_the_defaults() (+12 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "`yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker"
Cohesion: 0.29
Nodes (6): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker, test_pyproject_declares_yt_dlp_default_extra_for_ejs()

### Community 49 - ".mood_playlists"
Cohesion: 0.25
Nodes (3): Prevention, Problem, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves

### Community 50 - "loadReview"
Cohesion: 0.19
Nodes (16): setReviewCount(), applyReviewResponse(), followArtist(), hasPendingReviewJobs(), loadReview(), openIgnored(), pickCandidate(), restoreDismissed() (+8 more)

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.13
Nodes (10): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), Scheduler, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured() (+2 more)

### Community 52 - "code/KeoLogo.vue"
Cohesion: 0.13
Nodes (13): accentFill, cssHeight, grooveWidth, markTransform, numericSize, Props, props, viewBox (+5 more)

### Community 53 - "routes_browse.py"
Cohesion: 0.22
Nodes (8): charts_country_label(), require_api(), require_page(), api_charts(), api_mood(), api_moods(), api_playlist(), api_radio()

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.17
Nodes (8): readToken(), signIn(), readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "test_first_run_setup.py"
Cohesion: 0.15
Nodes (6): 8. Authentication, Onboarding & Security, SetupAlreadyCompleteError, _make_request(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret()

### Community 56 - "test_first_run_setup.py"
Cohesion: 0.15
Nodes (13): AuthUser, hash_password(), _now(), _row_to_auth_user(), _validate_credentials(), reset_password(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_reset_password_cli_helper() (+5 more)

### Community 57 - "test_web_settings.py"
Cohesion: 0.09
Nodes (11): Changes, Diagnosis (Verified on Current Tree), Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification, auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line() (+3 more)

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "normalize"
Cohesion: 0.13
Nodes (21): Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works, clean_title() (+13 more)

### Community 60 - "App.vue"
Cohesion: 0.05
Nodes (40): appearance, AppearanceMode, applyAppearance(), displayUsername, footerNavItems, isAuthScreen, navItems, {
  reviewCount,
  activeJobsCount,
  settingsWarn,
  username,
  searchOpen,
  openSearch,
  refreshSidebar,
  disconnectEvents,
} (+32 more)

### Community 61 - "MBTrack"
Cohesion: 0.19
Nodes (9): MBTrack, test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked(), release_group_tracks(), search_tracks(), test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match(), release_group_tracks(), search_tracks(), test_add_to_library_tracks_and_albums_without_queuing_jobs() (+1 more)

### Community 62 - "scan.py"
Cohesion: 0.05
Nodes (60): Filesystem, Media Info, Recycle Bin & System, AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall (+52 more)

### Community 63 - "test_library.py"
Cohesion: 0.19
Nodes (14): Why This Works, test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome(), test_is_owned_matches_diacritics_bilingual_and_stage_names(), test_is_owned_matches_mv_title_against_clean_song(), test_mark_owned_updates_bookmarked_song_in_place(), test_old_database_leaves_pull_facts_null() (+6 more)

### Community 64 - "PlaylistRef"
Cohesion: 0.53
Nodes (5): Solution, _mood_playlists_from_browse(), PlaylistRef, test_mood_playlists_from_browse_skips_non_playlist_sections(), _two_row()

### Community 65 - "test_web_auth_api.py"
Cohesion: 0.20
Nodes (4): FakeSpotdl, _make_request(), test_library_migrates_v6_to_v7_with_auth_user(), test_run_health_checks_api_key_length()

### Community 66 - "CookieGate"
Cohesion: 0.06
Nodes (26): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 4. Backend Modules Reference (`src/keo/`), 5. Data Model & SQLite Schema (`src/keo/library.py`), 9. Complete HTTP / REST API Surface (`src/keo/web/`), Entrypoints & Core Records, Kéo (`music_project`) — Complete Project Overview (+18 more)

### Community 67 - "Viewbox"
Cohesion: 0.31
Nodes (10): OuterGrooveLoop, ScissorBladeLeft, ScissorBladeRight, SpindleCore, Viewbox, VinylGroove1, VinylGroove2, VinylGroove3 (+2 more)

### Community 68 - "refreshSidebar"
Cohesion: 0.33
Nodes (7): syncSidebar(), refreshSidebar(), bulkDismiss(), bulkDownload(), clearSelection(), dismissItem(), downloadReviewItem()

### Community 69 - "sqlite-fts5-vietnamese-diacritics-and-d-stroke.md"
Cohesion: 0.33
Nodes (5): Prevention, Problem, Related, Root Cause, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search

### Community 70 - "recycle.py"
Cohesion: 0.12
Nodes (23): cleanup_recycle(), delete_from_recycle(), empty_recycle(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem, restore_from_recycle() (+15 more)

### Community 73 - "apiPostJson"
Cohesion: 0.08
Nodes (37): 3. Project map, 10. Frontend SPA (`ui/src/`), apiDelete(), apiGet(), apiPostForm(), apiPostJson(), handleResponse(), parseErrorDetail() (+29 more)

### Community 74 - "_song"
Cohesion: 0.21
Nodes (9): Prevention, Problem, Solution, What Didn't Work, Why This Works, `ytmusicapi` injects OMV/UGC view counts into item `artists`, _parse_duration(), _song() (+1 more)

### Community 75 - "findScrollParent"
Cohesion: 0.50
Nodes (4): Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 76 - "SpotdlSettings"
Cohesion: 0.19
Nodes (17): Configuration & Cookie Gate, Top 10 God Nodes (Most Connected Abstractions), cookie_ready(), is_premium(), Settings, SpotdlSettings, _cookie_mtime(), CookieGate (+9 more)

### Community 77 - "virtualWindow"
Cohesion: 0.50
Nodes (4): albumWindow, artistWindow, rowWindow, virtualWindow()

### Community 79 - "deezer.py"
Cohesion: 0.13
Nodes (21): Prevention / Guardrail, Problem, Root Cause, Solution, Unifying Deezer search, tracklist, and ownership matching across multi-artist, diacritic, and bilingual metadata, _deezer_artist_matches(), _looks_like_album_track(), match_deezer_track() (+13 more)

### Community 80 - "routes_api.py"
Cohesion: 0.07
Nodes (72): get_services(), _sidebar_status(), song_json(), api_activity(), api_auth_status(), api_check_cookie(), api_check_updates(), api_dashboard() (+64 more)

### Community 82 - "Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)"
Cohesion: 0.14
Nodes (10): services, Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work (+2 more)

### Community 84 - ".audio_path"
Cohesion: 0.40
Nodes (3): 4. Invariants (do not break), test_download_stores_nothing_when_no_file_appears(), test_download_stores_one_new_file()

### Community 85 - "checkHistoryNow"
Cohesion: 0.67
Nodes (3): checkHistoryNow(), startPolling(), stopPolling()

### Community 86 - "spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL"
Cohesion: 0.08
Nodes (21): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, Prevention, Problem, Solution (+13 more)

### Community 92 - "Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed"
Cohesion: 0.07
Nodes (24): Hyphenated Iconify collections like `material-symbols` require colon syntax in Nuxt UI, Prevention, Problem, Root Cause, Solution, 1. Mobile-Safe Navbar, Toolbar, and Floating FAB Clearance, 2. Strict 2-Font Scope (`Funnel Sans` vs `JetBrains Mono`), 3. Explicit `id` and `name` on Nuxt UI v4 Form Controls (+16 more)

### Community 94 - "SpotdlSettings"
Cohesion: 0.25
Nodes (7): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 97 - "test_web_ui_icons.py"
Cohesion: 0.38
Nodes (3): find_invalid_icon_classes(), test_find_invalid_icon_classes_catches_defects(), test_ui_uses_colon_material_symbols_only()

### Community 98 - "test_web_browse.py"
Cohesion: 0.15
Nodes (5): test_add_to_library_deduplicates_deezer_single_onto_owned_album_track(), test_browse_api_needs_the_token(), test_radio_and_playlist_annotate_library_ownership_and_active_jobs(), test_radio_api_resolves_mb_synthetic_id(), test_search_annotates_library_and_owned_status()

### Community 101 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 108 - "Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)"
Cohesion: 0.50
Nodes (3): Folder Structure, Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove), Quick Integration into Kéo

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 873 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `apiPostJson()` connect `apiPostJson` to `Library Page UI`, `BrowsePage.vue`, `refreshSidebar`, `SetupPage.vue`, `showError`, `Activity Page UI`, `Review Page UI`, `SpotdlSettings`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `loadReview`, `checkHistoryNow`, `GlobalSearchModal.vue`, `SongList.vue`, `App.vue`, `SpotdlSettings`?**
  _High betweenness centrality (0.168) - this node is a cross-community bridge._
- **Are the 53 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 53 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.021505376344086023 - nodes in this community are weakly interconnected._
- **Why does `Library` connect `Library` to `.add_to_library`, `.mark_owned`, `is_authorized`, `Worker`, `._finalize_audio_file`, `HistoryItem`, `test_history.py`, `conftest.py`, `._process_youtube`, `app.py`, `.get_review`, `library.py`, `._migrate`, `sync_followed_artists`, `test_web_home.py`, `History Pull Progress Tracker`, `Background Scheduler Loop`, `test_first_run_setup.py`, `test_first_run_setup.py`, `scan.py`, `test_library.py`, `test_web_auth_api.py`, `CookieGate`, `recycle.py`, `apiPostJson`, `SpotdlSettings`, `.audio_path`, `SpotdlSettings`, `test_web_browse.py`?**
  _High betweenness centrality (0.139) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `.add_to_library` be split into smaller, more focused modules?**
  _Cohesion score 0.06994535519125683 - nodes in this community are weakly interconnected._