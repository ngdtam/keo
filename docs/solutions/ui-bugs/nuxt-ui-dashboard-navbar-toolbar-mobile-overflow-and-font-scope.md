---
title: "Prevent UDashboardNavbar/Toolbar mobile overflow, restrict font-mono to technical specs, and label Nuxt UI form controls"
date: 2026-12-11
category: ui-bugs
module: "Library & Dashboard Shell"
problem_type: ui_bug
component: frontend_ui
symptoms:
  - "On 390px viewports, full-text action buttons in UDashboardNavbar #right overlapped the hamburger menu and clipped off the right edge"
  - "UDashboardToolbar clipped the third UTabs item and pushed Sort/Grid/List controls into horizontal scroll on 390px"
  - "Overusing font-mono on headings, eyebrows, stats, and card subtitles made /library look like it used competing fonts"
  - "Chrome DevTools flagged form fields missing id or name attributes on USelect, USlider, UCheckbox, and GlobalSearchModal UInput"
root_cause: ui_bug
resolution_type: code_fix
severity: low
tags: [nuxt-ui, responsive, mobile, typography, accessibility, library, vietnamese]
---

# Prevent UDashboardNavbar/Toolbar mobile overflow, restrict font-mono to technical specs, and label Nuxt UI form controls

## Problem

While expanding and redesigning `ui/src/pages/LibraryPage.vue` (adding `Artists` tab, Artist Stage header, sort direction toggle, album bulk selection, and inline track playback), Chrome DevTools checks at `1440×900` and `390×844` exposed three recurring UI pitfalls:

1. **Mobile (`390px`) navbar and toolbar clipping:** `<UDashboardNavbar>` right-slot buttons with full labels (`Re-download missing`, `Upgrade all`, `Rescan`) overflowed horizontally once `/api/library` loaded, overlapping the mobile menu toggle. `<UDashboardToolbar>` defaults to a single non-wrapping row (`overflow-x-auto`), clipping tabs (`Artists`) and pushing right-slot controls off-screen. The mobile footer status legend also collided with the bottom-right floating Search button in `ui/src/App.vue`.
2. **Visual font clutter from overusing `font-mono`:** Kéo loads two fonts (`Roboto Flex` — originally `Funnel Sans` — and `JetBrains Mono` in `ui/index.html` and `ui/src/assets/css/main.css`), yet applying `font-mono` to UI labels (`Artist:`, section headings, stats, card subtitles) created visual noise against surrounding sans-serif controls.
3. **Missing `id`/`name` on Nuxt UI v4 inputs:** `USelect`, `USlider`, `UCheckbox`, and `GlobalSearchModal.vue`'s `UInput` triggered Chrome DevTools `A form field element should have an id or name attribute` issues.

## Solution

### 1. Mobile-Safe Navbar, Toolbar, and Floating FAB Clearance

- Hide verbose text inside `<UDashboardNavbar #right>` buttons below `md` while preserving `aria-label` and `title` so Playwright/screen-reader selectors (`getByRole('button', { name: 'Rescan' })`) keep matching:

```vue
<UButton
  size="md"
  variant="outline"
  color="neutral"
  icon="i-material-symbols:refresh-rounded"
  aria-label="Rescan"
  title="Rescan"
  @click="runAction('rescan', '/api/library/rescan', 'Library rescanned')"
>
  <span class="hidden md:inline">Rescan</span>
</UButton>
```

- Allow `<UDashboardToolbar>` to wrap onto two clean rows on mobile and tighten `UTabs` trigger padding below `sm`:

```vue
<UDashboardToolbar
  :ui="{
    root: 'h-auto min-h-(--ui-header-height) flex-wrap gap-y-2 py-2 overflow-visible',
    left: 'w-full sm:w-auto max-w-full overflow-x-auto',
    right: 'w-full sm:w-auto justify-between sm:justify-end',
  }"
>
```

- Add right/bottom clearance (`pr-14 pb-2`) on mobile-only footer strips (`lg:hidden`) so content clears the floating Search button.

### 2. Strict 2-Font Scope (`Roboto Flex` vs `JetBrains Mono`) & Vietnamese Subset Requirement

- Use `Roboto Flex` (`opsz,wght@8..144,400..700` in `ui/index.html` and `--font-sans` in `ui/src/assets/css/main.css`) with `tabular-nums` for all UI headings, eyebrows, section labels, badges, navbar stats, and card subtitles.
- **Vietnamese subset & tracking:** `Funnel Sans` on Google Fonts only ships `latin`/`latin-ext` (no `vietnamese` subset), causing mixed-font fallback to `system-ui` on Vietnamese diacritics (`ă`, `â`, `đ`, `ê`, `ô`, `ơ`, `ư`, `ế`, `ộ`, `ữ`). Any primary UI font chosen for Kéo must include Google Fonts' `vietnamese` subset, and `body` should keep normal `letter-spacing` (avoid `-0.01em`) so stacked diacritics don't crowd.
- Reserve `font-mono` (`JetBrains Mono`) strictly for technical values (`Quality`, `Size`, file paths, video IDs, track numbers, and raw command/error logs).

### 3. Explicit `id` and `name` on Nuxt UI v4 Form Controls

- Pass explicit `id` and `name` props on `USelect` (`id="library-sort" name="sort"`), `USlider` (`id="library-cover-size" name="cover_size"`), `UCheckbox`, and `UInput` (`id="global-search-input" name="global_search"` in `ui/src/components/GlobalSearchModal.vue`).

## Prevention

- Always test pages with dynamic `<UDashboardNavbar>` action buttons in a real `390px` viewport *after* API data finishes loading (not only during initial skeleton render).
- Treat `font-mono` as a technical-spec token only; use `tabular-nums` alone when aligning numbers inside UI labels or card subtitles.
- Verify Chrome DevTools Issues (`0` form-field warnings) whenever adding new `UInput`, `USelect`, `USlider`, or `UCheckbox` controls.
- Before changing `--font-sans`, verify the Google Fonts family includes the `vietnamese` subset and test Vietnamese diacritics (`ă â đ ê ô ơ ư ế ộ ữ`) in a real browser.

## Related Issues

- [docs/solutions/ui-bugs/nuxt-ui-sidebar-collapse-duplication-and-collapsed-header-overlap.md](nuxt-ui-sidebar-collapse-duplication-and-collapsed-header-overlap.md)
- [docs/solutions/ui-bugs/nuxt-ui-dashboard-panel-inner-scroll-virtualization.md](nuxt-ui-dashboard-panel-inner-scroll-virtualization.md)
