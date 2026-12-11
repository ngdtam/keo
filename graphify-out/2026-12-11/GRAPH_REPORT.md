# Graph Report - music_project  (2026-12-11)

## Corpus Check
- 116 files · ~103,328 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: (none) 4, .lock 3, .example 1)

## Summary
- 2215 nodes · 5731 edges · 98 communities (89 shown, 9 thin omitted)
- Extraction: 75% EXTRACTED · 25% INFERRED · 0% AMBIGUOUS · INFERRED: 1426 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b165808e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- .add_to_library
- routes_api.py
- SongRow
- apiPostJson
- .mark_owned
- routes_library.py
- itemKey
- Worker
- library.py
- Review Page UI
- create_app
- routes_settings.py
- HistoryItem
- _Logger
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- Deezer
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
- is_authorized
- Frontend Vite & Build Tooling
- youtube_dl.py
- main.py
- 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu
- syncQueryAndReload
- .mark_owned
- download_youtube_audio
- project-overview.md
- .get_review
- showError
- Docker Compose Runtime Config
- routes_browse.py
- Activity Page UI
- History Pull Progress Tracker
- SpotdlSettings
- match.py
- pytest
- Frontend TypeScript Config
- `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker
- catalog.py
- virtualWindow
- Background Scheduler Loop
- vue
- run_health_checks
- Playwright E2E Tests
- synthetic_mb_id
- test_web_auth_api.py
- test_web_settings.py
- Library & Catalog
- Catalog
- App.vue
- library.py
- scan.py
- test_library.py
- CatalogError
- conftest.py
- test_trigger_media_refresh_gets_url_and_swallows_errors
- Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)
- test_embed_cover_art_supports_containers_and_guards_invalid_inputs
- test_scheduler_skips_ytm_syncs_when_catalog_unconfigured
- recycle.py
- Python Package Manifest
- TrashPage.vue
- _song
- Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`
- BrowsePage.vue
- test_web_auth_api.py
- _collect_rows
- pathlib
- routes_api.py
- FakeYTMusic
- test_first_run_setup.py
- 3. Security Controls (Wave 2 — Schema v19)
- steps
- embed_cover_art
- spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
- DownloadConfig
- Job
- Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output
- `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves
- .record_event
- test_web_browse.py
- SpotdlSettings
- test_artist_check_unconfigured_ytm_when_musicbrainz_misses
- jobs.py
- Plan: Fix 4 Windows Path Failures in Baseline Pytest

## God Nodes (most connected - your core abstractions)
1. `Library` - 165 edges
2. `get_services()` - 89 edges
3. `SpotdlSettings` - 66 edges
4. `Worker` - 65 edges
5. `Catalog` - 53 edges
6. `apiPostJson()` - 52 edges
7. `ConfigError` - 44 edges
8. `normalize()` - 37 edges
9. `run_pull()` - 36 edges
10. `CookieGate` - 35 edges

## Surprising Connections (you probably didn't know these)
- `Prevention` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `What Didn't Work` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `E. Lịch Tự Động, Tích Hợp & Bảo Mật` --references--> `Scheduler`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/history.py
- `1. Bản Chất & Triết Lý Sản Phẩm` --references--> `clean_title()`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/match.py
- `What Didn't Work` --references--> `normalize()`  [INFERRED]
  docs/solutions/logic-errors/mv-title-cleaning-without-breaking-editions-or-db-keys.md → src/keo/match.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (98 total, 9 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.03
Nodes (65): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, allVisibleAlbums, allVisibleRows (+57 more)

### Community 1 - ".add_to_library"
Cohesion: 0.09
Nodes (29): Prevention / Guardrail, Prevention / Guardrail, _row_to_song(), test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_inserts_and_deduplicates(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_mark_owned_updates_bookmarked_song_in_place(), test_scanned_song_cache_and_missing_cleanup() (+21 more)

### Community 2 - "routes_api.py"
Cohesion: 0.10
Nodes (42): get_services(), api_activity(), api_auth_status(), api_dashboard(), api_events(), api_library(), api_library_bulk(), api_library_cover() (+34 more)

### Community 3 - "SongRow"
Cohesion: 0.25
Nodes (5): _add(), _songs(), SongRow, test_unconfigured_catalog_raises_and_hot_reloads_with_use(), search()

### Community 4 - "apiPostJson"
Cohesion: 0.08
Nodes (34): 3. Project map, 10. Frontend SPA (`ui/src/`), Settings, apiGet(), apiPostForm(), apiPostJson(), handleResponse(), parseErrorDetail() (+26 more)

### Community 5 - ".mark_owned"
Cohesion: 0.09
Nodes (50): test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_finish_records_the_outcome(), test_housekeep_trims_old_history_and_finished_jobs(), test_requeue_running_after_a_restart(), test_retry_requeues_a_failed_job(), test_dashboard_counts_review_and_jobs() (+42 more)

### Community 6 - "routes_library.py"
Cohesion: 0.14
Nodes (22): inside_music(), add_library_track(), AddAlbumRequest, AddAlbumTrack, AddTrackRequest, _bulk_library_items(), _cached_cover(), _catalog_http_error() (+14 more)

### Community 7 - "itemKey"
Cohesion: 0.22
Nodes (9): allVisibleSelected, isSelected(), itemKey(), openArtistCheck(), rowMenuItems(), selectedAlbumTracks, statusDotClass(), toggleAllVisible() (+1 more)

### Community 8 - "Worker"
Cohesion: 0.08
Nodes (39): Why This Works, Worker, submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned(), test_owned_song_is_not_queued() (+31 more)

### Community 9 - "library.py"
Cohesion: 0.18
Nodes (19): Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works, _artists_close() (+11 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (70): apiDelete(), syncSidebar(), refreshSidebar(), setReviewCount(), activeJobs, allFilteredSelected, applyReviewResponse(), artistAutoQueue (+62 more)

### Community 11 - "create_app"
Cohesion: 0.11
Nodes (7): create_app(), spa_index(), _open(), test_auth_gap_shows_the_settings_sentence(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning(), test_api_library_detail_handles_spotify_and_404()

### Community 12 - "routes_settings.py"
Cohesion: 0.14
Nodes (23): Problem, atomic_write_bytes(), _blank(), _check_spotdl(), _coerce(), is_premium(), _load_file(), _one_of() (+15 more)

### Community 13 - "HistoryItem"
Cohesion: 0.24
Nodes (7): HeardCount, test_failed_history_call_changes_nothing(), test_not_due_after_an_ok_pull_today(), test_count_recent_counts_today_yesterday_and_this_week(), test_count_today_counts_only_today(), test_failed_pull_is_not_an_ok_pull(), test_run_health_checks_reports_music_tools_and_pull()

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.07
Nodes (38): accountUsername, activeSection, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea() (+30 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.06
Nodes (33): AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addedAlbum, addedTrackIds, addingAlbum (+25 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (31): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, data, downloadSong() (+23 more)

### Community 18 - "Deezer"
Cohesion: 0.08
Nodes (17): Music Catalogs, _album_to_rg(), Deezer, DeezerError, _default_fetch(), MBTrack, ReleaseGroup, FakeMusicBrainz (+9 more)

### Community 19 - "test_youtube_dl.py"
Cohesion: 0.17
Nodes (14): build_yt_dlp_args(), test_build_yt_dlp_args_default(), test_build_yt_dlp_args_prefers_native_m4a_and_honors_bitrate(), test_build_yt_dlp_args_supports_artist_subfolder_template(), test_build_yt_dlp_args_uses_music_youtube_with_cookies_and_honors_skip_album_art(), test_build_yt_dlp_args_uses_output_template_and_max_length(), test_build_yt_dlp_args_uses_ytsearch_for_synthetic_mb_id(), test_build_yt_dlp_args_wires_sponsorblock_restrict_proxy_ffmpeg_and_extra_args() (+6 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.17
Nodes (22): Solution, require_download(), api_review_bulk_download(), _activity_events(), api_download(), api_download_batch(), api_history_pull(), api_history_status() (+14 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "GlobalSearchModal.vue"
Cohesion: 0.07
Nodes (30): added, adding, addSong(), brokenCovers, catalogAlbums, CatalogSearchResponse, catalogSongs, downloading (+22 more)

### Community 24 - "Library"
Cohesion: 0.06
Nodes (13): Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work, Why This Works (+5 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.10
Nodes (17): format_job_time(), add_weak_row(), _cookie(), test_a_free_account_is_409(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_an_expired_cookie_is_409_and_the_next_tap_does_not_probe(), test_an_unknown_probe_is_409() (+9 more)

### Community 26 - "._process_youtube"
Cohesion: 0.16
Nodes (11): 2. Worker Staging, Retries & Process Lifecycle (Wave 2 — Schema v19), When to Apply, Why This Works, Symptoms, Solution, Why This Works, resolve_yt_dlp_output(), terminate_active_youtube() (+3 more)

### Community 27 - "SongList.vue"
Cohesion: 0.21
Nodes (12): added, adding, addToLibrary(), brokenCovers, download(), loading, playingKey, queued (+4 more)

### Community 28 - "test_cookies.py"
Cohesion: 0.11
Nodes (33): Configuration & Cookie Gate, cookie_ready(), SpotdlSettings, classify(), _cookie_mtime(), CookieGate, live_probe(), _probe_one() (+25 more)

### Community 29 - "is_authorized"
Cohesion: 0.30
Nodes (7): _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized(), session_value(), test_token_free_auth_helpers_sessions_and_lockout_reset(), test_auth_helpers_api_key_sources_rotation_and_session_isolation()

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.11
Nodes (21): @iconify-json/material-symbols, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-tsc, @iconify-json/material-symbols@^1.2.102, devDependencies (+13 more)

### Community 31 - "youtube_dl.py"
Cohesion: 0.10
Nodes (6): embed_cover_art(), embed_lyrics(), read_audio_duration(), sanitize_filename(), test_embed_lyrics_supports_containers_and_ignores_blank_or_bad(), test_sanitize_filename()

### Community 32 - "main.py"
Cohesion: 0.13
Nodes (13): 4. Backend Modules Reference (`src/keo/`), Entrypoints & Core Records, Filesystem, Media Info, Recycle Bin & System, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success() (+5 more)

### Community 33 - "3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu"
Cohesion: 0.07
Nodes (26): 1. Bản Chất & Triết Lý Sản Phẩm, 1. Vì Sao "Cây Kéo Hướng Xuống" Là Ý Tưởng Cực Kỳ Đắt Giá?, 2. Quy Tắc Hình Học Bắt Buộc (Tránh Các Cạm Bẫy Khi Vẽ Kéo Dựng Đứng), 2. Toàn Bộ Tính Năng & Luồng Sử Dụng, 3. Kiến Trúc & Hệ Thống Giao Diện Hiện Tại, 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu, 4. Bảng So Sánh Chọn Lựa, 5. Quy Chuẩn Lockup, Màu Sắc & Biến Thể Kích Thước (+18 more)

### Community 34 - "syncQueryAndReload"
Cohesion: 0.25
Nodes (8): clearArtistFilter(), clearSearchFilter(), filterByArtist(), onSortChange(), primaryArtistName(), setFilter(), setLibraryView(), syncQueryAndReload()

### Community 35 - ".mark_owned"
Cohesion: 0.16
Nodes (18): test_artists_overlap_avoids_false_positives(), test_is_owned_matches_mv_title_against_clean_song(), test_owned_by_artist_overlap(), test_owned_by_audio_path_filename_artist(), test_owned_by_job_linked_to_spotify_song(), test_owned_by_normalized_name(), test_owned_by_spotify_id_in_songs(), test_owned_by_video_id() (+10 more)

### Community 36 - "download_youtube_audio"
Cohesion: 0.14
Nodes (13): Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap (+5 more)

### Community 37 - "project-overview.md"
Cohesion: 0.09
Nodes (19): build, image, services, keo, 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 5. Data Model & SQLite Schema (`src/keo/library.py`) (+11 more)

### Community 38 - ".get_review"
Cohesion: 0.11
Nodes (36): Prevention, sync_followed_artists(), sync_watched_playlists(), ReviewRow, plays(), pull(), test_close_match_review_downloads_and_clears_review(), test_dismiss_permanent_skips_future_history_pulls() (+28 more)

### Community 39 - "showError"
Cohesion: 0.23
Nodes (14): addReleaseGroupToLibrary(), addRgTrackToLibrary(), checkRowAlbum(), downloadAlbumMissing(), downloadAlbumTrack(), downloadRow(), libraryMenuItems, loadLibrary() (+6 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.13
Nodes (15): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+7 more)

### Community 41 - "routes_browse.py"
Cohesion: 0.10
Nodes (16): charts_country_label(), annotate_songs(), LoginRequired, require_api(), require_page(), Services, _sidebar_status(), song_json() (+8 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.13
Nodes (16): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+8 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "SpotdlSettings"
Cohesion: 0.19
Nodes (16): apply_choice(), auth_gaps(), test_a_normal_format_works_without_a_cookie_file(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete(), test_generate_lrc_can_be_toggled_directly(), test_m4a_and_disable_need_a_cookie_file_that_exists() (+8 more)

### Community 45 - "match.py"
Cohesion: 0.15
Nodes (12): Prevention, Problem, Related, Root Cause, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search, fold_diacritics(), _dashboard_stats(), _format_bytes() (+4 more)

### Community 46 - "pytest"
Cohesion: 0.15
Nodes (26): Diagnosis (Verified on Current Tree), ConfigError, _is_oauth(), load_settings(), _require(), _zone(), env(), test_bad_setting_is_named() (+18 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "`yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker"
Cohesion: 0.29
Nodes (6): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker, test_pyproject_declares_yt_dlp_default_extra_for_ejs()

### Community 49 - "catalog.py"
Cohesion: 0.24
Nodes (5): Solution, _mood_playlists_from_browse(), PlaylistRef, test_mood_playlists_from_browse_skips_non_playlist_sections(), _two_row()

### Community 50 - "virtualWindow"
Cohesion: 0.67
Nodes (3): albumWindow, rowWindow, virtualWindow()

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.12
Nodes (14): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), Top 10 God Nodes (Most Connected Abstractions), is_due(), Scheduler, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_before_the_hour() (+6 more)

### Community 52 - "vue"
Cohesion: 0.06
Nodes (37): @nuxt/ui, vue, vue-router, dependencies, @nuxt/ui@^4.0.0, vue@^3.5.0, vue-router@^4.5.0, meta (+29 more)

### Community 53 - "run_health_checks"
Cohesion: 0.67
Nodes (3): _pkg_version(), run_health_checks(), api_system_status()

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.19
Nodes (6): readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "synthetic_mb_id"
Cohesion: 0.15
Nodes (16): Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Problem / Symptom, Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution (+8 more)

### Community 56 - "test_web_auth_api.py"
Cohesion: 0.11
Nodes (15): AuthUser, hash_password(), _row_to_auth_user(), SetupAlreadyCompleteError, _validate_credentials(), reset_password(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup() (+7 more)

### Community 57 - "test_web_settings.py"
Cohesion: 0.09
Nodes (11): ScheduledTask, test_history_pull_triggers_background_pull(), auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_writes_the_file_and_hides_the_bytes() (+3 more)

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "Catalog"
Cohesion: 0.19
Nodes (13): Catalog, HistoryItem, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_mood_playlists(), test_moods() (+5 more)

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

### Community 61 - "library.py"
Cohesion: 0.16
Nodes (7): _artist_in_filename(), _artist_tokens(), _artists_overlap(), Song, is_synthetic_id(), normalize(), test_normalize()

### Community 62 - "scan.py"
Cohesion: 0.05
Nodes (58): AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall, _parse() (+50 more)

### Community 63 - "test_library.py"
Cohesion: 0.20
Nodes (11): Solution, test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_migrate_v16_to_v17_deduplicates_and_restores_album(), test_migrate_v17_to_v18_backfills_file_state_indexes_and_fts_triggers(), test_migrate_v19_to_v20_rebuilds_fts_remove_diacritics_2(), test_migrates_v0_db_preserving_rows() (+3 more)

### Community 64 - "CatalogError"
Cohesion: 0.19
Nodes (3): CatalogError, MoodRef, FakeCatalog

### Community 65 - "conftest.py"
Cohesion: 0.20
Nodes (12): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+4 more)

### Community 66 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.15
Nodes (5): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_ssrf_blocks_cloud_metadata_ips_but_allows_lan_urls(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 67 - "Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)"
Cohesion: 0.15
Nodes (9): services, Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works (+1 more)

### Community 69 - "test_scheduler_skips_ytm_syncs_when_catalog_unconfigured"
Cohesion: 0.18
Nodes (8): FollowedArtist, HistoryPull, WatchedPlaylist, test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists(), test_migrate_v15_to_v16_adds_followed_artists_auto_queue(), test_review_follow_sync_and_unfollow_artist_routes(), test_review_watch_sync_and_unwatch_playlist_routes()

### Community 70 - "recycle.py"
Cohesion: 0.27
Nodes (15): cleanup_recycle(), delete_from_recycle(), empty_recycle(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem, restore_from_recycle() (+7 more)

### Community 73 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 74 - "_song"
Cohesion: 0.21
Nodes (9): Prevention, Problem, Solution, What Didn't Work, Why This Works, `ytmusicapi` injects OMV/UGC view counts into item `artists`, _parse_duration(), _song() (+1 more)

### Community 75 - "Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`"
Cohesion: 0.25
Nodes (7): Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`, Prevention, Problem, Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 76 - "BrowsePage.vue"
Cohesion: 0.15
Nodes (11): error, loading, Mode, mode, MoodRef, moodSections, PlaylistRef, playlists (+3 more)

### Community 77 - "test_web_auth_api.py"
Cohesion: 0.18
Nodes (4): FakeSpotdl, _make_request(), test_library_migrates_v6_to_v7_with_auth_user(), test_run_health_checks_api_key_length()

### Community 78 - "_collect_rows"
Cohesion: 0.29
Nodes (10): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), _collect_rows(), _groups(), _is_upgradable(), _quality_tier(), _redownload_missing(), _rescan_library(), _song_key() (+2 more)

### Community 80 - "routes_api.py"
Cohesion: 0.07
Nodes (41): edition_flags(), api_check_cookie(), api_check_updates(), api_library_link_song(), api_library_organize(), api_library_organize_preview(), api_library_trash_restore(), api_login() (+33 more)

### Community 82 - "test_first_run_setup.py"
Cohesion: 0.27
Nodes (8): Surprising Connections, _make_request(), test_first_run_setup_api_and_ytm_hot_reload(), test_library_migrates_v7_to_v8_adds_session_secret(), test_setup_remember_false_omits_max_age(), test_setup_spa_redirects(), test_ytm_oauth_requires_client_credentials_and_unconfigured_search_returns_502(), test_current_premium_choice_without_a_cookie_file_is_shown()

### Community 83 - "3. Security Controls (Wave 2 — Schema v19)"
Cohesion: 0.22
Nodes (8): 3. Security Controls (Wave 2 — Schema v19), 4. Real-Time & Playback UX (Wave 3), Guidance, event_stream(), _is_https(), _json_safe(), _sse_snapshot(), _trusted_proxies()

### Community 84 - "steps"
Cohesion: 0.22
Nodes (9): jobs, test, name, run, uses, with, runs-on, steps (+1 more)

### Community 85 - "embed_cover_art"
Cohesion: 0.13
Nodes (5): 6. Download Pipeline & Fallback Strategy, fetch_lrclib_lrc(), fetch_lrclib_lyrics(), test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses(), test_fetch_lrclib_lyrics_returns_synced_and_plain()

### Community 86 - "spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL"
Cohesion: 0.17
Nodes (9): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, Prevention, Problem, Solution (+1 more)

### Community 88 - "Job"
Cohesion: 0.43
Nodes (7): Job, _indicator(), _job_lines(), _live(), _row(), _song_view(), _detail()

### Community 89 - "Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output"
Cohesion: 0.11
Nodes (14): Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Related, Why This Matters, Problem, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms, What Didn't Work (+6 more)

### Community 90 - "`ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves"
Cohesion: 0.33
Nodes (3): Prevention, Problem, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves

### Community 91 - ".record_event"
Cohesion: 0.33
Nodes (4): Event, test_record_and_list_events(), test_activity_api_lists_recorded_events(), test_api_dashboard_library_review_activity_and_settings()

### Community 93 - "test_web_browse.py"
Cohesion: 0.18
Nodes (3): test_browse_api_needs_the_token(), test_radio_and_playlist_annotate_library_ownership_and_active_jobs(), test_radio_api_resolves_mb_synthetic_id()

### Community 94 - "SpotdlSettings"
Cohesion: 0.22
Nodes (8): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 96 - "jobs.py"
Cohesion: 0.13
Nodes (9): _is_provider_error(), backup_data(), check_package_updates(), last_backup_date(), _latest_pypi_version(), _start_thread(), _run_backup(), test_backup_data_copies_db_config_and_rotates() (+1 more)

### Community 102 - "Plan: Fix 4 Windows Path Failures in Baseline Pytest"
Cohesion: 0.50
Nodes (3): Changes, Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 798 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `.add_to_library`, `apiPostJson`, `.mark_owned`, `Worker`, `HistoryItem`, `is_authorized`, `main.py`, `.mark_owned`, `.get_review`, `routes_browse.py`, `History Pull Progress Tracker`, `Background Scheduler Loop`, `test_web_auth_api.py`, `test_web_settings.py`, `Catalog`, `library.py`, `scan.py`, `test_library.py`, `conftest.py`, `test_scheduler_skips_ytm_syncs_when_catalog_unconfigured`, `recycle.py`, `test_web_auth_api.py`, `pathlib`, `test_first_run_setup.py`, `DownloadConfig`, `.record_event`, `.retry`, `test_web_browse.py`, `SpotdlSettings`, `jobs.py`?**
  _High betweenness centrality (0.158) - this node is a cross-community bridge._
- **Are the 55 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 55 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02702702702702703 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `apiPostJson` to `Library Page UI`, `showError`, `TrashPage.vue`, `Activity Page UI`, `Review Page UI`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `Background Scheduler Loop`, `vue`, `GlobalSearchModal.vue`, `SongList.vue`, `App.vue`, `SpotdlSettings`?**
  _High betweenness centrality (0.101) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `.add_to_library` be split into smaller, more focused modules?**
  _Cohesion score 0.0945945945945946 - nodes in this community are weakly interconnected._