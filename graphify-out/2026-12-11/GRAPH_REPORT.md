# Graph Report - music_project  (2026-12-11)

## Corpus Check
- 113 files · ~95,795 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: (none) 4, .lock 3, .example 1)

## Summary
- 2133 nodes · 5605 edges · 106 communities (94 shown, 12 thin omitted)
- Extraction: 75% EXTRACTED · 25% INFERRED · 0% AMBIGUOUS · INFERRED: 1378 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `70e0542a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Library Page UI
- test_web_library.py
- get_services
- SongRow
- routes_api.py
- .mark_owned
- routes_library.py
- CookieGate
- test_jobs.py
- routes_browse.py
- Review Page UI
- youtube_dl.py
- routes_settings.py
- HistoryItem
- library.py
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
- is_authorized
- Frontend Vite & Build Tooling
- test_history.py
- Setup Wizard UI
- test_web_ui_api.py
- api_login
- test_library.py
- test_first_run_setup.py
- GitHub CI Workflow
- .get_review
- showError
- Docker Compose Runtime Config
- _now
- Activity Page UI
- History Pull Progress Tracker
- SpotdlSettings
- Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)
- pytest
- Frontend TypeScript Config
- Song
- test_web_auth_api.py
- Request
- Background Scheduler Loop
- vue
- ._migrate
- Playwright E2E Tests
- .submit
- loadReview
- test_web_settings.py
- Library & Catalog
- Catalog
- App.vue
- app.py
- scan.py
- main.py
- CatalogError
- conftest.py
- MBTrack
- test_trigger_media_refresh_gets_url_and_swallows_errors
- test_embed_cover_art_supports_containers_and_guards_invalid_inputs
- .claim_next
- recycle.py
- Python Package Manifest
- TrashPage.vue
- _song
- Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`
- test_fetch_lrclib_lyrics_returns_synced_and_plain
- require_page
- keo
- normalize
- yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap
- FakeYTMusic
- test_web_search.py
- synthetic_mb_id
- SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search
- fetch_lrclib_lrc
- Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded
- test_embed_lyrics_supports_containers_and_ignores_blank_or_bad
- _Logger
- 6. Download Pipeline & Fallback Strategy
- PlaylistRef
- Worker
- Kéo (`music_project`) — Complete Project Overview
- test_web_browse.py
- 1. Knowledge base first: graphify
- test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success
- routes_settings.py
- test_web_library.py
- test_web_home.py
- test_download_youtube_audio_failure
- refreshSidebar
- reset_password
- Plan: Fix 4 Windows Path Failures in Baseline Pytest
- test_worker_run_once_downloads_missing_track_that_already_has_spotify_id
- sanitize_filename
- test_write_tags_sets_artist_and_title_and_ignores_bad_files

## God Nodes (most connected - your core abstractions)
1. `Library` - 165 edges
2. `get_services()` - 89 edges
3. `SpotdlSettings` - 66 edges
4. `Worker` - 64 edges
5. `Catalog` - 53 edges
6. `apiPostJson()` - 48 edges
7. `ConfigError` - 44 edges
8. `normalize()` - 37 edges
9. `run_pull()` - 36 edges
10. `CookieGate` - 35 edges

## Surprising Connections (you probably didn't know these)
- `Solution` --references--> `is_synthetic_id()`  [INFERRED]
  docs/solutions/integration-issues/spotdl-needs-ytm-pipe-url-for-premium-256k.md → src/keo/match.py
- `Prevention` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `What Didn't Work` --references--> `atomic_write_bytes()`  [INFERRED]
  docs/solutions/runtime-errors/atomic-write-single-file-docker-bind-mount.md → src/keo/config.py
- `Solution` --references--> `build_yt_dlp_args()`  [INFERRED]
  docs/solutions/integration-issues/ytdlp-print-requires-no-simulate.md → src/keo/youtube_dl.py
- `Prevention` --references--> `fold_diacritics()`  [INFERRED]
  docs/solutions/database-issues/sqlite-fts5-vietnamese-diacritics-and-d-stroke.md → src/keo/match.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Daily Scheduled Maintenance & Sync Pipeline** — docs_superpowers_features_history_scheduler, docs_superpowers_features_filesystem_scanner, docs_superpowers_features_recycle_bin, docs_superpowers_features_system_health, docs_superpowers_features_ytm_catalog [EXTRACTED 1.00]
- **Download Pipeline & Fallback Flow** — docs_superpowers_features_download_worker, docs_superpowers_features_cookie_gate, docs_superpowers_features_track_matching, docs_superpowers_features_spotdl_cmd, docs_superpowers_features_youtube_dl_fallback [EXTRACTED 1.00]

## Communities (106 total, 12 thin omitted)

### Community 0 - "Library Page UI"
Cohesion: 0.03
Nodes (87): addedRg, addedRgTracks, addingRg, addingRgTrack, albumColumns, albumDetailOpen, albumWindow, allVisibleAlbums (+79 more)

### Community 1 - "test_web_library.py"
Cohesion: 0.11
Nodes (26): Prevention / Guardrail, _row_to_song(), test_add_to_library_deduplicates_by_release_group_even_with_drifted_album(), test_add_to_library_inserts_and_deduplicates(), test_mark_owned_matches_by_video_id_when_artist_differs(), test_mark_owned_updates_bookmarked_song_in_place(), test_scanned_song_cache_and_missing_cleanup(), test_set_audio_cache_preserves_release_group_album_and_track() (+18 more)

### Community 2 - "get_services"
Cohesion: 0.12
Nodes (38): get_services(), api_activity(), api_auth_status(), api_dashboard(), api_library(), api_library_bulk(), api_library_cover(), api_library_delete() (+30 more)

### Community 3 - "SongRow"
Cohesion: 0.23
Nodes (5): _add(), _songs(), SongRow, test_unconfigured_catalog_raises_and_hot_reloads_with_use(), search()

### Community 4 - "routes_api.py"
Cohesion: 0.09
Nodes (32): _pkg_version(), api_check_cookie(), api_check_updates(), api_library_link_song(), api_library_organize(), api_library_trash_restore(), api_review_follow_artist(), api_run_task() (+24 more)

### Community 5 - ".mark_owned"
Cohesion: 0.11
Nodes (41): Why This Works, test_enqueue_after_finish_creates_a_new_job(), test_enqueue_reuses_the_active_job(), test_housekeep_trims_old_history_and_finished_jobs(), test_owned_by_audio_path_filename_artist(), test_owned_by_spotify_id_in_songs(), test_plan_organize_prefers_embedded_tags_over_stale_db_artist(), test_refresh_and_scan_sync_spotify_song_metadata_from_embedded_tags() (+33 more)

### Community 6 - "routes_library.py"
Cohesion: 0.17
Nodes (18): 1. Database, Search & Read-Path Contracts (Wave 1 — Schema v18), fold_diacritics(), _dashboard_stats(), _collect_rows(), _format_bytes(), _groups(), _is_single_release(), _is_upgradable() (+10 more)

### Community 7 - "CookieGate"
Cohesion: 0.16
Nodes (8): 3. Knowledge Graph Structural Insights, Hyperedges (Cross-Cutting Pipelines), Top 10 God Nodes (Most Connected Abstractions), _cookie_mtime(), CookieGate, test_a_raised_probe_is_unknown_and_keeps_the_old_verdict(), __call__(), test_missing_yt_dlp_is_unknown()

### Community 8 - "test_jobs.py"
Cohesion: 0.17
Nodes (18): submit(), test_a_premium_job_fails_before_download_when_the_cookie_is_missing(), test_bitrate_disable_with_a_cookie_file_is_stored_as_premium(), test_crash_fails_the_job_instead_of_the_worker(), test_finished_download_marks_the_song_owned(), test_owned_song_is_not_queued(), test_started_worker_runs_the_queue(), test_submit_records_mp3_as_not_premium() (+10 more)

### Community 9 - "routes_browse.py"
Cohesion: 0.22
Nodes (11): charts_country_label(), annotate_songs(), song_json(), api_charts(), api_mood(), api_moods(), api_playlist(), api_radio() (+3 more)

### Community 10 - "Review Page UI"
Cohesion: 0.04
Nodes (42): activeJobs, allFilteredSelected, artistAutoQueue, artistInput, brokenThumbs, busy, CandidatesResponse, dismissed (+34 more)

### Community 11 - "youtube_dl.py"
Cohesion: 0.11
Nodes (11): Why This Works, is_synthetic_id(), download_youtube_audio(), DownloadResult, embed_cover_art(), fetch_lrclib_lrc(), fetch_lrclib_lyrics(), run_tracked_subprocess() (+3 more)

### Community 12 - "routes_settings.py"
Cohesion: 0.19
Nodes (19): Configuration & Cookie Gate, Problem, atomic_write_bytes(), _blank(), _check_spotdl(), _coerce(), _load_file(), _one_of() (+11 more)

### Community 13 - "HistoryItem"
Cohesion: 0.19
Nodes (12): Architecture Health & Open Questions, is_due(), HeardCount, HistoryItem, test_due_at_the_hour_and_as_a_catch_up_later_that_night(), test_not_due_after_an_ok_pull_today(), test_not_due_before_the_hour(), test_not_retried_the_same_day_after_an_attempt() (+4 more)

### Community 15 - "Settings & Setup UI Forms"
Cohesion: 0.08
Nodes (34): accountUsername, busy, confirmPassword, confirmResetKey, cookieFile, copyApiKey(), copyWithTextarea(), currentPassword (+26 more)

### Community 16 - "Search Page & Album Slideover"
Cohesion: 0.06
Nodes (35): AlbumSlideoverTrack, coverBroken, emit, props, SongItem, activeSource, addedAlbum, addedTrackIds (+27 more)

### Community 17 - "Song Detail Page UI"
Cohesion: 0.06
Nodes (31): breadcrumbs, busy, Candidate, candidateQuery, confirmDeleteOpen, coverBroken, data, downloadSong() (+23 more)

### Community 18 - "Deezer"
Cohesion: 0.18
Nodes (9): _album_to_rg(), Deezer, _default_fetch(), test_deezer_artist_release_groups_and_tracks(), fake_fetch(), test_deezer_captures_preview_urls_on_tracks(), test_deezer_rate_limits_bursts(), test_deezer_search_and_error_wrapping() (+1 more)

### Community 19 - "test_youtube_dl.py"
Cohesion: 0.29
Nodes (9): build_yt_dlp_args(), test_build_yt_dlp_args_default(), test_build_yt_dlp_args_supports_artist_subfolder_template(), test_build_yt_dlp_args_uses_music_youtube_with_cookies_and_honors_skip_album_art(), test_build_yt_dlp_args_uses_output_template_and_max_length(), test_build_yt_dlp_args_uses_ytsearch_for_synthetic_mb_id(), test_build_yt_dlp_args_wires_sponsorblock_restrict_proxy_ffmpeg_and_extra_args(), test_build_yt_dlp_args_with_cookies() (+1 more)

### Community 20 - "GitHub Publish Workflow"
Cohesion: 0.07
Nodes (29): jobs, publish, test, name, on, push, permissions, contents (+21 more)

### Community 21 - "Queue & History API Routes"
Cohesion: 0.15
Nodes (24): Solution, require_download(), api_review_bulk_download(), _activity_events(), api_download(), api_download_batch(), api_history_pull(), api_history_status() (+16 more)

### Community 22 - "Project Docs & Feature Inventory"
Cohesion: 0.11
Nodes (24): Kéo Feature Inventory Skill, Docker Compose Setup, First-Run Browser Onboarding (/setup), Kéo Install & Deployment Guide, keo.toml Runtime Configuration, Password Reset CLI (keo-reset-password), Audio Metadata & Cover Extractor (audio_info.py), Configuration & Settings Loader (config.py) (+16 more)

### Community 23 - "sync_followed_artists"
Cohesion: 0.16
Nodes (12): sync_followed_artists(), sync_watched_playlists(), FollowedArtist, WatchedPlaylist, test_sync_followed_artists_adds_new_releases_to_review(), test_sync_followed_artists_supports_auto_queue(), test_sync_watched_playlists_adds_to_review_or_auto_queues(), test_sync_watched_playlists_and_followed_artists_preserve_multiple_artists() (+4 more)

### Community 24 - "Library"
Cohesion: 0.08
Nodes (5): DismissedRow, HistoryPull, Library, test_migrate_v18_to_v19_sessions_retries_and_list_audio_ignores_tmp(), test_old_jobs_table_can_queue_a_library_download()

### Community 25 - "Queue API Tests & Formatting"
Cohesion: 0.10
Nodes (15): format_job_time(), add_weak_row(), test_api_downloads_batch_queues_missing_skips_owned_and_caps_size(), test_job_time_uses_the_configured_zone(), test_jobs_api_hides_pull_facts_when_they_were_not_stored(), test_jobs_api_lists_newest_first(), test_jobs_api_shows_a_new_pull(), test_queue_api_needs_the_token() (+7 more)

### Community 26 - "._process_youtube"
Cohesion: 0.12
Nodes (18): 2. Worker Staging, Retries & Process Lifecycle (Wave 2 — Schema v19), Architecture decisions and invariants from Kéo audit Waves 1 to 3, Context, Guidance, Related, When to Apply, Why This Matters, Prevention (+10 more)

### Community 27 - "SongList.vue"
Cohesion: 0.21
Nodes (12): added, adding, addToLibrary(), brokenCovers, download(), loading, playingKey, queued (+4 more)

### Community 28 - "test_cookies.py"
Cohesion: 0.13
Nodes (24): classify(), live_probe(), _probe_one(), ProbeResult, _youtube_dl(), Clock, cookie(), gate() (+16 more)

### Community 29 - "is_authorized"
Cohesion: 0.20
Nodes (10): 3. Security Controls (Wave 2 — Schema v19), _app_services(), ensure_services_auth_user(), extract_api_key(), is_authorized(), session_value(), require_api(), _make_request() (+2 more)

### Community 30 - "Frontend Vite & Build Tooling"
Cohesion: 0.10
Nodes (25): @iconify-json/lucide, @nuxt/ui, tailwindcss, typescript, vite, @vitejs/plugin-vue, vue-tsc, dependencies (+17 more)

### Community 31 - "test_history.py"
Cohesion: 0.33
Nodes (14): plays(), pull(), test_dismiss_permanent_skips_future_history_pulls(), test_dismissed_song_can_be_checked_again(), test_existing_review_row_is_kept_on_another_weak_match(), test_failed_history_call_changes_nothing(), test_multiple_unowned_songs_are_all_added_to_review(), test_owned_song_is_skipped() (+6 more)

### Community 32 - "Setup Wizard UI"
Cohesion: 0.09
Nodes (27): 3. Project map, 10. Frontend SPA (`ui/src/`), Settings, apiGet(), apiPostForm(), handleResponse(), parseErrorDetail(), authFile (+19 more)

### Community 33 - "test_web_ui_api.py"
Cohesion: 0.15
Nodes (5): Event, test_record_and_list_events(), test_activity_api_lists_recorded_events(), test_api_dashboard_library_review_activity_and_settings(), test_api_library_detail_handles_spotify_and_404()

### Community 34 - "api_login"
Cohesion: 0.23
Nodes (12): api_login(), api_setup(), api_update_credentials(), CredentialsRequest, _login_failures(), LoginRequest, _recent_failures(), _record_failure() (+4 more)

### Community 35 - "test_library.py"
Cohesion: 0.11
Nodes (22): Solution, _artist_in_filename(), test_artists_overlap_avoids_false_positives(), test_enqueue_stores_the_pull_and_keeps_it_on_the_active_job(), test_finish_records_the_outcome(), test_fresh_db_sets_user_version_and_columns(), test_is_owned_matches_mv_title_against_clean_song(), test_jobs_supports_youtube_source_and_migrates_old_table() (+14 more)

### Community 36 - "test_first_run_setup.py"
Cohesion: 0.24
Nodes (8): hash_password(), test_create_initial_user_and_verify(), test_fresh_library_needs_setup(), test_library_migrates_v7_to_v8_adds_session_secret(), test_reset_auth_password_preserves_api_key_and_allows_re_setup(), test_reset_password_cli_helper(), test_v7_migrated_user_login_without_token_backfills_session_secret(), test_library_auth_user_seed_verify_update_and_rotate()

### Community 37 - "GitHub CI Workflow"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, schedule, workflow_dispatch (+9 more)

### Community 38 - ".get_review"
Cohesion: 0.21
Nodes (14): Prevention, ReviewRow, test_close_match_review_downloads_and_clears_review(), test_add_review_keeps_or_replaces(), test_add_review_supports_close_match_reason_and_migrates_old_table(), test_add_review_supports_pending_reason(), test_dismiss_removes_from_review_and_does_not_blacklist(), test_mark_owned_clears_the_review_row() (+6 more)

### Community 39 - "showError"
Cohesion: 0.19
Nodes (18): apiPostJson(), addReleaseGroupToLibrary(), addRgTrackToLibrary(), downloadAlbumMissing(), downloadRow(), libraryMenuItems, loadLibrary(), queueArtistTrack() (+10 more)

### Community 40 - "Docker Compose Runtime Config"
Cohesion: 0.12
Nodes (16): KEO_API_KEY, KEO_RESET_PASSWORD, KEO_TOKEN, KEO_USERNAME, KEO_YTM_AUTH, KEO_YTM_CLIENT_ID, KEO_YTM_CLIENT_SECRET, TZ (+8 more)

### Community 41 - "_now"
Cohesion: 0.18
Nodes (8): AuthUser, _now(), _row_to_auth_user(), SetupAlreadyCompleteError, _validate_credentials(), test_create_app_reset_password_env_preserves_api_key(), test_login_rate_limit_and_https_secure_cookie(), test_logout_revokes_session_spray_limit_query_toggle_and_origin_csrf()

### Community 42 - "Activity Page UI"
Cohesion: 0.13
Nodes (16): ActivityResponse, error, history, historyColumns, HistoryEvent, isPulling(), jobColumns, JobRow (+8 more)

### Community 43 - "History Pull Progress Tracker"
Cohesion: 0.24
Nodes (5): 7. Background Automation & Scheduling (`src/keo/history.py`), HistoryProgress, run_pull(), test_history_progress_transitions(), test_run_pull_updates_progress()

### Community 44 - "SpotdlSettings"
Cohesion: 0.14
Nodes (22): apply_choice(), auth_gaps(), SpotdlSettings, _latest_pypi_version(), test_a_normal_format_works_without_a_cookie_file(), test_blank_browser_header_counts_as_missing(), test_browser_auth_names_a_missing_header(), test_browser_auth_with_the_three_headers_is_complete() (+14 more)

### Community 45 - "Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`)"
Cohesion: 0.14
Nodes (8): Atomic temp-file writes fail on single-file Docker bind mounts (`keo.toml`), Prevention, Related Issues, Solution, Symptoms, What Didn't Work, Why This Works, test_atomic_write_bytes_falls_back_in_place_for_single_file_bind_mounts()

### Community 46 - "pytest"
Cohesion: 0.15
Nodes (26): Diagnosis (Verified on Current Tree), ConfigError, _is_oauth(), load_settings(), _require(), _zone(), env(), test_bad_setting_is_named() (+18 more)

### Community 47 - "Frontend TypeScript Config"
Cohesion: 0.12
Nodes (15): compilerOptions, esModuleInterop, isolatedModules, jsx, lib, module, moduleResolution, noEmit (+7 more)

### Community 48 - "Song"
Cohesion: 0.20
Nodes (18): inside_music(), Job, Song, _bulk_library_items(), _delete_song_item(), download_spotify(), download_video(), _indicator() (+10 more)

### Community 49 - "test_web_auth_api.py"
Cohesion: 0.20
Nodes (4): FakeSpotdl, _make_request(), test_library_migrates_v6_to_v7_with_auth_user(), test_run_health_checks_api_key_length()

### Community 50 - "Request"
Cohesion: 0.24
Nodes (6): _cached_cover(), _catalog_http_error(), check_artist_releases(), release_group_tracks_route(), song_cover(), _song_cover_response()

### Community 51 - "Background Scheduler Loop"
Cohesion: 0.16
Nodes (7): Scheduler, test_scheduler_dynamic_recycle_days_and_persistent_task_guard(), test_scheduler_runs_daily_scan_once_per_day(), test_scheduler_runs_once_per_day(), test_scheduler_skips_ytm_syncs_when_catalog_unconfigured(), test_scheduler_sweeps_expired_recycle_files(), test_scheduler_waits_for_the_next_day_after_a_failed_pull()

### Community 52 - "vue"
Cohesion: 0.05
Nodes (41): vue, vue-router, vue-router@^4.5.0, meta, props, sourceKind, app, router (+33 more)

### Community 53 - "._migrate"
Cohesion: 0.13
Nodes (8): Prevention, Problem, Related Issues, Solution, SQLite schema indexes and FTS5 triggers must run after `_migrate()`, Symptoms, What Didn't Work, Why This Works

### Community 54 - "Playwright E2E Tests"
Cohesion: 0.19
Nodes (6): readToken(), signIn(), dependencies, devDependencies, @playwright/test@^1.65.1, @playwright/test

### Community 55 - ".submit"
Cohesion: 0.13
Nodes (10): test_submit_allow_missing_queues_bookmarked_song_but_skips_owned_with_audio(), test_worker_fallback_enforces_max_duration_but_direct_youtube_does_not(), ok_runner(), spy_runner(), test_youtube_embeds_cover_art_before_refresh_unless_skip_album_art(), test_youtube_fallback_embeds_plain_lyrics_before_refresh_when_no_synced(), test_youtube_fallback_writes_bookmarked_album_tags_and_uses_printed_path(), fake_runner() (+2 more)

### Community 56 - "loadReview"
Cohesion: 0.16
Nodes (19): apiDelete(), checkHistoryNow(), followArtist(), hasPendingReviewJobs(), loadReview(), openIgnored(), pickCandidate(), restoreDismissed() (+11 more)

### Community 57 - "test_web_settings.py"
Cohesion: 0.09
Nodes (12): ScheduledTask, test_history_pull_triggers_background_pull(), auth_file(), config_file(), page(), test_a_failed_check_keeps_the_failed_line(), test_check_cookie_stores_a_free_verdict(), test_cookie_upload_writes_the_file_and_hides_the_bytes() (+4 more)

### Community 58 - "Library & Catalog"
Cohesion: 0.15
Nodes (12): Bookmarked Track, Concepts, Cookie Gate, Discovery & Downloads, Library & Catalog, Missing Track, Non-Albums, On-Disk Track (+4 more)

### Community 59 - "Catalog"
Cohesion: 0.15
Nodes (18): Surprising Connections, Catalog, test_catalog_serializes_concurrent_calls(), test_charts_are_vietnam_playlists(), test_history_keeps_each_play_with_its_label(), test_history_preserves_multiple_artists(), test_mood_playlists(), test_moods() (+10 more)

### Community 60 - "App.vue"
Cohesion: 0.11
Nodes (18): 4. Real-Time & Playback UX (Wave 3), navItems, { reviewCount, activeJobsCount, settingsWarn, refreshSidebar, disconnectEvents }, route, router, signOut(), syncSidebar(), activeJobsCount (+10 more)

### Community 61 - "app.py"
Cohesion: 0.14
Nodes (3): create_app(), spa_index(), LoginRequired

### Community 62 - "scan.py"
Cohesion: 0.05
Nodes (59): Filesystem, Media Info, Recycle Bin & System, AudioView, cover_bytes(), cover_from_audio(), _library_missing(), load(), _number(), _Overall (+51 more)

### Community 63 - "main.py"
Cohesion: 0.09
Nodes (15): Entrypoints & Core Records, open_ytmusic(), DownloadConfig, build_app(), lifespan(), _on_failure(), _on_success(), _is_blocked_ip() (+7 more)

### Community 64 - "CatalogError"
Cohesion: 0.19
Nodes (3): CatalogError, MoodRef, FakeCatalog

### Community 65 - "conftest.py"
Cohesion: 0.20
Nodes (12): auth(), catalog(), client(), cookies(), fake_youtube_runner(), library(), logged_in(), musicbrainz() (+4 more)

### Community 66 - "MBTrack"
Cohesion: 0.21
Nodes (9): 4. Backend Modules Reference (`src/keo/`), Music Catalogs, DeezerError, MBTrack, ReleaseGroup, FakeMusicBrainz, test_artist_check_musicbrainz_and_release_group_tracks(), test_bookmark_track_and_album_assign_synthetic_mb_id_and_download_bookmarked_video() (+1 more)

### Community 67 - "test_trigger_media_refresh_gets_url_and_swallows_errors"
Cohesion: 0.15
Nodes (5): test_send_notification_posts_json_and_swallows_errors(), failing_open(), fake_open(), test_ssrf_blocks_cloud_metadata_ips_but_allows_lan_urls(), test_trigger_media_refresh_gets_url_and_swallows_errors()

### Community 69 - ".claim_next"
Cohesion: 0.14
Nodes (10): 4. Invariants (do not break), test_claim_next_takes_the_oldest_queued_job(), test_requeue_running_after_a_restart(), test_retry_requeues_a_failed_job(), test_download_stores_nothing_when_no_file_appears(), test_download_stores_one_new_file(), test_missing_audio_path_does_not_guess_by_title(), test_remove_from_library_without_a_file() (+2 more)

### Community 70 - "recycle.py"
Cohesion: 0.23
Nodes (15): cleanup_recycle(), delete_from_recycle(), empty_recycle(), list_recycle(), move_to_recycle(), recycle_root(), RecycleItem, restore_from_recycle() (+7 more)

### Community 73 - "TrashPage.vue"
Cohesion: 0.15
Nodes (14): busy, columns, confirmDestructiveAction(), confirmOpen, error, items, loading, loadTrash() (+6 more)

### Community 74 - "_song"
Cohesion: 0.19
Nodes (9): Prevention, Problem, Solution, What Didn't Work, Why This Works, `ytmusicapi` injects OMV/UGC view counts into item `artists`, _parse_duration(), _song() (+1 more)

### Community 75 - "Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`"
Cohesion: 0.25
Nodes (7): Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`, Prevention, Problem, Solution, findScrollParent(), measureVirtualViewport(), scheduleMeasure()

### Community 77 - "require_page"
Cohesion: 0.22
Nodes (7): require_page(), _sidebar_status(), api_events(), event_stream(), api_nav_counts(), _json_safe(), _sse_snapshot()

### Community 78 - "keo"
Cohesion: 0.40
Nodes (4): build, image, services, keo

### Community 79 - "normalize"
Cohesion: 0.12
Nodes (24): Cleaning YouTube MV titles for matching without altering `songs.title_key` or edition tags, Prevention, Problem, Solution, Symptoms, What Didn't Work, Why This Works, _artist_tokens() (+16 more)

### Community 80 - "yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap"
Cohesion: 0.25
Nodes (8): Prevention, Problem, Related Issues, Solution, Symptoms, What Didn't Work, yt-dlp transcodes Opus to ~453 kbps AAC without native format selector and bitrate cap, test_build_yt_dlp_args_prefers_native_m4a_and_honors_bitrate()

### Community 82 - "test_web_search.py"
Cohesion: 0.17
Nodes (3): test_download_api_reports_an_owned_song(), test_search_annotates_library_and_owned_status(), test_search_musicbrainz_returns_albums_and_songs()

### Community 83 - "synthetic_mb_id"
Cohesion: 0.13
Nodes (19): Deezer mistags full albums as `single` causing multi-track releases to route to Non-albums, Problem / Symptom, Root Cause, Solution, Problem / Symptom, Root Cause, Single-tagged download overwrote release-group metadata and orphan jobs surfaced duplicate library rows, Solution (+11 more)

### Community 84 - "SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search"
Cohesion: 0.40
Nodes (5): Prevention, Problem, Related, Root Cause, SQLite FTS5 `unicode61` needs `remove_diacritics 2` plus Python `đ`/`Đ` folding for Vietnamese search

### Community 86 - "Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded"
Cohesion: 0.12
Nodes (11): Prevention, Problem, Solution, spotDL falls back to 128 kbps YouTube streams unless given YouTube Music pipe URL, Why This Works, Jobs marked succeeded with no song on disk due to stale archive.txt and unverified download output, Prevention, Problem (+3 more)

### Community 89 - "6. Download Pipeline & Fallback Strategy"
Cohesion: 0.20
Nodes (7): 6. Download Pipeline & Fallback Strategy, Problem, Review downloads queued 0 tracks when songs were bookmarked without audio or already downloaded, Symptoms, What Didn't Work, Why This Works, edition_flags()

### Community 90 - "PlaylistRef"
Cohesion: 0.21
Nodes (8): Prevention, Problem, Solution, `ytmusicapi` `get_history` deduplicates plays per shelf and `get_mood_playlists` crashes on mixed genre shelves, _mood_playlists_from_browse(), PlaylistRef, test_mood_playlists_from_browse_skips_non_playlist_sections(), _two_row()

### Community 91 - "Worker"
Cohesion: 0.27
Nodes (3): Worker, test_queue_error_does_not_kill_the_worker(), test_retry_requeues_job_and_succeeds()

### Community 92 - "Kéo (`music_project`) — Complete Project Overview"
Cohesion: 0.29
Nodes (7): 11. Deployment, Testing & CI/CD, 1. Executive Overview & Tech Stack, 2. System Architecture, 5. Data Model & SQLite Schema (`src/keo/library.py`), 8. Authentication, Onboarding & Security, 9. Complete HTTP / REST API Surface (`src/keo/web/`), Kéo (`music_project`) — Complete Project Overview

### Community 93 - "test_web_browse.py"
Cohesion: 0.18
Nodes (3): test_browse_api_needs_the_token(), test_radio_and_playlist_annotate_library_ownership_and_active_jobs(), test_radio_api_resolves_mb_synthetic_id()

### Community 94 - "1. Knowledge base first: graphify"
Cohesion: 0.25
Nodes (7): 1. Knowledge base first: graphify, 2. Ponytail mode (always on, level: full), 5. Skills & MCP (load when relevant), 6. Capture problems, decisions, and feature specs, 7. Verify before you say "done", 8. Git commits, AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

### Community 95 - "test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success"
Cohesion: 0.29
Nodes (3): ok_yt(), test_worker_youtube_failure_triggers_provider_backoff_and_resets_on_success(), test_ytdlp_stamps_canonical_db_tags_before_refresh()

### Community 96 - "routes_settings.py"
Cohesion: 0.12
Nodes (13): cookie_ready(), is_premium(), backup_data(), check_package_updates(), last_backup_date(), run_health_checks(), _context(), _group() (+5 more)

### Community 97 - "test_web_library.py"
Cohesion: 0.14
Nodes (13): Prevention / Guardrail, _file(), test_artist_check_unconfigured_ytm_when_musicbrainz_misses(), test_card_and_song_show_probed_audio(), test_group_albums_promotes_mistagged_single_with_more_than_six_tracks(), test_library_bulk_redownload_and_delete(), test_library_preview_rename_shows_planned_moves_without_moving(), test_library_shows_more_than_100_songs_and_deletes_oldest() (+5 more)

### Community 98 - "test_web_home.py"
Cohesion: 0.43
Nodes (4): _open(), test_auth_gap_shows_the_settings_sentence(), test_missing_cookie_alone_hides_the_warning(), test_premium_format_without_a_cookie_shows_the_warning()

### Community 99 - "test_download_youtube_audio_failure"
Cohesion: 0.33
Nodes (4): test_download_youtube_audio_failure(), test_download_youtube_audio_success(), fake_runner(), test_download_youtube_audio_timeout()

### Community 100 - "refreshSidebar"
Cohesion: 0.40
Nodes (6): refreshSidebar(), bulkDismiss(), bulkDownload(), clearSelection(), dismissItem(), downloadReviewItem()

### Community 102 - "Plan: Fix 4 Windows Path Failures in Baseline Pytest"
Cohesion: 0.50
Nodes (3): Changes, Plan: Fix 4 Windows Path Failures in Baseline Pytest, Verification

### Community 103 - "test_worker_run_once_downloads_missing_track_that_already_has_spotify_id"
Cohesion: 0.50
Nodes (3): test_worker_run_once_downloads_missing_track_that_already_has_spotify_id(), test_worker_run_once_on_bookmarked_track_preserves_metadata_and_sets_audio(), fake_yt()

## Knowledge Gaps
- **6 isolated node(s):** `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)`, `System Backup & Health Checks (system.py)`, `Kéo` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 741 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Library` connect `Library` to `test_web_library.py`, `.mark_owned`, `CookieGate`, `test_jobs.py`, `HistoryItem`, `library.py`, `sync_followed_artists`, `._process_youtube`, `is_authorized`, `Setup Wizard UI`, `test_web_ui_api.py`, `test_library.py`, `test_first_run_setup.py`, `.get_review`, `_now`, `History Pull Progress Tracker`, `test_web_auth_api.py`, `Background Scheduler Loop`, `._migrate`, `.submit`, `test_web_settings.py`, `scan.py`, `main.py`, `conftest.py`, `.claim_next`, `recycle.py`, `normalize`, `6. Download Pipeline & Fallback Strategy`, `Worker`, `test_web_browse.py`, `1. Knowledge base first: graphify`, `routes_settings.py`, `test_web_library.py`, `reset_password`?**
  _High betweenness centrality (0.155) - this node is a cross-community bridge._
- **Are the 48 inferred relationships involving `Library` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`Library` has 48 INFERRED edges - model-reasoned connections that need verification._
- **What connects `keo`, `Frontend SPA HTML Entry (ui/index.html)`, `Deezer Public API Client (deezer.py)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Library Page UI` be split into smaller, more focused modules?**
  _Cohesion score 0.02543859649122807 - nodes in this community are weakly interconnected._
- **Why does `apiPostJson()` connect `showError` to `Setup Wizard UI`, `Library Page UI`, `refreshSidebar`, `CookieGate`, `TrashPage.vue`, `Activity Page UI`, `Review Page UI`, `Settings & Setup UI Forms`, `Search Page & Album Slideover`, `Song Detail Page UI`, `vue`, `loadReview`, `SongList.vue`, `App.vue`, `1. Knowledge base first: graphify`?**
  _High betweenness centrality (0.111) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `get_services()` (e.g. with `1. Knowledge base first: graphify` and `3. Project map`) actually correct?**
  _`get_services()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_web_library.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10695187165775401 - nodes in this community are weakly interconnected._