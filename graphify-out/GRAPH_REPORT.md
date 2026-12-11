# Graph Report - music_project  (2026-12-11)

## Corpus Check
- 114 files · ~96,073 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: (none) 4, .lock 3, .example 1)

## Summary
- 2140 nodes · 5602 edges · 94 communities (83 shown, 11 thin omitted)
- Extraction: 75% EXTRACTED · 25% INFERRED · 0% AMBIGUOUS · INFERRED: 1392 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ca4500fd`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- test_web_library.py
- routes_api.py
- SongRow
- apiPostJson
- .mark_owned
- routes_library.py
- itemKey
- Worker
- normalize
- Review Page UI
- download_youtube_audio
- routes_settings.py
- is_due
- deps.py
- Settings & Setup UI Forms
- Search Page & Album Slideover
- Song Detail Page UI
- Deezer
- test_youtube_dl.py
- GitHub Publish Workflow
- Queue & History API Routes
- Project Docs & Feature Inventory
- sync_followed_artists
- Library
- Queue API Tests & Formatting
- ._process_youtube
- SongList.vue
- test_cookies.py
- app.py
- Frontend Vite & Build Tooling
- test_history.py
- build_app
- test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not
- syncQueryAndReload
- .mark_owned
- youtube_dl.py
- GitHub CI Workflow
- .get_review
- showError
- Docker Compose Runtime Config
- library.py
- Activity Page UI
- History Pull Progress Tracker
- SpotdlSettings
- Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)
- pytest
- Frontend TypeScript Config
- `yt-dlp` requires the `[default]` extra for `yt-dlp-ejs` JS challenge solving in Docker
- catalog.py
- virtualWindow
- Background Scheduler Loop
- vue
- MBTrack
- Playwright E2E Tests
- ._migrate
- test_web_auth_api.py
- test_web_settings.py
- Library & Catalog
- Catalog
- App.vue
- fakes.py
- scan.py
- CatalogError
- conftest.py
- test_trigger_media_refresh_gets_url_and_swallows_errors
- is_authorized
- test_embed_cover_art_supports_containers_and_guards_invalid_inputs
- test_download_stores_one_new_file
- recycle.py
- Python Package Manifest
- TrashPage.vue
- _song
- Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`
- test_first_run_setup.py
- test_web_search.py
- keo
- Kéo (`music_project`) — Complete Project Overview
- api_login
- FakeYTMusic
- reset_password
- _json_safe
- embed_cover_art
- spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL
- _Logger
- Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output
- audit-waves-1-to-3-architecture-and-tradeoffs.md
- test_web_browse.py
- SpotdlSettings
- routes_settings.py
- test_artist_check_unconfigured_ytm_when_musicbrainz_misses
- Plan: Fix 4 Windows Path Failures in Baseline Pytest

## God Nodes (most connected - your core abstractions)
1. `Library` - 165 edges
2. `get_services()` - 89 edges
3. `SpotdlSettings` - 66 edges
4. `Worker` - 64 edges
5. `Catalog` - 53 edges
6. `apiPostJson()` - 48 edges
7. `normalize()` - 37 edges
8. `run_pull()` - 36 edges
9. `CookieGate` - 35 edges
10. `ConfigError` - 34 edges

## Surprising Connections (you probably didn't know these)
- `Why This Works` --references--> `resolve_yt_dlp_output()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Prevention` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `What Didn't Work` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `Solution` --references--> `build_yt_dlp_args()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Diagnosis (Verified on Current Tree)` --references--> `test_premium_settings_load()`  [INFERRED]
  docs/plans/2026-12-05-fix-windows-toml-and-path-tests.md → tests/test_config.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (94 total, 11 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.03
Nodes (65): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, allVisibleAlbums, allVisibleRows (+57 more)

### Community 1 - "test_web_library.py"
Cohesion: 0.08
Nodes (40): Prevention / Guardrail, Prevention / Guardrail, _row_to_song(), test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_inserts_and_deduplicates(), test_scanned_song_cache_and_missing_cleanup(), test_set_audio_cache_preserves_release_group_album_and_track(), test_refresh_song_cache_preserves_artist_and_title_for_release_group_song() (+32 more)

### Community 2 - "routes_api.py"
Cohesion: 0.07
Nodes (77): edition_flags(), get_services(), _sidebar_status(), api_activity(), api_auth_status(), api_check_cookie(), api_check_updates(), api_dashboard() (+69 more)

### Community 3 - "SongRow"
Cohesion: 0.25
Nodes (5): _add(), _songs(), SongRow, test_unconfigured_catalog_raises_and_hot_reloads_with_use(), search()

### Community 4 - "apiPostJson"
Cohesion: 0.06
Nodes (41): 3. Project map, 10. Frontend SPA (`ui/src/`), Settings, apiGet(), apiPostForm(), apiPostJson(), handleResponse(), parseErrorDetail() (+33 more)

### Community 5 - ".mark_owned"
Cohesion: 0.11
Nodes (31): test_claim_next_takes_the_oldest_queued_job(), test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome(), test_housekeep_trims_old_history_and_finished_jobs(), test_requeue_running_after_a_restart(), test_retry_requeues_a_failed_job() (+23 more)

### Community 6 - "routes_library.py"
Cohesion: 0.06
Nodes (58): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Problem / Symptom, Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows (+50 more)

### Community 7 - "itemKey"
Cohesion: 0.22
Nodes (9): allVisibleSelected, isSelected(), itemKey(), openArtistCheck(), rowMenuItems(), selectedAlbumTracks, statusDotClass(), toggleAllVisible() (+1 more)

### Community 8 - "Worker"
Cohesion: 0.07
Nodes (36): 6. Download Pipeline & Fallback Strategy, Why This Works, Worker, submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned() (+28 more)

### Community 9 - "normalize"
Cohesion: 0.06
Nodes (47): Prevention, Problem, Related, Root Cause, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search, Prevention, Problem, Solution (+39 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (67): apiDelete(), refreshSidebar(), setReviewCount(), activeJobs, allFilteredSelected, applyReviewResponse(), artistAutoQueue, artistInput (+59 more)

### Community 11 - "download_youtube_audio"
Cohesion: 0.15
Nodes (14): Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap (+6 more)

### Community 12 - "routes_settings.py"
Cohesion: 0.16
Nodes (24): Diagnosis (Verified on Current Tree), Configuration & Cookie Gate, Problem, atomic_write_bytes(), _blank(), _check_spotdl(), _coerce(), ConfigError (+16 more)

### Community 13 - "is_due"
Cohesion: 0.16
Nodes (12): 3. Knowledge Graph Structural Insights, Architecture Health & Open Questions, Hyperedges (Cross-Cutting Pipelines), is_due(), HeardCount, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_after_an_ok_pull_today(), test_not_due_before_the_hour() (+4 more)

### Community 14 - "deps.py"
Cohesion: 0.15
Nodes (4): DownloadConfig, settings_are_premium(), Services, _start_thread()

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.08
Nodes (34): accountUsername, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea(), currentPassword (+26 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.06
Nodes (35): AlbumSlideoverTrack, coverBroken, emit, props, SongItem, activeSource, addedAlbum, addedTrackIds (+27 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (32): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, confirmDeleteSong(), coverBroken, data (+24 more)

### Community 18 - "Deezer"
Cohesion: 0.18
Nodes (9): _album_to_rg(), Deezer, _default_fetch(), test_deezer_artist_release_groups_and_tracks(), fake_fetch(), test_deezer_captures_preview_urls_on_tracks(), test_deezer_rate_limits_bursts(), test_deezer_search_and_error_wrapping() (+1 more)

### Community 19 - "test_youtube_dl.py"
Cohesion: 0.18
Nodes (12): build_yt_dlp_args(), test_build_yt_dlp_args_default(), test_build_yt_dlp_args_prefers_native_m4a_and_honors_bitrate(), test_build_yt_dlp_args_supports_artist_subfolder_template(), test_build_yt_dlp_args_uses_music_youtube_with_cookies_and_honors_skip_album_art(), test_build_yt_dlp_args_uses_output_template_and_max_length(), test_build_yt_dlp_args_uses_ytsearch_for_synthetic_mb_id(), test_build_yt_dlp_args_wires_sponsorblock_restrict_proxy_ffmpeg_and_extra_args() (+4 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.13
Nodes (30): Solution, synthetic_mb_id(), Job, require_download(), api_review_bulk_download(), _job_lines(), _redownload(), api_download() (+22 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "sync_followed_artists"
Cohesion: 0.16
Nodes (12): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists() (+4 more)

### Community 24 - "Library"
Cohesion: 0.06
Nodes (13): Solution, Library, test_fresh_db_sets_user_version_and_columns(), test_jobs_supports_youtube_source_and_migrates_old_table(), test_migrate_v16_to_v17_deduplicates_and_restores_album(), test_migrate_v17_to_v18_backfills_file_state_indexes_and_fts_triggers(), test_migrate_v18_to_v19_sessions_retries_and_list_audio_ignores_tmp(), test_migrate_v19_to_v20_rebuilds_fts_remove_diacritics_2() (+5 more)

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.08
Nodes (19): format_job_time(), add_weak_row(), test_a_free_download_queues_without_a_probe(), test_a_missing_cookie_is_409(), test_activity_api_lists_recorded_events(), test_api_downloads_batch_queues_missing_skips_owned_and_caps_size(), test_job_time_uses_the_configured_zone(), test_jobs_api_hides_pull_facts_when_they_were_not_stored() (+11 more)

### Community 26 - "._process_youtube"
Cohesion: 0.25
Nodes (7): 2. Worker Staging, Retries & Process Lifecycle (Wave 2 — Schema v19), Symptoms, Solution, _is_provider_error(), embed_lyrics(), resolve_yt_dlp_output(), write_tags()

### Community 27 - "SongList.vue"
Cohesion: 0.21
Nodes (12): added, adding, addToLibrary(), brokenCovers, download(), loading, playingKey, queued (+4 more)

### Community 28 - "test_cookies.py"
Cohesion: 0.13
Nodes (24): classify(), live_probe(), _probe_one(), ProbeResult, _youtube_dl(), Clock, cookie(), gate() (+16 more)

### Community 29 - "app.py"
Cohesion: 0.11
Nodes (5): create_app(), spa_index(), LoginRequired, require_api(), require_page()

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.11
Nodes (21): @iconify-json/lucide, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-tsc, @iconify-json/lucide@^1.2.0, devDependencies (+13 more)

### Community 31 - "test_history.py"
Cohesion: 0.33
Nodes (14): plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing(), test_multiple_unowned_songs_are_all_added_to_review(), test_owned_song_is_skipped() (+6 more)

### Community 32 - "build_app"
Cohesion: 0.14
Nodes (12): Entrypoints & Core Records, build_app(), lifespan(), _on_failure(), _on_success(), _is_blocked_ip(), _is_blocked_metadata_url(), _is_discord() (+4 more)

### Community 33 - "test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not"
Cohesion: 0.40
Nodes (5): Event, test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not(), ok_runner(), spy_runner(), test_record_and_list_events()

### Community 34 - "syncQueryAndReload"
Cohesion: 0.25
Nodes (8): clearArtistFilter(), filterByArtist(), onSearchInput(), onSortChange(), primaryArtistName(), setFilter(), setLibraryView(), syncQueryAndReload()

### Community 35 - ".mark_owned"
Cohesion: 0.12
Nodes (28): Why This Works, _artist_in_filename(), test_artists_overlap_avoids_false_positives(), test_is_owned_matches_mv_title_against_clean_song(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_mark_owned_updates_bookmarked_song_in_place(), test_old_database_leaves_pull_facts_null(), test_owned_by_artist_overlap() (+20 more)

### Community 36 - "youtube_dl.py"
Cohesion: 0.13
Nodes (7): format_output_template(), run_tracked_subprocess(), sanitize_filename(), _set_active_yt_proc(), terminate_active_youtube(), terminate_proc(), test_sanitize_filename()

### Community 37 - "GitHub CI Workflow"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - ".get_review"
Cohesion: 0.21
Nodes (14): Prevention, ReviewRow, test_close_match_review_downloads_and_clears_review(), test_add_review_keeps_or_replaces(), test_add_review_supports_close_match_reason_and_migrates_old_table(), test_add_review_supports_pending_reason(), test_dismiss_removes_from_review_and_does_not_blacklist(), test_mark_owned_clears_the_review_row() (+6 more)

### Community 39 - "showError"
Cohesion: 0.23
Nodes (14): addReleaseGroupToLibrary(), addRgTrackToLibrary(), checkRowAlbum(), downloadAlbumMissing(), downloadAlbumTrack(), downloadRow(), libraryMenuItems, loadLibrary() (+6 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.13
Nodes (15): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+7 more)

### Community 41 - "library.py"
Cohesion: 0.12
Nodes (8): AuthUser, DismissedRow, HistoryPull, _row_to_auth_user(), SetupAlreadyCompleteError, _validate_credentials(), test_login_rate_limit_and_https_secure_cookie(), test_logout_revokes_session_spray_limit_query_toggle_and_origin_csrf()

### Community 42 - "Activity Page UI"
Cohesion: 0.13
Nodes (16): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+8 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.31
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "SpotdlSettings"
Cohesion: 0.15
Nodes (17): apply_choice(), auth_gaps(), _latest_pypi_version(), test_a_normal_format_works_without_a_cookie_file(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete(), test_generate_lrc_can_be_toggled_directly() (+9 more)

### Community 45 - "Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)"
Cohesion: 0.15
Nodes (9): services, Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works (+1 more)

### Community 46 - "pytest"
Cohesion: 0.17
Nodes (21): load_settings(), env(), test_bad_setting_is_named(), test_charts_country_validation_and_persistence(), test_concurrent_config_writes_preserve_all_updates(), test_data_dir_browser_json_takes_precedence_over_ytm_auth(), test_defaults_suit_a_regular_account(), test_example_file_matches_the_defaults() (+13 more)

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
Cohesion: 0.14
Nodes (7): Scheduler, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull()

### Community 52 - "vue"
Cohesion: 0.05
Nodes (38): @nuxt/ui, vue, vue-router, dependencies, @nuxt/ui@^4.0.0, vue@^3.5.0, vue-router@^4.5.0, meta (+30 more)

### Community 53 - "MBTrack"
Cohesion: 0.16
Nodes (9): 4. Backend Modules Reference (`src/keo/`), Music Catalogs, open_ytmusic(), DeezerError, MBTrack, ReleaseGroup, FakeMusicBrainz, test_bookmark_track_and_album_assign_synthetic_mb_id_and_download_bookmarked_video() (+1 more)

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.19
Nodes (6): readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - "._migrate"
Cohesion: 0.14
Nodes (8): Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work, Why This Works

### Community 56 - "test_web_auth_api.py"
Cohesion: 0.21
Nodes (8): hash_password(), _now(), _make_request(), test_auth_helpers_api_key_sources_rotation_and_session_isolation(), test_create_app_reset_password_env_preserves_api_key(), test_library_auth_user_seed_verify_update_and_rotate(), test_library_migrates_v6_to_v7_with_auth_user(), test_run_health_checks_api_key_length()

### Community 57 - "test_web_settings.py"
Cohesion: 0.09
Nodes (11): ScheduledTask, test_history_pull_triggers_background_pull(), auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_writes_the_file_and_hides_the_bytes() (+3 more)

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "Catalog"
Cohesion: 0.14
Nodes (19): Surprising Connections, Catalog, HistoryItem, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_mood_playlists() (+11 more)

### Community 60 - "App.vue"
Cohesion: 0.13
Nodes (16): 4. Real-Time & Playback UX (Wave 3), navItems, { reviewCount, activeJobsCount, settingsWarn, refreshSidebar, disconnectEvents }, route, router, signOut(), syncSidebar(), activeJobsCount (+8 more)

### Community 61 - "fakes.py"
Cohesion: 0.16
Nodes (5): _open(), test_auth_gap_shows_the_settings_sentence(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning(), test_api_library_detail_handles_spotify_and_404()

### Community 62 - "scan.py"
Cohesion: 0.05
Nodes (58): Filesystem, Media Info, Recycle Bin & System, AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall (+50 more)

### Community 64 - "CatalogError"
Cohesion: 0.19
Nodes (3): CatalogError, MoodRef, FakeCatalog

### Community 65 - "conftest.py"
Cohesion: 0.16
Nodes (13): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+5 more)

### Community 66 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.15
Nodes (5): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_ssrf_blocks_cloud_metadata_ips_but_allows_lan_urls(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 67 - "is_authorized"
Cohesion: 0.24
Nodes (6): 3. Security Controls (Wave 2 — Schema v19), _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized(), session_value()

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

### Community 76 - "test_first_run_setup.py"
Cohesion: 0.30
Nodes (8): _make_request(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_reset_password_cli_helper(), test_token_free_auth_helpers_sessions_and_lockout_reset(), test_v7_migrated_user_login_without_token_backfills_session_secret()

### Community 78 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 79 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.29
Nodes (7): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 5. Data Model & SQLite Schema (`src/keo/library.py`), 8. Authentication, Onboarding & Security, 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview

### Community 80 - "api_login"
Cohesion: 0.47
Nodes (5): api_login(), _login_failures(), LoginRequest, _recent_failures(), _record_failure()

### Community 85 - "embed_cover_art"
Cohesion: 0.12
Nodes (5): embed_cover_art(), fetch_lrclib_lrc(), fetch_lrclib_lyrics(), test_fetch_lrclib_lrc_queries_synced_lyrics_and_handles_misses(), test_fetch_lrclib_lyrics_returns_synced_and_plain()

### Community 86 - "spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL"
Cohesion: 0.25
Nodes (5): Prevention, Problem, Solution, Why This Works, yt-dlp `--print after_move:filepath` silently skips downloading without `--no-simulate`

### Community 89 - "Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output"
Cohesion: 0.17
Nodes (10): Problem, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms, What Didn't Work, Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output, Prevention, Problem, Related Issues (+2 more)

### Community 90 - "audit-waves-1-to-3-architecture-and-tradeoffs.md"
Cohesion: 0.14
Nodes (9): Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, When to Apply, Why This Matters, Prevention, Problem (+1 more)

### Community 93 - "test_web_browse.py"
Cohesion: 0.17
Nodes (4): test_browse_api_needs_the_token(), test_radio_and_playlist_annotate_library_ownership_and_active_jobs(), test_radio_api_resolves_mb_synthetic_id(), test_search_annotates_library_and_owned_status()

### Community 94 - "SpotdlSettings"
Cohesion: 0.11
Nodes (19): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 4. Invariants (do not break), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader) (+11 more)

### Community 96 - "routes_settings.py"
Cohesion: 0.11
Nodes (16): cookie_ready(), is_premium(), backup_data(), check_package_updates(), last_backup_date(), _pkg_version(), run_health_checks(), _check_cookie() (+8 more)

### Community 102 - "Plan: Fix 4 Windows Path Failures in Baseline Pytest"
Cohesion: 0.50
Nodes (3): Changes, Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 745 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `test_web_library.py`, `apiPostJson`, `.mark_owned`, `Worker`, `normalize`, `is_due`, `deps.py`, `sync_followed_artists`, `Queue API Tests & Formatting`, `._process_youtube`, `build_app`, `test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not`, `.mark_owned`, `.get_review`, `library.py`, `History Pull Progress Tracker`, `Background Scheduler Loop`, `._migrate`, `test_web_auth_api.py`, `test_web_settings.py`, `Catalog`, `scan.py`, `.__init__`, `conftest.py`, `is_authorized`, `recycle.py`, `test_first_run_setup.py`, `reset_password`, `test_web_browse.py`, `SpotdlSettings`, `routes_settings.py`?**
  _High betweenness centrality (0.157) - this node is a cross-community bridge._
- **Are the 48 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 48 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02702702702702703 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `apiPostJson` to `Library Page UI`, `showError`, `TrashPage.vue`, `Activity Page UI`, `Review Page UI`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `vue`, `SongList.vue`, `App.vue`, `SpotdlSettings`?**
  _High betweenness centrality (0.101) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_web_library.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08013468013468013 - nodes in this community are weakly interconnected._