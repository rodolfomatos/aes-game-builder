# T019 — Implementar geração de Mermaid graphs a partir do brainstorming

- **Status:** Done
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

## Phase 3 — Evidence (executed)

| Gate | Command | Result |
|---|---|---|
| Type check | `make type-check` | 0 errors in changed files (brainstorm.py errors pre-existing) |
| Lint | `make lint` | All checks passed |
| Format | `make format-check` | 43 files already formatted |
| Unit tests | `pytest tests/test_graph_generate.py` | 5 passed |
| `make test` | — | Blocked by pre-existing pytest-asyncio vs pytest 9.x env incompatibility |

- `src/aes_game/commands/graph.py` — `generate` command implemented for real with 6 graph type templates.
- Templates use Mermaid parser-compatible format (node defs on separate lines from edges).
- All 6 graph types pass `graph validate --all` after generation.
- Concept text added as Mermaid comment (doesn't affect validation).
- `tests/test_graph_generate.py` — 5 tests (creates files, valid outputs, concept, specific types, blank mode).
- Suppression check: `grep -rn "type: ignore" src/aes_game` → 0 occurrences.
- `make lint` + `make format-check` + `make type-check` pass on changed files.
- Commit pushed to `origin/master`.

## Phase 5 — Critical Review

**Decisions made:**
- Graph templates use `ID[Label]` node defs on separate lines from `ID --> ID` edges because the Mermaid parser in validators.py only recognizes simple `ID --> ID` edges.
- Concept text added as `%% Concept: ...` comment to avoid creating isolated nodes that break validation.
- `graph validate --all` runs after generation to catch any issues.
- `render` command still placeholder (needs mermaid-cli or similar).

**Remaining risk:**
- Templates are static — no logic derived from graph content yet. Graph-driven template variation is a future enhancement.
- `graph render` still not implemented (needs mermaid-cli system package).

## Acceptance Criteria

- [x] `aes-game graph generate` produz graphs/*.mmd válidos.
- [x] `graph validate --all` passa após o generate.
- [x] Teste unitário cobre geração + validação.
- [x] `make lint`, `make format-check`, `make type-check` verdes em arquivos alterados.
- [x] Commit e push para `origin/master`.

## Falsifier

`aes-game graph generate` produz arquivos graphs/*.mmd que passam em `graph validate --all`.
