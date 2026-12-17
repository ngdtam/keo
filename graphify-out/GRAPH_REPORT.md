# Graph Report - music_project  (2026-12-17)

## Corpus Check
- 128 files · ~142,262 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 5, .lock 3, .ico 2)

## Summary
- 2434 nodes · 6260 edges · 98 communities (85 shown, 13 thin omitted)
- Extraction: 76% EXTRACTED · 24% INFERRED · 0% AMBIGUOUS · INFERRED: 1532 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `795634a1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- .add_to_library
- apiPostJson
- sync_followed_artists
- SetupPage.vue
- test_web_library.py
- .is_owned
- ._migrate
- Worker
- test_youtube_dl.py
- Review Page UI
- Catalog
- scan.py
- HistoryItem
- syncQueryAndReload
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap
- test_first_run_setup.py
- GitHub Publish Workflow
- Queue & History API Routes
- Project Docs & Feature Inventory
- GlobalSearchModal.vue
- Library
- Queue API Tests & Formatting
- test_history.py
- SongList.vue
- SpotdlSettings
- ._process_youtube
- Frontend Vite & Build Tooling
- test_trigger_media_refresh_gets_url_and_swallows_errors
- match.py
- 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu
- routes_search.py
- _Logger
- app.py
- on
- FakeMusicBrainz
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
- test_web_ui_api.py
- config.py
- Background Scheduler Loop
- `ytmusicapi` injects OMV/UGC view counts into item `artists`
- routes_browse.py
- Playwright E2E Tests
- test_web_auth_api.py
- Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode
- test_web_settings.py
- Library & Catalog
- is_close
- App.vue
- test_web_browse.py
- Kéo (`music_project`) — Complete Project Overview
- _album_to_rg
- test_embed_lyrics_supports_containers_and_ignores_blank_or_bad
- ._finalize_audio_file
- DeezerTrack
- Viewbox
- yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`
- vue
- Python Package Manifest
- code/KeoLogo.vue
- 1. Knowledge base first: graphify
- routes_settings.py
- FakeYTMusic
- download_youtube_audio
- routes_api.py
- Deezer
- test_web_home.py
- normalize
- reset_password.py
- build_app
- Plan: Fix 4 Windows Path Failures in Baseline Pytest
- fetch_lrclib_lyrics
- findScrollParent
- Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed
- test_artist_check_unconfigured_ytm_when_musicbrainz_misses
- keo
- library.py
- virtualWindow
- .create_initial_user
- test_embed_cover_art_supports_containers_and_guards_invalid_inputs
- albumCoverSrc
- fetchMissingArtistCovers
- KeoLogo.tsx
- Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)

## God Nodes (most connected - your core abstractions)
1. `Library` - 174 edges
2. `get_services()` - 90 edges
3. `SpotdlSettings` - 65 edges
4. `Worker` - 63 edges
5. `Catalog` - 53 edges
6. `apiPostJson()` - 53 edges
7. `normalize()` - 46 edges
8. `ConfigError` - 42 edges
9. `run_pull()` - 37 edges
10. `Job` - 32 edges

## Surprising Connections (you probably didn't know these)
- `E. Lịch Tự Động, Tích Hợp & Bảo Mật` --references--> `Scheduler`  [INFERRED]
  docs/keo-app-details-and-logo-ideas.md → src/keo/history.py
- `Why This Works` --references--> `download_youtube_audio()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-m4a-transcodes-opus-at-453kbps-without-format-selector.md → src/keo/youtube_dl.py
- `Why This Works` --references--> `resolve_yt_dlp_output()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Problem / Symptom` --references--> `live_probe()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-needs-default-extra-for-ejs-challenge-solver.md → src/keo/cookies.py
- `Prevention` --references--> `_song()`  [INFERRED]
  docs/solutions/integration-issues/ytmusicapi-omv-view-count-in-artists.md → src/keo/catalog.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (98 total, 13 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.02
Nodes (81): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, albumSections, allVisibleAlbums (+73 more)

### Community 1 - ".add_to_library"
Cohesion: 0.07
Nodes (49): Prevention / Guardrail, Prevention / Guardrail, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution, _row_to_song(), test_add_to_library_deduplicates_by_release_group_even_with_drifted_album() (+41 more)

### Community 2 - "apiPostJson"
Cohesion: 0.08
Nodes (35): 3. Project map, 10. Frontend SPA (`ui/src/`), Settings, apiGet(), apiPostForm(), apiPostJson(), handleResponse(), parseErrorDetail() (+27 more)

### Community 3 - "sync_followed_artists"
Cohesion: 0.16
Nodes (12): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists() (+4 more)

### Community 4 - "SetupPage.vue"
Cohesion: 0.09
Nodes (20): authFile, AuthStatusResponse, checking, confirmPassword, cookieFile, hasPremium, headersRaw, password (+12 more)

### Community 5 - "test_web_library.py"
Cohesion: 0.07
Nodes (64): Job, _now(), test_artists_overlap_avoids_false_positives(), test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome() (+56 more)

### Community 6 - ".is_owned"
Cohesion: 0.22
Nodes (12): Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works, clean_title() (+4 more)

### Community 7 - "._migrate"
Cohesion: 0.13
Nodes (8): Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work, Why This Works

### Community 8 - "Worker"
Cohesion: 0.06
Nodes (45): 6. Download Pipeline & Fallback Strategy, 2. Worker Retries, Backoff & Process Lifecycle (Wave 2 — Schema v19; updated for yt-dlp-only Worker), _is_provider_error(), Worker, submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_compilation_download_enriches_via_file_album_tag_and_syncs_canonical_metadata() (+37 more)

### Community 9 - "test_youtube_dl.py"
Cohesion: 0.20
Nodes (14): build_yt_dlp_args(), format_output_template(), resolve_yt_dlp_output(), sanitize_filename(), test_build_yt_dlp_args_default(), test_build_yt_dlp_args_prefers_native_m4a_and_honors_bitrate(), test_build_yt_dlp_args_supports_artist_subfolder_template(), test_build_yt_dlp_args_uses_music_youtube_with_cookies_and_honors_skip_album_art() (+6 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (70): apiDelete(), syncSidebar(), refreshSidebar(), setReviewCount(), activeJobs, allFilteredSelected, applyReviewResponse(), artistAutoQueue (+62 more)

### Community 11 - "Catalog"
Cohesion: 0.10
Nodes (27): Solution, Solution, Catalog, _add(), CatalogError, _mood_playlists_from_browse(), _parse_duration(), _song() (+19 more)

### Community 12 - "scan.py"
Cohesion: 0.06
Nodes (59): Filesystem, Media Info, Recycle Bin & System, AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall (+51 more)

### Community 13 - "HistoryItem"
Cohesion: 0.19
Nodes (12): is_due(), HeardCount, HistoryItem, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_after_an_ok_pull_today(), test_not_due_before_the_hour(), test_not_retried_the_same_day_after_an_attempt(), test_count_recent_counts_today_yesterday_and_this_week() (+4 more)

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
Nodes (39): audioEl, breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, currentTime (+31 more)

### Community 18 - "yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap"
Cohesion: 0.25
Nodes (8): Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap

### Community 19 - "test_first_run_setup.py"
Cohesion: 0.24
Nodes (9): Surprising Connections, _make_request(), test_first_run_setup_api_and_ytm_hot_reload(), test_library_migrates_v7_to_v8_adds_session_secret(), test_setup_remember_false_omits_max_age(), test_setup_spa_redirects(), test_v7_migrated_user_login_without_token_backfills_session_secret(), test_ytm_oauth_requires_client_credentials_and_unconfigured_search_returns_502() (+1 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.15
Nodes (23): require_download(), api_download(), api_download_batch(), api_history_pull(), api_history_status(), api_jobs(), api_retry(), api_review() (+15 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "GlobalSearchModal.vue"
Cohesion: 0.06
Nodes (34): added, adding, addSong(), brokenCovers, catalogAlbums, catalogArtists, CatalogSearchResponse, catalogSongs (+26 more)

### Community 24 - "Library"
Cohesion: 0.05
Nodes (15): Solution, DismissedRow, HistoryPull, Library, test_fresh_db_sets_user_version_and_columns(), test_migrate_v16_to_v17_deduplicates_and_restores_album(), test_migrate_v17_to_v18_backfills_file_state_indexes_and_fts_triggers(), test_migrate_v18_to_v19_sessions_retries_and_list_audio_ignores_tmp() (+7 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.09
Nodes (17): format_job_time(), add_weak_row(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_api_downloads_batch_queues_missing_skips_owned_and_caps_size(), test_job_time_uses_the_configured_zone(), test_jobs_api_hides_pull_facts_when_they_were_not_stored(), test_jobs_api_lists_newest_first() (+9 more)

### Community 26 - "test_history.py"
Cohesion: 0.16
Nodes (29): ReviewRow, plays(), pull(), test_close_match_review_downloads_and_clears_review(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing() (+21 more)

### Community 27 - "SongList.vue"
Cohesion: 0.13
Nodes (17): Detaching HTMLAudioElement handlers before teardown and avoiding retrying Playwright assertions for transient toasts, Prevention / Guardrail, Problem, Root Cause, Solution, added, adding, addToLibrary() (+9 more)

### Community 28 - "SpotdlSettings"
Cohesion: 0.13
Nodes (24): classify(), live_probe(), _probe_one(), ProbeResult, _youtube_dl(), Clock, cookie(), gate() (+16 more)

### Community 29 - "._process_youtube"
Cohesion: 0.19
Nodes (9): Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Related, When to Apply, Why This Matters, Symptoms, _looks_like_album_track(), match_deezer_track() (+1 more)

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.11
Nodes (21): @iconify-json/material-symbols, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-tsc, @iconify-json/material-symbols@^1.2.102, devDependencies (+13 more)

### Community 31 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.15
Nodes (5): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_ssrf_blocks_cloud_metadata_ips_but_allows_lan_urls(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 32 - "match.py"
Cohesion: 0.26
Nodes (7): _deezer_artist_matches(), artist_matches_song(), artist_tokens(), _artists_close(), artists_overlap(), edition_flags(), _side_matches_artist()

### Community 33 - "3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu"
Cohesion: 0.07
Nodes (26): 1. Bản Chất & Triết Lý Sản Phẩm, 1. Vì Sao "Cây Kéo Hướng Xuống" Là Ý Tưởng Cực Kỳ Đắt Giá?, 2. Quy Tắc Hình Học Bắt Buộc (Tránh Các Cạm Bẫy Khi Vẽ Kéo Dựng Đứng), 2. Toàn Bộ Tính Năng & Luồng Sử Dụng, 3. Kiến Trúc & Hệ Thống Giao Diện Hiện Tại, 3. Sáu Concept Logo Cây Kéo Hướng Xuống Chuyên Sâu, 4. Bảng So Sánh Chọn Lựa, 5. Quy Chuẩn Lockup, Màu Sắc & Biến Thể Kích Thước (+18 more)

### Community 36 - "app.py"
Cohesion: 0.09
Nodes (13): 3. Security Controls (Wave 2 — Schema v19), create_app(), _make_icon_route(), spa_index(), _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized() (+5 more)

### Community 37 - "on"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - "FakeMusicBrainz"
Cohesion: 0.25
Nodes (4): DeezerAlbum, DeezerArtist, DeezerError, FakeMusicBrainz

### Community 39 - "showError"
Cohesion: 0.12
Nodes (27): addReleaseGroupToLibrary(), addRgTrackToLibrary(), allVisibleSelected, checkRowAlbum(), deleteSlideoverTrack(), downloadAlbumMissing(), downloadAlbumTrack(), downloadRow() (+19 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.07
Nodes (24): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+16 more)

### Community 41 - "conftest.py"
Cohesion: 0.11
Nodes (13): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+5 more)

### Community 42 - "Activity Page UI"
Cohesion: 0.13
Nodes (16): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+8 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.16
Nodes (10): 1. Knowledge base first: graphify, 3. Knowledge Graph Structural Insights, 7. Background Automation & Scheduling (`src/keo/history.py`), Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), Top 10 God Nodes (Most Connected Abstractions), HistoryProgress, run_pull() (+2 more)

### Community 44 - "json"
Cohesion: 0.13
Nodes (23): apply_choice(), auth_gaps(), DownloadConfig, SpotdlSettings, _latest_pypi_version(), test_a_normal_format_works_without_a_cookie_file(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header() (+15 more)

### Community 45 - "routes_library.py"
Cohesion: 0.06
Nodes (75): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Problem / Symptom, Root Cause, Solution, inside_music(), Song, cleanup_recycle() (+67 more)

### Community 46 - "pytest"
Cohesion: 0.15
Nodes (26): Diagnosis (Verified on Current Tree), ConfigError, _is_oauth(), load_settings(), _require(), _zone(), env(), test_bad_setting_is_named() (+18 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "`yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker"
Cohesion: 0.29
Nodes (6): Prevention / Guardrail, Problem / Symptom, Root Cause, Solution, `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker, test_pyproject_declares_yt_dlp_default_extra_for_ejs()

### Community 49 - "test_web_ui_api.py"
Cohesion: 0.14
Nodes (5): Event, test_record_and_list_events(), test_activity_api_lists_recorded_events(), test_api_dashboard_library_review_activity_and_settings(), test_api_library_detail_handles_spotify_and_404()

### Community 50 - "config.py"
Cohesion: 0.07
Nodes (15): open_ytmusic(), _blank(), _check_spotdl(), _coerce(), _load_file(), _one_of(), _validate_charts_country(), settings_are_premium() (+7 more)

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.16
Nodes (7): Scheduler, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull()

### Community 52 - "`ytmusicapi` injects OMV/UGC view counts into item `artists`"
Cohesion: 0.18
Nodes (8): Prevention, Problem, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves, Prevention, Problem, What Didn't Work, Why This Works, `ytmusicapi` injects OMV/UGC view counts into item `artists`

### Community 53 - "routes_browse.py"
Cohesion: 0.33
Nodes (7): charts_country_label(), song_json(), api_charts(), api_mood(), api_moods(), api_playlist(), api_radio()

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.17
Nodes (8): readToken(), signIn(), readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "test_web_auth_api.py"
Cohesion: 0.17
Nodes (4): FakeSpotdl, _make_request(), test_library_migrates_v6_to_v7_with_auth_user(), test_run_health_checks_api_key_length()

### Community 56 - "Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode"
Cohesion: 0.33
Nodes (5): Prevention, Problem, Root Cause, Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode, Solution

### Community 57 - "test_web_settings.py"
Cohesion: 0.09
Nodes (10): ScheduledTask, auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_writes_the_file_and_hides_the_bytes(), test_opus_is_saved_when_the_cookie_file_exists() (+2 more)

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "is_close"
Cohesion: 0.26
Nodes (11): is_close(), Name, test_artist_inside_a_longer_name_as_whole_words_is_close(), test_artists_overlap_handles_multi_artist_diacritics_aliases_and_stage_names(), test_different_title_is_not_close(), test_empty_artist_is_not_close(), test_is_close_matches_mv_title_against_clean_spotify_title(), test_normalize() (+3 more)

### Community 60 - "App.vue"
Cohesion: 0.06
Nodes (35): 4. Real-Time & Playback UX (Wave 3), Guidance, appearance, AppearanceMode, applyAppearance(), displayUsername, footerNavItems, isAuthScreen (+27 more)

### Community 61 - "test_web_browse.py"
Cohesion: 0.20
Nodes (3): test_browse_api_needs_the_token(), test_radio_and_playlist_annotate_library_ownership_and_active_jobs(), test_radio_api_resolves_mb_synthetic_id()

### Community 62 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.22
Nodes (9): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 4. Backend Modules Reference (`src/keo/`), 5. Data Model & SQLite Schema (`src/keo/library.py`), 8. Authentication, Onboarding & Security, 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview (+1 more)

### Community 65 - "._finalize_audio_file"
Cohesion: 0.16
Nodes (5): embed_lyrics(), read_audio_duration(), write_tags(), test_write_tags_is_noop_when_all_fields_empty(), test_write_tags_sets_artist_and_title_and_ignores_bad_files()

### Community 66 - "DeezerTrack"
Cohesion: 0.07
Nodes (17): DeezerTrack, test_match_deezer_track_falls_back_to_album_artist_for_compilation(), test_mv_download_enriches_via_deezer_swaps_to_official_ytm_audio_and_merges_bookmarked(), release_group_tracks(), search(), search_tracks(), test_mv_download_falls_back_to_original_video_id_when_ytm_has_no_match(), release_group_tracks() (+9 more)

### Community 67 - "Viewbox"
Cohesion: 0.31
Nodes (10): OuterGrooveLoop, ScissorBladeLeft, ScissorBladeRight, SpindleCore, Viewbox, VinylGroove1, VinylGroove2, VinylGroove3 (+2 more)

### Community 68 - "yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`"
Cohesion: 0.29
Nodes (5): Prevention, Problem, Solution, Why This Works, yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`

### Community 70 - "vue"
Cohesion: 0.05
Nodes (39): @nuxt/ui, vue, vue-router, dependencies, @nuxt/ui@^4.0.0, vue@^3.5.0, vue-router@^4.5.0, meta (+31 more)

### Community 74 - "code/KeoLogo.vue"
Cohesion: 0.22
Nodes (8): accentFill, cssHeight, grooveWidth, markTransform, numericSize, Props, props, viewBox

### Community 76 - "1. Knowledge base first: graphify"
Cohesion: 0.15
Nodes (12): 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader), _cookie_mtime() (+4 more)

### Community 77 - "routes_settings.py"
Cohesion: 0.12
Nodes (28): Configuration & Cookie Gate, Problem, atomic_write_bytes(), cookie_ready(), is_premium(), _render(), _replace_assignment(), save_charts_country() (+20 more)

### Community 79 - "download_youtube_audio"
Cohesion: 0.19
Nodes (8): download_youtube_audio(), DownloadResult, run_tracked_subprocess(), _set_active_yt_proc(), test_download_youtube_audio_failure(), test_download_youtube_audio_success(), fake_runner(), test_download_youtube_audio_timeout()

### Community 80 - "routes_api.py"
Cohesion: 0.06
Nodes (86): get_services(), _sidebar_status(), api_activity(), api_auth_status(), api_check_cookie(), api_check_updates(), api_dashboard(), api_events() (+78 more)

### Community 83 - "Deezer"
Cohesion: 0.16
Nodes (9): Deezer, test_deezer_artist_picture_matches_and_filters_placeholders(), test_deezer_artist_release_groups_and_tracks(), fake_fetch(), test_deezer_captures_preview_urls_on_tracks(), test_deezer_rate_limits_bursts(), test_deezer_search_and_error_wrapping(), test_deezer_search_artists_maps_fields_and_filters_placeholders() (+1 more)

### Community 84 - "test_web_home.py"
Cohesion: 0.43
Nodes (4): _open(), test_auth_gap_shows_the_settings_sentence(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning()

### Community 85 - "normalize"
Cohesion: 0.15
Nodes (16): Prevention / Guardrail, Problem, Root Cause, Solution, Unifying Deezer search, tracklist, and ownership matching across multi-artist, diacritic, and bilingual metadata, album_base(), albums_match(), fold_diacritics() (+8 more)

### Community 86 - "reset_password.py"
Cohesion: 0.22
Nodes (3): main(), reset_password(), test_build_app_wires_the_services()

### Community 88 - "build_app"
Cohesion: 0.21
Nodes (10): Entrypoints & Core Records, build_app(), lifespan(), _on_failure(), _on_success(), _is_blocked_ip(), _is_blocked_metadata_url(), _is_discord() (+2 more)

### Community 89 - "Plan: Fix 4 Windows Path Failures in Baseline Pytest"
Cohesion: 0.50
Nodes (3): Changes, Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification

### Community 90 - "fetch_lrclib_lyrics"
Cohesion: 0.14
Nodes (4): fetch_lrclib_lrc(), fetch_lrclib_lyrics(), test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses(), test_fetch_lrclib_lyrics_returns_synced_and_plain()

### Community 91 - "findScrollParent"
Cohesion: 0.50
Nodes (4): Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 92 - "Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed"
Cohesion: 0.06
Nodes (27): Hyphenated Iconify collections like `material-symbols` require colon syntax in Nuxt UI, Prevention, Problem, Root Cause, Solution, 1. Mobile-Safe Navbar, Toolbar, and Floating FAB Clearance, 2. Strict 2-Font Scope (`Archivo` + `Roboto`, Zero Monospace) & Vietnamese Subset Requirement, 3. Explicit `id` and `name` on Nuxt UI v4 Form Controls (+19 more)

### Community 95 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 96 - "library.py"
Cohesion: 0.13
Nodes (8): Prevention, Problem, Related, Root Cause, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search, synthetic_dz_id(), _artist_in_filename(), test_bookmark_track_and_album_assign_synthetic_dz_id_and_download_bookmarked_video()

### Community 98 - "virtualWindow"
Cohesion: 0.50
Nodes (4): albumWindow, artistWindow, rowWindow, virtualWindow()

### Community 99 - ".create_initial_user"
Cohesion: 0.14
Nodes (15): AuthUser, hash_password(), _row_to_auth_user(), SetupAlreadyCompleteError, _validate_credentials(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_reset_auth_password_preserves_api_key_and_allows_re_setup() (+7 more)

### Community 108 - "Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)"
Cohesion: 0.50
Nodes (3): Folder Structure, Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove), Quick Integration into Kéo

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 908 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `.add_to_library`, `apiPostJson`, `sync_followed_artists`, `test_web_library.py`, `.is_owned`, `._migrate`, `Worker`, `scan.py`, `HistoryItem`, `test_first_run_setup.py`, `test_history.py`, `app.py`, `conftest.py`, `History Pull Progress Tracker`, `routes_library.py`, `test_web_ui_api.py`, `config.py`, `Background Scheduler Loop`, `test_web_auth_api.py`, `test_web_settings.py`, `._finalize_audio_file`, `DeezerTrack`, `1. Knowledge base first: graphify`, `routes_settings.py`, `normalize`, `reset_password.py`, `build_app`, `library.py`, `.create_initial_user`?**
  _High betweenness centrality (0.159) - this node is a cross-community bridge._
- **Are the 55 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 55 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.021052631578947368 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `apiPostJson` to `Library Page UI`, `SetupPage.vue`, `vue`, `showError`, `Activity Page UI`, `History Pull Progress Tracker`, `Review Page UI`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `GlobalSearchModal.vue`, `SongList.vue`, `App.vue`?**
  _High betweenness centrality (0.114) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `.add_to_library` be split into smaller, more focused modules?**
  _Cohesion score 0.06696428571428571 - nodes in this community are weakly interconnected._