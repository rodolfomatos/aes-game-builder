# T022 — Definir current_ticket no kanban e garantir pré-commit roda gate de verificação

- **Status:** Backlog
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T001
- **Source finding:** F-09 (lenses: epistemic; severity: MINOR)

## Objective

Definir `current_ticket` em `aes/kanban.md` para que o hook de pré-commit execute a gate de verificação (`scripts/verify-implementation.sh`) do ticket em curso, em vez de pular silenciosamente.

## Phase 0 — Reconnaissance

- `aes/kanban.md` não contém a linha `current_ticket:`.
- `.aes/hooks/pre-commit.sh` (linha ~120): `if [ -z "$CURRENT_TICKET" ] ... skipping verification gate` — quando não há current_ticket, a gate é pulada.
- Isso significa que commits podem ser feitos sem verificar o ticket em curso.

## Phase 1 — Hostile Analysis

- **Risco:** commits sem verificação de gate podem introduzir regressões não detectadas. Mitigação: definir current_ticket e garantir que o pré-commit rode a verificação.
- **Custo de estar errado:** baixa — regressões podem passar despercebidas; o `make check` ainda roda manualmente.

## Phase 2 — Plan

1. Adicionar `current_ticket: T014` (ou o ticket em curso) em `aes/kanban.md`.
2. Verificar que `scripts/verify-implementation.sh` existe e é executável.
3. Testar que o pré-commit roda a gate quando current_ticket está definido.
4. Rodar `make check` e commit de teste.
5. Commit e push.

## Acceptance Criteria

- [ ] `aes/kanban.md` contém `current_ticket:` definido.
- [ ] Pré-commit executa `scripts/verify-implementation.sh` para o current_ticket.
- [ ] `make lint`, `make format-check`, `make type-check`, `make test`, `make check` verdes.
- [ ] Commit e push para `origin/master`.

## Falsifier

`aes/kanban.md` contém `current_ticket` definido e o pré-commit executa a gate de verificação para esse ticket.
