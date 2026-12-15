---
title: "Prevent UDashboardNavbar/Toolbar mobile overflow, enforce Archivo + Roboto typography scale, and label Nuxt UI form controls"
date: 2026-12-14
category: ui-bugs
module: "Library & Dashboard Shell"
problem_type: ui_bug
component: frontend_ui
symptoms:
  - "On 390px viewports, full-text action buttons in UDashboardNavbar #right overlapped the hamburger menu and clipped off the right edge"
  - "UDashboardToolbar clipped the third UTabs item and pushed Sort/Grid/List controls into horizontal scroll on 390px"
  - "Overusing font-mono and mixing 14px Roboto with 16px condensed Archivo inline (Artist — Title) caused font clutter and mid-line baseline/weight jumps"
  - "Condensed Archivo (wdth 75) at 14px and setting body to 14px made music titles and UI labels look optically smaller than Nuxt UI's 16px default scale"
  - "Chrome DevTools flagged form fields missing id or name attributes on USelect, USlider, UCheckbox, and GlobalSearchModal UInput"
root_cause: ui_bug
resolution_type: code_fix
severity: low
tags: [nuxt-ui, responsive, mobile, typography, accessibility, library, vietnamese]
---

# Prevent UDashboardNavbar/Toolbar mobile overflow, enforce Archivo + Roboto typography scale, and label Nuxt UI form controls

## Problem

While expanding and redesigning `ui/src/pages/LibraryPage.vue` (adding `Artists` tab, Artist Stage header, sort direction toggle, album bulk selection, and inline track playback), Chrome DevTools checks at `1440×900` and `390×844` exposed three recurring UI pitfalls:

1. **Mobile (`390px`) navbar and toolbar clipping:** `<UDashboardNavbar>` right-slot buttons with full labels (`Re-download missing`, `Upgrade all`, `Rescan`) overflowed horizontally once `/api/library` loaded, overlapping the mobile menu toggle. `<UDashboardToolbar>` defaults to a single non-wrapping row (`overflow-x-auto`), clipping tabs (`Artists`) and pushing right-slot controls off-screen. The mobile footer status legend also collided with the bottom-right floating Search button in `ui/src/App.vue`.
2. **Visual font clutter, condensed optical sizing, and inline font mixing:** Overusing `font-mono` (`JetBrains Mono`) created visual noise, while switching to `Archivo` + `Roboto` exposed two subtler typography traps:
   - Condensed `Archivo` (`wdth: 75`) at `14px` and overriding `body` to `14px` made the UI and song titles look optically smaller than Nuxt UI's `16px` (`1rem`) default scale.
   - Mixing `14px` regular `Roboto` and `16px` condensed `Archivo` on a single `Artist — Title` line (`ReviewPage.vue`, `ActivityPage.vue`, `HomePage.vue`, `OrganizePreviewPage.vue`) caused a visible baseline/weight jump mid-line, and middot chains (`History · Yesterday`) looked templated.
   - Applying condensed `Archivo` only to songs while leaving album and artist titles in `Roboto` broke visual consistency across Library/Search cards.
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

### 2. Strict 2-Font Scope (`Archivo` + `Roboto`, Zero Monospace) & Vietnamese Subset Requirement

- **2 fonts only (`ui/index.html`, `ui/src/assets/css/main.css`):**
  - `--font-sans` & `--font-mono`: `'Roboto', Arial, sans-serif` (keeps `body` at the default `16px` / `24px` line-height, with `tabular-nums` for aligned numbers/IDs/paths and zero monospace).
  - `--font-display`: `'Archivo', Arial, sans-serif` (`wdth: 62..100`, `wght: 600..700`) for `h1`/`h2` headings (`600`) and primary music titles.
- **Optical sizing for condensed music titles:**
  - `@utility font-track`: `Archivo`, `16px` (`1rem` / `1.375rem`), `600`, `font-variation-settings: 'wdth' 75` — applied uniformly to all primary music titles (songs, albums, and artists) across Library, Search, Slideover, and Queue/Review views.
  - `@utility font-track-display`: `Archivo`, `24px` (`1.5rem` / `2rem`), `700`, `font-variation-settings: 'wdth' 70` — used for the hero `<h1>` on `SongDetailPage.vue`.
- **Stack Title over Artist & drop middots:** Never mix `Roboto` and condensed `Archivo` on the same `Artist — Title` line; stack Title (`font-track`) over Artist (`text-sm text-muted`), and place source/time metadata (`History, Yesterday`) in a separate right-aligned group without `·` middots.
- **Vietnamese subset & tracking:** `Funnel Sans` on Google Fonts only ships `latin`/`latin-ext` (no `vietnamese` subset), causing mixed-font fallback to `system-ui` on Vietnamese diacritics (`ă`, `â`, `đ`, `ê`, `ô`, `ơ`, `ư`, `ế`, `ộ`, `ữ`). Both `Archivo` and `Roboto` include Google Fonts' `vietnamese` subset; keep normal `body` `letter-spacing` so stacked diacritics don't crowd.

### 3. Explicit `id` and `name` on Nuxt UI v4 Form Controls

- Pass explicit `id` and `name` props on `USelect` (`id="library-sort" name="sort"`), `USlider` (`id="library-cover-size" name="cover_size"`), `UCheckbox`, and `UInput` (`id="global-search-input" name="global_search"` in `ui/src/components/GlobalSearchModal.vue`).

## Prevention

- Always test pages with dynamic `<UDashboardNavbar>` action buttons in a real `390px` viewport *after* API data finishes loading (not only during initial skeleton render).
- Keep `body` at the `16px` Nuxt UI default (avoid global `14px` `body` overrides or `text-[11px]` micro-text), and size condensed `Archivo` (`wdth: 75`) music titles at `16px` (`font-track`) / `24px` (`font-track-display`) so they match `Roboto` optically.
- Never place `Roboto` and condensed `Archivo` side-by-side on one `Artist — Title` line; stack Title over Artist and use `tabular-nums` in `Roboto` for numeric/technical metadata.
- Verify Chrome DevTools Issues (`0` form-field warnings) whenever adding new `UInput`, `USelect`, `USlider`, or `UCheckbox` controls.
- Before changing `--font-sans`, verify the Google Fonts family includes the `vietnamese` subset and test Vietnamese diacritics (`ă â đ ê ô ơ ư ế ộ ữ`) in a real browser.

## Related Issues

- [docs/solutions/ui-bugs/nuxt-ui-sidebar-collapse-duplication-and-collapsed-header-overlap.md](nuxt-ui-sidebar-collapse-duplication-and-collapsed-header-overlap.md)
- [docs/solutions/ui-bugs/nuxt-ui-dashboard-panel-inner-scroll-virtualization.md](nuxt-ui-dashboard-panel-inner-scroll-virtualization.md)
