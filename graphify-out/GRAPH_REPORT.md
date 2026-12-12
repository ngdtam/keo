# Graph Report - music_project  (2026-12-11)

## Corpus Check
- 129 files · ~133,557 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 4, .lock 3, .ico 2)

## Summary
- 2342 nodes · 5918 edges · 97 communities (86 shown, 11 thin omitted)
- Extraction: 76% EXTRACTED · 24% INFERRED · 0% AMBIGUOUS · INFERRED: 1414 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `803bc479`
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
- download_youtube_audio
- Worker
- fetch_lrclib_lrc
- Review Page UI
- Catalog
- config.py
- HistoryItem
- _Logger
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- conftest.py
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
- library.py
- 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu
- syncQueryAndReload
- test_migrate_v17_to_v18_backfills_file_state_indexes_and_fts_triggers
- synthetic_mb_id
- on
- test_history.py
- showError
- Docker Compose Runtime Config
- test_web_ui_api.py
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
- code/KeoLogo.vue
- routes_browse.py
- Playwright E2E Tests
- test_web_home.py
- test_first_run_setup.py
- test_web_settings.py
- Library & Catalog
- normalize
- App.vue
- routes_queue.py
- scan.py
- .mark_owned
- PlaylistRef
- .start
- CookieGate
- Viewbox
- test_embed_cover_art_supports_containers_and_guards_invalid_inputs
- spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
- recycle.py
- Python Package Manifest
- TrashPage.vue
- _song
- findScrollParent
- SpotdlSettings
- virtualWindow
- test_embed_lyrics_supports_containers_and_ignores_blank_or_bad
- match.py
- routes_api.py
- FakeYTMusic
- config.py
- albumCoverSrc
- .audio_path
- spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
- _library_page_data
- Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed
- SpotdlSettings
- test_web_ui_icons.py
- test_web_browse.py
- .record_event
- keo
- SourceBadge.vue
- reset_password.py
- KeoLogo.tsx
- Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)

## God Nodes (most connected - your core abstractions)
1. `Library` - 164 edges
2. `get_services()` - 89 edges
3. `SpotdlSettings` - 66 edges
4. `Worker` - 63 edges
5. `apiPostJson()` - 53 edges
6. `Catalog` - 51 edges
7. `ConfigError` - 43 edges
8. `normalize()` - 36 edges
9. `run_pull()` - 35 edges
10. `Job` - 33 edges

## Surprising Connections (you probably didn't know these)
- `1. Bản Chất & Triết Lý Sản Phẩm` --references--> `clean_title()`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/match.py
- `Solution` --references--> `is_synthetic_id()`  [INFERRED]
  docs/solutions/integration-issues/spotdl-needs-ytm-pipe-url-for-premium-256k.md → src/keo/match.py
- `E. Lịch Tự Động, Tích Hợp & Bảo Mật` --references--> `Scheduler`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/history.py
- `Why This Works` --references--> `resolve_yt_dlp_output()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Solution` --references--> `build_yt_dlp_args()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (97 total, 11 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.02
Nodes (80): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, albumSections, allVisibleAlbums (+72 more)

### Community 1 - ".add_to_library"
Cohesion: 0.06
Nodes (49): Prevention / Guardrail, Prevention / Guardrail, MBTrack, test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_deduplicates_deezer_single_onto_owned_album_track(), test_add_to_library_inserts_and_deduplicates(), test_scanned_song_cache_and_missing_cleanup(), test_set_audio_cache_preserves_release_group_album_and_track() (+41 more)

### Community 2 - "vue"
Cohesion: 0.07
Nodes (34): @nuxt/ui, vue, vue-router, dependencies, @nuxt/ui@^4.0.0, vue@^3.5.0, vue-router@^4.5.0, app (+26 more)

### Community 3 - "SongRow"
Cohesion: 0.23
Nodes (5): _add(), _songs(), SongRow, test_unconfigured_catalog_raises_and_hot_reloads_with_use(), search()

### Community 4 - "SetupPage.vue"
Cohesion: 0.08
Nodes (34): 3. Project map, 10. Frontend SPA (`ui/src/`), apiGet(), apiPostForm(), apiPostJson(), handleResponse(), parseErrorDetail(), addAlbum() (+26 more)

### Community 5 - ".mark_owned"
Cohesion: 0.11
Nodes (37): test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome(), test_housekeep_trims_old_history_and_finished_jobs(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_requeue_running_after_a_restart() (+29 more)

### Community 6 - "FakeCatalog"
Cohesion: 0.19
Nodes (3): CatalogError, MoodRef, FakeCatalog

### Community 7 - "download_youtube_audio"
Cohesion: 0.15
Nodes (12): Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap (+4 more)

### Community 8 - "Worker"
Cohesion: 0.07
Nodes (37): 6. Download Pipeline & Fallback Strategy, Why This Works, Worker, submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned() (+29 more)

### Community 9 - "fetch_lrclib_lrc"
Cohesion: 0.14
Nodes (4): fetch_lrclib_lrc(), fetch_lrclib_lyrics(), test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses(), test_fetch_lrclib_lyrics_returns_synced_and_plain()

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (69): apiDelete(), syncSidebar(), refreshSidebar(), activeJobs, allFilteredSelected, applyReviewResponse(), artistAutoQueue, artistInput (+61 more)

### Community 11 - "Catalog"
Cohesion: 0.15
Nodes (18): Surprising Connections, Catalog, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_mood_playlists(), test_moods() (+10 more)

### Community 12 - "config.py"
Cohesion: 0.08
Nodes (36): Changes, Diagnosis (Verified on Current Tree), Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification, Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Problem, Related Issues (+28 more)

### Community 13 - "HistoryItem"
Cohesion: 0.18
Nodes (11): HeardCount, ScheduledTask, HistoryItem, test_failed_history_call_changes_nothing(), test_count_recent_counts_today_yesterday_and_this_week(), test_count_today_counts_only_today(), test_failed_pull_is_not_an_ok_pull(), test_run_health_checks_reports_music_tools_and_pull() (+3 more)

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
Cohesion: 0.06
Nodes (26): _album_to_rg(), Deezer, DeezerError, _default_fetch(), ReleaseGroup, auth(), catalog(), client() (+18 more)

### Community 19 - "test_youtube_dl.py"
Cohesion: 0.13
Nodes (16): build_yt_dlp_args(), sanitize_filename(), test_build_yt_dlp_args_default(), test_build_yt_dlp_args_prefers_native_m4a_and_honors_bitrate(), test_build_yt_dlp_args_supports_artist_subfolder_template(), test_build_yt_dlp_args_uses_music_youtube_with_cookies_and_honors_skip_album_art(), test_build_yt_dlp_args_uses_output_template_and_max_length(), test_build_yt_dlp_args_uses_ytsearch_for_synthetic_mb_id() (+8 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.18
Nodes (18): Solution, require_download(), api_download(), api_download_batch(), api_history_pull(), api_history_status(), api_jobs(), api_retry() (+10 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "GlobalSearchModal.vue"
Cohesion: 0.08
Nodes (26): added, adding, addSong(), brokenCovers, catalogAlbums, catalogSongs, downloading, downloadSong() (+18 more)

### Community 24 - "Library"
Cohesion: 0.05
Nodes (15): Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work, Why This Works (+7 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.10
Nodes (18): format_job_time(), add_weak_row(), _cookie(), test_a_free_account_is_409(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_an_expired_cookie_is_409_and_the_next_tap_does_not_probe(), test_an_unknown_probe_is_409() (+10 more)

### Community 26 - "._process_youtube"
Cohesion: 0.18
Nodes (9): 2. Worker Staging, Retries & Process Lifecycle (Wave 2 — Schema v19), Symptoms, Solution, _is_provider_error(), embed_lyrics(), read_audio_duration(), resolve_yt_dlp_output(), write_tags() (+1 more)

### Community 27 - "SongList.vue"
Cohesion: 0.08
Nodes (26): CatalogSearchResponse, added, adding, addToLibrary(), brokenCovers, download(), loading, playingKey (+18 more)

### Community 28 - "test_cookies.py"
Cohesion: 0.13
Nodes (24): classify(), live_probe(), _probe_one(), ProbeResult, _youtube_dl(), Clock, cookie(), gate() (+16 more)

### Community 29 - "app.py"
Cohesion: 0.10
Nodes (13): 8. Authentication, Onboarding & Security, 3. Security Controls (Wave 2 — Schema v19), create_app(), _make_icon_route(), spa_index(), _app_services(), ensure_services_auth_user(), extract_api_key() (+5 more)

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.11
Nodes (21): @iconify-json/material-symbols, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-tsc, @iconify-json/material-symbols@^1.2.102, devDependencies (+13 more)

### Community 31 - "youtube_dl.py"
Cohesion: 0.20
Nodes (3): embed_cover_art(), terminate_active_youtube(), terminate_proc()

### Community 32 - "library.py"
Cohesion: 0.11
Nodes (8): backup_data(), check_package_updates(), last_backup_date(), _run_backup(), FakeSpotdl, test_backup_data_copies_db_config_and_rotates(), test_check_package_updates_compares_pypi_versions(), test_run_health_checks_api_key_length()

### Community 33 - "3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu"
Cohesion: 0.07
Nodes (26): 1. Bản Chất & Triết Lý Sản Phẩm, 1. Vì Sao "Cây Kéo Hướng Xuống" Là Ý Tưởng Cực Kỳ Đắt Giá?, 2. Quy Tắc Hình Học Bắt Buộc (Tránh Các Cạm Bẫy Khi Vẽ Kéo Dựng Đứng), 2. Toàn Bộ Tính Năng & Luồng Sử Dụng, 3. Kiến Trúc & Hệ Thống Giao Diện Hiện Tại, 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu, 4. Bảng So Sánh Chọn Lựa, 5. Quy Chuẩn Lockup, Màu Sắc & Biến Thể Kích Thước (+18 more)

### Community 34 - "syncQueryAndReload"
Cohesion: 0.17
Nodes (13): clearArtistFilter(), clearSearchFilter(), defaultSortOrder(), filterByArtist(), onArtistRowSelect(), onSortChange(), openArtistCheck(), openArtistFromList() (+5 more)

### Community 35 - "test_migrate_v17_to_v18_backfills_file_state_indexes_and_fts_triggers"
Cohesion: 0.20
Nodes (6): Solution, test_migrate_v16_to_v17_deduplicates_and_restores_album(), test_migrate_v17_to_v18_backfills_file_state_indexes_and_fts_triggers(), test_migrate_v19_to_v20_rebuilds_fts_remove_diacritics_2(), test_library_search_ignores_vietnamese_diacritics_and_d_stroke(), test_settings_runs_search_reindex_task()

### Community 36 - "synthetic_mb_id"
Cohesion: 0.13
Nodes (18): Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Problem / Symptom, Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution (+10 more)

### Community 37 - "on"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - "test_history.py"
Cohesion: 0.10
Nodes (38): Prevention, sync_followed_artists(), sync_watched_playlists(), ReviewRow, WatchedPlaylist, plays(), pull(), test_close_match_review_downloads_and_clears_review() (+30 more)

### Community 39 - "showError"
Cohesion: 0.12
Nodes (27): addReleaseGroupToLibrary(), addRgTrackToLibrary(), allVisibleSelected, checkRowAlbum(), deleteSlideoverTrack(), downloadAlbumMissing(), downloadAlbumTrack(), downloadRow() (+19 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.13
Nodes (15): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+7 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.13
Nodes (16): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+8 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "SpotdlSettings"
Cohesion: 0.16
Nodes (16): apply_choice(), auth_gaps(), _latest_pypi_version(), test_build_app_wires_the_services(), test_a_normal_format_works_without_a_cookie_file(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete() (+8 more)

### Community 45 - "routes_library.py"
Cohesion: 0.18
Nodes (22): inside_music(), Job, _row_to_song(), Song, _bulk_library_items(), _cached_cover(), _collect_rows(), _delete_song_item() (+14 more)

### Community 46 - "pytest"
Cohesion: 0.18
Nodes (21): ConfigError, load_settings(), _require(), _zone(), env(), test_bad_setting_is_named(), test_data_dir_browser_json_takes_precedence_over_ytm_auth(), test_defaults_suit_a_regular_account() (+13 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "`yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker"
Cohesion: 0.29
Nodes (6): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker, test_pyproject_declares_yt_dlp_default_extra_for_ejs()

### Community 49 - ".mood_playlists"
Cohesion: 0.13
Nodes (10): 4. Real-Time & Playback UX (Wave 3), Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, When to Apply, Why This Matters, Prevention (+2 more)

### Community 50 - "Request"
Cohesion: 0.23
Nodes (9): add_library_track(), _catalog_http_error(), check_artist_releases(), check_song_album(), download_spotify(), download_video(), _matching_jobs(), song_cover() (+1 more)

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.10
Nodes (16): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), is_due(), Scheduler, HistoryPull, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_after_an_ok_pull_today() (+8 more)

### Community 52 - "code/KeoLogo.vue"
Cohesion: 0.22
Nodes (8): accentFill, cssHeight, grooveWidth, markTransform, numericSize, Props, props, viewBox

### Community 53 - "routes_browse.py"
Cohesion: 0.32
Nodes (7): charts_country_label(), is_synthetic_id(), api_charts(), api_mood(), api_moods(), api_playlist(), api_radio()

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.17
Nodes (8): readToken(), signIn(), readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "test_web_home.py"
Cohesion: 0.43
Nodes (4): _open(), test_auth_gap_shows_the_settings_sentence(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning()

### Community 56 - "test_first_run_setup.py"
Cohesion: 0.12
Nodes (19): AuthUser, hash_password(), _now(), _row_to_auth_user(), SetupAlreadyCompleteError, _validate_credentials(), _make_request(), test_create_initial_user_and_verify() (+11 more)

### Community 57 - "test_web_settings.py"
Cohesion: 0.12
Nodes (6): auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_opus_is_saved_when_the_cookie_file_exists()

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "normalize"
Cohesion: 0.15
Nodes (23): Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works, _artists_close() (+15 more)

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

### Community 61 - "routes_queue.py"
Cohesion: 0.15
Nodes (4): LoginRequired, require_api(), require_page(), _start_thread()

### Community 62 - "scan.py"
Cohesion: 0.05
Nodes (60): AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall, _parse() (+52 more)

### Community 63 - ".mark_owned"
Cohesion: 0.14
Nodes (24): Why This Works, _artist_in_filename(), test_artists_overlap_avoids_false_positives(), test_fresh_db_sets_user_version_and_columns(), test_is_owned_matches_diacritics_bilingual_and_stage_names(), test_is_owned_matches_mv_title_against_clean_song(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_mark_owned_updates_bookmarked_song_in_place() (+16 more)

### Community 64 - "PlaylistRef"
Cohesion: 0.53
Nodes (5): Solution, _mood_playlists_from_browse(), PlaylistRef, test_mood_playlists_from_browse_skips_non_playlist_sections(), _two_row()

### Community 66 - "CookieGate"
Cohesion: 0.06
Nodes (25): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 4. Backend Modules Reference (`src/keo/`), 5. Data Model & SQLite Schema (`src/keo/library.py`), 9. Complete HTTP / REST API Surface (`src/keo/web/`), Entrypoints & Core Records, Filesystem, Media Info, Recycle Bin & System (+17 more)

### Community 67 - "Viewbox"
Cohesion: 0.31
Nodes (10): OuterGrooveLoop, ScissorBladeLeft, ScissorBladeRight, SpindleCore, Viewbox, VinylGroove1, VinylGroove2, VinylGroove3 (+2 more)

### Community 69 - "spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL"
Cohesion: 0.40
Nodes (5): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works

### Community 70 - "recycle.py"
Cohesion: 0.27
Nodes (15): cleanup_recycle(), delete_from_recycle(), empty_recycle(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem, restore_from_recycle() (+7 more)

### Community 73 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 74 - "_song"
Cohesion: 0.19
Nodes (9): Prevention, Problem, Solution, What Didn't Work, Why This Works, `ytmusicapi` injects OMV/UGC view counts into item `artists`, _parse_duration(), _song() (+1 more)

### Community 75 - "findScrollParent"
Cohesion: 0.50
Nodes (4): Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 76 - "SpotdlSettings"
Cohesion: 0.13
Nodes (13): Configuration & Cookie Gate, Top 10 God Nodes (Most Connected Abstractions), cookie_ready(), DownloadConfig, is_premium(), Settings, SpotdlSettings, _cookie_mtime() (+5 more)

### Community 77 - "virtualWindow"
Cohesion: 0.50
Nodes (4): albumWindow, artistWindow, rowWindow, virtualWindow()

### Community 79 - "match.py"
Cohesion: 0.13
Nodes (18): Deezer search and tracklist library matching gaps, Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, Prevention, Problem, Related (+10 more)

### Community 80 - "routes_api.py"
Cohesion: 0.05
Nodes (97): _pkg_version(), run_health_checks(), get_services(), _sidebar_status(), song_json(), api_activity(), api_auth_status(), api_check_cookie() (+89 more)

### Community 82 - "config.py"
Cohesion: 0.21
Nodes (7): services, _blank(), _check_spotdl(), _coerce(), _load_file(), _one_of(), _validate_charts_country()

### Community 84 - ".audio_path"
Cohesion: 0.29
Nodes (5): 4. Invariants (do not break), test_download_stores_nothing_when_no_file_appears(), test_download_stores_one_new_file(), test_missing_audio_path_does_not_guess_by_title(), test_two_title_matches_are_not_saved()

### Community 86 - "spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL"
Cohesion: 0.10
Nodes (15): Prevention, Problem, Solution, Why This Works, yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`, Problem, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms (+7 more)

### Community 87 - "_library_page_data"
Cohesion: 0.17
Nodes (16): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), _dashboard_stats(), _artist_group_key(), _format_bytes(), _group_artists(), _is_single_release(), _is_upgradable(), _library_page_data() (+8 more)

### Community 92 - "Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed"
Cohesion: 0.07
Nodes (24): Hyphenated Iconify collections like `material-symbols` require colon syntax in Nuxt UI, Prevention, Problem, Root Cause, Solution, 1. Mobile-Safe Navbar, Toolbar, and Floating FAB Clearance, 2. Strict 2-Font Scope (`Funnel Sans` vs `JetBrains Mono`), 3. Explicit `id` and `name` on Nuxt UI v4 Form Controls (+16 more)

### Community 94 - "SpotdlSettings"
Cohesion: 0.25
Nodes (7): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 97 - "test_web_ui_icons.py"
Cohesion: 0.47
Nodes (3): find_invalid_icon_classes(), test_find_invalid_icon_classes_catches_defects(), test_ui_uses_colon_material_symbols_only()

### Community 98 - "test_web_browse.py"
Cohesion: 0.20
Nodes (3): test_browse_api_needs_the_token(), test_radio_and_playlist_annotate_library_ownership_and_active_jobs(), test_radio_api_resolves_mb_synthetic_id()

### Community 100 - ".record_event"
Cohesion: 0.33
Nodes (4): Event, test_record_and_list_events(), test_activity_api_lists_recorded_events(), test_api_dashboard_library_review_activity_and_settings()

### Community 101 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 103 - "SourceBadge.vue"
Cohesion: 0.50
Nodes (3): meta, props, sourceKind

### Community 108 - "Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)"
Cohesion: 0.50
Nodes (3): Folder Structure, Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove), Quick Integration into Kéo

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 864 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `.add_to_library`, `SetupPage.vue`, `.mark_owned`, `Worker`, `HistoryItem`, `conftest.py`, `._process_youtube`, `app.py`, `library.py`, `test_migrate_v17_to_v18_backfills_file_state_indexes_and_fts_triggers`, `test_history.py`, `History Pull Progress Tracker`, `routes_library.py`, `Background Scheduler Loop`, `test_first_run_setup.py`, `routes_queue.py`, `scan.py`, `.mark_owned`, `CookieGate`, `recycle.py`, `SpotdlSettings`, `.audio_path`, `SpotdlSettings`, `.record_event`, `reset_password.py`?**
  _High betweenness centrality (0.151) - this node is a cross-community bridge._
- **Are the 54 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 54 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.021505376344086023 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `SetupPage.vue` to `Library Page UI`, `vue`, `showError`, `TrashPage.vue`, `Activity Page UI`, `Review Page UI`, `SpotdlSettings`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `GlobalSearchModal.vue`, `SongList.vue`, `App.vue`, `SpotdlSettings`?**
  _High betweenness centrality (0.115) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `.add_to_library` be split into smaller, more focused modules?**
  _Cohesion score 0.06433566433566433 - nodes in this community are weakly interconnected._