# T029 — Implementar scrapers para todas as fontes de assets recomendadas

- **Status:** In Progress
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-07
- **Mode:** AES-standard
- **Depends on:** T028 (itch.io real)

## Objective
Implementar scrapers/downloaders para as 6 fontes recomendadas além da itch.io:
1. Kenney.nl (CC0, HTML estático, .zip directos)
2. OpenGameArt (CC0/CC-BY/OGA-BY, HTML + possível API)
3. Google Fonts (SIL OFL 1.1, API oficial)
4. Font Squirrel (variável, HTML)
5. Freesound (CC0/CC-BY/CC-BY-NC, API OAuth)
6. Sketchfab (variável, API + download .glb)

Cada fonte: busca por tags, filtro de licença, download organizado em `assets/sprites|audio|fonts|models/`, manifest único.

## Phase 1 — Hostile Analysis (por fonte)
- **Kenney:** baixo risco — HTML estático, CC0 tudo, estrutura previsível
- **OpenGameArt:** médio — HTML inconsistente, licença por página, rate limit
- **Google Fonts:** baixo — API oficial, bem documentada, SIL OFL
- **Font Squirrel:** médio — HTML, licença variável por fonte
- **Freesound:** alto — OAuth obrigatório, rate limit estrito, API paginada
- **Sketchfab:** alto — API key, download .glb requer conta, rate limit, modelos 3D

## Phase 2 — Plan (sequencial, um ticket por fonte)
1. **T029a** — Kenney.nl (manual only — no direct download URLs) ❌
2. **T029b** — Google Fonts (API) ✅
3. **T029c** — OpenGameArt (manual only — anti-bot, changed URLs) ❌
4. **T029d** — Font Squirrel (Playwright scraper) ✅
5. **T029e** — Freesound (OAuth, API) ✅
6. **T029f** — Sketchfab (API + download .glb) ✅

Cada sub-ticket: ticket próprio → Plan → Build → Verify → Review → Learn → commit + push.

Arquitetura comum:
- `src/aes_game/scraping/sources/` — um módulo por fonte
- Interface comum: `search()`, `download()`, `normalize_license()`
- Factory em `assets.py` para selecionar fonte(s)
- Manifest único `assets/manifest.yaml` agrega todas as fontes

## Acceptance Criteria (global)
- [ ] `aes-game assets discover --source kenney --tags platformer` → assets Kenney (MANUAL ONLY)
- [x] `aes-game assets discover --source google-fonts --tags sans-serif` → fontes Google
- [ ] `aes-game assets discover --source opengameart --tags rpg` → assets OGA (MANUAL ONLY)
- [x] `aes-game assets discover --source fontsquirrel --tags pixel` → fontes Font Squirrel
- [x] `aes-game assets discover --source freesound --tags jump` → áudio Freesound (requer API key)
- [x] `aes-game assets discover --source sketchfab --tags chess` → modelos Sketchfab (requer API key)
- [x] `aes-game assets download` baixa de todas as fontes para subdirs corretos
- [x] Manifest único com `source` field por asset
- [x] `make check` verde em cada passo

## Falsifier
Se `assets discover --source kenney` não fizer request HTTP real a `kenney.nl/assets` e não retornar assets CC0 com URLs de download directas `.zip`, a implementação falhou.