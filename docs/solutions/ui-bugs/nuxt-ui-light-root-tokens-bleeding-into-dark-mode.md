---
title: "Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode"
date: 2026-12-12
category: ui-bugs
module: "Theme & Design Tokens"
problem_type: ui_bug
component: frontend_ui
symptoms:
  - "Adding --ui-bg-elevated, --ui-bg-accented, --ui-border, and --ui-border-muted to :root, .light in ui/src/assets/css/main.css turned dark-mode elevated panels, inputs, and borders cream/white"
root_cause: css_cascade
resolution_type: code_fix
severity: medium
tags: [nuxt-ui, tailwind-v4, css-layers, dark-mode, theming]
---

# Scope unlayered light-mode --ui-* overrides to :root:not(.dark) so they do not bleed into Nuxt UI dark mode

## Problem

When refining Kéo's light mode in `ui/src/assets/css/main.css` with warm-paper surface and border tokens (`--ui-bg: #f3f1ec`, `--ui-bg-elevated: #faf9f6`, `--ui-bg-accented: #e2dfd7`, `--ui-border: #dfdcd4`, `--ui-border-muted: #e7e4dc`), switching the app to Dark mode produced cream/white elevated panels, select inputs, and borders on top of the dark stone background.

## Root Cause

In Tailwind CSS v4 + `@nuxt/ui`, Nuxt UI defines its `.dark` `--ui-*` tokens inside `@layer base`. Unlayered rules declared after `@import "@nuxt/ui";` (such as `:root, .light { ... }` in `ui/src/assets/css/main.css`) always beat `@layer` rules in the CSS cascade regardless of specificity. Because `:root` still matches `<html class="dark">`, any light-mode token in `:root, .light` that was not explicitly re-declared inside the unlayered `.dark` block bled straight into dark mode.

## Solution

Scope the light-mode surface and border overrides to `:root:not(.dark), .light` in `ui/src/assets/css/main.css`:

```css
:root:not(.dark), .light {
  --ui-bg: #f3f1ec;
  --ui-bg-muted: #eae7e0;
  --ui-bg-elevated: #faf9f6;
  --ui-bg-accented: #e2dfd7;
  --ui-border: #dfdcd4;
  --ui-border-muted: #e7e4dc;
  --ui-text-inverted: #faf9f6;
}
```

This keeps `:root` active for initial/light renders while ensuring Nuxt UI's `.dark` tokens take over cleanly whenever `.dark` is applied.

## Prevention

- Always scope light-only overrides in `ui/src/assets/css/main.css` to `:root:not(.dark), .light` (or place them inside `@layer base`).
- Verify **both** Light and Dark modes in Chrome DevTools whenever editing `--ui-*` CSS variables.
