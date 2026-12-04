# T020 — Elevar cobertura de testes para 80% (T003)

- **Status:** Backlog
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T003
- **Source finding:** F-07 (lenses: tests; severity: MAJOR)

## Objective

Elevar a cobertura de testes de 55% para 80%, adicionando testes para os comandos principais (init, build, assets, test, verify, graph) e aumentando a cobertura dos módulos existentes.

## Phase 0 — Reconnaissance

- `make test` reporta cobertura 55.42% (observado em 2026-12-04).
- `pyproject.toml` tem `cov-fail-under=10` (baixo; meta é 80% via T003).
- `tests/` cobre: main, smoke, brainstorm, brainstorm_command, graph_validate, asset_sources.
- Faltam testes para: init, build, assets, test, verify, pipeline, scraping, personas.

## Phase 1 — Hostile Analysis

- **Risco:** testes frágeis que quebram com mudanças de interface. Mitigação: testar comportamento, não implementação.
- **Risco:** cobertura artificial (testes que só verificam existência de comando). Mitigação: testar fluxos reais com tmp_path e mocks.
- **Custo de estar errado:** baixa — cobertura baixa é reversível com mais testes.

## Phase 2 — Plan

1. Adicionar testes para `init` (estrutura criada, path traversal rejeitado — T014).
2. Adicionar testes para `build` (renderização em tmp_path — T015).
3. Adicionar testes para `assets` (discover/download/verify com mock — T016).
4. Adicionar testes para `test` (test/ui e test/ux com mock — T017).
5. Adicionar testes para `verify` (pipeline fases com mock — T018).
6. Adicionar testes para `graph.generate` (T019).
7. Elevar `cov-fail-under` gradualmente em pyproject.toml.
8. Rodar `make check` e `make test`.

## Acceptance Criteria

- [ ] Cobertura >= 80% (`make test` reporta Total coverage >= 80%).
- [ ] Todos os comandos principais têm pelo menos um teste de comportamento.
- [ ] `make lint`, `make format-check`, `make type-check`, `make test`, `make check` verdes.
- [ ] Commit e push para `origin/master`.

## Falsifier

`make test` reporta cobertura de testes >= 80%.
