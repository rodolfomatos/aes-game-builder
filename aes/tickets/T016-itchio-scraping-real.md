# T016 — Implementar scraping real da itch.io + catálogo + verificação de licença

- **Status:** Backlog
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T006, T012
- **Source finding:** F-03 (lenses: correctness, missing-capability; severity: BLOCKER)

## Objective

Implementar `aes-game assets discover/download/verify` para buscar ativos reais na itch.io, filtrar por licença (CC0/CC-BY/MIT/OGA-BY), baixar para `assets/sprites/`, `audio/`, `fonts/`, registrar no catálogo SQLite e gerar `assets/manifest.yaml`.

## Phase 0 — Reconnaissance

- `src/aes_game/commands/assets.py` é placeholder (`⚠ Asset discovery not yet implemented`).
- `src/aes_game/scraping/itch.py` é esqueleto (não conectado à itch.io real).
- `src/aes_game/scraping/catalog.py` e `scraping/license.py` existem e são tipados (T004).
- CLAUDE.md proíbe scraping sem respeitar robots.txt e rate limit (mínimo 2s entre requisições).

## Phase 1 — Hostile Analysis

- **Risco legal:** baixar ativos com licença não-permissiva. Mitigação: filtrar estritamente por CC0/CC-BY/MIT/OGA-BY e registrar no manifest.
- **Risco de rede:** scraping sem rate limit pode ser bloqueado pela itch.io. Mitigação: MIN_DELAY=2.0, robots.txt compliance.
- **Custo de estar errado:** alta — violação de licença ou banimento de IP.

## Phase 2 — Plan

1. Conectar `itch.py` à itch.io real com Playwright (robots.txt, rate limit 2s).
2. Implementar `assets discover` para buscar e filtrar ativos.
3. Implementar `assets download` para baixar e organizar por tipo.
4. Implementar `assets verify` para checar licenças no manifest.
5. Testes com mock de Playwright (sem rede real no CI).
6. Rodar `make check` e `make test`.

## Acceptance Criteria

- [ ] `aes-game assets discover --tags platformer` retorna ativos reais (mock no teste).
- [ ] `aes-game assets verify` rejeita ativos com licença não-permissiva.
- [ ] Testes usam mock de Playwright (sem requisições reais à itch.io).
- [ ] `make lint`, `make format-check`, `make type-check`, `make test`, `make check` verdes.
- [ ] Commit e push para `origin/master`.

## Falsifier

`aes-game assets discover` busca e filtra ativos reais da itch.io; `aes-game assets verify` rejeita licenças não-permissivas.
