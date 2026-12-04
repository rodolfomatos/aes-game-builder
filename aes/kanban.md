# Kanban — aes-game-builder

## Backlog

- [ ] T009 — Graph parser must handle `node[Label] --> node[Label]` single-line edges
- [ ] T003 — Add command-level tests (init/build/test/verify/brainstorm) to raise coverage toward 80%
- [ ] T005 — Wire real LLM integration into brainstorm personas (replace placeholder outputs)
- [ ] T006 — Implement real itch.io Playwright scraping + asset download/verify flow
- [ ] T007 — Complete build template rendering to Godot project from graphs+assets
- [ ] T008 — Implement UX FC-1..FC-9 validation in `aes-game test ux`

## In Progress

_(none)_

## In Review

_(none)_

## Done

- [x] T001 — Stabilize base quality gates (lint/format/test) and document AES infra
- [x] T002 — Align domain quality gates with CLI (`graph validate --all`, MCP config gate)
- [x] T004 — Fix `mypy --strict` typing debt (183 errors → 0; two brainstorm defects fixed)
- [x] T010 — Publish repository to GitHub and keep commits/pushes current
- [x] T011 — Documentar o projeto: README + docs alinhadas com o estado real
- [x] T012 — Catálogo estático de projetos externos + recomendação no brainstorming (fase 1)
    - Fase 2 pendente: busca autônoma no GitHub via browse/playwright quando não houver correspondência no catálogo

---

## Learning History

| Date | Ticket | Insight |
|------|--------|---------|
| 2026-12-04 | T001 | Running `ruff --unsafe-fixes` without a ticket broke `src/main.py` behavior; AES discipline would have caught this via diffstory+test evidence before moving on. |
| 2026-12-04 | T002 | A gate that swallows failures (`|| true`) hides implementation bugs. First version of the new validator compared lowercase severities and passed everything; fixing the test to require non-zero exit exposed it. |
| 2026-12-04 | T004 | Type errors pointed at behavior: the brainstorm prompt dropped CLI defaults via a `dir()` hack, and the CLI reported graphs that were never written. Make success messages derive from the data (`len(merged_graphs)`), not from a hardcoded expectation. |
| 2026-12-04 | T011 | Documentação não refletia o código: `SUMMARY.md`/`TODO.md` afirmavam funcionalidades como concluídas que são placeholders; `DESIGN.md` citava módulos inexistentes; não existia `README.md`. Reescrever docs com o estado real e criar `README.md` honesto evita que agentes ou contribuidores futuros baseiem trabalho em afirmações falsas. |
