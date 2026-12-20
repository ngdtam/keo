# Graph Report - music_project  (2026-12-19)

## Corpus Check
- 114 files · ~142,286 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 5, .lock 3, .ico 2)

## Summary
- 2728 nodes · 6949 edges · 114 communities (97 shown, 17 thin omitted)
- Extraction: 77% EXTRACTED · 23% INFERRED · 0% AMBIGUOUS · INFERRED: 1595 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `5feb612d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- sync_followed_artists
- SystemPage.vue
- .get_review
- SetupPage.vue
- .mark_owned
- app.py
- loadReview
- test_jobs.py
- sync_lrc_to_audio.py
- Review Page UI
- library.py
- scan.py
- HistoryItem
- yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- test_web_auth_api.py
- config.py
- GitHub Publish Workflow
- Queue & History API Routes
- Project Docs & Feature Inventory
- GlobalSearchModal.vue
- Library
- Queue API Tests & Formatting
- vue
- Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)
- SpotdlSettings
- run_pull
- Frontend Vite & Build Tooling
- showError
- SongRow
- 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu
- .submit
- TrashPage.vue
- ._process_youtube
- on
- code/KeoLogo.vue
- showError
- keo
- Settings
- Activity Page UI
- run_pull
- json
- routes_library.py
- pytest
- Frontend TypeScript Config
- `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker
- save_lyrics
- library.py
- BrowsePage.vue
- test_catalog.py
- routes_browse.py
- Playwright E2E Tests
- `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves
- Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode
- test_web_settings.py
- Library & Catalog
- get_services
- App.vue
- test_web_browse.py
- Kéo (`music_project`) — Complete Project Overview
- Worker
- api_upload_cookie
- CatalogError
- recycle.py
- Viewbox
- system.py
- test_worker_persistent_retry_survives_restart_and_honors_job_format
- test_edition_flagged_and_direct_youtube_skip_ytm_swap_and_deezer_enrichment
- Python Package Manifest
- test_library.py
- Any
- test_youtube_dl.py
- CookieGate
- Catalog
- test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses
- test_fetch_lrclib_lyrics_returns_synced_and_plain
- routes_api.py
- build_app
- startJobPolling
- DeezerTrack
- conftest.py
- normalize
- test_youtube_fallback_writes_bookmarked_album_tags_and_uses_printed_path
- .run_once
- youtube_dl.py
- download_youtube_audio
- Plan: Fix 4 Windows Path Failures in Baseline Pytest
- Catalog
- Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed
- .add_to_library
- .add_to_library
- keo
- .enqueue
- test_write_tags_writes_year_and_genre
- useSidebarState.ts
- loadTasks
- test_embed_cover_art_supports_containers_and_guards_invalid_inputs
- test_artist_check_unconfigured_ytm_when_musicbrainz_misses
- formatRelative
- formatUptime
- FakeYTMusic
- ._finalize_audio_file
- KeoLogo.tsx
- Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)
- require_api
- read_audio_duration
- reset_password
- test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match
- api_system_check_updates

## God Nodes (most connected - your core abstractions)
1. `Library` - 186 edges
2. `get_services()` - 110 edges
3. `Worker` - 77 edges
4. `SpotdlSettings` - 65 edges
5. `apiPostJson()` - 58 edges
6. `Catalog` - 50 edges
7. `normalize()` - 47 edges
8. `ConfigError` - 39 edges
9. `run_pull()` - 37 edges
10. `CookieGate` - 34 edges

## Surprising Connections (you probably didn't know these)
- `E. Lịch Tự Động, Tích Hợp & Bảo Mật` --references--> `Scheduler`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/history.py
- `Why This Works` --references--> `resolve_yt_dlp_output()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Problem / Symptom` --references--> `live_probe()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-needs-default-extra-for-ejs-challenge-solver.md → src/keo/cookies.py
- `Why This Works` --references--> `_artists_close()`  [INFERRED]
  docs/solutions/logic-errors/mv-title-cleaning-without-breaking-editions-or-db-keys.md → src/keo/match.py
- `Prevention` --references--> `fold_diacritics()`  [INFERRED]
  docs/solutions/database-issues/sqlite-fts5-vietnamese-diacritics-and-d-stroke.md → src/keo/match.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (114 total, 17 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.02
Nodes (108): Solution, addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumCoverSrc(), albumDetailOpen (+100 more)

### Community 1 - "sync_followed_artists"
Cohesion: 0.14
Nodes (14): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists() (+6 more)

### Community 2 - "SystemPage.vue"
Cohesion: 0.04
Nodes (44): AboutInfo, activeSection, AppUpdate, backupColumns, BackupRow, backups, busy, componentOptions (+36 more)

### Community 3 - ".get_review"
Cohesion: 0.13
Nodes (28): ReviewRow, plays(), pull(), test_close_match_review_downloads_and_clears_review(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing() (+20 more)

### Community 4 - "SetupPage.vue"
Cohesion: 0.06
Nodes (39): 3. Project map, 10. Frontend SPA (`ui/src/`), apiDelete(), apiGet(), apiPostForm(), handleResponse(), parseErrorDetail(), busyKey (+31 more)

### Community 5 - ".mark_owned"
Cohesion: 0.11
Nodes (28): Problem, _artist_in_filename(), test_artists_overlap_avoids_false_positives(), test_is_owned_matches_diacritics_bilingual_and_stage_names(), test_is_owned_matches_mv_title_against_clean_song(), test_owned_by_artist_overlap(), test_owned_by_audio_path_filename_artist(), test_owned_by_job_linked_to_spotify_song() (+20 more)

### Community 6 - "app.py"
Cohesion: 0.09
Nodes (13): 8. Authentication, Onboarding & Security, 3. Security Controls (Wave 2 — Schema v19), create_app(), _make_icon_route(), spa_index(), _app_services(), ensure_services_auth_user(), extract_api_key() (+5 more)

### Community 7 - "loadReview"
Cohesion: 0.16
Nodes (21): syncSidebar(), refreshSidebar(), bulkDismiss(), bulkDownload(), checkHistoryNow(), clearSelection(), dismissItem(), downloadReviewItem() (+13 more)

### Community 8 - "test_jobs.py"
Cohesion: 0.19
Nodes (15): submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned(), test_owned_song_is_not_queued(), test_retry_requeues_job_and_succeeds(), test_started_worker_runs_the_queue() (+7 more)

### Community 9 - "sync_lrc_to_audio.py"
Cohesion: 0.07
Nodes (13): main(), _read_embedded_lyrics(), sync_lrc_to_audio(), backfill_replaygain(), has_replaygain_tags(), measure_loudness(), parse_ebur128_output(), tag_replaygain() (+5 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (42): activeJobs, allFilteredSelected, artistAutoQueue, artistInput, brokenThumbs, busy, CandidatesResponse, dismissed (+34 more)

### Community 11 - "library.py"
Cohesion: 0.12
Nodes (24): Prevention / Guardrail, Root Cause, Solution, Unifying Deezer search, tracklist, and ownership matching across multi-artist, diacritic, and bilingual metadata, _deezer_artist_matches(), _looks_like_album_track(), match_deezer_track(), album_base() (+16 more)

### Community 12 - "scan.py"
Cohesion: 0.05
Nodes (66): Filesystem, Media Info, Recycle Bin & System, AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall (+58 more)

### Community 13 - "HistoryItem"
Cohesion: 0.31
Nodes (7): HeardCount, HistoryItem, test_count_recent_counts_today_yesterday_and_this_week(), test_count_today_counts_only_today(), test_failed_pull_is_not_an_ok_pull(), test_run_health_checks_reports_music_tools_and_pull(), test_history_pull_triggers_background_pull()

### Community 14 - "yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`"
Cohesion: 0.29
Nodes (5): Prevention, Problem, Solution, Why This Works, yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.07
Nodes (37): accountUsername, activeSection, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea() (+29 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.05
Nodes (35): AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addedAlbum, addedTrackIds, addingAlbum (+27 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.04
Nodes (44): audioEl, breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, currentTime (+36 more)

### Community 18 - "test_web_auth_api.py"
Cohesion: 0.20
Nodes (8): AuthUser, hash_password(), _row_to_auth_user(), _validate_credentials(), test_create_app_reset_password_env_preserves_api_key(), test_library_auth_user_seed_verify_update_and_rotate(), test_login_rate_limit_and_https_secure_cookie(), test_logout_revokes_session_spray_limit_query_toggle_and_origin_csrf()

### Community 19 - "config.py"
Cohesion: 0.14
Nodes (25): Configuration & Cookie Gate, Problem, atomic_write_bytes(), _blank(), _check_spotdl(), _coerce(), is_premium(), _load_file() (+17 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.06
Nodes (34): GH_TOKEN, jobs, publish, test, name, on, push, permissions (+26 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.14
Nodes (28): require_download(), api_review_bulk_download(), api_cancel_job(), api_clear_failed_jobs(), api_download(), api_download_batch(), api_history_pull(), api_history_status() (+20 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "GlobalSearchModal.vue"
Cohesion: 0.06
Nodes (34): added, adding, addSong(), brokenCovers, catalogAlbums, catalogArtists, CatalogSearchResponse, catalogSongs (+26 more)

### Community 24 - "Library"
Cohesion: 0.04
Nodes (19): Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work, Why This Works (+11 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.09
Nodes (20): format_job_time(), add_weak_row(), _cookie(), test_a_free_account_is_409(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_an_expired_cookie_is_409_and_the_next_tap_does_not_probe(), test_an_unknown_probe_is_409() (+12 more)

### Community 26 - "vue"
Cohesion: 0.05
Nodes (39): @nuxt/ui, vue, vue-router, dependencies, @nuxt/ui@^4.0.0, vue@^3.5.0, vue-router@^4.5.0, meta (+31 more)

### Community 27 - "Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)"
Cohesion: 0.15
Nodes (9): services, Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works (+1 more)

### Community 28 - "SpotdlSettings"
Cohesion: 0.13
Nodes (24): classify(), live_probe(), _probe_one(), ProbeResult, _youtube_dl(), Clock, cookie(), gate() (+16 more)

### Community 29 - "run_pull"
Cohesion: 0.17
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.11
Nodes (21): @iconify-json/material-symbols, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-tsc, @iconify-json/material-symbols@^1.2.102, devDependencies (+13 more)

### Community 31 - "showError"
Cohesion: 0.23
Nodes (12): checkCookieNow(), checkUpdates(), clearEventsNow(), clearLogsNow(), confirmDeleteBackup(), createBackup(), loadActiveSection(), loadBackups() (+4 more)

### Community 32 - "SongRow"
Cohesion: 0.27
Nodes (6): _add(), _songs(), SongRow, test_playlist(), search(), search()

### Community 33 - "3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu"
Cohesion: 0.07
Nodes (26): 1. Bản Chất & Triết Lý Sản Phẩm, 1. Vì Sao "Cây Kéo Hướng Xuống" Là Ý Tưởng Cực Kỳ Đắt Giá?, 2. Quy Tắc Hình Học Bắt Buộc (Tránh Các Cạm Bẫy Khi Vẽ Kéo Dựng Đứng), 2. Toàn Bộ Tính Năng & Luồng Sử Dụng, 3. Kiến Trúc & Hệ Thống Giao Diện Hiện Tại, 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu, 4. Bảng So Sánh Chọn Lựa, 5. Quy Chuẩn Lockup, Màu Sắc & Biến Thể Kích Thước (+18 more)

### Community 34 - ".submit"
Cohesion: 0.11
Nodes (8): test_compilation_download_enriches_via_file_album_tag_and_syncs_canonical_metadata(), test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked(), test_submit_allow_missing_queues_bookmarked_song_but_skips_owned_with_audio(), test_youtube_embeds_cover_art_before_refresh_unless_skip_album_art(), test_youtube_fallback_embeds_plain_lyrics_before_refresh_when_no_synced(), fake_runner(), test_youtube_fallback_writes_lrclib_lrc_when_enabled(), test_youtube_resolves_synthetic_id_via_catalog_and_falls_back_on_weak_or_error()

### Community 35 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 36 - "._process_youtube"
Cohesion: 0.17
Nodes (10): 2. Worker Retries, Backoff & Process Lifecycle (Wave 2 — Schema v19; updated for yt-dlp-only Worker), 4. Real-Time & Playback UX (Wave 3), Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, When to Apply, Why This Matters (+2 more)

### Community 37 - "on"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - "code/KeoLogo.vue"
Cohesion: 0.22
Nodes (8): accentFill, cssHeight, grooveWidth, markTransform, numericSize, Props, props, viewBox

### Community 39 - "showError"
Cohesion: 0.12
Nodes (31): apiPostJson(), addAlbum(), addReleaseGroupToLibrary(), addRgTrackToLibrary(), allVisibleSelected, checkRowAlbum(), deleteSlideoverTrack(), downloadAlbumMissing() (+23 more)

### Community 40 - "keo"
Cohesion: 0.22
Nodes (9): path, required, env_file, image, ports, restart, user, volumes (+1 more)

### Community 41 - "Settings"
Cohesion: 0.33
Nodes (6): Alternatives Considered, Consequences / Trade-offs, Context, Decision, Promote System Section and Unify Warm Analog UI, Settings

### Community 42 - "Activity Page UI"
Cohesion: 0.09
Nodes (24): ActivityResponse, cancelJob(), cancellingId, clearFailedJobs(), clearingFailed, error, hasFailedJobs, history (+16 more)

### Community 43 - "run_pull"
Cohesion: 0.16
Nodes (15): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), is_due(), Scheduler, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_after_an_ok_pull_today(), test_not_due_before_the_hour() (+7 more)

### Community 44 - "json"
Cohesion: 0.13
Nodes (19): apply_choice(), auth_gaps(), SpotdlSettings, _latest_github_release(), _latest_pypi_version(), test_a_normal_format_works_without_a_cookie_file(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header() (+11 more)

### Community 45 - "routes_library.py"
Cohesion: 0.06
Nodes (70): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Problem / Symptom, Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows (+62 more)

### Community 46 - "pytest"
Cohesion: 0.15
Nodes (26): Diagnosis (Verified on Current Tree), ConfigError, _is_oauth(), load_settings(), _require(), _zone(), env(), test_bad_setting_is_named() (+18 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "`yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker"
Cohesion: 0.29
Nodes (6): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker, test_pyproject_declares_yt_dlp_default_extra_for_ejs()

### Community 49 - "save_lyrics"
Cohesion: 0.13
Nodes (8): clear_embedded_lyrics(), embed_lyrics(), is_synced_lrc(), save_lyrics(), strip_lrc_timestamps(), _touch_parent_dir(), test_embed_lyrics_supports_containers_and_ignores_blank_or_bad(), test_lyrics_helpers_read_save_and_clear()

### Community 50 - "library.py"
Cohesion: 0.11
Nodes (5): DownloadConfig, ChartArtistRef, MoodRef, Services, _start_thread()

### Community 51 - "BrowsePage.vue"
Cohesion: 0.06
Nodes (32): Detaching HTMLAudioElement handlers before teardown and avoiding retrying Playwright assertions for transient toasts, Prevention / Guardrail, Problem, Root Cause, Solution, added, adding, addToLibrary() (+24 more)

### Community 52 - "test_catalog.py"
Cohesion: 0.24
Nodes (10): Solution, _best_thumb(), _mood_playlists_from_browse(), PlaylistRef, test_charts_are_vietnam_playlists(), test_charts_full_extracts_thumbnails_and_artists(), test_mood_playlists(), test_mood_playlists_from_browse_extracts_thumbnail_and_subtitle() (+2 more)

### Community 53 - "routes_browse.py"
Cohesion: 0.23
Nodes (9): charts_country_label(), song_json(), api_charts(), api_mood(), api_moods(), api_playlist(), api_radio(), api_search() (+1 more)

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.17
Nodes (8): readToken(), signIn(), readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "`ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves"
Cohesion: 0.33
Nodes (3): Prevention, Problem, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves

### Community 56 - "Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode"
Cohesion: 0.33
Nodes (5): Prevention, Problem, Root Cause, Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode, Solution

### Community 57 - "test_web_settings.py"
Cohesion: 0.09
Nodes (11): ScheduledTask, auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_auto_connects_ytm_when_valid_and_keeps_dummy_compat(), test_cookie_upload_writes_the_file_and_hides_the_bytes() (+3 more)

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "get_services"
Cohesion: 0.09
Nodes (52): get_services(), api_auth_status(), api_check_cookie(), api_check_updates(), api_dashboard(), api_library(), api_library_bulk(), api_library_cover() (+44 more)

### Community 60 - "App.vue"
Cohesion: 0.09
Nodes (21): appearance, AppearanceMode, applyAppearance(), displayUsername, footerNavItems, isAuthScreen, navItems, {
  reviewCount,
  activeJobsCount,
  settingsWarn,
  healthCount,
  healthLevel,
  username,
  searchOpen,
  openSearch,
  refreshSidebar,
  disconnectEvents,
} (+13 more)

### Community 62 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.18
Nodes (9): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 4. Backend Modules Reference (`src/keo/`), 5. Data Model & SQLite Schema (`src/keo/library.py`), 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview, Music Catalogs (+1 more)

### Community 63 - "Worker"
Cohesion: 0.17
Nodes (6): 1. Knowledge base first: graphify, Top 10 God Nodes (Most Connected Abstractions), Worker, Job, test_queue_error_does_not_kill_the_worker(), test_worker_pause_resume_and_cancel_queued_job()

### Community 64 - "api_upload_cookie"
Cohesion: 0.40
Nodes (3): browser_json_from_cookies_txt(), api_upload_cookie(), _apply_ytm_auth_json()

### Community 65 - "CatalogError"
Cohesion: 0.19
Nodes (5): CatalogError, test_moods(), test_radio(), test_suggestions(), test_unconfigured_catalog_raises_and_hot_reloads_with_use()

### Community 66 - "recycle.py"
Cohesion: 0.20
Nodes (19): cleanup_recycle(), delete_from_recycle(), empty_recycle(), _ensure_ignore_markers(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem (+11 more)

### Community 67 - "Viewbox"
Cohesion: 0.31
Nodes (10): OuterGrooveLoop, ScissorBladeLeft, ScissorBladeRight, SpindleCore, Viewbox, VinylGroove1, VinylGroove2, VinylGroove3 (+2 more)

### Community 68 - "system.py"
Cohesion: 0.11
Nodes (24): about_info(), backup_data(), backup_zip(), clear_log_files(), delete_backup(), disk_space_info(), last_backup_date(), list_backups() (+16 more)

### Community 69 - "test_worker_persistent_retry_survives_restart_and_honors_job_format"
Cohesion: 0.20
Nodes (5): test_synced_lrc_download_also_embeds_plain_lyrics(), test_worker_persistent_retry_survives_restart_and_honors_job_format(), ok_yt(), test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success(), fail_yt()

### Community 73 - "test_library.py"
Cohesion: 0.10
Nodes (19): Prevention, Problem, Related, Root Cause, Solution, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search, test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_fresh_db_sets_user_version_and_columns() (+11 more)

### Community 74 - "Any"
Cohesion: 0.21
Nodes (9): Prevention, Problem, Solution, What Didn't Work, Why This Works, `ytmusicapi` injects OMV/UGC view counts into item `artists`, _parse_duration(), _song() (+1 more)

### Community 75 - "test_youtube_dl.py"
Cohesion: 0.17
Nodes (16): build_yt_dlp_args(), format_output_template(), resolve_yt_dlp_output(), sanitize_filename(), test_build_yt_dlp_args_default(), test_build_yt_dlp_args_prefers_native_m4a_and_honors_bitrate(), test_build_yt_dlp_args_supports_artist_subfolder_template(), test_build_yt_dlp_args_uses_music_youtube_with_cookies_and_honors_skip_album_art() (+8 more)

### Community 76 - "CookieGate"
Cohesion: 0.14
Nodes (14): 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader), cookie_ready() (+6 more)

### Community 77 - "Catalog"
Cohesion: 0.10
Nodes (10): _make_request(), test_browser_json_from_cookies_txt_parses_httponly_and_validates(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_v7_migrated_user_login_without_token_backfills_session_secret(), test_ytm_setup_from_cookies_txt_and_saved_cookie() (+2 more)

### Community 80 - "routes_api.py"
Cohesion: 0.06
Nodes (42): SetupAlreadyCompleteError, api_activity(), api_library_link_song(), api_library_organize(), api_library_organize_preview(), api_library_trash_delete(), api_library_trash_restore(), api_login() (+34 more)

### Community 81 - "build_app"
Cohesion: 0.08
Nodes (17): Entrypoints & Core Records, build_app(), lifespan(), _on_failure(), _on_success(), _is_blocked_ip(), _is_blocked_metadata_url(), _is_discord() (+9 more)

### Community 82 - "startJobPolling"
Cohesion: 0.40
Nodes (5): setReviewCount(), applyReviewResponse(), hasPendingReviewJobs(), startJobPolling(), stopJobPolling()

### Community 83 - "DeezerTrack"
Cohesion: 0.05
Nodes (30): _album_to_rg(), Deezer, DeezerAlbum, DeezerArtist, DeezerError, DeezerTrack, _default_fetch(), FakeMusicBrainz (+22 more)

### Community 84 - "conftest.py"
Cohesion: 0.05
Nodes (26): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+18 more)

### Community 85 - "normalize"
Cohesion: 0.14
Nodes (22): Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works, clean_title() (+14 more)

### Community 87 - ".run_once"
Cohesion: 0.15
Nodes (9): test_worker_auto_retries_once_then_succeeds_on_second_attempt(), test_worker_cancel_running_job_skips_retry_and_failure_callback(), test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not(), ok_runner(), spy_runner(), test_worker_run_once_downloads_missing_track_that_already_has_spotify_id(), test_worker_run_once_on_bookmarked_track_preserves_metadata_and_sets_audio(), fake_yt() (+1 more)

### Community 88 - "youtube_dl.py"
Cohesion: 0.15
Nodes (6): 6. Download Pipeline & Fallback Strategy, embed_cover_art(), fetch_lrclib_lrc(), fetch_lrclib_lyrics(), terminate_active_youtube(), terminate_proc()

### Community 89 - "download_youtube_audio"
Cohesion: 0.11
Nodes (16): Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap (+8 more)

### Community 90 - "Plan: Fix 4 Windows Path Failures in Baseline Pytest"
Cohesion: 0.50
Nodes (3): Changes, Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification

### Community 91 - "Catalog"
Cohesion: 0.17
Nodes (13): Surprising Connections, Symptoms, Catalog, test_catalog_serializes_concurrent_calls(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_search_returns_songs_with_a_video(), test_ytmusicapi_errors_become_catalog_errors() (+5 more)

### Community 92 - "Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed"
Cohesion: 0.06
Nodes (27): Hyphenated Iconify collections like `material-symbols` require colon syntax in Nuxt UI, Prevention, Problem, Root Cause, Solution, 1. Mobile-Safe Navbar, Toolbar, and Floating FAB Clearance, 2. Strict 2-Font Scope (`Archivo` + `Roboto`, Zero Monospace) & Vietnamese Subset Requirement, 3. Explicit `id` and `name` on Nuxt UI v4 Form Controls (+19 more)

### Community 93 - ".add_to_library"
Cohesion: 0.11
Nodes (26): Prevention / Guardrail, test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_scanned_song_cache_and_missing_cleanup(), test_album_grouping_uses_album_artist_and_trims_payload_with_fts(), test_api_library_duplicates_groups_formats_ranks_best_and_skips_editions(), test_api_library_song_lyrics_get_save_and_fetch(), test_collect_rows_does_not_surface_orphan_mv_job_when_song_swapped_to_official_audio(), test_collect_rows_merges_finished_job_under_different_video_id() (+18 more)

### Community 94 - ".add_to_library"
Cohesion: 0.10
Nodes (20): Prevention / Guardrail, _row_to_song(), Song, test_add_to_library_deduplicates_deezer_single_onto_owned_album_track(), test_add_to_library_inserts_and_deduplicates(), test_add_to_library_merges_subtitle_variant_album_and_replaces_bookmark(), test_is_owned_matches_subsequence_title_and_compilation_album_hint(), test_mark_owned_matches_by_video_id_when_artist_differs() (+12 more)

### Community 95 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 96 - ".enqueue"
Cohesion: 0.11
Nodes (33): _now(), test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_finish_records_the_outcome(), test_housekeep_trims_old_history_and_finished_jobs(), test_requeue_running_after_a_restart(), test_retry_requeues_a_failed_job() (+25 more)

### Community 98 - "useSidebarState.ts"
Cohesion: 0.15
Nodes (14): activeJobsCount, connectEvents(), disconnectEvents(), healthCount, healthLevel, jobsVersion, reviewCount, searchOpen (+6 more)

### Community 99 - "loadTasks"
Cohesion: 0.50
Nodes (4): loadTasks(), runTask(), stopTaskPolling(), syncTaskPolling()

### Community 106 - "._finalize_audio_file"
Cohesion: 0.22
Nodes (4): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution

### Community 108 - "Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)"
Cohesion: 0.50
Nodes (3): Folder Structure, Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove), Quick Integration into Kéo

### Community 109 - "require_api"
Cohesion: 0.18
Nodes (8): require_api(), require_page(), _sidebar_status(), api_events(), event_stream(), api_nav_counts(), _json_safe(), _sse_snapshot()

### Community 117 - "test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match"
Cohesion: 0.33
Nodes (3): test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match(), release_group_tracks(), search_tracks()

### Community 121 - "api_system_check_updates"
Cohesion: 0.25
Nodes (6): check_app_update(), check_package_updates(), api_system_check_updates(), _check_updates(), test_check_app_update_with_and_without_repo(), test_check_package_updates_compares_pypi_versions()

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1045 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `sync_followed_artists`, `.get_review`, `SetupPage.vue`, `.mark_owned`, `app.py`, `test_jobs.py`, `sync_lrc_to_audio.py`, `library.py`, `scan.py`, `HistoryItem`, `test_web_auth_api.py`, `run_pull`, `._process_youtube`, `run_pull`, `routes_library.py`, `library.py`, `test_web_settings.py`, `Worker`, `recycle.py`, `system.py`, `test_library.py`, `CookieGate`, `Catalog`, `build_app`, `conftest.py`, `test_youtube_fallback_writes_bookmarked_album_tags_and_uses_printed_path`, `.add_to_library`, `.add_to_library`, `.enqueue`, `._finalize_audio_file`, `reset_password`?**
  _High betweenness centrality (0.139) - this node is a cross-community bridge._
- **Are the 60 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 60 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.01923858555751253 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `showError` to `Library Page UI`, `SystemPage.vue`, `loadTasks`, `SetupPage.vue`, `TrashPage.vue`, `loadReview`, `Activity Page UI`, `Review Page UI`, `showError`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `BrowsePage.vue`, `GlobalSearchModal.vue`, `vue`, `App.vue`, `Worker`?**
  _High betweenness centrality (0.114) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `sync_followed_artists` be split into smaller, more focused modules?**
  _Cohesion score 0.13852813852813853 - nodes in this community are weakly interconnected._