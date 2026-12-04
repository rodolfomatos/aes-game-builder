# T011 — Documentar o projeto: README + docs alinhadas com o estado real

- **Status:** Done
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-04
- **Mode:** AES-light (operational)
- **Depends on:** T001, T002, T004, T010

## Objective

Alinhar toda a documentação com o estado real do código, sem inventar
funcionalidades que não existem:

- Criar `README.md` honesto (o que está feito, o que é placeholder, como instalar e usar).
- `docs/VISION.md` e `docs/REQUIREMENTS.md`: remover texto de exemplo do brainstorm.
- `docs/DESIGN.md`: remover referências a módulos que não existem (`perspectives/`, `godot_headless.py`, `shadow.py`, `hostile.py`).
- `docs/ROADMAP.md`: marcar com precisão o que está done vs. pendente.
- `docs/SUMMARY.md` e `docs/TODO.md`: corrigir afirmações falsas (LLM real, scraping real, renderização de templates, export).
- `docs/PERSONAS.md`: marcar como amostra/placeholder.

## Phase 0 — Reconnaissance

- `pyproject.toml` declara `readme = "README.md"` mas o arquivo não existe.
- `grep -rn "not yet implemented\|TODO:\|PLACEHOLDER\|placeholder" src/aes_game` mostra placeholders em `build.py`, `verify.py`, `assets.py`, `test.py`, `graph.py`, `brainstorm.py`.
- `make check` verde: lint, format, type-check strict (0 errors), test (18 pass), graph-check 6/6.

## Phase 1 — Hostile Analysis

- **Risco:** escrever um README que prometa o que não existe. Mitigação: ser explícito sobre o que é funcional e o que é placeholder.
- **Risco:** alterar `docs/` sem correr `make docs-check`. Mitigação: verificar após cada edição.

## Acceptance Criteria

- [x] `README.md` existe e descreve o estado real (feito vs. placeholder).
- [x] Nenhum `docs/*.md` afirma como concluído algo que é placeholder no código.
- [x] `make lint`, `make format-check`, `make type-check`, `make test`, `make check` passam.
- [x] Commit e push para `origin/master` com `make check` verde.

## Phase 3 — Evidence

- `make check` → exit 0
- `make type-check` → 0 errors in 23 source files
- `make test` → 18 passed
- `make lint` → All checks passed
- `make format-check` → 31 files already formatted
- `README.md` criado (estado honesto)
- `docs/VISION.md`, `docs/REQUIREMENTS.md`, `docs/PERSONAS.md`, `docs/DESIGN.md`, `docs/ROADMAP.md`, `SUMMARY.md`, `TODO.md` reescritos/atualizados
- `aes/tickets/T011-document-project-state.md` marcado Done
- `aes/kanban.md` atualizado (T011 Done)

