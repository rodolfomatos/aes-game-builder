# T029f — Sketchfab source (API + download .glb)

- **Status:** Done
- **Evidence:** `make check` verde; `aes-game assets discover --source sketchfab --tags chess --max 2` → modelos .glb; `aes-game assets download` baixa para `assets/models/`
- **Owner:** agent
- **Date:** 2026-12-08
- **Mode:** AES-standard
- **Depends on:** T029e

## Objective
Implementar fonte Sketchfab via API oficial. Busca modelos 3D, filtro por licença (CC0, CC-BY, CC-BY-SA), download `.glb`/`.gltf`, integração no manifest único.

## Phase 1 — Hostile Analysis
- **Risco:** API key obrigatória → configuração via `AES_GAME_SKETCHFAB_TOKEN`
- **Risco:** Rate limit (100 req/min para autenticado)
- **Risco:** Download de modelos grandes (>100MB) → timeout configurável
- **Risco:** Licenças variadas → filtro obrigatório (só CC0, CC-BY, CC-BY-SA para uso comercial)
- **Benefício:** Modelos 3D prontos para Godot (`.glb` nativo)

## Phase 2 — Plan
1. Novo módulo `scraping/sketchfab.py` com `SketchfabSource`
2. Cliente HTTP com token (env `AES_GAME_SKETCHFAB_TOKEN` ou config)
3. `search_assets(tags, max_results)` → API `/models` com filtros
4. `download_asset()` → URL direta do `.glb` (precisa endpoint `/download`)
5. Integração em `commands/assets.py` (source `sketchfab`)
6. Adicionar licenças CC-BY-SA ao parser (já existe)
7. Testes offline (mock) + `make check`

## Acceptance Criteria
- [ ] `aes-game assets discover --source sketchfab --tags chess --max 3` → 3 modelos .glb
- [ ] `aes-game assets download` baixa `.glb` para `assets/models/`
- [ ] Manifest inclui `source: "sketchfab.com"` e licença correcta
- [ ] `make check` verde
- [ ] Commit + push

## Falsifier
Se `assets discover --source sketchfab` sem `SKETCHFAB_TOKEN` não falhar graciosamente com aviso, a implementação falhou.
