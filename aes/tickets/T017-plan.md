# T017 — Plan: Implementar runner de testes Playwright + Godot headless + validação UX FC-1..FC-9

- **Ticket:** T017
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T008, T015

## Objective

Implementar `aes-game test ui/ux` para executar testes Playwright (web export) e Godot headless (GUT), testar categorias (smoke, mechanic, progression, accessibility, performance), validar UX FC-1..FC-9 e gerar resultados com screenshots/traces.

## Design Decisions

1. **`testing/playwright_runner.py`** — já existe como esqueleto. Conectar a Playwright real (navegador, página, screenshots, traces).
2. **`testing/godot_headless.py`** — novo. Rodar GUT tests headless via `godot --headless`.
3. **`testing/ux_checks.py`** — novo. Validar manifests FC-1..FC-9 (UX pages YAML).
4. **Comandos `test ui` e `test ux`** — implementar em `commands/test.py`.
5. **Mocks nos testes** — sem navegador/Godot reais no CI; mockar `async_playwright`, `Browser`, `Page`, `subprocess`.
6. **Rate limiting** — não aplicável aqui (não é scraping web).

## Files to touch

- `src/aes_game/testing/playwright_runner.py` — conectar Playwright real
- `src/aes_game/testing/godot_headless.py` — novo
- `src/aes_game/testing/ux_checks.py` — novo
- `src/aes_game/testing/__init__.py` — exportar novos símbolos
- `src/aes_game/commands/test.py` — implementar ui/ux comandos
- `tests/test_playwright_runner.py` — novo (mock)
- `tests/test_ux_checks.py` — novo
- `tests/test_godot_headless.py` — novo (mock subprocess)
- `tests/test_test_command.py` — novo (CLI)
- `pyproject.toml` — garantir que não haja dependências faltando
- `aes/tickets/T017-test-runner-playwright-godot.md` — marcar Phase 3/5
- `aes/shadow/learn/` — shadow doc de aprendizado (se houver lição)

## Acceptance Criteria

- [ ] `aes-game test ui --mode web` executa testes Playwright (mock no teste).
- [ ] `aes-game test ux` valida manifests FC-1..FC-9.
- [ ] Testes usam mock (não exigem navegador/Godot reais no CI).
- [ ] `make lint`, `make format-check`, `make type-check` verdes em arquivos alterados.
- [ ] Commit e push para `origin/master`.

## Falsifier

`aes-game test ui` executa testes de UI e reporta pass/fail; `aes-game test ux` valida FC-1..FC-9.

## Risks

- Média: Playwright exige navegadores instalados (Chromium/Firefox/WebKit). Mitigação: testes no CI instalam playwright; testes locais marcam como skip se não houver navegador.
- Média: Godot pode não estar instalado no ambiente de CI. Mitigação: godot-check apenas avisa (⚠️ Godot not installed).
- Baixa: testes com mock não validam comportamento real. Mitigação: testes de integração cobrem o fluxo real (T021).
