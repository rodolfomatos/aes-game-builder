# T012 — Catálogo estático de projetos externos + busca no GitHub + recomendação no brainstorming

- **Status:** In Progress
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T001, T002, T004, T011

## Objective

Criar um catálogo estático de projetos externos (bibliotecas Godot, ferramentas de ativos, motores físicos, etc.) que possam complementar jogos gerados pelo AES Game Builder. Durante o `aes-game brainstorm`, o AES deve:

1. Consultar o catálogo estático para identificar projetos úteis às necessidades do jogo.
2. Se não houver correspondência, buscar no GitHub (via browse/playwright) projetos que possam ser úteis, avaliar e propor (nunca instalar sem confirmação humana).
3. Documentar as recomendações nos docs gerados (VISION/REQUIREMENTS) com licença, versão Godot e motivo.

## Phase 0 — Reconnaissance

- 12 projetos linkados pelo usuário: JoltPhysics, Terrain3D, material-maker, Effekseer, godot_voxel, recastnavigation, ozz-animation, godot-forge, state-machine-lite-godot, meshoptimizer, FastNoise2, effekseer.github.io.
- Nenhum catálogo existe no repositório ainda.
- `aes-game brainstorm` já funciona com output placeholder; o sintetizador pode ser estendido para consultar o catálogo.
- `scraping/itch.py` existe como esqueleto (não conectado); pode servir de referência para estrutura de scraping.
- `.opencode/config.json` já tem MCP playwright; `browse` está disponível via OpenCode.

## Phase 1 — Hostile Analysis

- **Risco legal:** incluir projetos com licença incompatível (ex. GPL) num jogo comercial. Mitigação: cada entrada do catálogo deve ter `license` explícita; busca no GitHub deve exigir confirmação humana antes de qualquer inclusão.
- **Risco de qualidade:** repositórios abandonados ou incompatíveis com Godot 4.3. Mitigação: campo `godot_versions` e `status` (ex. `candidate`, `verified`).
- **Risco de segurança:** baixar código de terceiros. Mitigação: nunca instalar automaticamente; apenas propor.
- **Risco de rate limit:** busca no GitHub sem token é limitada. Mitigação: respeitar rate limits; usar `browse` com moderação.
- **Assumption:** catálogo estático é suficiente para v1; busca autônoma é opcional e sempre com confirmação humana.

## Phase 2 — Plan

1. Criar `src/aes_game/asset_sources.yaml` com os 12 projetos linkados (id, name, type, repo, license, godot_versions, produces, install_hint, status).
2. Criar módulo `src/aes_game/asset_sources.py` para carregar e consultar o catálogo (busca por keyword/type/produces).
3. Estender `synthesizer.py` ou `brainstorm.py` para consultar o catálogo durante a síntese e anexar recomendações aos docs gerados.
4. Implementar busca no GitHub via `browse` quando não houver correspondência no catálogo (apenas proposta, sem instalação).
5. Adicionar testes para o catálogo (carregamento, busca por keyword, filtro por licença).
6. `make check` verde; commit e push.

## Acceptance Criteria

- [ ] `src/aes_game/asset_sources.yaml` existe com os 12 projetos.
- [ ] `src/aes_game/asset_sources.py` carrega o catálogo e permite busca por keyword/type/license.
- [ ] `aes-game brainstorm` anexa recomendações de projetos externos aos docs gerados.
- [ ] Busca no GitHub propõe (não instala) quando não há correspondência no catálogo.
- [ ] Testes para o catálogo passam.
- [ ] `make lint`, `make format-check`, `make type-check`, `make test`, `make check` verdes.
- [ ] Commit e push para `origin/master`.
