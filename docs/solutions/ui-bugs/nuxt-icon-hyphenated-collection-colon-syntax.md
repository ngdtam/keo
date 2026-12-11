---
title: Hyphenated Iconify collections like material-symbols require colon syntax in Nuxt UI
date: 2026-12-11
category: ui-bugs
module: UI Icons
problem_type: ui_bug
component: frontend_ui
symptoms:
  - Material Symbols icons rendered as blank circles/spaces with zero JavaScript console errors
  - Network requests hit api.iconify.design/material.json?icons=symbols-... and returned HTTP 200 with body "404"
root_cause: ui_bug
resolution_type: code_fix
severity: high
tags: [nuxt-ui, nuxt-icon, iconify, material-symbols, icons]
---

# Hyphenated Iconify collections like `material-symbols` require colon syntax in Nuxt UI

## Problem
When referencing `@iconify-json/material-symbols` icons as `i-material-symbols-home-outline-rounded`, almost every icon across the UI rendered blank while throwing zero JS errors. Chrome DevTools Network showed requests going to `https://api.iconify.design/material.json?icons=symbols-home-outline-rounded` (HTTP `200`, response body `"404"`) instead of `material-symbols.json`.

## Root Cause
`@nuxt/ui` derives `trustedCollections` in its Vite plugin from its default `lucide` icon set (`node_modules/@nuxt/ui/dist/shared/ui.*.mjs`), and `@nuxt/icon`'s `resolveName()` (`node_modules/@nuxt/icon/dist/runtime/components/resolve-name.js`) only preserves a hyphenated collection prefix when it is in `collections` or already contains `:`. Without a `:`, Iconify splits at the first hyphen (`material` + `symbols-...`).

## Solution
Use colon separator syntax (`i-material-symbols:<icon-name>`) in both `ui/vite.config.ts` (`ui.icons`) and all Vue/TS templates, e.g.:

```ts
// ui/vite.config.ts
ui({
  ui: {
    icons: {
      search: 'i-material-symbols:search-rounded',
      home: 'i-material-symbols:home-outline-rounded',
    },
  },
})
```

Also uninstalled `@iconify-json/lucide` and migrated all remaining `i-lucide-*` icons so the app uses a single icon source.

## Prevention
- Guarded automatically by [test_web_ui_icons.py](file:///f:/Projects/music_project/tests/test_web_ui_icons.py), which fails `pytest` if any `i-material-symbols-*` (hyphen) or `i-lucide-*` class appears in `ui/vite.config.ts` or `ui/src/**/*.{vue,ts}`.
- When switching to any hyphenated Iconify collection, always verify `material-symbols.json?...` (not `<first-word>.json?...`) in DevTools Network.
