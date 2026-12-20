<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/banner_light@2x.png">
    <img src="docs/images/banner_dark@2x.png" width="240" alt="Kéo">
  </picture>
</p>

<p align="center">
  A self-hosted music library, discovery queue, and automated downloader built around YouTube Music and Deezer. Downloads audio with <code>yt-dlp</code>, embeds metadata, cover art, synced lyrics, and ReplayGain tags for Navidrome, Jellyfin, and Plex, and configures through the web UI or <code>keo.toml</code>.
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
  <a href="LICENSE"><img alt="License" src="https://img.shields.io/github/license/ngdtam/keo"></a>
</p>

# Features

Kéo tracks what you listen to on YouTube Music, browses releases via Deezer, downloads missing tracks with `yt-dlp`, and keeps your local music folder organized for external media servers.

- **YouTube Music & Deezer discovery** - Global `Ctrl+K` / `Cmd+K` search across your local library, Deezer (with 30s audio previews, album tracklists, and artist discographies), and YouTube Music (charts, moods, playlists, and song radio).
- **History review, watched playlists & followed artists** - Pulls YouTube Music listening history on a daily schedule into a Review queue, tracks watched playlists (with optional auto-queue) and followed artists, and remembers dismissed tracks.
- **Automated downloads with `yt-dlp`** - Single-threaded background worker with pause/resume/cancel, persistent retries, exponential backoff, YouTube Music official-audio matching, and on-disk audio verification.
- **Premium audio, synced lyrics & ReplayGain** - Enforces YouTube Music Premium `cookies.txt` (via `CookieGate`) for `opus`/`m4a` downloads, embeds tags and square cover art with `mutagen`, fetches `.lrc` lyrics from LRCLIB (saved as sidecar and embedded tags), and optionally writes EBU R128 ReplayGain tags with `ffmpeg`.
- **Library management & hygiene** - SQLite + FTS5 search, `Albums` / `Non-albums` / `Artists` views, `Bookmarked` / `Missing` / `Upgradable` tracking, Deezer album sync, duplicate finder, file organizer preview, in-browser playback, and a recoverable Trash bin (with `.ndignore`/`.ignore`/`.plexignore` markers).
- **System, backups & notifications** - Dedicated System section (`Status`, `Tasks`, `Backups`, `Events`, `Logs`) with live uptime, zip backups, rotating logs, update checks, Navidrome/Jellyfin/Plex refresh triggers, and Discord/ntfy/Gotify failure webhooks.
- **Multi-arch Docker images** - Prebuilt `linux/amd64` and `linux/arm64` images bundling `ffmpeg`, `libmediainfo`, and `deno` (for `yt-dlp` EJS).

## Discovery & Review Queue

Search simultaneously across your local library, Deezer, and YouTube Music from anywhere via `Ctrl+K` / `Cmd+K`. Browse country-specific charts, mood and genre playlists, artist discographies, and song radio. On a daily schedule (default `22:00`, configurable via `TZ` and `history_hour`), Kéo pulls your YouTube Music listening history, syncs watched playlists (either to review or straight to the queue), and checks followed artists for new releases while skipping permanently dismissed tracks.

## Downloads, Metadata, Lyrics & ReplayGain

A single-threaded worker processes jobs in order with persistent retries, exponential backoff on rate limits or expired cookies, and pause/resume/cancel controls over live Server-Sent Events (SSE). Before marking a job succeeded, Kéo verifies that an audio file exists on disk. When Premium `cookies.txt` are configured, `CookieGate` probes and caches Premium status before allowing `opus`/`m4a` (or `bitrate = "disable"`) downloads.

Every download writes artist, title, album, album artist, track/disc numbers, year, and genre tags plus square cover art via `mutagen`. When enabled, synced lyrics from LRCLIB are written both as `.lrc` sidecars and embedded audio tags (required by players like Navidrome), and optional ReplayGain/R128 loudness tags are measured non-destructively with `ffmpeg`.

## Library & Media Server Integration

Each album track is stored as its own file with embedded tags and cover art, so external players like Navidrome, Jellyfin, and Plex read complete albums directly from `/music`. Kéo indexes files in SQLite (WAL mode, schema v25) with FTS5 diacritic-insensitive search, displays codec/bitrate specs via `libmediainfo`, detects duplicates across folders/formats, previews and executes `output_template` renames alongside `.lrc` sidecars, and moves deleted files to `music/.recycle/` with scanner-ignore markers (`.ndignore`, `.ignore`, `.plexignore`).

## System, Backups & Webhooks

The System section covers actionable health checks, live server uptime, disk usage, scheduled task controls (`history_pull`, `library_scan`, `recycle_sweep`, `housekeeping`, `backup`, `search_reindex`, `replaygain_backfill`), downloadable zip backups of `keo.db` and `keo.toml`, paginated event logs, rotating log files (`data/logs/keo.log`), and update checks. Integrations support download-failure POST webhooks (Discord, ntfy, Gotify, or generic JSON) and download-success GET refresh calls to Navidrome/Subsonic, Jellyfin, or Plex.

# Getting Started

For full setup notes and password resets, see [docs/README.md](docs/README.md).

## Security Notice 🔒

Kéo hashes passwords with PBKDF2-HMAC-SHA512, issues revocable server-side `keo_session` cookies, supports 3-way API key auth (`?apikey=`, `X-Api-Key`, `Authorization: Bearer`), checks `Origin` headers against CSRF on cookie-authenticated mutations, and throttles login brute-force attempts. If you expose Kéo outside your home network:

1. **Always** place it behind a reverse proxy or VPN/tunnel with TLS (set `KEO_TRUSTED_PROXIES` so secure cookies work behind your proxy).
2. Keep `cookies.txt`, `browser.json`, and `.env` private and never commit them to git.

## With Docker

Using Docker Compose:

```yaml
services:
  keo:
    image: ghcr.io/ngdtam/keo:latest
    restart: unless-stopped
    user: "${PUID:-1000}:${PGID:-1000}"
    ports:
      - "${KEO_PORT:-8000}:8000"
    env_file:
      - path: .env
        required: false
    volumes:
      - ./music:/music
      - ./data:/data
      - ./keo.toml:/config/keo.toml
```

Create the local folders and config files first:

```bash
mkdir -p music data
cp .env.example .env          # optional: set PUID, PGID, KEO_PORT, and TZ
cp keo.example.toml keo.toml  # edit to taste
docker compose up -d
```

Or with `docker run`:

```bash
docker run --name keo \
  -p 8000:8000 \
  -v $(pwd)/music:/music \
  -v $(pwd)/data:/data \
  -v $(pwd)/keo.toml:/config/keo.toml \
  --restart unless-stopped \
  ghcr.io/ngdtam/keo:latest
```

Open `http://<server>:8000` in your browser. On a fresh install, `/setup` guides you through creating your account and connecting YouTube Music (with one-step `cookies.txt` upload, or fallback request-headers / `browser.json` import).

## From Source

Requirements: Python 3.11 to 3.15, [`uv`](https://docs.astral.sh/uv/), [`bun`](https://bun.sh/), `ffmpeg`, `libmediainfo`, and `deno` (for `yt-dlp[default]` EJS support). On macOS: `brew install ffmpeg media-info deno`.

```bash
git clone https://github.com/ngdtam/keo.git
cd keo

# Build the Vue frontend
cd ui && bun install && bun run build && cd ..

# Install backend dependencies and run
uv sync
uv run uvicorn --factory keo.main:build_app --host 0.0.0.0 --port 8000
```

# Configuration

Changes made in the Settings UI (`General`, `Connections`, `Security`) are written atomically to `keo.toml` and applied on the next download. If you edit `keo.toml` by hand, restart the container (`docker compose restart keo`).

- See [keo.example.toml](keo.example.toml) for config options.
- See [.env.example](.env.example) for environment variables (`PUID`, `PGID`, `KEO_PORT`, `TZ`, optional `KEO_TOKEN`, `KEO_USERNAME`, `KEO_API_KEY`, `KEO_RESET_PASSWORD`, `KEO_TRUSTED_PROXIES`).
- Forgot your password? Run `docker compose exec keo keo-reset-password` (see [docs/README.md](docs/README.md#resetting-your-password)).

# Development

Rebuild and run the local dev stack with Docker:

```bash
docker compose -f compose.yaml -f compose.dev.yaml up -d --build
```

Run backend tests, frontend checks, and Playwright E2E tests:

```bash
uv run pytest -q
cd ui && bun run typecheck && bun run build
npx playwright test
```

For live frontend work, run `bun run dev` inside `ui/`.

# Support & Suggestions

Found a bug or have an idea? Open an issue on [GitHub Issues](https://github.com/ngdtam/keo/issues).

## Troubleshooting

Check **System > Status** and **System > Logs** inside Kéo first to spot missing binaries, cookie expiration, or disk issues. Install and password-reset notes live in [docs/README.md](docs/README.md).

## Contributing

Contributions are welcome. Keep changes focused, include tests for new behavior, and make sure `uv run pytest -q` and `cd ui && bun run typecheck` pass before opening a pull request.

Licensed under the [MIT License](LICENSE).
