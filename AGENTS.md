# AGENTS.md — Kéo (Music Discovery, Library & Automated Downloader)

Instructions for AI agents working in this repo. Read this before any task.

## 1. Knowledge base first: graphify

`graphify-out/` holds a prebuilt knowledge graph of this codebase (code, docs, tests, workflows). Before working on anything (fixing, adding, refactoring, reviewing, or answering a question), query the graph instead of grepping blind.

- Skim `graphify-out/GRAPH_REPORT.md` for community hubs and god nodes (`Library`, `SpotdlSettings`, `get_services()`, `Worker`, `Catalog`, `apiPostJson()`, `ConfigError`, `run_pull()`, `Job`, `Spotdl`).
- Query the graph for the area you're touching:
  ```bash
  graphify query "how does a download job fall back to yt-dlp?"     # broad context (BFS)
  graphify query "trace review queue dismissal and history pull" --dfs # follow one path
  graphify path "Worker" "CookieGate"                                # how two things connect
  graphify explain "Library"                                         # a node + its neighbors
  ```
- Open the real files the graph points to, then read them. The graph is a map: it shows you where to look, but the source files are what's true.
- After code changes, refresh the graph: `graphify update .` (use `--force` after deleting code). For doc or spec changes, run `/graphify . --update`.

## 2. Ponytail mode (always on, level: full)

You are a lazy senior developer. The best code is the code never written. You solve the whole problem with the least new code. End your reply with one or two lines: what you skipped or did not check, and any risk the user must know.

**Before you write:** Read the task and the code it touches (via graphify → files) and check `docs/superpowers/features.md`. List every place your change must reach: callers, tests, fixtures (`tests/fakes.py`, `tests/conftest.py`), config, routes, and `SPA_ROUTES`. Check what your change could break for users: library rows or audio files it would lose, callers that stop working. That is scope. Extra features are not.

**The smallest complete change.** Take the first option that fully works:

1. **Does it need to exist?** Skip features, options, and flexibility nobody asked for, and name them in one line. A vague request ("build me X") gets the smallest version that does the core job.
2. **Already in this codebase?** Check graphify, then reuse the existing helper, composable, service, or pattern the way the surrounding code does.
3. **Standard library or a platform feature?** Use it, unless the project has its own (a house Nuxt UI v4 component beats a hand-rolled widget). Prefer native HTML/CSS over JS, and SQLite constraints/indexes over app code.
4. **An installed dependency?** Use it. Never add a dependency for a few lines.
5. **Can it be one line a reader gets at a glance?** One line.
6. **Otherwise:** the minimum code that works.

**Rules:**
- Be lazy about the solution, never about the change itself: finish every part the task needs, including callers, tests, migrations, and `docs/superpowers/features.md`.
- No unrequested abstractions: no wrapper, type conversion, option, config, boilerplate, or "for later" code nobody asked for. Deletion beats addition. Keep the structure the codebase already has.
- The shortest working diff wins, once you know everything it must touch. A one-liner that needs decoding is not short.
- Comment only the *why* the code cannot show, in one line.
- **Bug fix:** before you edit, query graphify or grep every caller of the function you touch, then fix the root cause once in the shared code.
- Code you move or merge keeps its error handling and validation.
- Between options of equal size, take the one that is correct on edge cases.
- **Lazy code without its check is unfinished:** new non-trivial logic (a branch, a loop, a parser, download/matching/auth/filesystem logic, or a schema migration) leaves one small test or an assert-based self-check. Trivial changes need none.
- A shortcut with a known limit gets a code comment in this form: `shortcut: <the limit>, <when to upgrade>` (e.g. `# shortcut: linear scan over songs, add index if >10k rows`; tracked by `/ponytail-debt`).
- **Never cut:** validation at trust boundaries (FastAPI/Pydantic, `ConfigError`), error handling that prevents data/file loss, security (`CookieGate`, auth/rate-limiting, recycle-bin path checks), accessibility, or anything the user asked for.

Switch levels with `/ponytail lite|full|ultra|off` (or "stop ponytail" / "normal mode").

## 3. Project map

| Layer | Stack | Where |
|---|---|---|
| **Backend** | Python 3.11–3.15, FastAPI, Uvicorn, Pydantic, `ytmusicapi`, `spotdl`, `yt-dlp`, `pymediainfo`, `mutagen` | `src/keo/`, `src/keo/web/` |
| **Database** | SQLite (single connection, WAL mode, schema v16) + FTS5 (`unicode61`) | `src/keo/library.py` (`data/keo.db`) |
| **Frontend** | Vue 3, Vue Router, Nuxt UI v4 (`@nuxt/ui`, `amber`/`stone`), Tailwind CSS v4, Vite, TypeScript | `ui/src/` → builds to `src/keo/web/ui_dist/` |
| **Tests** | `pytest` + `httpx`/`TestClient` (unit/API), Playwright (E2E) | `tests/`, `e2e/` |
| **Infra** | Docker (`Dockerfile`, `compose.yaml`, `compose.dev.yaml`, port `8000`), GitHub Actions | `compose*.yaml`, `.github/workflows/` |

- **Backend core (`src/keo/`):** `main.py` (FastAPI factory & lifespan), `library.py` (SQLite + FTS5 + migrations), `jobs.py` (single-thread `Worker` + fallback + backoff), `history.py` (`Scheduler`, `run_pull()`, playlist/artist sync), `catalog.py` (`ytmusicapi` wrapper), `deezer.py` (zero-auth Deezer client), `spotdl_cmd.py`, `youtube_dl.py` (`yt-dlp` + `mutagen` + LRCLIB), `match.py`, `archive.py`, `cookies.py` (`CookieGate`), `config.py` (`SpotdlSettings`, `Settings`, `keo.toml` writers), `scan.py`, `audio_info.py`, `recycle.py`, `system.py`, `notify.py`, `records.py`, `reset_password.py`.
- **Backend web (`src/keo/web/`):** `app.py` (app factory + `SPA_ROUTES`), `auth.py`, `deps.py` (`get_services()`), and route modules `routes_{api,library,queue,search,browse,settings}.py`.
- **Frontend (`ui/src/`):** `App.vue`, `main.ts`, `api.ts` (`apiGet`, `apiPostJson`, `apiPostForm`, `apiDelete`), `composables/useSidebarState.ts`, `components/{AlbumDetailSlideover,SongList,SourceBadge}.vue`, and 12 views in `pages/`.
- **Data flow:** Vue SPA (`ui/src/`) → `/api/*` (`src/keo/web/`) → Services (`Library`, `Worker`, `Catalog`, `Deezer`, `CookieGate`, `Scan`, `Recycle`) → SQLite (`data/keo.db`) & filesystem (`music/`).
- **Docs:** `CONCEPTS.md` (shared domain vocabulary — entities, states, and processes relevant when orienting to Kéo), `docs/project-overview.md` (architecture & API overview), `docs/README.md` (install & dev setup), `docs/superpowers/features.md` (living feature inventory — local/gitignored), and `docs/{specs,plans,decisions,solutions,archive}/`.

## 4. Invariants (do not break)

- **Feature inventory:** Read `docs/superpowers/features.md` before coding and update it in the same change whenever adding, modifying, or removing a feature, function, SQLite table, API route, or UI view (see `.agents/skills/keo-features/SKILL.md`).
- **SQLite & migrations:** `Library` uses a single SQLite WAL connection serialized via `Library._lock`. Any schema change must increment `user_version` (currently v16), provide a row-preserving migration in `src/keo/library.py`, and add a migration test in `tests/test_library.py`. Keep `songs_fts` in sync.
- **Premium CookieGate:** Enforce `CookieGate` on **all** premium download paths (`opus`/`m4a` or `bitrate = "disable"`), including `source == "youtube"`. Do not bypass `FRESH_SECONDS = 1800` caching or allow premium downloads with missing/free/expired cookies.
- **Download verification & fallback:** Never mark a job `succeeded` if `music_dir` is set and no audio file exists on disk. Prune stale `archive.txt` entries before retrying when no file exists on disk. `max_fallback_duration` applies to automatic fallback, not direct YouTube downloads.
- **Ownership & synthetic IDs:** Bookmarked rows (`audio_path IS NULL`) are **not** owned on disk. Preserve `mb:`/`dz:` synthetic ID handling, `album_type` routing (`Albums` vs `Non-albums`), and `disc_number`/`track_number` ordering.
- **Scanner & Recycle Bin safety:** Never wipe DB `audio_path` entries when `music_dir` is empty or unmounted. Preserve `_safe_entry()` path-traversal checks in `recycle.py` and move/delete `.lrc` sidecars alongside audio files in `scan.py` and `recycle.py`.
- **Auth & security:** Preserve 3-way API key auth (`?apikey=`, `X-Api-Key`, `Authorization: Bearer`) + HMAC-signed `keo_session` cookie, PBKDF2-HMAC-SHA512 password hashing, and login brute-force throttling (10 failures / 60s per `(IP, username)`). Never weaken `POST /api/auth/credentials` requiring `current_password`.
- **SPA routing & UI:** Any new Vue Router path must also be registered in `SPA_ROUTES` in `src/keo/web/app.py` so direct loads/refreshes work. Use Nuxt UI v4 (`@nuxt/ui`) components and theme tokens (`amber`/`stone` in `ui/vite.config.ts`) rather than bespoke widgets.

## 5. Skills & MCP (load when relevant)

**Project (`.agents/`):**
- `keo-features` (`.agents/skills/keo-features/SKILL.md`): read and update `docs/superpowers/features.md` on every code/feature change (always).
- `nuxt-ui` plugin & `nuxt-ui_nuxt-ui` MCP server: look up Nuxt UI v4 component props, slots, and examples before building or editing Vue views.

**Global:**
- `graphify`: codebase exploration and graph updates (always).
- `ponytail`: smallest complete change rules (always on, `full`).
- `ce-compound`: capture solved problems in `docs/solutions/` and refresh stale learnings.
- `frontend-design`: distinctive, restrained UI taste, typography, layout, and UX copy when designing, restyling, or reviewing pages.
- `ui-ux-pro-max`: Nuxt UI stack guidance, accessibility checks, and compact-component/motion lookups paired with `frontend-design`.
- `ce-plan`, `ce-debug`: structured planning and diagnosis when relevant.

## 6. Capture problems, decisions, and feature specs

Always record hard-won problems and non-obvious decisions so future sessions don't repeat mistakes or reverse intentional trade-offs. Create `docs/specs/`, `docs/plans/`, `docs/decisions/`, `docs/solutions/`, or `docs/archive/` on first use. (Historical plans/specs also exist in `docs/superpowers/{plans,specs}/`.)

- **Problems solved → `docs/solutions/`:** Whenever you hit and verify a fix for a non-trivial bug, unexpected runtime/tool behavior, failed approach, wrong assumption, or review defect, invoke `ce-compound` (or write a concise entry under `docs/solutions/<category>/<slug>.md` or `docs/solutions/YYYY-MM-DD-<slug>.md`) capturing: Problem/Symptom, Root cause, Solution, and Prevention/Guardrail (prefer encoding prevention as a test or invariant when cheaper). Skip trivial typos or work that went as first planned.
- **Decisions made → `docs/decisions/`:** For meaningful architectural, schema, API, UX, library, or trade-off choices, write a short note at `docs/decisions/YYYY-MM-DD-<slug>.md` covering: Context, Decision, Alternatives considered, and Consequences/Trade-offs.
- **New features → `docs/specs/`:** Before implementing a new feature or significant change, write or update a spec at `docs/specs/NN-<slug>.md` (or `YYYY-MM-DD-<slug>.md`).
- **Multi-step plans & audits → `docs/plans/` → `docs/archive/`:** Track active refactors or audits under `docs/plans/YYYY-MM-<initiative>/`, then `git mv` to `docs/archive/YYYY-MM-<initiative>/` once shipped.
- **Feature inventory:** Always keep `docs/superpowers/features.md` synchronized with the code.
- **Check first:** Before changing a tricky subsystem or revisiting an existing design, check `docs/project-overview.md`, `docs/solutions/`, and `docs/decisions/` (or query graphify).

## 7. Verify before you say "done"

Run the checks for the layers you touched (don't add new tooling). On Windows, run `uv run pytest`, `docker compose`, `graphify`, and HTTP checks with `BypassSandbox: true` (the Windows sandbox hangs `uv run pytest`):

```bash
uv run pytest -q
cd ui && bun run typecheck && bun run build
graphify update .   # keep the knowledge base current
```

Then, once unit/build checks pass, rebuild the local Docker dev container so the running app matches the code:

```bash
docker compose -f compose.yaml -f compose.dev.yaml up -d --build
docker compose ps
```

Verify the `keo` container is up and `GET /ping` responds OK. If the rebuild or startup fails, inspect `docker compose logs keo`, fix the cause, and rebuild.

After the container is running the new code, verify UI/navigation/API changes end-to-end against `http://localhost:8000`:
- Run Playwright E2E (`npx playwright test`) when changing auth, navigation, or core UI flows.
- Inspect the affected pages in a real browser with Chrome DevTools (via the `browser` subagent / Chrome DevTools MCP) to verify rendered UI state, network responses, and zero console/page errors.

The task isn't done until the container is running the new code and the browser checks pass.

## 8. Git commits

- **Split large changes into logical commits.** Never dump unrelated concerns into one giant commit. Stage and commit in coherent, reviewable chunks — for example:
  - Backend / SQLite schema & migration changes + `tests/`
  - Frontend (`ui/src/`) changes
  - Refactors or bug fixes separated from new features
  - Docs (`docs/project-overview.md`, `docs/specs/`, `docs/solutions/`, `docs/decisions/`) and `graphify-out/` updates
- Keep every commit self-contained and passing `uv run pytest -q` (and `bun run typecheck` for UI commits).
- **Match repo commit style:** use Conventional Commits (`feat:`, `fix:`, `refactor:`, `perf:`, `docs:`, `test:`, `chore:`) with a concise imperative summary explaining what and why.
- **Stage intentionally** (`git add <paths>` or `git add -p`), never blind `git add -A`. Never commit secrets or local runtime artifacts (`.env`, `keo.toml`, `secrets/`, `data/`, `music/`, `src/keo/web/ui_dist/`).
- **Only commit and push when asked by the user.**

## 9. Releases

When asked to cut a release (`vX.Y.Z`):
1. Bump `version = "X.Y.Z"` in `pyproject.toml`, commit (`chore: bump version to X.Y.Z`), and push `main`.
2. Create an annotated tag (`git tag -a vX.Y.Z -m "Release vX.Y.Z"`) and push it (`git push origin vX.Y.Z`), which triggers `.github/workflows/publish.yml`.
3. Publish the GitHub Release with `gh release create vX.Y.Z --title "vX.Y.Z" --notes-file <path>` (write notes in plain `/humanizer` prose — no em dashes, no sales fluff, no bold labels) so `publish.yml` preserves the custom notes instead of auto-generating them.

**Release note format:**
```markdown
## What's Changed

### <Short one-line headline.>

> <1-2 sentence plain-English summary of what changed.>

* <type>(<scope>): <summary> <7-char-hash>
  * <optional sub-bullet for grouped/related changes or commit hash>

**Full Changelog**: https://github.com/ngdtam/keo/compare/v<prev>...v<next>
```
- Include user-facing commits only (skip internal `chore(graph)` and local doc churn).
- Leave bare 7-char commit hashes and the full compare URL so GitHub auto-renders clickable pills.
