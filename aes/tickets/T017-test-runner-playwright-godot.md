# T017 — Implementar runner de testes Playwright + Godot headless + validação UX FC-1..FC-9

- **Status:** Backlog
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T008, T015
- **Source finding:** F-04 (lenses: correctness, missing-capability; severity: MAJOR)

## Objective

Implementar `aes-game test ui/ux` para executar testes Playwright (web export) e Godot headless (GUT), testar categorias (smoke, mechanic, progression, accessibility, performance), validar UX FC-1..FC-9 e gerar resultados com screenshots/traces.

## Phase 0 — Reconnaissance

- `src/aes_game/commands/test.py` é placeholder (`⚠ UI testing not yet implemented`).
- `src/aes_game/testing/playwright_runner.py` é esqueleto (não executa testes reais).
- `testing/godot_headless.py` e `testing/ux_checks.py` não existem.

## Phase 1 — Hostile Analysis

- **Risco:** testes Playwright exigem navegadores instalados (Chromium/Firefox/WebKit). Mitigação: testes no CI instalam playwright; testes locais marcam como skip se não houver navegador.
- **Risco:** Godot pode não estar instalado no ambiente de CI. Mitigação: godot-check apenas avisa (⚠️ Godot not installed).
- **Custo de estar errado:** média — testes não executam; reversível.

## Phase 2 — Plan

1. Conectar `playwright_runner.py` a Playwright real (navegadores, páginas, screenshots).
2. Criar `testing/godot_headless.py` para rodar GUT tests headless.
3. Criar `testing/ux_checks.py` para validar FC-1..FC-9.
4. Implementar `test ui` e `test ux` comandos.
5. Testes com mock de navegador/Godot (sem executar realmente no CI se não disponível).
6. Rodar `make check` e `make test`.

## Acceptance Criteria

- [ ] `aes-game test ui --mode web` executa testes Playwright (mock no teste).
- [ ] `aes-game test ux` valida manifests FC-1..FC-9.
- [ ] Testes usam mock (não exigem navegador/Godot reais no CI).
- [ ] `make lint`, `make format-check`, `make type-check`, `make test`, `make check` verdes.
- [ ] Commit e push para `origin/master`.

## Falsifier

`aes-game test ui` executa testes de UI e reporta pass/fail; `aes-game test ux` valida FC-1..FC-9.
