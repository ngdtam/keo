# Graph Report - music_project  (2026-12-18)

## Corpus Check
- 110 files · ~134,050 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 5, .lock 3, .ico 2)

## Summary
- 2588 nodes · 6590 edges · 118 communities (100 shown, 18 thin omitted)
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
- Catalog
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
- test_library.py
- 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu
- .submit
- recycle.py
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
- save_lyrics
- library.py
- BrowsePage.vue
- Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)
- deps.py
- Playwright E2E Tests
- test_web_auth_api.py
- Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode
- test_web_settings.py
- Library & Catalog
- require_page
- App.vue
- test_web_browse.py
- Kéo (`music_project`) — Complete Project Overview
- Worker
- ._finalize_audio_file
- run_tracked_subprocess
- SetupAlreadyCompleteError
- Viewbox
- system.py
- test_worker_persistent_retry_survives_restart_and_honors_job_format
- OrganizePreviewPage.vue
- Python Package Manifest
- sqlite-fts5-vietnamese-diacritics-and-d-stroke.md
- code/KeoLogo.vue
- test_youtube_dl.py
- AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)
- test_first_run_setup.py
- .record_event
- yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`
- routes_api.py
- build_app
- `ytmusicapi` injects OMV/UGC view counts into item `artists`
- Deezer
- test_web_home.py
- normalize
- FakeCatalog
- test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match
- fetch_lrclib_lrc
- test_download_youtube_audio_failure
- Plan: Fix 4 Windows Path Failures in Baseline Pytest
- findScrollParent
- Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed
- test_web_library.py
- test_web_library.py
- keo
- app.py
- FakeYTMusic
- test_embed_lyrics_supports_containers_and_ignores_blank_or_bad
- test_write_tags_writes_year_and_genre
- test_embed_cover_art_supports_containers_and_guards_invalid_inputs
- notify.py
- create_app
- yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap
- format_output_template
- trigger_media_refresh
- KeoLogo.tsx
- Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)
- test_youtube_resolves_synthetic_id_via_catalog_and_falls_back_on_weak_or_error
- test_fetch_lrclib_lyrics_returns_synced_and_plain
- virtualWindow
- loadDetail
- Any
- DeezerError
- test_match_deezer_track_falls_back_to_album_artist_for_compilation
- albumCoverSrc
- fetchMissingArtistCovers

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
- `Prevention` --references--> `_song()`  [INFERRED]
  docs/solutions/integration-issues/ytmusicapi-omv-view-count-in-artists.md → src/keo/catalog.py
- `E. Lịch Tự Động, Tích Hợp & Bảo Mật` --references--> `Scheduler`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/history.py
- `Why This Works` --references--> `resolve_yt_dlp_output()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Prevention` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `What Didn't Work` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (118 total, 18 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.02
Nodes (81): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, albumSections, allVisibleAlbums (+73 more)

### Community 1 - "_now"
Cohesion: 0.18
Nodes (8): _now(), test_claim_next_takes_the_oldest_queued_job(), test_requeue_running_after_a_restart(), test_retry_requeues_a_failed_job(), test_collect_rows_merges_mid_download_spotify_candidate_with_bookmarked_song(), test_queued_and_running_jobs_not_counted_as_missing_and_detail_keeps_jobs(), test_retry_a_failed_job(), test_api_worker_pause_resume_cancel_and_clear_failed()

### Community 2 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 3 - ".get_review"
Cohesion: 0.11
Nodes (27): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, ReviewRow, test_close_match_review_downloads_and_clears_review(), test_run_pull_skips_and_clears_owned_compilation_subsequence_track(), test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue() (+19 more)

### Community 4 - "SetupPage.vue"
Cohesion: 0.06
Nodes (41): 3. Project map, 10. Frontend SPA (`ui/src/`), Top 10 God Nodes (Most Connected Abstractions), Settings, apiGet(), apiPostForm(), apiPostJson(), handleResponse() (+33 more)

### Community 5 - "test_web_library.py"
Cohesion: 0.13
Nodes (38): test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_owned_by_spotify_id_in_songs(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags(), test_external_api_cover_library_trash_review_and_tasks(), test_dashboard_counts_review_and_jobs(), test_add_to_library_tracks_and_albums_without_queuing_jobs() (+30 more)

### Community 6 - "._process_youtube"
Cohesion: 0.11
Nodes (26): Symptoms, Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works (+18 more)

### Community 7 - "DeezerTrack"
Cohesion: 0.10
Nodes (17): DeezerAlbum, DeezerArtist, DeezerTrack, release_group_tracks(), search_tracks(), test_add_to_library_deduplicates_deezer_single_onto_owned_album_track(), test_artist_check_musicbrainz_and_release_group_tracks(), test_bookmark_track_and_album_assign_synthetic_dz_id_and_download_bookmarked_video() (+9 more)

### Community 8 - "test_jobs.py"
Cohesion: 0.19
Nodes (15): submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned(), test_owned_song_is_not_queued(), test_retry_requeues_job_and_succeeds(), test_started_worker_runs_the_queue() (+7 more)

### Community 9 - "recycle.py"
Cohesion: 0.07
Nodes (15): main(), _read_embedded_lyrics(), sync_lrc_to_audio(), backfill_replaygain(), has_replaygain_tags(), measure_loudness(), parse_ebur128_output(), tag_replaygain() (+7 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (70): apiDelete(), syncSidebar(), refreshSidebar(), moveToTrash(), activeJobs, allFilteredSelected, applyReviewResponse(), artistAutoQueue (+62 more)

### Community 11 - "Catalog"
Cohesion: 0.09
Nodes (31): 1. Knowledge base first: graphify, Surprising Connections, Solution, _best_thumb(), Catalog, _add(), _mood_playlists_from_browse(), _parse_duration() (+23 more)

### Community 12 - "scan.py"
Cohesion: 0.05
Nodes (61): Filesystem, Media Info, Recycle Bin & System, AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall (+53 more)

### Community 13 - "HistoryItem"
Cohesion: 0.23
Nodes (8): HeardCount, HistoryItem, test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_count_recent_counts_today_yesterday_and_this_week(), test_count_today_counts_only_today(), test_failed_pull_is_not_an_ok_pull(), test_history_pull_triggers_background_pull()

### Community 14 - "syncQueryAndReload"
Cohesion: 0.17
Nodes (13): clearArtistFilter(), clearSearchFilter(), defaultSortOrder(), filterByArtist(), onArtistRowSelect(), onSortChange(), openArtistCheck(), openArtistFromList() (+5 more)

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.07
Nodes (40): accountUsername, activeSection, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea() (+32 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.05
Nodes (35): AlbumSlideoverTrack, coverBroken, emit, props, activeSource, addedAlbum, addedTrackIds, addingAlbum (+27 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.04
Nodes (41): audioEl, breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, currentTime (+33 more)

### Community 18 - "is_authorized"
Cohesion: 0.11
Nodes (18): 8. Authentication, Onboarding & Security, 3. Security Controls (Wave 2 — Schema v19), AuthUser, hash_password(), _row_to_auth_user(), _validate_credentials(), _app_services(), ensure_services_auth_user() (+10 more)

### Community 19 - "config.py"
Cohesion: 0.14
Nodes (25): Configuration & Cookie Gate, Problem, atomic_write_bytes(), _blank(), _check_spotdl(), _coerce(), is_premium(), _load_file() (+17 more)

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
Nodes (34): added, adding, addSong(), brokenCovers, catalogAlbums, catalogArtists, CatalogSearchResponse, catalogSongs (+26 more)

### Community 24 - "Library"
Cohesion: 0.04
Nodes (25): Solution, Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work (+17 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.09
Nodes (19): format_job_time(), add_weak_row(), _cookie(), test_a_free_account_is_409(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_an_expired_cookie_is_409_and_the_next_tap_does_not_probe(), test_an_unknown_probe_is_409() (+11 more)

### Community 26 - "test_history.py"
Cohesion: 0.23
Nodes (19): is_due(), plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing() (+11 more)

### Community 27 - "SongList.vue"
Cohesion: 0.13
Nodes (17): Detaching HTMLAudioElement handlers before teardown and avoiding retrying Playwright assertions for transient toasts, Prevention / Guardrail, Problem, Root Cause, Solution, added, adding, addToLibrary() (+9 more)

### Community 28 - "SpotdlSettings"
Cohesion: 0.14
Nodes (23): cookie_ready(), DownloadConfig, SpotdlSettings, _cookie_mtime(), CookieGate, ProbeResult, Clock, cookie() (+15 more)

### Community 29 - "run_pull"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.09
Nodes (27): @iconify-json/material-symbols, @nuxt/ui, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-router, vue-tsc (+19 more)

### Community 31 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.15
Nodes (5): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_ssrf_blocks_cloud_metadata_ips_but_allows_lan_urls(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 32 - "test_library.py"
Cohesion: 0.19
Nodes (15): Problem, test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome(), test_is_owned_matches_diacritics_bilingual_and_stage_names(), test_is_owned_matches_mv_title_against_clean_song(), test_is_owned_matches_subsequence_title_and_compilation_album_hint(), test_migrate_v22_to_v23_adds_heard_album_preserving_review_rows() (+7 more)

### Community 33 - "3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu"
Cohesion: 0.07
Nodes (26): 1. Bản Chất & Triết Lý Sản Phẩm, 1. Vì Sao "Cây Kéo Hướng Xuống" Là Ý Tưởng Cực Kỳ Đắt Giá?, 2. Quy Tắc Hình Học Bắt Buộc (Tránh Các Cạm Bẫy Khi Vẽ Kéo Dựng Đứng), 2. Toàn Bộ Tính Năng & Luồng Sử Dụng, 3. Kiến Trúc & Hệ Thống Giao Diện Hiện Tại, 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu, 4. Bảng So Sánh Chọn Lựa, 5. Quy Chuẩn Lockup, Màu Sắc & Biến Thể Kích Thước (+18 more)

### Community 34 - ".submit"
Cohesion: 0.08
Nodes (16): test_compilation_download_enriches_via_file_album_tag_and_syncs_canonical_metadata(), test_edition_flagged_and_direct_youtube_skip_ytm_swap_and_deezer_enrichment(), test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked(), search(), test_submit_allow_missing_queues_bookmarked_song_but_skips_owned_with_audio(), test_worker_run_once_downloads_missing_track_that_already_has_spotify_id(), test_worker_run_once_on_bookmarked_track_preserves_metadata_and_sets_audio(), fake_yt() (+8 more)

### Community 35 - "recycle.py"
Cohesion: 0.24
Nodes (17): cleanup_recycle(), delete_from_recycle(), empty_recycle(), _ensure_ignore_markers(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem (+9 more)

### Community 36 - "._process_youtube"
Cohesion: 0.20
Nodes (9): 2. Worker Retries, Backoff & Process Lifecycle (Wave 2 — Schema v19; updated for yt-dlp-only Worker), 4. Real-Time & Playback UX (Wave 3), Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, When to Apply, Why This Matters (+1 more)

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
Cohesion: 0.13
Nodes (13): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+5 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.10
Nodes (24): ActivityResponse, cancelJob(), cancellingId, clearFailedJobs(), clearingFailed, error, hasFailedJobs, history (+16 more)

### Community 43 - "run_pull"
Cohesion: 0.11
Nodes (12): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), Scheduler, WatchedPlaylist, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day() (+4 more)

### Community 44 - "json"
Cohesion: 0.15
Nodes (16): apply_choice(), auth_gaps(), test_a_normal_format_works_without_a_cookie_file(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete(), test_generate_lrc_can_be_toggled_directly(), test_m4a_and_disable_need_a_cookie_file_that_exists() (+8 more)

### Community 45 - "routes_library.py"
Cohesion: 0.07
Nodes (66): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Problem / Symptom, Root Cause, Solution, synthetic_dz_id(), inside_music(), Job (+58 more)

### Community 46 - "pytest"
Cohesion: 0.15
Nodes (26): Diagnosis (Verified on Current Tree), ConfigError, _is_oauth(), load_settings(), _require(), _zone(), env(), test_bad_setting_is_named() (+18 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "classify"
Cohesion: 0.11
Nodes (15): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker, classify(), live_probe(), _probe_one() (+7 more)

### Community 49 - "save_lyrics"
Cohesion: 0.09
Nodes (10): _Logger, clear_embedded_lyrics(), embed_cover_art(), embed_lyrics(), is_synced_lrc(), read_audio_duration(), save_lyrics(), strip_lrc_timestamps() (+2 more)

### Community 50 - "library.py"
Cohesion: 0.12
Nodes (4): _artist_in_filename(), ChartArtistRef, MoodRef, _start_thread()

### Community 51 - "BrowsePage.vue"
Cohesion: 0.05
Nodes (35): vue, meta, props, sourceKind, app, router, artists, brokenThumbs (+27 more)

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
Cohesion: 0.14
Nodes (5): FakeSpotdl, test_run_health_checks_reports_music_tools_and_pull(), _make_request(), test_library_migrates_v6_to_v7_with_auth_user(), test_run_health_checks_api_key_length()

### Community 56 - "Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode"
Cohesion: 0.33
Nodes (5): Prevention, Problem, Root Cause, Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode, Solution

### Community 57 - "test_web_settings.py"
Cohesion: 0.09
Nodes (11): ScheduledTask, auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_auto_connects_ytm_when_valid_and_keeps_dummy_compat(), test_cookie_upload_writes_the_file_and_hides_the_bytes() (+3 more)

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "require_page"
Cohesion: 0.22
Nodes (7): require_page(), _sidebar_status(), api_events(), event_stream(), api_nav_counts(), _json_safe(), _sse_snapshot()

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

### Community 61 - "test_web_browse.py"
Cohesion: 0.20
Nodes (3): test_browse_api_needs_the_token(), test_radio_and_playlist_annotate_library_ownership_and_active_jobs(), test_radio_api_resolves_mb_synthetic_id()

### Community 62 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.33
Nodes (6): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 5. Data Model & SQLite Schema (`src/keo/library.py`), 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview

### Community 63 - "Worker"
Cohesion: 0.18
Nodes (5): 6. Download Pipeline & Fallback Strategy, Worker, terminate_active_youtube(), test_queue_error_does_not_kill_the_worker(), test_worker_pause_resume_and_cancel_queued_job()

### Community 64 - "._finalize_audio_file"
Cohesion: 0.22
Nodes (4): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution

### Community 65 - "run_tracked_subprocess"
Cohesion: 0.29
Nodes (3): run_tracked_subprocess(), _set_active_yt_proc(), terminate_proc()

### Community 67 - "Viewbox"
Cohesion: 0.31
Nodes (10): OuterGrooveLoop, ScissorBladeLeft, ScissorBladeRight, SpindleCore, Viewbox, VinylGroove1, VinylGroove2, VinylGroove3 (+2 more)

### Community 68 - "system.py"
Cohesion: 0.19
Nodes (7): backup_data(), check_package_updates(), last_backup_date(), _latest_pypi_version(), _run_backup(), test_backup_data_copies_db_config_and_rotates(), test_check_package_updates_compares_pypi_versions()

### Community 69 - "test_worker_persistent_retry_survives_restart_and_honors_job_format"
Cohesion: 0.20
Nodes (5): test_synced_lrc_download_also_embeds_plain_lyrics(), test_worker_persistent_retry_survives_restart_and_honors_job_format(), ok_yt(), test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success(), fail_yt()

### Community 70 - "OrganizePreviewPage.vue"
Cohesion: 0.15
Nodes (11): applying, applyRenames(), columns, error, loading, moves, OrganizeMove, OrganizePreviewResponse (+3 more)

### Community 73 - "sqlite-fts5-vietnamese-diacritics-and-d-stroke.md"
Cohesion: 0.25
Nodes (5): Prevention, Problem, Related, Root Cause, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search

### Community 74 - "code/KeoLogo.vue"
Cohesion: 0.22
Nodes (8): accentFill, cssHeight, grooveWidth, markTransform, numericSize, Props, props, viewBox

### Community 75 - "test_youtube_dl.py"
Cohesion: 0.24
Nodes (11): build_yt_dlp_args(), test_build_yt_dlp_args_default(), test_build_yt_dlp_args_prefers_native_m4a_and_honors_bitrate(), test_build_yt_dlp_args_supports_artist_subfolder_template(), test_build_yt_dlp_args_uses_music_youtube_with_cookies_and_honors_skip_album_art(), test_build_yt_dlp_args_uses_output_template_and_max_length(), test_build_yt_dlp_args_uses_ytsearch_for_synthetic_dz_id(), test_build_yt_dlp_args_wires_sponsorblock_restrict_proxy_ffmpeg_and_extra_args() (+3 more)

### Community 76 - "AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)"
Cohesion: 0.29
Nodes (6): 2. Ponytail mode (always on, level: full), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 77 - "test_first_run_setup.py"
Cohesion: 0.08
Nodes (11): reset_password(), _make_request(), test_browser_json_from_cookies_txt_parses_httponly_and_validates(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_reset_password_cli_helper() (+3 more)

### Community 78 - ".record_event"
Cohesion: 0.20
Nodes (8): Event, test_worker_cancel_running_job_skips_retry_and_failure_callback(), test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not(), ok_runner(), spy_runner(), test_record_and_list_events(), test_activity_api_lists_recorded_events(), test_api_dashboard_library_review_activity_and_settings()

### Community 79 - "yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`"
Cohesion: 0.29
Nodes (5): Prevention, Problem, Solution, Why This Works, yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`

### Community 80 - "routes_api.py"
Cohesion: 0.07
Nodes (74): browser_json_from_cookies_txt(), _pkg_version(), run_health_checks(), get_services(), api_activity(), api_auth_status(), api_check_cookie(), api_check_updates() (+66 more)

### Community 81 - "build_app"
Cohesion: 0.21
Nodes (10): 4. Backend Modules Reference (`src/keo/`), Entrypoints & Core Records, Music Catalogs, open_ytmusic(), build_app(), lifespan(), _on_failure(), _on_success() (+2 more)

### Community 82 - "`ytmusicapi` injects OMV/UGC view counts into item `artists`"
Cohesion: 0.15
Nodes (10): Prevention, Problem, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves, Prevention, Problem, Solution, What Didn't Work, Why This Works (+2 more)

### Community 83 - "Deezer"
Cohesion: 0.15
Nodes (11): _album_to_rg(), Deezer, test_deezer_artist_picture_matches_and_filters_placeholders(), test_deezer_artist_release_groups_and_tracks(), fake_fetch(), test_deezer_captures_preview_urls_on_tracks(), test_deezer_rate_limits_bursts(), test_deezer_search_and_error_wrapping() (+3 more)

### Community 84 - "test_web_home.py"
Cohesion: 0.43
Nodes (4): _open(), test_auth_gap_shows_the_settings_sentence(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning()

### Community 85 - "normalize"
Cohesion: 0.13
Nodes (22): Prevention / Guardrail, Root Cause, Solution, Unifying Deezer search, tracklist, and ownership matching across multi-artist, diacritic, and bilingual metadata, _deezer_artist_matches(), album_base(), albums_match(), artist_matches_song() (+14 more)

### Community 87 - "test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match"
Cohesion: 0.33
Nodes (3): test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match(), release_group_tracks(), search_tracks()

### Community 89 - "test_download_youtube_audio_failure"
Cohesion: 0.24
Nodes (8): Solution, Why This Works, download_youtube_audio(), DownloadResult, test_download_youtube_audio_failure(), test_download_youtube_audio_success(), fake_runner(), test_download_youtube_audio_timeout()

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
Cohesion: 0.09
Nodes (37): Prevention / Guardrail, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution, _row_to_song(), Song, test_add_to_library_deduplicates_by_release_group_even_with_drifted_album() (+29 more)

### Community 94 - "test_web_library.py"
Cohesion: 0.09
Nodes (19): 4. Invariants (do not break), Prevention / Guardrail, _file(), test_artist_check_unconfigured_ytm_when_musicbrainz_misses(), test_artist_covers_cache_resolve_fallback_and_stage_header(), test_card_and_song_show_probed_audio(), test_download_stores_nothing_when_no_file_appears(), test_download_stores_one_new_file() (+11 more)

### Community 95 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 96 - "app.py"
Cohesion: 0.17
Nodes (3): CatalogError, LoginRequired, Services

### Community 101 - "notify.py"
Cohesion: 0.36
Nodes (4): _is_blocked_ip(), _is_blocked_metadata_url(), _is_discord(), send_notification()

### Community 102 - "create_app"
Cohesion: 0.22
Nodes (3): create_app(), _make_icon_route(), spa_index()

### Community 104 - "yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap"
Cohesion: 0.33
Nodes (6): Prevention, Problem, Related Issues, Symptoms, What Didn't Work, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap

### Community 105 - "format_output_template"
Cohesion: 0.40
Nodes (5): format_output_template(), resolve_yt_dlp_output(), sanitize_filename(), test_format_output_template_album_track_and_fallbacks(), test_sanitize_filename()

### Community 106 - "trigger_media_refresh"
Cohesion: 0.40
Nodes (3): trigger_media_refresh(), api_library_fetch_lyrics(), fetch_lrclib_lyrics()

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
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 976 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `_now`, `.get_review`, `SetupPage.vue`, `test_web_library.py`, `DeezerTrack`, `test_jobs.py`, `recycle.py`, `Catalog`, `scan.py`, `HistoryItem`, `is_authorized`, `test_history.py`, `run_pull`, `test_library.py`, `.submit`, `recycle.py`, `._process_youtube`, `conftest.py`, `run_pull`, `library.py`, `test_web_auth_api.py`, `test_web_settings.py`, `Worker`, `._finalize_audio_file`, `system.py`, `test_first_run_setup.py`, `.record_event`, `build_app`, `normalize`, `test_web_library.py`, `test_web_library.py`, `app.py`?**
  _High betweenness centrality (0.128) - this node is a cross-community bridge._
- **Are the 55 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 55 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.021052631578947368 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `SetupPage.vue` to `Library Page UI`, `TrashPage.vue`, `OrganizePreviewPage.vue`, `showError`, `Activity Page UI`, `Catalog`, `Review Page UI`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `loadDetail`, `GlobalSearchModal.vue`, `SongList.vue`, `App.vue`?**
  _High betweenness centrality (0.104) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `.get_review` be split into smaller, more focused modules?**
  _Cohesion score 0.11470985155195682 - nodes in this community are weakly interconnected._