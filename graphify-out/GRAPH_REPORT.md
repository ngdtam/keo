# Graph Report - music_project  (2026-12-12)

## Corpus Check
- 129 files · ~138,311 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 4, .lock 3, .ico 2)

## Summary
- 2405 nodes · 6116 edges · 111 communities (98 shown, 13 thin omitted)
- Extraction: 76% EXTRACTED · 24% INFERRED · 0% AMBIGUOUS · INFERRED: 1440 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `616c6787`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- .add_to_library
- vue
- SongRow
- SetupPage.vue
- .enqueue
- FakeCatalog
- create_app
- Worker
- youtube_dl.py
- Review Page UI
- Catalog
- .list_songs
- HistoryItem
- .add_review
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- config.py
- download_youtube_audio
- GitHub Publish Workflow
- Queue & History API Routes
- Project Docs & Feature Inventory
- GlobalSearchModal.vue
- Library
- Queue API Tests & Formatting
- sync_followed_artists
- SongList.vue
- SpotdlSettings
- ._process_youtube
- Frontend Vite & Build Tooling
- test_history.py
- recycle.py
- 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu
- _collect_rows
- classify
- is_authorized
- on
- Kéo (`music_project`) — Complete Project Overview
- showError
- Docker Compose Runtime Config
- conftest.py
- Activity Page UI
- History Pull Progress Tracker
- json
- routes_library.py
- pytest
- Frontend TypeScript Config
- `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker
- PlaylistRef
- normalize
- Background Scheduler Loop
- code/KeoLogo.vue
- routes_browse.py
- Playwright E2E Tests
- test_web_auth_api.py
- .create_initial_user
- test_web_settings.py
- Library & Catalog
- is_close
- App.vue
- AuthUser
- FakeMusicBrainz
- test_library.py
- syncQueryAndReload
- test_main.py
- test_trigger_media_refresh_gets_url_and_swallows_errors
- Viewbox
- Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)
- BrowsePage.vue
- reset_password
- Python Package Manifest
- apiPostJson
- _song
- test_artist_check_unconfigured_ytm_when_musicbrainz_misses
- 1. Knowledge base first: graphify
- routes_settings.py
- OrganizePreviewPage.vue
- deezer.py
- routes_api.py
- FakeYTMusic
- test_web_search.py
- Deezer
- notify.py
- ensure_services_auth_user
- spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
- sqlite-fts5-vietnamese-diacritics-and-d-stroke.md
- build_app
- Architecture decisions and invariants from Kéo audit Waves 1 to 3
- test_youtube_dl.py
- Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded
- Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed
- resolve_yt_dlp_output
- write_tags
- keo
- findScrollParent
- library.py
- test_web_browse.py
- test_first_run_setup.py
- test_embed_cover_art_supports_containers_and_guards_invalid_inputs
- require_page
- yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap
- _Logger
- _json_safe
- test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses
- KeoLogo.tsx
- Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)
- test_fetch_lrclib_lyrics_returns_synced_and_plain
- test_embed_lyrics_supports_containers_and_ignores_blank_or_bad
- Plan: Fix 4 Windows Path Failures in Baseline Pytest

## God Nodes (most connected - your core abstractions)
1. `Library` - 166 edges
2. `get_services()` - 90 edges
3. `SpotdlSettings` - 65 edges
4. `Worker` - 62 edges
5. `apiPostJson()` - 53 edges
6. `Catalog` - 51 edges
7. `ConfigError` - 43 edges
8. `normalize()` - 39 edges
9. `run_pull()` - 35 edges
10. `CookieGate` - 32 edges

## Surprising Connections (you probably didn't know these)
- `Why This Works` --references--> `resolve_yt_dlp_output()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Solution` --references--> `build_yt_dlp_args()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `E. Lịch Tự Động, Tích Hợp & Bảo Mật` --references--> `Scheduler`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/history.py
- `Prevention` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `What Didn't Work` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (111 total, 13 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.02
Nodes (91): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumCoverSrc(), albumDetailOpen, albumSections (+83 more)

### Community 1 - ".add_to_library"
Cohesion: 0.08
Nodes (38): Prevention / Guardrail, Prevention / Guardrail, MBTrack, _row_to_song(), test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_deduplicates_deezer_single_onto_owned_album_track(), test_scanned_song_cache_and_missing_cleanup(), test_set_audio_cache_preserves_release_group_album_and_track() (+30 more)

### Community 2 - "vue"
Cohesion: 0.07
Nodes (26): vue, accentFill, cssHeight, grooveWidth, isTextVariant, markTransform, numericSize, Props (+18 more)

### Community 3 - "SongRow"
Cohesion: 0.25
Nodes (4): _add(), CatalogError, _songs(), test_unconfigured_catalog_raises_and_hot_reloads_with_use()

### Community 4 - "SetupPage.vue"
Cohesion: 0.09
Nodes (28): 3. Project map, 10. Frontend SPA (`ui/src/`), Settings, apiGet(), apiPostForm(), handleResponse(), parseErrorDetail(), authFile (+20 more)

### Community 5 - ".enqueue"
Cohesion: 0.09
Nodes (53): 4. Invariants (do not break), test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_plan_organize_prefers_embedded_tags_over_stale_db_artist(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(), test_dashboard_counts_review_and_jobs() (+45 more)

### Community 6 - "FakeCatalog"
Cohesion: 0.22
Nodes (3): MoodRef, PlaylistRef, FakeCatalog

### Community 7 - "create_app"
Cohesion: 0.22
Nodes (3): create_app(), _make_icon_route(), spa_index()

### Community 8 - "Worker"
Cohesion: 0.06
Nodes (45): Why This Works, Worker, submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_edition_flagged_and_direct_youtube_skip_ytm_swap_and_deezer_enrichment(), test_finished_download_marks_the_song_owned() (+37 more)

### Community 9 - "youtube_dl.py"
Cohesion: 0.09
Nodes (10): 6. Download Pipeline & Fallback Strategy, embed_cover_art(), embed_lyrics(), fetch_lrclib_lrc(), fetch_lrclib_lyrics(), terminate_active_youtube(), terminate_proc(), find_invalid_icon_classes() (+2 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (70): apiDelete(), syncSidebar(), refreshSidebar(), setReviewCount(), activeJobs, allFilteredSelected, applyReviewResponse(), artistAutoQueue (+62 more)

### Community 11 - "Catalog"
Cohesion: 0.19
Nodes (12): Catalog, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_mood_playlists(), test_moods(), test_playlist() (+4 more)

### Community 12 - ".list_songs"
Cohesion: 0.06
Nodes (57): Filesystem, Media Info, Recycle Bin & System, AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall (+49 more)

### Community 13 - "HistoryItem"
Cohesion: 0.19
Nodes (12): Architecture Health & Open Questions, is_due(), HeardCount, HistoryItem, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_after_an_ok_pull_today(), test_not_due_before_the_hour(), test_not_retried_the_same_day_after_an_attempt() (+4 more)

### Community 14 - ".add_review"
Cohesion: 0.18
Nodes (15): Prevention, DismissedRow, ReviewRow, test_close_match_review_downloads_and_clears_review(), test_add_review_keeps_or_replaces(), test_add_review_supports_close_match_reason_and_migrates_old_table(), test_add_review_supports_pending_reason(), test_dismiss_removes_from_review_and_does_not_blacklist() (+7 more)

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.07
Nodes (38): accountUsername, activeSection, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea() (+30 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.05
Nodes (35): AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addedAlbum, addedTrackIds, addingAlbum (+27 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (32): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, data, downloadSong() (+24 more)

### Community 18 - "config.py"
Cohesion: 0.15
Nodes (7): _blank(), _check_spotdl(), _coerce(), DownloadConfig, _load_file(), _one_of(), _validate_charts_country()

### Community 19 - "download_youtube_audio"
Cohesion: 0.16
Nodes (10): Solution, Why This Works, download_youtube_audio(), DownloadResult, run_tracked_subprocess(), _set_active_yt_proc(), test_download_youtube_audio_failure(), test_download_youtube_audio_success() (+2 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.13
Nodes (27): Solution, Job, require_download(), api_review_bulk_download(), api_download(), api_download_batch(), api_history_pull(), api_history_status() (+19 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "GlobalSearchModal.vue"
Cohesion: 0.06
Nodes (34): added, adding, addSong(), brokenCovers, catalogAlbums, catalogArtists, CatalogSearchResponse, catalogSongs (+26 more)

### Community 24 - "Library"
Cohesion: 0.04
Nodes (21): Solution, Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work (+13 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.10
Nodes (16): format_job_time(), add_weak_row(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_api_downloads_batch_queues_missing_skips_owned_and_caps_size(), test_job_time_uses_the_configured_zone(), test_jobs_api_hides_pull_facts_when_they_were_not_stored(), test_jobs_api_lists_newest_first() (+8 more)

### Community 26 - "sync_followed_artists"
Cohesion: 0.13
Nodes (16): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, WatchedPlaylist, SongRow, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues() (+8 more)

### Community 27 - "SongList.vue"
Cohesion: 0.21
Nodes (12): added, adding, addToLibrary(), brokenCovers, download(), loading, playingKey, queued (+4 more)

### Community 28 - "SpotdlSettings"
Cohesion: 0.13
Nodes (30): 3. Knowledge Graph Structural Insights, Hyperedges (Cross-Cutting Pipelines), Top 10 God Nodes (Most Connected Abstractions), SpotdlSettings, _cookie_mtime(), CookieGate, ProbeResult, Clock (+22 more)

### Community 29 - "._process_youtube"
Cohesion: 0.12
Nodes (12): 2. Worker Staging, Retries & Process Lifecycle (Wave 2 — Schema v19), Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output, Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work (+4 more)

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.09
Nodes (27): @iconify-json/material-symbols, @nuxt/ui, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-router, vue-tsc (+19 more)

### Community 31 - "test_history.py"
Cohesion: 0.33
Nodes (14): plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing(), test_multiple_unowned_songs_are_all_added_to_review(), test_owned_song_is_skipped() (+6 more)

### Community 32 - "recycle.py"
Cohesion: 0.12
Nodes (24): cleanup_recycle(), delete_from_recycle(), empty_recycle(), _ensure_ignore_markers(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem (+16 more)

### Community 33 - "3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu"
Cohesion: 0.07
Nodes (26): 1. Bản Chất & Triết Lý Sản Phẩm, 1. Vì Sao "Cây Kéo Hướng Xuống" Là Ý Tưởng Cực Kỳ Đắt Giá?, 2. Quy Tắc Hình Học Bắt Buộc (Tránh Các Cạm Bẫy Khi Vẽ Kéo Dựng Đứng), 2. Toàn Bộ Tính Năng & Luồng Sử Dụng, 3. Kiến Trúc & Hệ Thống Giao Diện Hiện Tại, 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu, 4. Bảng So Sánh Chọn Lựa, 5. Quy Chuẩn Lockup, Màu Sắc & Biến Thể Kích Thước (+18 more)

### Community 34 - "_collect_rows"
Cohesion: 0.17
Nodes (13): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), _pkg_version(), run_health_checks(), api_system_status(), _collect_rows(), _groups(), _is_upgradable(), _quality_tier() (+5 more)

### Community 35 - "classify"
Cohesion: 0.17
Nodes (9): classify(), live_probe(), _probe_one(), _youtube_dl(), test_a_broken_probe_is_unknown(), test_any_other_format_list_is_free(), test_format_141_or_774_is_premium(), test_live_probe_falls_back_across_probe_urls() (+1 more)

### Community 36 - "is_authorized"
Cohesion: 0.35
Nodes (7): 3. Security Controls (Wave 2 — Schema v19), _app_services(), extract_api_key(), is_authorized(), session_value(), require_api(), test_auth_helpers_api_key_sources_rotation_and_session_isolation()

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

### Community 41 - "conftest.py"
Cohesion: 0.07
Nodes (21): Event, auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in() (+13 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.13
Nodes (16): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+8 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "json"
Cohesion: 0.18
Nodes (17): apply_choice(), auth_gaps(), _latest_pypi_version(), test_a_normal_format_works_without_a_cookie_file(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete(), test_generate_lrc_can_be_toggled_directly() (+9 more)

### Community 45 - "routes_library.py"
Cohesion: 0.07
Nodes (56): Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Problem / Symptom, Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution (+48 more)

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
Cohesion: 0.17
Nodes (7): Prevention, Problem, Solution, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves, _mood_playlists_from_browse(), test_mood_playlists_from_browse_skips_non_playlist_sections(), _two_row()

### Community 50 - "normalize"
Cohesion: 0.20
Nodes (13): Prevention / Guardrail, Problem, Root Cause, Solution, Unifying Deezer search, tracklist, and ownership matching across multi-artist, diacritic, and bilingual metadata, artists_overlap(), fold_diacritics(), normalize() (+5 more)

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.14
Nodes (8): Scheduler, HistoryPull, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull()

### Community 52 - "code/KeoLogo.vue"
Cohesion: 0.22
Nodes (8): accentFill, cssHeight, grooveWidth, markTransform, numericSize, Props, props, viewBox

### Community 53 - "routes_browse.py"
Cohesion: 0.27
Nodes (8): charts_country_label(), is_synthetic_id(), song_json(), api_charts(), api_mood(), api_moods(), api_playlist(), api_radio()

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.17
Nodes (8): readToken(), signIn(), readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "test_web_auth_api.py"
Cohesion: 0.17
Nodes (4): FakeSpotdl, _make_request(), test_library_migrates_v6_to_v7_with_auth_user(), test_run_health_checks_api_key_length()

### Community 56 - ".create_initial_user"
Cohesion: 0.25
Nodes (4): SetupAlreadyCompleteError, _validate_credentials(), test_login_rate_limit_and_https_secure_cookie(), test_logout_revokes_session_spray_limit_query_toggle_and_origin_csrf()

### Community 57 - "test_web_settings.py"
Cohesion: 0.09
Nodes (10): ScheduledTask, test_history_pull_triggers_background_pull(), auth_file(), config_file(), page(), test_cookie_upload_writes_the_file_and_hides_the_bytes(), test_current_premium_choice_without_a_cookie_file_is_shown(), test_opus_is_saved_when_the_cookie_file_exists() (+2 more)

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "is_close"
Cohesion: 0.16
Nodes (18): Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works, is_close() (+10 more)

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

### Community 61 - "AuthUser"
Cohesion: 0.30
Nodes (6): AuthUser, hash_password(), _row_to_auth_user(), test_v7_migrated_user_login_without_token_backfills_session_secret(), test_create_app_reset_password_env_preserves_api_key(), test_library_auth_user_seed_verify_update_and_rotate()

### Community 62 - "FakeMusicBrainz"
Cohesion: 0.25
Nodes (4): DeezerArtist, DeezerError, ReleaseGroup, FakeMusicBrainz

### Community 63 - "test_library.py"
Cohesion: 0.12
Nodes (23): test_add_to_library_inserts_and_deduplicates(), test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome(), test_fresh_db_sets_user_version_and_columns(), test_is_owned_matches_diacritics_bilingual_and_stage_names(), test_is_owned_matches_mv_title_against_clean_song(), test_jobs_supports_youtube_source_and_migrates_old_table() (+15 more)

### Community 64 - "syncQueryAndReload"
Cohesion: 0.15
Nodes (14): clearArtistFilter(), clearSearchFilter(), defaultSortOrder(), filterByArtist(), onArtistRowSelect(), onSortChange(), openArtistCheck(), openArtistFromList() (+6 more)

### Community 66 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.15
Nodes (5): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_ssrf_blocks_cloud_metadata_ips_but_allows_lan_urls(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 67 - "Viewbox"
Cohesion: 0.31
Nodes (10): OuterGrooveLoop, ScissorBladeLeft, ScissorBladeRight, SpindleCore, Viewbox, VinylGroove1, VinylGroove2, VinylGroove3 (+2 more)

### Community 68 - "Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)"
Cohesion: 0.15
Nodes (9): services, Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works (+1 more)

### Community 69 - "BrowsePage.vue"
Cohesion: 0.15
Nodes (11): error, loading, Mode, mode, MoodRef, moodSections, PlaylistRef, playlists (+3 more)

### Community 70 - "reset_password"
Cohesion: 0.25
Nodes (3): reset_password(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_reset_password_cli_helper()

### Community 73 - "apiPostJson"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 74 - "_song"
Cohesion: 0.19
Nodes (10): Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works, `ytmusicapi` injects OMV/UGC view counts into item `artists`, _parse_duration() (+2 more)

### Community 76 - "1. Knowledge base first: graphify"
Cohesion: 0.25
Nodes (7): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 77 - "routes_settings.py"
Cohesion: 0.20
Nodes (21): Configuration & Cookie Gate, Problem, atomic_write_bytes(), cookie_ready(), is_premium(), _render(), _replace_assignment(), save_charts_country() (+13 more)

### Community 78 - "OrganizePreviewPage.vue"
Cohesion: 0.15
Nodes (11): applying, applyRenames(), columns, error, loading, moves, OrganizeMove, OrganizePreviewResponse (+3 more)

### Community 79 - "deezer.py"
Cohesion: 0.20
Nodes (11): _deezer_artist_matches(), _looks_like_album_track(), match_deezer_track(), artist_tokens(), _artists_close(), clean_title(), edition_flags(), is_mv_title() (+3 more)

### Community 80 - "routes_api.py"
Cohesion: 0.07
Nodes (78): get_services(), _sidebar_status(), api_activity(), api_auth_status(), api_check_cookie(), api_check_updates(), api_dashboard(), api_events() (+70 more)

### Community 82 - "test_web_search.py"
Cohesion: 0.17
Nodes (3): test_download_api_reports_an_owned_song(), test_search_musicbrainz_returns_albums_and_songs(), test_search_returns_annotated_artists_without_ytm_fallback()

### Community 83 - "Deezer"
Cohesion: 0.14
Nodes (11): _album_to_rg(), Deezer, _default_fetch(), test_deezer_artist_picture_matches_and_filters_placeholders(), test_deezer_artist_release_groups_and_tracks(), fake_fetch(), test_deezer_captures_preview_urls_on_tracks(), test_deezer_rate_limits_bursts() (+3 more)

### Community 84 - "notify.py"
Cohesion: 0.36
Nodes (4): _is_blocked_ip(), _is_blocked_metadata_url(), _is_discord(), send_notification()

### Community 85 - "ensure_services_auth_user"
Cohesion: 0.32
Nodes (6): ensure_services_auth_user(), api_login(), _login_failures(), LoginRequest, _recent_failures(), _record_failure()

### Community 86 - "spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL"
Cohesion: 0.15
Nodes (10): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, Prevention, Problem, Solution (+2 more)

### Community 87 - "sqlite-fts5-vietnamese-diacritics-and-d-stroke.md"
Cohesion: 0.33
Nodes (5): Prevention, Problem, Related, Root Cause, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search

### Community 88 - "build_app"
Cohesion: 0.22
Nodes (9): 4. Backend Modules Reference (`src/keo/`), Entrypoints & Core Records, Music Catalogs, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success() (+1 more)

### Community 89 - "Architecture decisions and invariants from Kéo audit Waves 1 to 3"
Cohesion: 0.29
Nodes (7): 4. Real-Time & Playback UX (Wave 3), Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, When to Apply, Why This Matters

### Community 90 - "test_youtube_dl.py"
Cohesion: 0.36
Nodes (9): build_yt_dlp_args(), test_build_yt_dlp_args_default(), test_build_yt_dlp_args_prefers_native_m4a_and_honors_bitrate(), test_build_yt_dlp_args_supports_artist_subfolder_template(), test_build_yt_dlp_args_uses_music_youtube_with_cookies_and_honors_skip_album_art(), test_build_yt_dlp_args_uses_output_template_and_max_length(), test_build_yt_dlp_args_uses_ytsearch_for_synthetic_mb_id(), test_build_yt_dlp_args_wires_sponsorblock_restrict_proxy_ffmpeg_and_extra_args() (+1 more)

### Community 91 - "Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded"
Cohesion: 0.33
Nodes (4): Problem, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms, What Didn't Work

### Community 92 - "Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed"
Cohesion: 0.07
Nodes (24): Hyphenated Iconify collections like `material-symbols` require colon syntax in Nuxt UI, Prevention, Problem, Root Cause, Solution, 1. Mobile-Safe Navbar, Toolbar, and Floating FAB Clearance, 2. Strict 2-Font Scope (`Roboto Flex` vs `JetBrains Mono`) & Vietnamese Subset Requirement, 3. Explicit `id` and `name` on Nuxt UI v4 Form Controls (+16 more)

### Community 93 - "resolve_yt_dlp_output"
Cohesion: 0.40
Nodes (5): format_output_template(), resolve_yt_dlp_output(), sanitize_filename(), test_format_output_template_album_track_and_fallbacks(), test_sanitize_filename()

### Community 94 - "write_tags"
Cohesion: 0.40
Nodes (3): write_tags(), test_write_tags_is_noop_when_all_fields_empty(), test_write_tags_sets_artist_and_title_and_ignores_bad_files()

### Community 95 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 96 - "findScrollParent"
Cohesion: 0.50
Nodes (4): Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 97 - "library.py"
Cohesion: 0.10
Nodes (4): _artist_in_filename(), LoginRequired, Services, _start_thread()

### Community 98 - "test_web_browse.py"
Cohesion: 0.20
Nodes (3): test_browse_api_needs_the_token(), test_radio_and_playlist_annotate_library_ownership_and_active_jobs(), test_radio_api_resolves_mb_synthetic_id()

### Community 99 - "test_first_run_setup.py"
Cohesion: 0.21
Nodes (10): Surprising Connections, _make_request(), test_create_initial_user_and_verify(), test_first_run_setup_api_and_ytm_hot_reload(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_setup_remember_false_omits_max_age(), test_setup_spa_redirects() (+2 more)

### Community 102 - "yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap"
Cohesion: 0.33
Nodes (6): Prevention, Problem, Related Issues, Symptoms, What Didn't Work, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap

### Community 108 - "Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)"
Cohesion: 0.50
Nodes (3): Folder Structure, Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove), Quick Integration into Kéo

### Community 114 - "Plan: Fix 4 Windows Path Failures in Baseline Pytest"
Cohesion: 0.50
Nodes (3): Changes, Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 887 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `.add_to_library`, `SetupPage.vue`, `.enqueue`, `Worker`, `.list_songs`, `HistoryItem`, `.add_review`, `sync_followed_artists`, `SpotdlSettings`, `._process_youtube`, `recycle.py`, `_collect_rows`, `is_authorized`, `conftest.py`, `History Pull Progress Tracker`, `Background Scheduler Loop`, `test_web_auth_api.py`, `.create_initial_user`, `test_web_settings.py`, `AuthUser`, `test_library.py`, `reset_password`, `1. Knowledge base first: graphify`, `build_app`, `library.py`, `test_first_run_setup.py`?**
  _High betweenness centrality (0.161) - this node is a cross-community bridge._
- **Are the 42 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 42 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.020146520146520148 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `showError` to `Library Page UI`, `vue`, `SetupPage.vue`, `apiPostJson`, `Activity Page UI`, `Review Page UI`, `1. Knowledge base first: graphify`, `App.vue`, `OrganizePreviewPage.vue`, `Search Page & Album Slideover`, `Settings & Setup UI Forms`, `Song Detail Page UI`, `GlobalSearchModal.vue`, `SongList.vue`, `SpotdlSettings`?**
  _High betweenness centrality (0.123) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `.add_to_library` be split into smaller, more focused modules?**
  _Cohesion score 0.0797872340425532 - nodes in this community are weakly interconnected._