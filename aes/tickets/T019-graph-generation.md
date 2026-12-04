# T019 — Implementar geração de Mermaid graphs a partir do brainstorming

- **Status:** Backlog
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T012, T013
- **Source finding:** F-06 (lenses: correctness, missing-capability; severity: MAJOR)

## Objective

Implementar `aes-game graph generate` para sintetizar 6 grafos Mermaid (mechanic, progression, asset, narrative, economy, ux) a partir do output do brainstorming e gravar em `graphs/*.mmd`.

## Phase 0 — Reconnaissance

- `src/aes_game/commands/graph.py` tem `generate` como placeholder (`⚠ Graph generation not yet implemented`).
- `graph validate --all` já funciona (T002).
- `src/aes_game/graph/types.py` e `graph/validators.py` existem e são tipados (T004).
- `synthesizer.py` já produz `merged_graphs` (placeholders de fragmentos).

## Phase 1 — Hostile Analysis

- **Risco:** graphs gerados sem validação podem ser inválidos. Mitigação: rodar `graph validate` após gerar.
- **Risco:** fragmentos de brainstorming são placeholders (sem LLM real). Mitigação: graphs gerados a partir de placeholders são placeholders; documentar claramente.
- **Custo de estar errado:** baixa — graphs inválidos são detectados pelo validate.

## Phase 2 — Plan

1. Implementar `graph generate` para ler output do brainstorming (docs/VISION.md, PERSONAS.md, fragmentos).
2. Sintetizar 6 grafos Mermaid válidos.
3. Gravar em `graphs/*.mmd`.
4. Rodar `graph validate --all` após gerar.
5. Adicionar teste que gera graphs e valida.
6. Rodar `make check` e `make test`.

## Acceptance Criteria

- [ ] `aes-game graph generate` produz graphs/*.mmd válidos.
- [ ] `graph validate --all` passa após o generate.
- [ ] Teste unitário cobre geração + validação.
- [ ] `make lint`, `make format-check`, `make type-check`, `make test`, `make check` verdes.
- [ ] Commit e push para `origin/master`.

## Falsifier

`aes-game graph generate` produz arquivos graphs/*.mmd que passam em `graph validate --all`.
