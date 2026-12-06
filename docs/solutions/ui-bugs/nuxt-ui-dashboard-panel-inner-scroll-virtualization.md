---
title: Library scroll virtualization must listen on Nuxt UI UDashboardPanel scroll ancestor, not window
date: 2026-12-05
category: ui-bugs
module: Library Virtualization
problem_type: ui_bug
component: frontend_ui
symptoms:
  - Scrolling down a large Library (>120 items) did not render additional items when listeners were attached to window
  - window.scrollTo() left the Library list stuck on the initial slice
root_cause: ui_bug
resolution_type: code_fix
severity: medium
tags: [nuxt-ui, udashboardpanel, virtualization, scroll, vue]
---

# Library scroll virtualization must listen on Nuxt UI `UDashboardPanel` scroll ancestor, not `window`

## Problem
Attaching scroll listeners and reading `window.scrollY` / `window.innerHeight` broke client-side windowing in `ui/src/pages/LibraryPage.vue` because Nuxt UI's `<UDashboardPanel>` renders an inner scrollable container (`overflow-y: auto` or `scroll`), leaving `window.scrollY` permanently at `0`.

## Solution
Walk `el.parentElement` with `findScrollParent()` (`ui/src/pages/LibraryPage.vue`) to locate the nearest ancestor with `overflowY === 'auto' || overflowY === 'scroll'` (falling back to `window`), attach the `scroll` listener to that `scrollTarget`, and compute `scrollTop`, `clientHeight`, and relative `rect.top - targetTop`:

```ts
// ui/src/pages/LibraryPage.vue
function findScrollParent(el: HTMLElement | null): HTMLElement | Window {
  let cur = el?.parentElement ?? null
  while (cur) {
    const oy = window.getComputedStyle(cur).overflowY
    if (oy === 'auto' || oy === 'scroll') return cur
    cur = cur.parentElement
  }
  return window
}
```

## Prevention
- Any scroll-driven UI or Playwright scroll test inside `<UDashboardPanel>` must target the overflow-y scroll ancestor rather than `window`.
