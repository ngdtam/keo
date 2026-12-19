# Kéo — Vector Brand Assets (Concept 03: The Split-Blade Groove)

Pure XML/SVG vector geometry (sub-pixel Bézier trace: 98.48% mark IoU, 99.63% wordmark IoU vs the Concept 03 brand sheet) and drop-in frontend components (`viewBox="0 0 512 512"`). Wordmark glyphs (`Kéo`) are outlined Bézier paths with zero font dependency.

## Folder Structure

```text
keo-brand-vectors/
├── preview.html                        # Open locally in browser to inspect all SVGs live
├── svg/
│   ├── mark/
│   │   ├── keo-mark-amber.svg          # Primary Burnt Clay dark highlight (#f97316), editable arc strokes
│   │   ├── keo-mark-amber-deep.svg     # Light-mode Burnt Clay (#c2410c)
│   │   ├── keo-mark-current.svg        # Inherits CSS currentColor (Tailwind / Nuxt UI)
│   │   ├── keo-mark-mono-white.svg     # Monochrome #ffffff
│   │   ├── keo-mark-mono-black.svg     # Monochrome #0f172a
│   │   ├── keo-mark-outlined.svg       # All strokes expanded to filled even-odd paths
│   │   └── keo-app-icon.svg            # 512x512 rounded tile (#0f172a + #f97316)
│   ├── lockup/
│   │   ├── keo-lockup-dark.svg         # Horizontal mark + white Kéo (Burnt Clay acute)
│   │   ├── keo-lockup-light.svg        # Horizontal Burnt Clay mark + slate-900 Kéo
│   │   ├── keo-lockup-mono-white.svg   # Horizontal monochrome white
│   │   ├── keo-lockup-mono-dark.svg    # Horizontal monochrome slate-900
│   │   ├── keo-lockup-banner-dark.svg  # Framed dark hero banner (GitHub README)
│   │   └── keo-lockup-banner-light.svg # Framed light hero banner (GitHub README)
│   ├── wordmark/
│   │   ├── keo-wordmark-dark.svg       # Outlined Kéo (white + Burnt Clay acute)
│   │   └── keo-wordmark-light.svg      # Outlined Kéo (slate-900 + Burnt Clay acute)
│   └── favicon/
│       ├── favicon.svg                 # Adaptive light/dark tile favicon (optical 16px stroke)
│       ├── favicon-transparent.svg     # Adaptive bare favicon (no tile)
│       └── safari-pinned-tab.svg       # Monochrome black mask-icon for Safari
├── xml/
│   ├── ic_keo_logo.xml                 # Android VectorDrawable (24dp, evenOdd)
│   ├── keo-symbols.svg                 # SVG <symbol> sprite sheet
│   └── keo-logo.xaml                   # WPF / WinUI / Avalonia XAML Canvas vector
├── code/
│   ├── KeoLogo.vue                     # Vue 3 + TS component (Nuxt UI v4 ready)
│   ├── KeoLogo.tsx                     # React / TSX component
│   ├── tokens.css                      # Brand CSS custom properties
│   ├── keo-data-uri.css                # Inline SVG Data URI + CSS mask helper
│   └── index-head-snippet.html         # <link> tags for ui/index.html
└── raster/
    ├── favicon.ico                     # Multi-size 16/32/48 ICO rendered from SVG
    ├── favicon-32x32.png
    ├── apple-touch-icon.png            # 180x180 opaque #0f172a tile
    ├── icon-192.png                    # 192x192 PWA icon (rounded transparent corners)
    └── icon-512.png                    # 512x512 PWA icon (rounded transparent corners)
```

## Quick Integration into Kéo

1. Copy favicons & PWA icons into `ui/public/`:
   - `svg/favicon/favicon.svg`, `svg/favicon/safari-pinned-tab.svg`
   - `raster/favicon.ico`, `favicon-32x32.png`, `apple-touch-icon.png`, `icon-192.png`, `icon-512.png`
2. Add the tags from `code/index-head-snippet.html` to `<head>` in `ui/index.html`.
3. Drop `code/KeoLogo.vue` into `ui/src/components/KeoLogo.vue`:

```vue
<KeoLogo variant="mark" :size="24" class="text-primary" />
<KeoLogo variant="lockup" :size="48" class="text-slate-900 dark:text-white" />
<KeoLogo variant="tile" :size="40" />
```
