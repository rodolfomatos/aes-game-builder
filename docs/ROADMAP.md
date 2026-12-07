# Roadmap (estado real — Dezembro 2026)

Este roadmap descreve o plano original (6 sprints) e o **estado real** do código.
As colunas **Status** reflectem o que está implementado, não o que é planeado.

> Os IDs T001..T056 são IDs de planeamento do roadmap. Os tickets AES reais
> estão em `aes/tickets/` e são a fonte de verdade para o trabalho em curso.

---

## Sprint 1: Foundation (Semanas 1-2) — **CONCLUÍDO**
**Objetivo:** Bootstrap da estrutura AES + `aes-game init` com template Godot básico

| ID | Tarefa | Impacto | Esforço | Status real |
|----|--------|---------|---------|-------------|
| T001 | Estrutura do projeto AES inicializada (kanban, sprints, tickets, hooks) | High | Low | ✅ done |
| T002 | `CLAUDE.md`, `VISION.md`, `PERSONAS.md`, `REQUIREMENTS.md` escritos | High | Low | ✅ done (revisados em T011) |
| T003 | Scaffolding do projeto Python (pyproject.toml, src/, tests/, Makefile) | High | Low | ✅ done |
| T004 | Framework CLI (typer) com comandos `init`, `brainstorm`, `assets`, `graph`, `test`, `build`, `verify` | High | Medium | ✅ **done** (7 comandos funcionais) |
| T005 | `aes-game init` — template Godot 4.x (project.godot, scenes/, scripts/, assets/, autoloads/) | High | Medium | ✅ **done** |
| T006 | `aes-game init` — geração da estrutura AES (kanban.md, sprints/, tickets/, handoffs/, verification/) | High | Medium | ✅ **done** |
| T007 | `aes-game init` — geração de docs/ (VISION, REQUIREMENTS, ROADMAP, DESIGN, CHECKLIST, QUALITY_GATES, PERSONAS, UX/) | High | Medium | ✅ **done** |
| T008 | `aes-game init` — geração de CLAUDE.md para o projeto de jogo | Medium | Low | ✅ **done** |
| T009 | Inicialização Git + .gitignore (Godot + Python) | Medium | Low | ✅ done |
| T010 | Tipos de grafo Mermaid definidos (Mecânico, Progressão, Ativo, Narrativa, Economia, UX) + validadores base | High | Medium | ✅ done |
| T011 | Comando `aes-game graph validate` com gate BLOCKER | High | Medium | ✅ done |

**Definition of Done do Sprint 1 (estado real):**
- [x] `aes-game graph validate --all` roda (6 grafos, todos PASS)
- [x] AES kanban.md existe com tickets
- [x] `make check` passa (pytest, ruff check, ruff format --check, mypy strict)
- [x] `aes-game init "Test Game" --genre platformer` cria projeto Godot executável
- [x] `godot --check-only` passa no projeto gerado

---

## Sprint 2: Brainstorming Engine (Semanas 3-4) — **CONCLUÍDO**
**Objetivo:** Brainstorming multi-pessoa produzindo docs de design + grafos Mermaid

| ID | Tarefa | Impacto | Esforço | Status real |
|----|--------|---------|---------|-------------|
| T012 | Registro de personas com 8 perspetivas | High | Medium | ✅ done (`personas/registry.py`) |
| T013 | Templates de prompt de persona | High | Medium | ✅ done |
| T014 | Invocação paralela de personas (async) com output estruturado | High | High | ⚠️ **sequencial** (não paralelo; T005 aberto) |
| T015 | Síntese cross-persona: deteção de conflitos, análise hostil, design unificado | High | High | ✅ **done** (`synthesizer.py`) |
| T016 | Output: VISION/REQUIREMENTS/PERSONAS atualizados a partir do brainstorming | High | Medium | ✅ **done** (heurísticas determinísticas) |
| T017 | Output: 6 grafos Mermaid gerados a partir de fragmentos sintetizados | High | High | ✅ **done** |
| T018 | Comando `aes-game brainstorm` com opção `--personas` | Medium | Low | ✅ done |
| T019 | Modo interativo do `brainstorm` (pede conceito se não fornecido) | Medium | Low | ✅ done |

**Definition of Done do Sprint 2 (estado real):**
- [x] `aes-game brainstorm` roda 8 personas e produz 6 grafos
- [x] Grafos passam `aes-game graph validate --all`
- [x] VISION/REQUIREMENTS/PERSONAS atualizados com insights de persona (heurísticas)
- [x] Análise hostil documentada para conflitos

---

## Sprint 3: Asset Pipeline (Semanas 5-6) — **CONCLUÍDO**
**Objetivo:** Descoberta automatizada de ativos, validação de licença, download, manifest

| ID | Tarefa | Impacto | Esforço | Status real |
|----|--------|---------|---------|-------------|
| T020 | Scraper Playwright da itch.io (busca, paginação, extração de metadados) | High | High | ✅ **done** (`scraping/itch.py`) |
| T021 | Filtro de licença: CC0, CC-BY, MIT, OGA-BY apenas (configurável) | High | Medium | ✅ done (`scraping/license.py`) |
| T022 | Filtro de formato: Godot-compatível (.png, .ogg, .tres, .tscn, .glb, .wav, .ttf) | High | Medium | ✅ **done** (catalog + manifest) |
| T023 | Rate limiting (2s mínimo entre requisições) + conformidade robots.txt | High | Medium | ✅ **done** (aplicado em `ItchScraper`) |
| T024 | Catálogo SQLite local (assets/catalog.db) com metadados + caminhos locais | High | Medium | ✅ done (`scraping/catalog.py`) |
| T025 | Asset manifest (assets/manifest.yaml) com IDs, fontes, licenças, atribuições | High | Medium | ✅ **done** |
| T026 | `aes-game assets discover` — buscar por tags do grafo do Asset Pipeline | High | Medium | ✅ **done** (real itch.io + licença) |
| T027 | `aes-game assets download` — buscar + organizar em assets/sprites/, audio/, fonts/ | High | Medium | ✅ **done** (fluxo real browser) |
| T028 | `aes-game assets verify` — verificação de conformidade de licença (gate BLOCKER) | High | Low | ✅ **done** |
| T029 | Geração de manifest de atribuição para exportações | Medium | Low | ⚠️ **parcial** (licenças no manifest, script dedicado pendente) |

**Definition of Done do Sprint 3 (estado real):**
- [x] `aes-game assets discover --tags platformer` retorna ativos reais CC0/CC-BY/MIT/OGA-BY
- [x] `aes-game assets download` organiza ficheiros corretamente (sprites/, audio/, fonts/, packages/)
- [x] `aes-game assets verify` passa em ativos baixados
- [x] Manifest inclui autor, URL, licença para atribuição

---

## Sprint 4: Geração Direcionada por Grafos (Semanas 7-8) — **PARCIAL**
**Objetivo:** Código/templates gerados a partir de grafos Mermaid validados

| ID | Tarefa | Impacto | Esforço | Status real |
|----|--------|---------|---------|-------------|
| T030 | Grafo de Dependências de Mecânico → templates de componentes GDScript | High | High | ⚠️ **parcial** (templates estáticos; T028d em curso) |
| T031 | Grafo de Fluxo de Progressão → templates de cena/nível | High | High | ❌ todo |
| T032 | Grafo do Pipeline de Ativos → scripts de importação | High | Medium | ❌ todo |
| T033 | Grafo Narrativo → sistema de diálogo/eventos | Medium | High | ❌ todo |
| T034 | Grafo de Economia de Sistemas → templates de autoload (moeda, inventário, stats) | High | High | ❌ todo |
| T035 | Grafo de Fluxo UX → templates de cenas UI (menus, HUD, transições, nós de acessibilidade) | High | High | ❌ todo |
| T036 | Motor de composição de templates (grafos → projeto completo) | High | High | ⚠️ **parcial** (Jinja2 estáticos) |
| T037 | `aes-game build` — renderiza todos os templates num projeto de jogo | High | Medium | ✅ **done** (templates estáticos) |

**Definition of Done do Sprint 4 (estado real):**
- [x] `aes-game build` gera project.godot, cena principal, autoload GameManager, PlayerController, export_presets.cfg
- [ ] Todos os 6 tipos de grafo geram código Godot funcional (apenas mechanic parcial)
- [x] Projeto gerado passa `godot --check-only`

---

## Sprint 5: Testes e Verificação (Semanas 9-10) — **CONCLUÍDO**
**Objetivo:** Testes UI/UX autónomos + verificação completa do pipeline AES

| ID | Tarefa | Impacto | Esforço | Status real |
|----|--------|---------|---------|-------------|
| T038 | Runner de testes Playwright para exportações HTML5 (chromium, firefox, webkit) | High | High | ✅ **done** (`testing/playwright_runner.py`) |
| T039 | Runner de testes Godot headless (integração GUT) | High | High | ✅ **done** (`testing/godot_headless.py`) |
| T040 | Categorias de teste: Smoke, Mechanic, Progression, Accessibility, Performance | High | High | ✅ **done** (`commands/test.py`) |
| T041 | Regressão visual (screenshots Playwright + comparação com linha base) | Medium | Medium | ❌ todo |
| T042 | Testes de acessibilidade: contraste de cor (WCAG AA), navegação por teclado, rótulos de ecrã leitor | High | Medium | ✅ **done** (UX FC-1..FC-9) |
| T043 | Orçamentos de desempenho impostos (FPS, memória, tempo de carregamento) | High | Medium | ✅ **done** (gate PERFORMANCE) |
| T044 | Validação de Manifest UX (FC-1..FC-9) — `aes-game test ux` | High | High | ✅ **done** |
| T045 | `aes-game verify` — pipeline AES completo de 5 fases com gates | High | High | ✅ **done** |
| T046 | Geração de diffstory na fase Build | Medium | Low | ✅ **done** (via `build.py` + `verify.py`) |
| T047 | Criação de shadow docs na fase Learn (SD-META, SD-CI) | Medium | Medium | ✅ **done** (para este projeto; jogos gerados usam `aes-learn`) |

**Definition of Done do Sprint 5 (estado real):**
- [x] `aes-game test ui --mode web` passa em plataforma gerada
- [x] `aes-game test ui --mode headless` passa
- [x] `aes-game test ux` passa FC-1..FC-9
- [x] `aes-game verify --phase all` sai com código 0
- [x] Diffstory + shadow docs criados

---

## Sprint 6: Integração MCP e Polimento (Semanas 11-12) — **PARCIAL**
**Objetivo:** Wiring de servidores MCP, revisão ética, documentação, exemplos

| ID | Tarefa | Impacto | Esforço | Status real |
|----|--------|---------|---------|-------------|
| T048 | `.opencode/config.json` com servidores MCP Filesystem, Playwright, Godot | High | Medium | ✅ done |
| T049 | Integração Godot MCP: criação de cena, escrita de script, teste headless, screenshots via MCP | High | High | ❌ todo |
| T050 | Integração Playwright MCP: scraping da itch.io + teste de exportação web via MCP | High | Medium | ❌ todo |
| T051 | Lista de verificação de revisão ética (análise hostil): dark patterns, a11y, privacidade, adequação etária | High | Medium | ✅ **done** (HOSTILE_INSIGHTS.md + brainstorm) |
| T052 | Expansão da suíte de testes de acessibilidade (neurodivergente, motor, visual) | Medium | Medium | ❌ todo |
| T053 | Documentação: referência CLI, arquitetura, extensão para novos motores | Medium | Medium | ✅ **done** (README + docs alinhadas) |
| T054 | Jogos de exemplo: platformer, puzzle, educacional (gerados + verificados) | High | High | ❌ todo |
| T055 | Pipeline CI: `make check` roda todos os gates (pytest, ruff, graph validate, asset verify, test) | High | Medium | ✅ **done** (CI verde) |
| T056 | Otimização de desempenho: cache, invocação paralela de personas, resume de download de ativos | Medium | High | ❌ todo |

**Definition of Done do Sprint 6 (estado real):**
- [x] `make check` passa num repositório limpo
- [x] Documentação completa e alinhada
- [ ] Servidores MCP configurados e usados na geração
- [ ] 3 jogos de exemplo gerados e verificados

---

## Backlog (Pós-v1.0)

| ID | Ideia | Impacto | Esforço |
|----|-------|---------|---------|
| B001 | Suporte a Unity (C#) como motor alvo | High | Very High |
| B002 | Suporte a Phaser/PixiJS (JavaScript) como motor alvo | Medium | High |
| B003 | Pipeline de ativos 3D (glTF, integração Blender via MCP) | Medium | High |
| B004 | Ativos placeholder gerados por IA (Stable Diffusion via MCP) | Medium | High |
| B005 | Scaffold de backend multijogador (Nakama/GodotSteam) | Low | High |
| B006 | Modo game jam (scaffold de 48h com AES time-boxed) | Medium | Medium |
| B007 | Editor visual de grafos (editor Mermaid baseado na web) | Low | High |
| B008 | Marketplace de plugins para pacotes de persona/grafo/template | Low | Very High |
