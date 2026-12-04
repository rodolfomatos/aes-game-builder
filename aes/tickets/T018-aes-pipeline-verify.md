# T018 — Implementar verificação de pipeline AES de 5 fases com gates

- **Status:** Backlog
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T001, T015, T017
- **Source finding:** F-05 (lenses: correctness, missing-capability; severity: MAJOR)

## Objective

Implementar `aes-game verify --phase all` para executar o pipeline AES completo (Plan→Build→Verify→Review→Learn) com gates BLOCKER em cada fase, reportando PASS/FAIL e código de saída apropriado.

## Phase 0 — Reconnaissance

- `src/aes_game/commands/verify.py` é placeholder (`⚠ AES verification not yet implemented`).
- `src/aes_game/aes/pipeline.py` existe com orquestração de fases (estrutura, execução pendente).
- `make check` já roda os gates base (lint, format, type-check, test, graph-check).

## Phase 1 — Hostile Analysis

- **Risco:** verify pular fases silenciosamente dá falsa confiança. Mitigação: cada fase deve reportar explicitamente PASS/FAIL/BLOCKED.
- **Risco:** gates BLOCKER que não são realmente verificados. Mitigação: cada gate chama o comando real (ex: `make test` para VERIFY).
- **Custo de estar errado:** média — falsa confiança na qualidade do projeto.

## Phase 2 — Plan

1. Implementar `verify` para cada fase chamando o comando real correspondente.
2. PLAN → verificar hostile analysis e kanban.
3. BUILD → verificar templates renderizados + diffstory.
4. VERIFY → rodar `make test` + graph-check + asset-verify.
5. REVIEW → rodar hostile-lint + verificar simplicidade.
6. LEARN → verificar shadow docs + kanban atualizado.
7. Testes mockados para cada fase.
8. Rodar `make check` e `make test`.

## Acceptance Criteria

- [ ] `aes-game verify --phase all` executa as 5 fases e reporta PASS/FAIL.
- [ ] Cada fase tem gate BLOCKER verificado com comando real.
- [ ] Código de saída != 0 se qualquer fase falhar.
- [ ] `make lint`, `make format-check`, `make type-check`, `make test`, `make check` verdes.
- [ ] Commit e push para `origin/master`.

## Falsifier

`aes-game verify --phase all` executa todas as 5 fases com gates reais e sai com código != 0 se alguma falhar.
