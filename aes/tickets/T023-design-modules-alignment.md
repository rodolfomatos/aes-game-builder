# T023 — Alinhar DESIGN.md com módulos reais existentes ou implementar módulos em falta

- **Status:** Backlog
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T011
- **Source finding:** F-10 (lenses: architecture, documentation; severity: MINOR)

## Objective

Alinhar `docs/DESIGN.md` com os módulos que realmente existem em `src/aes_game/` (ou implementar os módulos referenciados que estão em falta), para que a documentação não crie expectativa falsa de funcionalidade.

## Phase 0 — Reconnaissance

- `docs/DESIGN.md` (versão pré-T011) referenciava módulos inexistentes: `aes/shadow.py`, `aes/hostile.py`, `aes/kanban.py`, `testing/godot_headless.py`, `testing/ux_checks.py`, `personas/perspectives/`, `graph/mermaid.py`.
- Após T011, o DESIGN.md foi revisado para marcar esses módulos como `[planeado]`, mas alguns ainda podem não estar claramente separados do estado real.
- Módulos reais existentes: `commands/`, `personas/registry.py`, `personas/synthesizer.py`, `graph/validators.py`, `graph/types.py`, `scraping/itch.py`, `scraping/catalog.py`, `scraping/license.py`, `testing/playwright_runner.py`, `aes/pipeline.py`, `asset_sources.py`.

## Phase 1 — Hostile Analysis

- **Risco:** desenvolvedores ou agentes futuros baseiam trabalho em módulos que não existem, perdendo tempo. Mitigação: DESIGN.md deve claramente separar "existe" de "planeado".
- **Custo de estar errado:** baixa — confusão de documentação, reversível.

## Phase 2 — Plan

1. Revisar `docs/DESIGN.md` e marcar cada módulo como `existe` ou `planeado`.
2. Remover referências a módulos inexistentes como se fossem existentes.
3. Adicionar seção "Estado real vs. planeado" se ainda não houver.
4. Rodar `make lint`, `make format-check` (docs não são checados por ruff, mas verificar consistência).
5. Commit e push.

## Acceptance Criteria

- [ ] `docs/DESIGN.md` não menciona módulos inexistentes como se existissem.
- [ ] Cada módulo é marcado claramente como `existe` ou `planeado`.
- [ ] Commit e push para `origin/master`.

## Falsifier

Todos os módulos referenciados em DESIGN.md existem em src/aes_game/ ou o documento os marca explicitamente como planeados (não existentes).
