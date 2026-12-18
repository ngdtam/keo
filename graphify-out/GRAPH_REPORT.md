# Graph Report - music_project  (2026-12-18)

## Corpus Check
- 132 files · ~147,704 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 5, .lock 3, .ico 2)

## Summary
- 2548 nodes · 6526 edges · 107 communities (93 shown, 14 thin omitted)
- Extraction: 76% EXTRACTED · 24% INFERRED · 0% AMBIGUOUS · INFERRED: 1580 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6a872705`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- .set_audio_cache
- api.ts
- sync_followed_artists
- SetupPage.vue
- test_web_library.py
- is_close
- recycle.py
- test_jobs.py
- recycle.py
- Review Page UI
- SongRow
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
- test_trigger_media_refresh_gets_url_and_swallows_errors
- test_library.py
- 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu
- test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked
- .submit
- app.py
- on
- api_login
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
- save_lyrics
- library.py
- _song
- Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)
- deps.py
- Playwright E2E Tests
- test_web_auth_api.py
- Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode
- test_web_settings.py
- Library & Catalog
- FakeMusicBrainz
- App.vue
- test_web_browse.py
- Kéo (`music_project`) — Complete Project Overview
- Worker
- catalog.py
- youtube_dl.py
- DeezerTrack
- Viewbox
- _now
- test_worker_persistent_retry_survives_restart_and_honors_job_format
- vue
- Python Package Manifest
- ._process
- code/KeoLogo.vue
- FakeYTMusic
- SpotdlSettings
- Catalog
- .record_event
- 1. Knowledge base first: graphify
- routes_api.py
- audit-waves-1-to-3-architecture-and-tradeoffs.md
- test_edition_flagged_and_direct_youtube_skip_ytm_swap_and_deezer_enrichment
- Deezer
- _album_to_rg
- match.py
- _Logger
- Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums
- build_app
- require_api
- test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked
- findScrollParent
- Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed
- test_web_library.py
- keo
- sqlite-fts5-vietnamese-diacritics-and-d-stroke.md
- test_match_deezer_track_falls_back_to_album_artist_for_compilation
- system.py
- .create_initial_user
- ._finalize_audio_file
- AuthUser
- KeoLogo.tsx
- Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)
- virtualWindow
- albumCoverSrc
- fetchMissingArtistCovers

## God Nodes (most connected - your core abstractions)
1. `Library` - 178 edges
2. `get_services()` - 97 edges
3. `Worker` - 72 edges
4. `SpotdlSettings` - 65 edges
5. `apiPostJson()` - 54 edges
6. `Catalog` - 52 edges
7. `normalize()` - 47 edges
8. `ConfigError` - 44 edges
9. `run_pull()` - 36 edges
10. `CookieGate` - 32 edges

## Surprising Connections (you probably didn't know these)
- `E. Lịch Tự Động, Tích Hợp & Bảo Mật` --references--> `Scheduler`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/history.py
- `Problem / Symptom` --references--> `live_probe()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-needs-default-extra-for-ejs-challenge-solver.md → src/keo/cookies.py
- `Prevention` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `What Didn't Work` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `1. Bản Chất & Triết Lý Sản Phẩm` --references--> `clean_title()`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/match.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (107 total, 14 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.02
Nodes (81): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, albumSections, allVisibleAlbums (+73 more)

### Community 1 - ".set_audio_cache"
Cohesion: 0.16
Nodes (17): _row_to_song(), Song, test_migrate_v17_to_v18_backfills_file_state_indexes_and_fts_triggers(), test_scanned_song_cache_and_missing_cleanup(), test_set_audio_cache_preserves_release_group_album_and_track(), test_refresh_song_cache_preserves_artist_and_title_for_release_group_song(), test_album_grouping_uses_album_artist_and_trims_payload_with_fts(), test_api_library_duplicates_groups_formats_ranks_best_and_skips_editions() (+9 more)

### Community 2 - "api.ts"
Cohesion: 0.08
Nodes (35): 3. Project map, 10. Frontend SPA (`ui/src/`), Settings, apiDelete(), apiGet(), apiPostForm(), handleResponse(), parseErrorDetail() (+27 more)

### Community 3 - "sync_followed_artists"
Cohesion: 0.11
Nodes (15): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists() (+7 more)

### Community 4 - "SetupPage.vue"
Cohesion: 0.07
Nodes (27): apiPostJson(), addAlbum(), addAlbumToLibrary(), addTrackToLibrary(), queueTrack(), authFile, AuthStatusResponse, checking (+19 more)

### Community 5 - "test_web_library.py"
Cohesion: 0.09
Nodes (50): test_owned_song_is_not_queued(), test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_finish_records_the_outcome(), test_housekeep_trims_old_history_and_finished_jobs(), test_owned_by_audio_path_filename_artist(), test_owned_by_spotify_id_in_songs() (+42 more)

### Community 6 - "is_close"
Cohesion: 0.26
Nodes (11): is_close(), Name, test_artist_inside_a_longer_name_as_whole_words_is_close(), test_artists_overlap_handles_multi_artist_diacritics_aliases_and_stage_names(), test_different_title_is_not_close(), test_empty_artist_is_not_close(), test_is_close_matches_mv_title_against_clean_spotify_title(), test_normalize() (+3 more)

### Community 7 - "recycle.py"
Cohesion: 0.08
Nodes (12): backfill_replaygain(), has_replaygain_tags(), measure_loudness(), parse_ebur128_output(), tag_replaygain(), write_replaygain_tags(), _run_scheduled_task(), _run_rg_backfill() (+4 more)

### Community 8 - "test_jobs.py"
Cohesion: 0.17
Nodes (15): submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned(), test_retry_requeues_job_and_succeeds(), test_started_worker_runs_the_queue(), test_submit_records_mp3_as_not_premium() (+7 more)

### Community 9 - "recycle.py"
Cohesion: 0.22
Nodes (17): cleanup_recycle(), delete_from_recycle(), empty_recycle(), _ensure_ignore_markers(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem (+9 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (66): syncSidebar(), refreshSidebar(), setReviewCount(), activeJobs, allFilteredSelected, applyReviewResponse(), artistAutoQueue, artistInput (+58 more)

### Community 11 - "SongRow"
Cohesion: 0.13
Nodes (12): _add(), CatalogError, _songs(), SongRow, test_playlist(), test_radio(), test_search_returns_songs_with_a_video(), test_suggestions() (+4 more)

### Community 12 - "scan.py"
Cohesion: 0.05
Nodes (57): Filesystem, Media Info, Recycle Bin & System, AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall (+49 more)

### Community 13 - "HistoryItem"
Cohesion: 0.26
Nodes (7): HeardCount, HistoryItem, test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_count_recent_counts_today_yesterday_and_this_week(), test_count_today_counts_only_today(), test_failed_pull_is_not_an_ok_pull()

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
Nodes (44): audioEl, breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, currentTime (+36 more)

### Community 18 - "app.py"
Cohesion: 0.12
Nodes (4): create_app(), _make_icon_route(), spa_index(), LoginRequired

### Community 19 - "config.py"
Cohesion: 0.16
Nodes (20): Problem, atomic_write_bytes(), _blank(), _coerce(), _is_oauth(), _load_file(), _render(), _replace_assignment() (+12 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.13
Nodes (27): require_download(), api_cancel_job(), api_clear_failed_jobs(), api_download(), api_download_batch(), api_history_pull(), api_history_status(), api_jobs() (+19 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "GlobalSearchModal.vue"
Cohesion: 0.06
Nodes (34): added, adding, addSong(), brokenCovers, catalogAlbums, catalogArtists, CatalogSearchResponse, catalogSongs (+26 more)

### Community 24 - "Library"
Cohesion: 0.06
Nodes (11): Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work, Why This Works (+3 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.10
Nodes (18): format_job_time(), add_weak_row(), _cookie(), test_a_free_account_is_409(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_an_expired_cookie_is_409_and_the_next_tap_does_not_probe(), test_an_unknown_probe_is_409() (+10 more)

### Community 26 - "test_history.py"
Cohesion: 0.15
Nodes (29): ReviewRow, plays(), pull(), test_close_match_review_downloads_and_clears_review(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing() (+21 more)

### Community 27 - "SongList.vue"
Cohesion: 0.13
Nodes (17): Detaching HTMLAudioElement handlers before teardown and avoiding retrying Playwright assertions for transient toasts, Prevention / Guardrail, Problem, Root Cause, Solution, added, adding, addToLibrary() (+9 more)

### Community 28 - "SpotdlSettings"
Cohesion: 0.12
Nodes (25): classify(), live_probe(), _probe_one(), ProbeResult, _youtube_dl(), Clock, cookie(), gate() (+17 more)

### Community 29 - "run_pull"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.11
Nodes (21): @iconify-json/material-symbols, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-tsc, @iconify-json/material-symbols@^1.2.102, devDependencies (+13 more)

### Community 31 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.15
Nodes (5): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_ssrf_blocks_cloud_metadata_ips_but_allows_lan_urls(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 32 - "test_library.py"
Cohesion: 0.10
Nodes (27): test_add_to_library_inserts_and_deduplicates(), test_add_to_library_merges_subtitle_variant_album_and_replaces_bookmark(), test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_fresh_db_sets_user_version_and_columns(), test_is_owned_matches_diacritics_bilingual_and_stage_names(), test_is_owned_matches_subsequence_title_and_compilation_album_hint(), test_jobs_supports_youtube_source_and_migrates_old_table() (+19 more)

### Community 33 - "3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu"
Cohesion: 0.07
Nodes (26): 1. Bản Chất & Triết Lý Sản Phẩm, 1. Vì Sao "Cây Kéo Hướng Xuống" Là Ý Tưởng Cực Kỳ Đắt Giá?, 2. Quy Tắc Hình Học Bắt Buộc (Tránh Các Cạm Bẫy Khi Vẽ Kéo Dựng Đứng), 2. Toàn Bộ Tính Năng & Luồng Sử Dụng, 3. Kiến Trúc & Hệ Thống Giao Diện Hiện Tại, 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu, 4. Bảng So Sánh Chọn Lựa, 5. Quy Chuẩn Lockup, Màu Sắc & Biến Thể Kích Thước (+18 more)

### Community 34 - "test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked"
Cohesion: 0.11
Nodes (8): test_compilation_download_enriches_via_file_album_tag_and_syncs_canonical_metadata(), test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match(), release_group_tracks(), search_tracks(), test_youtube_embeds_cover_art_before_refresh_unless_skip_album_art(), fake_runner(), test_youtube_fallback_writes_lrclib_lrc_when_enabled(), test_youtube_resolves_synthetic_id_via_catalog_and_falls_back_on_weak_or_error()

### Community 35 - ".submit"
Cohesion: 0.14
Nodes (10): test_submit_allow_missing_queues_bookmarked_song_but_skips_owned_with_audio(), test_worker_run_once_downloads_missing_track_that_already_has_spotify_id(), test_worker_run_once_on_bookmarked_track_preserves_metadata_and_sets_audio(), fake_yt(), test_youtube_fallback_embeds_plain_lyrics_before_refresh_when_no_synced(), test_youtube_fallback_writes_bookmarked_album_tags_and_uses_printed_path(), test_youtube_source_job_downloads_via_youtube_and_marks_owned(), test_ytdlp_stamps_canonical_db_tags_before_refresh() (+2 more)

### Community 36 - "app.py"
Cohesion: 0.26
Nodes (8): 3. Security Controls (Wave 2 — Schema v19), _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized(), session_value(), test_token_free_auth_helpers_sessions_and_lockout_reset(), test_auth_helpers_api_key_sources_rotation_and_session_isolation()

### Community 37 - "on"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - "api_login"
Cohesion: 0.19
Nodes (14): api_login(), api_setup(), api_update_credentials(), CredentialsRequest, _is_https(), _login_failures(), LoginRequest, _recent_failures() (+6 more)

### Community 39 - "showError"
Cohesion: 0.12
Nodes (27): addReleaseGroupToLibrary(), addRgTrackToLibrary(), allVisibleSelected, checkRowAlbum(), deleteSlideoverTrack(), downloadAlbumMissing(), downloadAlbumTrack(), downloadRow() (+19 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.13
Nodes (15): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+7 more)

### Community 41 - "conftest.py"
Cohesion: 0.06
Nodes (20): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+12 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.10
Nodes (24): ActivityResponse, cancelJob(), cancellingId, clearFailedJobs(), clearingFailed, error, hasFailedJobs, history (+16 more)

### Community 43 - "run_pull"
Cohesion: 0.11
Nodes (15): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), is_due(), Scheduler, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_after_an_ok_pull_today(), test_not_due_before_the_hour() (+7 more)

### Community 44 - "json"
Cohesion: 0.13
Nodes (19): apply_choice(), auth_gaps(), _check_spotdl(), ConfigError, _one_of(), test_a_normal_format_works_without_a_cookie_file(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header() (+11 more)

### Community 45 - "routes_library.py"
Cohesion: 0.07
Nodes (65): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution, synthetic_dz_id() (+57 more)

### Community 46 - "pytest"
Cohesion: 0.17
Nodes (21): load_settings(), env(), test_bad_setting_is_named(), test_charts_country_validation_and_persistence(), test_concurrent_config_writes_preserve_all_updates(), test_data_dir_browser_json_takes_precedence_over_ytm_auth(), test_defaults_suit_a_regular_account(), test_example_file_matches_the_defaults() (+13 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "`yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker"
Cohesion: 0.29
Nodes (6): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker, test_pyproject_declares_yt_dlp_default_extra_for_ejs()

### Community 49 - "save_lyrics"
Cohesion: 0.14
Nodes (9): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, is_synced_lrc(), read_lyrics(), save_lyrics(), strip_lrc_timestamps() (+1 more)

### Community 50 - "library.py"
Cohesion: 0.13
Nodes (4): _is_blocked_ip(), _is_blocked_metadata_url(), Services, _start_thread()

### Community 51 - "_song"
Cohesion: 0.21
Nodes (9): Prevention, Problem, Solution, What Didn't Work, Why This Works, `ytmusicapi` injects OMV/UGC view counts into item `artists`, _parse_duration(), _song() (+1 more)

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
Cohesion: 0.15
Nodes (5): _make_request(), test_library_migrates_v7_to_v8_adds_session_secret(), _make_request(), test_library_migrates_v6_to_v7_with_auth_user(), test_run_health_checks_api_key_length()

### Community 56 - "Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode"
Cohesion: 0.33
Nodes (5): Prevention, Problem, Root Cause, Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode, Solution

### Community 57 - "test_web_settings.py"
Cohesion: 0.09
Nodes (12): ScheduledTask, test_history_pull_triggers_background_pull(), auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_writes_the_file_and_hides_the_bytes() (+4 more)

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "FakeMusicBrainz"
Cohesion: 0.25
Nodes (4): DeezerAlbum, DeezerArtist, DeezerError, FakeMusicBrainz

### Community 60 - "App.vue"
Cohesion: 0.07
Nodes (33): appearance, AppearanceMode, applyAppearance(), displayUsername, footerNavItems, isAuthScreen, navItems, {
  reviewCount,
  activeJobsCount,
  settingsWarn,
  username,
  searchOpen,
  openSearch,
  refreshSidebar,
  disconnectEvents,
} (+25 more)

### Community 61 - "test_web_browse.py"
Cohesion: 0.20
Nodes (3): test_browse_api_needs_the_token(), test_radio_and_playlist_annotate_library_ownership_and_active_jobs(), test_radio_api_resolves_mb_synthetic_id()

### Community 62 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.17
Nodes (10): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 4. Backend Modules Reference (`src/keo/`), 5. Data Model & SQLite Schema (`src/keo/library.py`), 8. Authentication, Onboarding & Security, 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview (+2 more)

### Community 63 - "Worker"
Cohesion: 0.14
Nodes (7): 2. Worker Retries, Backoff & Process Lifecycle (Wave 2 — Schema v19; updated for yt-dlp-only Worker), 4. Real-Time & Playback UX (Wave 3), Guidance, _is_provider_error(), Worker, test_queue_error_does_not_kill_the_worker(), test_worker_pause_resume_and_cancel_queued_job()

### Community 64 - "catalog.py"
Cohesion: 0.23
Nodes (7): Solution, _mood_playlists_from_browse(), PlaylistRef, test_charts_are_vietnam_playlists(), test_mood_playlists(), test_mood_playlists_from_browse_skips_non_playlist_sections(), _two_row()

### Community 65 - "youtube_dl.py"
Cohesion: 0.05
Nodes (45): Changes, Diagnosis (Verified on Current Tree), Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification, Prevention, Problem, Related Issues, Solution (+37 more)

### Community 66 - "DeezerTrack"
Cohesion: 0.10
Nodes (15): DeezerTrack, release_group_tracks(), search_tracks(), test_add_to_library_deduplicates_deezer_single_onto_owned_album_track(), test_add_to_library_tracks_and_albums_without_queuing_jobs(), test_artist_check_musicbrainz_and_release_group_tracks(), test_bookmark_track_and_album_assign_synthetic_dz_id_and_download_bookmarked_video(), test_release_group_tracks_disc_number_and_json_library_actions() (+7 more)

### Community 67 - "Viewbox"
Cohesion: 0.31
Nodes (10): OuterGrooveLoop, ScissorBladeLeft, ScissorBladeRight, SpindleCore, Viewbox, VinylGroove1, VinylGroove2, VinylGroove3 (+2 more)

### Community 69 - "test_worker_persistent_retry_survives_restart_and_honors_job_format"
Cohesion: 0.20
Nodes (5): test_synced_lrc_download_also_embeds_plain_lyrics(), test_worker_persistent_retry_survives_restart_and_honors_job_format(), ok_yt(), test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success(), fail_yt()

### Community 70 - "vue"
Cohesion: 0.05
Nodes (46): @nuxt/ui, vue, vue-router, dependencies, @nuxt/ui@^4.0.0, vue@^3.5.0, vue-router@^4.5.0, meta (+38 more)

### Community 73 - "._process"
Cohesion: 0.33
Nodes (5): Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Related, When to Apply, Why This Matters

### Community 74 - "code/KeoLogo.vue"
Cohesion: 0.22
Nodes (8): accentFill, cssHeight, grooveWidth, markTransform, numericSize, Props, props, viewBox

### Community 76 - "SpotdlSettings"
Cohesion: 0.14
Nodes (14): Configuration & Cookie Gate, Top 10 God Nodes (Most Connected Abstractions), cookie_ready(), DownloadConfig, is_premium(), SpotdlSettings, _cookie_mtime(), CookieGate (+6 more)

### Community 77 - "Catalog"
Cohesion: 0.27
Nodes (10): Surprising Connections, Catalog, MoodRef, test_catalog_serializes_concurrent_calls(), test_moods(), test_first_run_setup_api_and_ytm_hot_reload(), test_setup_remember_false_omits_max_age(), test_setup_spa_redirects() (+2 more)

### Community 78 - ".record_event"
Cohesion: 0.20
Nodes (8): Event, test_worker_cancel_running_job_skips_retry_and_failure_callback(), test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not(), ok_runner(), spy_runner(), test_record_and_list_events(), test_activity_api_lists_recorded_events(), test_api_dashboard_library_review_activity_and_settings()

### Community 79 - "1. Knowledge base first: graphify"
Cohesion: 0.22
Nodes (8): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 80 - "routes_api.py"
Cohesion: 0.07
Nodes (76): get_services(), _sidebar_status(), api_activity(), api_auth_status(), api_check_cookie(), api_check_updates(), api_dashboard(), api_events() (+68 more)

### Community 81 - "audit-waves-1-to-3-architecture-and-tradeoffs.md"
Cohesion: 0.25
Nodes (3): Prevention, Problem, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves

### Community 83 - "Deezer"
Cohesion: 0.15
Nodes (10): Deezer, test_deezer_artist_picture_matches_and_filters_placeholders(), test_deezer_artist_release_groups_and_tracks(), fake_fetch(), test_deezer_captures_preview_urls_on_tracks(), test_deezer_rate_limits_bursts(), test_deezer_search_and_error_wrapping(), test_deezer_search_artists_maps_fields_and_filters_placeholders() (+2 more)

### Community 85 - "match.py"
Cohesion: 0.09
Nodes (39): 6. Download Pipeline & Fallback Strategy, Prevention / Guardrail, Problem, Root Cause, Solution, Unifying Deezer search, tracklist, and ownership matching across multi-artist, diacritic, and bilingual metadata, Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention (+31 more)

### Community 87 - "Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums"
Cohesion: 0.50
Nodes (3): Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Prevention / Guardrail, Problem / Symptom

### Community 88 - "build_app"
Cohesion: 0.22
Nodes (10): Entrypoints & Core Records, build_app(), lifespan(), _on_failure(), _on_success(), _is_discord(), send_notification(), trigger_media_refresh() (+2 more)

### Community 91 - "findScrollParent"
Cohesion: 0.50
Nodes (4): Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 92 - "Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed"
Cohesion: 0.06
Nodes (27): Hyphenated Iconify collections like `material-symbols` require colon syntax in Nuxt UI, Prevention, Problem, Root Cause, Solution, 1. Mobile-Safe Navbar, Toolbar, and Floating FAB Clearance, 2. Strict 2-Font Scope (`Archivo` + `Roboto`, Zero Monospace) & Vietnamese Subset Requirement, 3. Explicit `id` and `name` on Nuxt UI v4 Form Controls (+19 more)

### Community 93 - "test_web_library.py"
Cohesion: 0.08
Nodes (28): Prevention / Guardrail, test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), _file(), test_api_library_song_lyrics_get_save_and_fetch(), test_artist_check_unconfigured_ytm_when_musicbrainz_misses(), test_artist_covers_cache_resolve_fallback_and_stage_header(), test_card_and_song_show_probed_audio(), test_collect_rows_does_not_surface_orphan_mv_job_when_song_swapped_to_official_audio() (+20 more)

### Community 95 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 96 - "sqlite-fts5-vietnamese-diacritics-and-d-stroke.md"
Cohesion: 0.22
Nodes (8): Prevention, Problem, Related, Root Cause, Solution, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search, _matches(), _matches_scope()

### Community 98 - "system.py"
Cohesion: 0.15
Nodes (9): backup_data(), check_package_updates(), last_backup_date(), _latest_pypi_version(), _pkg_version(), run_health_checks(), _run_backup(), test_backup_data_copies_db_config_and_rotates() (+1 more)

### Community 99 - ".create_initial_user"
Cohesion: 0.13
Nodes (9): SetupAlreadyCompleteError, _validate_credentials(), reset_password(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_reset_password_cli_helper(), test_login_rate_limit_and_https_secure_cookie() (+1 more)

### Community 100 - "._finalize_audio_file"
Cohesion: 0.07
Nodes (11): Symptoms, embed_cover_art(), fetch_lrclib_lrc(), fetch_lrclib_lyrics(), write_tags(), test_embed_cover_art_supports_containers_and_guards_invalid_inputs(), test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses(), test_fetch_lrclib_lyrics_returns_synced_and_plain() (+3 more)

### Community 102 - "AuthUser"
Cohesion: 0.30
Nodes (6): AuthUser, hash_password(), _row_to_auth_user(), test_v7_migrated_user_login_without_token_backfills_session_secret(), test_create_app_reset_password_env_preserves_api_key(), test_library_auth_user_seed_verify_update_and_rotate()

### Community 108 - "Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)"
Cohesion: 0.50
Nodes (3): Folder Structure, Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove), Quick Integration into Kéo

### Community 111 - "virtualWindow"
Cohesion: 0.50
Nodes (4): albumWindow, artistWindow, rowWindow, virtualWindow()

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 965 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `.set_audio_cache`, `api.ts`, `sync_followed_artists`, `test_web_library.py`, `recycle.py`, `test_jobs.py`, `recycle.py`, `scan.py`, `HistoryItem`, `test_history.py`, `run_pull`, `test_library.py`, `.submit`, `app.py`, `conftest.py`, `run_pull`, `library.py`, `test_web_auth_api.py`, `test_web_settings.py`, `Worker`, `DeezerTrack`, `_now`, `SpotdlSettings`, `.record_event`, `1. Knowledge base first: graphify`, `match.py`, `build_app`, `test_web_library.py`, `system.py`, `.create_initial_user`, `AuthUser`?**
  _High betweenness centrality (0.154) - this node is a cross-community bridge._
- **Are the 55 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 55 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.021052631578947368 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `SetupPage.vue` to `Library Page UI`, `api.ts`, `vue`, `showError`, `Activity Page UI`, `Review Page UI`, `SpotdlSettings`, `1. Knowledge base first: graphify`, `Search Page & Album Slideover`, `Settings & Setup UI Forms`, `Song Detail Page UI`, `GlobalSearchModal.vue`, `SongList.vue`, `App.vue`?**
  _High betweenness centrality (0.103) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `api.ts` be split into smaller, more focused modules?**
  _Cohesion score 0.07557354925775979 - nodes in this community are weakly interconnected._