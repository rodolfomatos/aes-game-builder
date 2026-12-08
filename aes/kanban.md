# Kanban — aes-game-builder

## Backlog

- [ ] T009 — Graph parser must handle `node[Label] --> node[Label]` single-line edges
- [ ] T003 — Add command-level tests (init/build/test/verify/brainstorm) to raise coverage toward 80%
- [ ] T005 — Wire real LLM integration into brainstorm personas (replace placeholder outputs)
- [x] T006 — Implement real itch.io Playwright scraping + asset download/verify flow
- [ ] T007 — Complete build template rendering to Godot project from graphs+assets
- [ ] T008 — Implement UX FC-1..FC-9 validation in `aes-game test ux`
- [ ] T024 — Avaliar engines alternativas para a fase pós-v1 (Forma, etc.) [pós-v1]
- [x] T025 — Transformar o AES Game Builder em uma skill instalável do OpenCode [pós-v1]
- [x] T014 — Sanitizar name e output em init.py para prevenir path traversal (F-01, BLOCKER)
- [x] T015 — Implementar renderização de templates build.py → projeto Godot (F-02, BLOCKER)
- [x] T016 — Implementar scraping real da itch.io + catálogo + verificação de licença (F-03, BLOCKER)
- [x] T017 — Implementar runner de testes Playwright + Godot headless + validação UX FC-1..FC-9 (F-04, MAJOR)
- [x] T018 — Implementar verificação de pipeline AES de 5 fases com gates (F-05, MAJOR)
- [x] T019 — Implementar geração de Mermaid graphs a partir do brainstorming (F-06, MAJOR)
- [ ] T020 — Elevar cobertura de testes para 80% (F-07, MAJOR)
- [ ] T021 — Adicionar testes de integração end-to-end para o pipeline completo (F-08, MAJOR)
- [ ] T022 — Definir current_ticket no kanban e garantir pré-commit roda gate de verificação (F-09, MINOR)
- [ ] T023 — Alinhar DESIGN.md com módulos reais existentes ou implementar módulos em falta (F-10, MINOR)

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
- [x] T012 — Catálogo estático de projetos externos + recomendação no brainstorming (fases 1 e 2)
    - Fase 1: catálogo estático YAML com 12 projetos + busca no catálogo
    - Fase 2: busca autônoma no GitHub via API pública quando catálogo não tem match (propostas apenas, sem instalação)
- [x] T028 — Eliminar todos os placeholders restantes (personas LLM, docs aspiracionais, build variável, parsers)
    - T028a: limpar TODOs de código (graph/types.py parser, synthesizer fallback, brainstorm TODOs) ✅
    - T028b: sincronizar ROADMAP.md, DESIGN.md, REQUIREMENTS.md com realidade ✅
    - T028c: parser de grafo Mermaid mínimo (from_mermaid em types.py) ✅
    - T028d: build data-driven — templates usam dados dos grafos (mechanic, progression, asset) ✅
    - T028e: personas com LLM real opcional (flag --llm, fallback heurísticas) — fecha T005 ✅
- [x] T029 — Pipeline multi-fonte de assets (itch.io, Google Fonts, Font Squirrel, Freesound, Sketchfab) + config tokens
    - T029a: Kenney.nl (manual only) ❌
    - T029b: Google Fonts (API) ✅
    - T029c: OpenGameArt (manual only) ❌
    - T029d: Font Squirrel (Playwright) ✅
    - T029e: Freesound (OAuth) ✅
    - T029f: Sketchfab (API + .glb) ✅

---

## Learning History

| Date | Ticket | Insight |
|------|--------|---------|
| 2026-12-04 | T001 | Running `ruff --unsafe-fixes` without a ticket broke `src/main.py` behavior; AES discipline would have caught this via diffstory+test evidence before moving on. |
| 2026-12-04 | T002 | A gate that swallows failures (`|| true`) hides implementation bugs. First version of the new validator compared lowercase severities and passed everything; fixing the test to require non-zero exit exposed it. |
| 2026-12-04 | T004 | Type errors pointed at behavior: the brainstorm prompt dropped CLI defaults via a `dir()` hack, and the CLI reported graphs that were never written. Make success messages derive from the data (`len(merged_graphs)`), not from a hardcoded expectation. |
| 2026-12-04 | T011 | Documentação não refletia o código: `SUMMARY.md`/`TODO.md` afirmavam funcionalidades como concluídas que são placeholders; `DESIGN.md` citava módulos inexistentes; não existia `README.md`. Reescrever docs com o estado real e criar `README.md` honesto evita que agentes ou contribuidores futuros baseiem trabalho em afirmações falsas. |
| 2026-12-04 | T012/T013 | Catálogo estático de projetos externos + busca no GitHub como fallback. Lição: propostas nunca devem instalar automaticamente — sempre exigir confirmação humana; licença desconhecida deve ser marcada como `unknown`, não assumida. |
| 2026-12-04 | T014 | Path traversal em `init.py`: sanitização de `name` e `output` antes de qualquer escrita de arquivo. Lição: validar entradas do usuário antes de compor caminhos de arquivo; falhar rápido (fail-fast) em nomes inválidos. |
| 2026-12-04 | T015 | Build template rendering: contagem de arquivos gerados deve vir dos dados (`len(written)`), não hardcoded (repetição da lição T004). Templates Jinja2 estáticos gerados com sucesso; variação de conteúdo a partir dos graphs é futuro. |
| 2026-12-04 | T016 | itch.io scraping real: `_check_robots_compliance` estava stubbed (retornava False sempre). Agora busca robots.txt de verdade com `RobotFileParser` e aplica `MIN_DELAY=2.0`. Lição: nunca stubbar compliance de robots.txt ou rate limit em scraper. |
| 2026-12-04 | T017 | Test runner Playwright/Godot + UX FC-1..FC-9: Typer sync commands need `asyncio.run()` for async Playwright runner. FC-3 passes when no manifests. UX validator exits 0 when no manifests. |
| 2026-12-04 | T018 | AES pipeline verify: each phase gate calls a real command (pytest for VERIFY, file existence for others). `--strict=True` by default exits != 0 on failure. |
| 2026-12-04 | T019 | Graph generation: Mermaid templates must use `ID[Label]` on separate lines from `ID --> ID` edges (parser limitation). Concept as `%%` comment to avoid isolated nodes. |
| 2026-12-04 | T024 | Ticket criado para avaliar engines alternativas (Forma, etc.) na fase pós-v1. Backlog: B001 (Unity), B002 (Phaser/PixiJS). Avaliação documental apenas — não afeta a v1. |
| 2026-12-05 | T025 | Transformar o AES Game Builder em uma skill instalável do OpenCode (SKILL.md, skill.yaml, triggers.yaml, README atualizado). Lição: o formato de skill do OpenCode é simples — apenas arquivos markdown/YAML na raiz do repositório. |
| 2026-12-05 | T027 | `assets discover` mostrava 0 conformes porque os cards da itch.io não trazem licença e o scraper nunca visitava a página do ativo. Lição: não inferir licença a partir de cards; visitar a página, usar word-boundaries (`mit` dentro de `submit`) e reportar `Unknown` em vez de adivinhar. O download real exige o fluxo `/purchase` → "No thanks" → botão JS, capturado como `Download` do Playwright. |
| 2026-12-08 | T029 | Pipeline multi-fonte de assets implementado: 4 fontes automatizadas (itch.io, Google Fonts, Font Squirrel, Freesound, Sketchfab) + 2 manuais (Kenney.nl, OpenGameArt). Config centralizada em `~/.config/aes-game/config.yaml` com `aes-game config` CLI. Lição: tokens via env vars + config file; fallback gracioso sem token (warning + skip); manifest único agrega todas as fontes; subdirs por tipo (`sprites/`, `audio/`, `fonts/`, `models/`, `packages/`). | |
