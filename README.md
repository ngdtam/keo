<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/banner_light@2x.png">
    <img src="docs/images/banner_dark@2x.png" width="240" alt="Kéo">
  </picture>
</p>

<p align="center">
  A self-hosted music library manager and automated downloader for YouTube Music and Deezer.<br>
  <sub><b>Kéo</b> /kɛw˧˥/ - Vietnamese for <i>"to pull"</i> and <i>"scissors"</i>.</sub>
</p>

<p align="center">
  <img src="docs/images/preview.png" alt="Kéo library view" />
</p>

<p align="center">
  <a href="https://github.com/ngdtam/keo/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/ngdtam/keo/ci.yml?label=CI"></a>
  &nbsp;
  <a href="https://github.com/ngdtam/keo/actions/workflows/publish.yml"><img alt="Docker" src="https://img.shields.io/github/actions/workflow/status/ngdtam/keo/publish.yml?label=Docker"></a>
  &nbsp;
  <a href="https://github.com/ngdtam/keo/releases/latest"><img alt="Latest Release" src="https://img.shields.io/github/v/release/ngdtam/keo"></a>
  &nbsp;
  <a href="https://keo-1.gitbook.io/keo-docs/"><img alt="Docs" src="https://img.shields.io/badge/Docs-GitBook-orange"></a>
  &nbsp;
  <a href="LICENSE"><img alt="License" src="https://img.shields.io/github/license/ngdtam/keo"></a>
</p>

## Features

- Search your local library, Deezer (no account required), and YouTube Music from one `Ctrl+K` / `Cmd+K` modal.
- Pull listening history daily into a review queue, watch playlists, and follow artists for new releases.
- Download tracks with `yt-dlp` using a background queue with retries, rate-limit backoff, and pause/resume/cancel controls.
- Tag files with metadata, cover art, LRCLIB synced lyrics (`.lrc` sidecar and embedded), and optional ReplayGain tags.
- Keep `/music` organized for Navidrome, Jellyfin, and Plex with duplicate detection, rename previews, and a recoverable Trash bin.

## Getting started

Kéo is containerized on GitHub Container Registry (`ghcr.io/ngdtam/keo:latest`) for `linux/amd64` and `linux/arm64`.

- [Installation](https://keo-1.gitbook.io/keo-docs/getting-started/installation) covers Docker Compose, Docker Run, source setup, and first-run onboarding.
- [YouTube Music & Cookies](https://keo-1.gitbook.io/keo-docs/getting-started/youtube-music) explains free vs. Premium accounts and uploading `cookies.txt`.
- [Configuration](https://keo-1.gitbook.io/keo-docs/getting-started/configuration) lists environment variables and `keo.toml` options.
- [Troubleshooting & FAQs](https://keo-1.gitbook.io/keo-docs/help/troubleshooting) helps fix common setup, cookie, and reverse-proxy issues.

## Support

Report bugs or request features on [GitHub Issues](https://github.com/ngdtam/keo/issues). Licensed under the [MIT License](LICENSE).
