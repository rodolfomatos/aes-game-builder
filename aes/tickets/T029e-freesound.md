# T029e — Freesound source (API OAuth)

- **Status:** In Progress
- **Owner:** agent
- **Date:** 2026-12-07
- **Mode:** AES-standard
- **Depends on:** T029d

## Objective
Implementar fonte Freesound via API oficial (OAuth2 + token). Busca por tags, filtro por licença (CC0, CC-BY, CC-BY-NC), download direto `.wav`/`.ogg`/`.mp3`, integração no manifest único.

## Phase 1 — Hostile Analysis
- **Risco:** OAuth token expira → renovação automática necessária
- **Risco:** Rate limit estrito (100 req/15min para não-autenticado, mais para autenticado)
- **Risco:** Licença CC-BY-NC não permitida em projetos comerciais → filtro obrigatório
- **Benefício:** API oficial, JSON limpo, downloads diretos HTTPS

## Phase 2 — Plan
1. Novo módulo `scraping/freesound.py` com `FreesoundSource`
2. Cliente HTTP com token (env `FREESOUND_TOKEN`)
3. `search_assets(tags, max_results)` → API `/search/text/`
4. `download_asset()` → URL direta do preview/mp3/ogg/wav
4. Integração em `commands/assets.py` (source `freesound`)
5. Adicionar `CC-BY-NC` ao license parser (mas marcar como não-comercial)
6. Testes offline (mock) + `make check`

## Acceptance Criteria
- [ ] `aes-game assets discover --source freesound --tags jump --max 3` → 3 assets CC0/CC-BY
- [ ] `aes-game assets download` baixa `.ogg`/`.wav` para `assets/audio/`
- [ ] Manifest inclui `source: "freesound.org"` e licença correcta
- [ ] `make check` verde
- [ ] Commit + push

## Falsifier
Se `assets discover --source freesound` sem `FREESOUND_TOKEN` não falhar graciosamente com aviso, a implementação falhou.
