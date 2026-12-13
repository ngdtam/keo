---
title: "Detaching HTMLAudioElement handlers before teardown and avoiding retrying Playwright assertions for transient toasts"
date: 2026-12-12
category: ui-bugs
module: "Audio Preview & E2E"
problem_type: ui_bug
component: frontend
symptoms:
  - "Pausing or replaying an On disk track in the Library album slideover triggered a 'Failed to play <title>' error toast"
  - "Initial Playwright regression test using await expect(locator).toHaveCount(0) falsely passed before the fix"
root_cause: ui_bug
resolution_type: code_fix
severity: medium
tags:
  - html-audio
  - vue
  - playwright
  - toast
  - testing
related_components:
  - library-ui
  - e2e
---

# Detaching HTMLAudioElement handlers before teardown and avoiding retrying Playwright assertions for transient toasts

## Problem

1. Clicking **Play** → **Pause** (or **Play** again) on an `On disk` track in `LibraryPage.vue`'s album slideover displayed a `"Failed to play <title>"` error toast.
2. When writing a Playwright E2E regression test in `e2e/library.spec.ts`, asserting `await expect(page.getByText(/Failed to play/)).toHaveCount(0)` passed even *before* the fix.

## Root Cause

1. **Audio teardown triggers `onerror`:** `stopSlideoverAudio()` in `ui/src/pages/LibraryPage.vue` (and `stopPreview()` in `ui/src/components/SongList.vue`) called `previewAudio.pause()` and set `previewAudio.src = ''` without detaching `onerror` / `onended` first. In Chromium, assigning `''` to `HTMLAudioElement.src` resolves to the current page URL (HTML, not audio) and asynchronously fires an `error` event (`code: 4`, `MEDIA_ELEMENT_ERROR: Empty src attribute`), which invoked the still-attached `audio.onerror` handler and fired the toast.
2. **Retrying assertion outwaits the toast:** Playwright's `await expect(locator).toHaveCount(0)` retries for 5 seconds by default — matching Nuxt UI's ~5s toast auto-dismiss duration — so it simply waited for the error toast to vanish and then passed.

## Solution

- Detach `onended = null` and `onerror = null` before `pause()`, `removeAttribute('src')`, and `load()`, and guard `onended`, `onerror`, and `.play().catch(...)` with `previewAudio === audio` (`ui/src/pages/LibraryPage.vue`, `ui/src/components/SongList.vue`).
- In `e2e/library.spec.ts`, wait briefly after clicking Pause/Play and use a non-retrying count check: `expect(await page.getByText(/Failed to play/).count()).toBe(0)`.

## Prevention / Guardrail

- Never assign `audio.src = ''` on an `HTMLAudioElement` that still has `onerror` attached; always clear `onended`/`onerror` and use `removeAttribute('src')` + `load()`.
- When asserting in Playwright that a transient/auto-dismissing toast did **not** appear, use `expect(await locator.count()).toBe(0)` after a short wait rather than `await expect(locator).toHaveCount(0)`.
