---
title: SQLite schema indexes and FTS5 triggers must run after _migrate()
date: 2026-12-10
category: database-issues
module: SQLite Store & Migrations
problem_type: database_issue
component: database
symptoms:
  - "Opening legacy pre-v10 databases raised sqlite3.OperationalError: no such column: mb_release_group_id"
  - "Upgrading v16 DBs raised sqlite3.IntegrityError / FTS5 trigger collisions during manual songs_fts inserts"
root_cause: data_integrity
resolution_type: code_fix
severity: high
tags: [sqlite, migrations, fts5, triggers, indexes, library]
related_components: [library, search]
---

# SQLite schema indexes and FTS5 triggers must run after `_migrate()`

## Problem
Adding secondary `CREATE INDEX` statements (on columns added in later migrations such as `mb_release_group_id` or `audio_path`) and FTS5 sync triggers (`songs_fts_ai`, `songs_fts_ad`, `songs_fts_au`) directly into the top-level `SCHEMA` string in `src/keo/library.py` broke legacy database upgrades in tests (`v0`, `v6`, `v7`, `v9`, and `v16 -> v17`).

## Symptoms
- Migrating `v0`/`v6`/`v7`/`v9` databases failed in `self._db.executescript(SCHEMA)` with `sqlite3.OperationalError: no such column: mb_release_group_id` because `songs` existed without the v10+ columns yet.
- Migrating `v16 -> v17` collided with active `songs_fts` triggers when earlier migration steps manipulated rows before the v18 FTS5 rebuild ran.

## What Didn't Work
- Putting `CREATE INDEX IF NOT EXISTS ...` for migrated columns or `CREATE TRIGGER IF NOT EXISTS songs_fts_*` inside `SCHEMA` in `src/keo/library.py`. `Library.__init__` always runs `self._db.executescript(SCHEMA)` *before* `self._migrate(is_fresh)`.

## Solution
Kept `SCHEMA` restricted to base `CREATE TABLE IF NOT EXISTS` definitions and `jobs_one_active`, and moved all secondary indexes plus the three FTS5 triggers into `Library._ensure_indexes_and_triggers()`, called at the end of `Library._migrate()` (and prior to setting `LATEST_VERSION` on fresh databases):

```python
# src/keo/library.py
class Library:
    def _ensure_indexes_and_triggers(self) -> None:
        with self._db:
            self._db.execute("CREATE INDEX IF NOT EXISTS idx_songs_title_key ON songs (title_key)")
            self._db.execute(
                "CREATE INDEX IF NOT EXISTS idx_songs_audio_path ON songs (audio_path) WHERE audio_path IS NOT NULL"
            )
            self._db.execute(
                "CREATE INDEX IF NOT EXISTS idx_songs_deezer_album_id ON songs (deezer_album_id) WHERE deezer_album_id IS NOT NULL"
            )
            # (Originally idx_songs_rg_id on mb_release_group_id; renamed to deezer_album_id in schema v22)
            ...
            # songs_fts_ai / songs_fts_ad / songs_fts_au triggers created after migrations complete
```

Covered by existing legacy-DB upgrade tests and `test_migrate_v18_to_v19_sessions_retries_and_list_audio_ignores_tmp` in `tests/test_library.py`.

## Why This Works
`CREATE TABLE IF NOT EXISTS` in `SCHEMA` is a no-op when legacy tables already exist, deferring column additions, row deduplication, and `songs_fts` backfills to `_migrate()`. Creating indexes and FTS5 triggers afterward guarantees every referenced column exists and every migration rewrite has settled before triggers begin firing.

## Prevention
- Never place `CREATE INDEX` referencing columns added in `version >= 1` or `CREATE TRIGGER` statements in `SCHEMA` in `src/keo/library.py`. Always register them inside `_ensure_indexes_and_triggers()`.
- Keep `test_library.py` migration tests covering ancient DB snapshots (`v0`/`v7`/`v16`/`v18`) whenever bumping `LATEST_VERSION`.

## Related Issues
- [src/keo/library.py](../../../src/keo/library.py)
- [tests/test_library.py](../../../tests/test_library.py)
