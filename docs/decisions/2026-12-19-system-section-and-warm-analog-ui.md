# Promote System Section and Unify Warm Analog UI

**Date:** 2026-12-19

## Context

After auditing a local Lidarr instance's `System` pages (`Status`, `Tasks`, `Backup`, `Updates`, `Events`, `Log Files`), Kéo had its diagnostics, backups, and scheduled tasks buried inside `Settings → System` with raw task names, no downloadable zip backups, no rotating log files, no level-filterable events, and a cold navy-slate dark mode paired with bordered `UBadge variant="subtle"` pills across tables and KPIs.

## Decision

1. **Option B Navigation:** Promote **System** to its own top-level sidebar group with 5 tabs (`Status`, `Tasks`, `Backups`, `Events`, `Logs`) backed by SQLite schema v25 (`events.level`, `events.component`, `scheduled_tasks.last_duration_ms`, `scheduled_tasks.last_summary`), timestamped `.zip` backups, rotating `data/logs/keo.log`, and async task execution. Keep `Settings` for configuration (`General`, `Connections`, `Security`) and redirect `/settings/system` → `/system/status`.
2. **Warm Analog Design System:** Replace cold Tailwind `slate` dark-mode surfaces (`#0f172a` / `#1e293b`) with warm obsidian/espresso charcoal (`#12110f` / `#201d19`) and `stone` neutral tokens matching light mode's chiffon (`#faf7ef`) and burnt clay (`#c2410c` / `#f97316`).
3. **Anti-Slop Components & Motion:** Standardize Nuxt UI v4 `card`/`table`/`alert`/`badge` to sharp `4px` radius and flat `soft` fills (removing glowing 1px rings), introduce `StatusDot.vue` for status/level columns and KPIs, render `SourceBadge.vue` as a borderless icon, and add reduced-motion-safe route fades, bulk-bar transitions, and a 3-bar playing equalizer (`.keo-eq`).
4. **Skills Workflow:** Switch `AGENTS.md` from `design-taste-frontend` (landing-page focused) to `frontend-design` + `ui-ux-pro-max` paired with the `nuxt-ui_nuxt-ui` MCP server.

## Alternatives Considered

- **Option A (keep System inside `Settings → System` with inner tabs):** Rejected in favor of Option B to cleanly separate configuration from operations and break `SystemPage.vue` out of the ~957-line `SettingsPage.vue`.
- **In-app self-updater / `Restart` button:** Skipped — Kéo runs in Docker where container updates are safer and stopping the process causes restart loops.

## Consequences / Trade-offs

- Schema bumps from v24 → v25 with a row-preserving migration; existing tasks display `—` for duration/result until their next run.
- Both `Settings` and `System` start collapsed unless active to keep the sidebar compact on laptop screens, while staying highlighted (`active: route.path.startsWith(...)`) across all sub-routes.
