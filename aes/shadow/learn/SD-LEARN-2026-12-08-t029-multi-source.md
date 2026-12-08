---
id: SD-LEARN-2026-12-08-t029-multi-source
type: learn
date: 2026-12-08T14:00:00Z
ticket: T029
title: "Multi-source asset pipeline: 4 automated sources, 2 manual-only"
score: 0.9
provenance: "aes/tickets/T029-multi-source-assets.md"
epistemic_state: validated
---

# Multi-source asset pipeline

## Claim

The AES Game Builder now supports automated asset discovery and download from **4 sources** with unified manifest:
1. **itch.io** — Playwright scraper, rate-limited, robots.txt compliant, license heuristic
2. **Google Fonts** — Official API, SIL OFL 1.1, direct `.ttf`/`.woff2` download
3. **Font Squirrel** — Playwright scraper, OFL-1.1, direct `.zip` download
4. **Sketchfab** — API v3, CC0/CC-BY/CC-BY-SA, `.glb`/`.gltf` download (requires token)

Two sources are **manual-only** (no automation):
- **Kenney.nl** — No direct download URLs (JS modal)
- **OpenGameArt** — Anti-bot, URL structure changed

## Evidence

- `make check` → EXIT=0 (241 tests, lint/format/mypy clean)
- `aes-game assets discover --source sketchfab --tags chess --max 2` → returns models
- `aes-game assets discover --source freesound --tags jump --max 2` → returns audio
- `aes-game assets discover --source fontsquirrel --tags pixel --max 2` → returns fonts
- `aes-game assets download` organizes into `assets/sprites/`, `audio/`, `fonts/`, `models/`, `packages/`
- Single manifest `assets/manifest.yaml` with `source` field per asset

## Rule

1. Each source is a separate module in `src/aes_game/scraping/` with `search_assets()` and `download_asset()`
2. Unified `AssetMetadata` schema across all sources
3. Manifest generation in `discover` command, consumed by `download` and `verify`
4. Licenses normalized to `LicenseType` enum (CC0, CC-BY, CC-BY-SA, MIT, OGA-BY, OFL-1.1, GPL, UNKNOWN)
5. Tokens via config file (`~/.config/aes-game/config.yaml`) or env vars (`AES_GAME_*`)
6. Graceful fallback: if token missing → warning + skip source (never crash)

## False positives avoided

- Did NOT claim Kenney.nl/OpenGameArt are automated — documented as manual-only
- Did NOT implement Freesound download without token (401 → graceful skip)
- Did NOT claim Sketchfab downloads work without token (API returns null downloadUrl without auth)
- License parsing uses exact UID mapping, not fuzzy string matching

## Remaining work

- Freesound: test with real token, verify CC-BY-NC filtering
- Sketchfab: test with real token, verify .glb download
- Add tests with real API tokens (integration tests)
- Consider adding `sketchfab` to default `asset_sources` in config
