---
title: Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed
date: 2026-12-11
category: ui-bugs
module: Dashboard Shell
problem_type: ui_bug
component: frontend_ui
symptoms:
  - Two sidebar collapse buttons appeared side by side on Home and Settings (one in the sidebar header and one in the navbar)
  - When collapsed with global lg button sizing, the sidebar brand icon and collapse button overlapped in the narrow sidebar header
root_cause: ui_bug
resolution_type: code_fix
severity: low
tags: [nuxt-ui, udashboardsidebar, udashboardnavbar, sidebar, layout, vue]
---

# Avoid duplicate UDashboardSidebarCollapse in pages and hide brand link when sidebar is collapsed

## Problem
`ui/src/App.vue` already renders `<UDashboardSidebarCollapse>` inside `<UDashboardSidebar>`'s `#header` slot, so pages that also placed `<UDashboardSidebarCollapse class="hidden lg:inline-flex" />` inside `<UDashboardNavbar>`'s `#leading` slot (`HomePage.vue` and `SettingsPage.vue`) showed two collapse buttons on desktop. Additionally, after raising global button `defaultVariants.size` to `'lg'` in `ui/vite.config.ts`, keeping the `<RouterLink>` brand icon visible in `<UDashboardSidebar>`'s `#header` when `collapsed` is true caused the brand icon and the `lg` collapse button to overlap in the narrow collapsed rail.

## Symptoms
- Home (`/`) and Settings (`/settings/*`) rendered two sidebar collapse buttons: one in the sidebar header and one next to the page title in `<UDashboardNavbar>`.
- Removing the page-level `<UDashboardSidebarCollapse>` left the sidebar header's `<RouterLink>` logo icon and `<UDashboardSidebarCollapse>` overlapping each other when the sidebar was collapsed.

## What Didn't Work
- **Removing only the page-level `#leading` `<UDashboardSidebarCollapse>`**: fixed the duplicate button on Home and Settings, but exposed the collapsed-rail overlap in `ui/src/App.vue` where `<RouterLink>` still rendered the `size-6` brand icon next to the `lg` collapse button inside the collapsed sidebar header.

## Solution
1. Keep `<UDashboardSidebarCollapse>` in a single place (`ui/src/App.vue`) and remove desktop `<UDashboardSidebarCollapse>` overrides from `<UDashboardNavbar>` `#leading` slots (`ui/src/pages/HomePage.vue`, `ui/src/pages/SettingsPage.vue`).
2. Hide the brand `<RouterLink>` when `collapsed` is true and center the collapse/expand button in `ui/src/App.vue`:

```vue
<!-- ui/src/App.vue -->
<template #header="{ collapsed }">
  <RouterLink
    v-if="!collapsed"
    to="/"
    class="flex items-center gap-2 font-semibold text-base tracking-tight px-1 min-w-0"
    aria-label="Kéo"
  >
    <span class="size-6 shrink-0 rounded bg-primary/15 text-primary flex items-center justify-center">
      <UIcon name="i-material-symbols:album-outline" class="size-4" />
    </span>
    <span class="truncate">Kéo</span>
  </RouterLink>
  <UDashboardSidebarCollapse :class="collapsed ? 'mx-auto' : 'ms-auto'" />
</template>
```

## Why This Works
- `ui/src/App.vue` owns the desktop sidebar collapse/expand control globally, so individual pages using `<UDashboardNavbar>` do not need a `#leading` `<UDashboardSidebarCollapse>` (and `<UDashboardNavbar>` already handles mobile drawer toggling).
- Hiding `<RouterLink>` when `collapsed` frees the full collapsed header width for the `lg` `<UDashboardSidebarCollapse>` button and centers it with `mx-auto`.

## Prevention
- Do not add `<UDashboardSidebarCollapse>` to `<UDashboardNavbar>` `#leading` in individual pages; keep the single control in `ui/src/App.vue`.
- When changing global `button.defaultVariants.size` in `ui/vite.config.ts`, verify `<UDashboardSidebar>` in both expanded and collapsed states in a real browser.

## Related Issues
- [docs/solutions/ui-bugs/nuxt-ui-dashboard-panel-inner-scroll-virtualization.md](nuxt-ui-dashboard-panel-inner-scroll-virtualization.md)
- [docs/solutions/ui-bugs/nuxt-icon-hyphenated-collection-colon-syntax.md](nuxt-icon-hyphenated-collection-colon-syntax.md)
