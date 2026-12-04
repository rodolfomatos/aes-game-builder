# Roadmap

## Sprint 1: Foundation (Week 1-2)
**Goal:** AES project bootstrap + `aes-game init` with full AES structure + basic Godot template

| ID | Task | Impact | Effort | Status |
|----|------|--------|--------|--------|
| T001 | AES project structure initialized (kanban, sprints, tickets, hooks) | High | Low | done |
| T002 | `CLAUDE.md`, `VISION.md`, `PERSONAS.md`, `REQUIREMENTS.md` written | High | Low | done |
| T003 | Python project scaffolding (pyproject.toml, src/, tests/, Makefile) | High | Low | done |
| T004 | CLI framework (typer) with `init`, `brainstorm`, `assets`, `graph`, `test`, `build`, `verify` commands | High | Medium | todo |
| T005 | `aes-game init` — Godot 4.x project template (project.godot, scenes/, scripts/, assets/, autoloads/) | High | Medium | todo |
| T006 | `aes-game init` — AES structure generation (kanban.md, sprints/, tickets/, handoffs/, verification/) | High | Medium | todo |
| T007 | `aes-game init` — docs/ generation (VISION, REQUIREMENTS, ROADMAP, DESIGN, CHECKLIST, QUALITY_GATES, PERSONAS, UX/) | High | Medium | todo |
| T008 | `aes-game init` — CLAUDE.md generation for game project | Medium | Low | todo |
| T009 | Git initialization + .gitignore (Godot + Python) | Medium | Low | todo |
| T010 | Mermaid graph types defined (Mechanic, Progression, Asset, Narrative, Economy, UX) + base validators | High | Medium | todo |
| T011 | `aes-game graph validate` command with BLOCKER gate | High | Medium | todo |

**Sprint 1 Definition of Done:**
- `aes-game init "Test Game" --genre platformer` creates runnable Godot project
- `godot --check-only` passes on generated project
- `aes-game graph validate --all` runs (no graphs yet, but command works)
- AES kanban.md exists with sprint-01 and 5+ tickets
- `make check` passes (pytest, ruff check, ruff format --check)

---

## Sprint 2: Brainstorming Engine (Week 3-4)
**Goal:** Multi-persona AI brainstorming producing design docs + Mermaid graphs

| ID | Task | Impact | Effort | Status |
|----|------|--------|--------|--------|
| T012 | Persona registry with 8 personas (Player, Educator, Parent, Developer, Accessibility, Narrative, Systems, Child) | High | Medium | todo |
| T013 | Persona prompt templates (seeded from game concept: genre, theme, target age, core mechanic) | High | Medium | todo |
| T014 | Parallel persona invocation (async) with structured output (claims + confidence + graph fragments) | High | High | todo |
| T015 | Cross-persona synthesis: conflict detection, hostile analysis, unified design docs | High | High | todo |
| T016 | Output: Updated VISION.md, REQUIREMENTS.md, PERSONAS.md from brainstorming | High | Medium | todo |
| T017 | Output: 6 Mermaid graphs generated from synthesized fragments (graphs/*.mmd) | High | High | todo |
| T018 | `aes-game brainstorm` command with `--personas` filter option | Medium | Low | todo |
| T019 | Interactive mode for `brainstorm` (prompts for concept if not provided) | Medium | Low | todo |

**Sprint 2 Definition of Done:**
- `aes-game brainstorm` runs 8 personas, produces 6 graphs
- Graphs pass `aes-game graph validate --all`
- VISION/REQUIREMENTS/PERSONAS updated with persona insights
- Hostile analysis documented for any conflicts

---

## Sprint 3: Asset Pipeline (Week 5-6)
**Goal:** Automated itch.io asset discovery, license validation, download, manifest

| ID | Task | Impact | Effort | Status |
|----|------|--------|--------|--------|
| T020 | Playwright-based itch.io scraper (search, pagination, metadata extraction) | High | High | todo |
| T021 | License filter: CC0, CC-BY, MIT, OGA-BY only (configurable) | High | Medium | todo |
| T022 | Format filter: Godot-compatible (.png, .ogg, .tres, .tscn, .glb, .wav, .ttf) | High | Medium | todo |
| T023 | Rate limiting (2s min between requests) + robots.txt compliance | High | Medium | todo |
| T024 | Local SQLite catalog (assets/catalog.db) with metadata + local paths | High | Medium | todo |
| T025 | Asset manifest (assets/manifest.yaml) with IDs, sources, licenses, attributions | High | Medium | todo |
| T026 | `aes-game assets discover` — search by tags from Asset Pipeline graph | High | Medium | todo |
| T027 | `aes-game assets download` — fetch + organize into assets/sprites/, audio/, fonts/ | High | Medium | todo |
| T028 | `aes-game assets verify` — license compliance check (BLOCKER gate) | High | Low | todo |
| T029 | Attribution manifest generation for exports | Medium | Low | todo |

**Sprint 3 Definition of Done:**
- `aes-game assets discover --tags platformer,pixel-art` returns ≥10 CC0 assets
- `aes-game assets download` organizes files correctly
- `aes-game assets verify` passes on downloaded assets
- Manifest includes proper attributions for CC-BY assets

---

## Sprint 4: Graph-Driven Generation (Week 7-8)
**Goal:** Code/templates generated from validated Mermaid graphs

| ID | Task | Impact | Effort | Status |
|----|------|--------|--------|--------|
| T030 | Mechanic Dependency graph → GDScript component templates (base classes, signals) | High | High | todo |
| T031 | Progression Flow graph → Scene/level templates (level selector, progress tracking) | High | High | todo |
| T032 | Asset Pipeline graph → Import scripts (texture import settings, audio bus config) | High | Medium | todo |
| T033 | Narrative graph → Dialogue/event system templates (YAML dialogue, trigger nodes) | Medium | High | todo |
| T034 | System Economy graph → Resource/autoload templates (currency, inventory, stats) | High | High | todo |
| T035 | UX Flow graph → UI scene templates (menus, HUD, transitions, accessibility nodes) | High | High | todo |
| T036 | Template composition engine (graphs → complete project) | High | High | todo |
| T037 | `aes-game build` — renders all templates into generated game project | High | Medium | todo |

**Sprint 4 Definition of Done:**
- All 6 graph types generate working Godot code/templates
- Generated project passes `godot --check-only`
- Mechanic templates implement core loop from graph
- Progression templates implement save/load/unlock flow

---

## Sprint 5: Testing & Verification (Week 9-10)
**Goal:** Autonomous UI/UX testing + full AES pipeline verification

| ID | Task | Impact | Effort | Status |
|----|------|--------|--------|--------|
| T038 | Playwright test runner for HTML5 exports (chromium, firefox, webkit) | High | High | todo |
| T039 | Godot headless test runner (GUT framework integration) | High | High | todo |
| T040 | Test categories: Smoke, Mechanic, Progression, Accessibility, Performance | High | High | todo |
| T041 | Visual regression testing (Playwright screenshots + baseline comparison) | Medium | Medium | todo |
| T042 | Accessibility tests: color contrast (WCAG AA), keyboard nav, screen reader labels | High | Medium | todo |
| T043 | Performance budgets enforced (FPS, memory, load time from REQUIREMENTS) | High | Medium | todo |
| T044 | UX Manifest validation (FC-1..FC-9) — `aes-game test ux` | High | High | todo |
| T045 | `aes-game verify` — full 5-phase AES pipeline with gates | High | High | todo |
| T046 | Diffstory generation in Build phase | Medium | Low | todo |
| T047 | Shadow doc creation in Learn phase (SD-META, SD-CI) | Medium | Medium | todo |

**Sprint 5 Definition of Done:**
- `aes-game test ui --mode web` passes on generated platformer
- `aes-game test ui --mode headless` passes
- `aes-game test ux` passes FC-1..FC-9
- `aes-game verify --phase all` exits 0
- Diffstory + shadow docs created

---

## Sprint 6: MCP Integration & Polish (Week 11-12)
**Goal:** MCP server wiring, ethical review, documentation, examples

| ID | Task | Impact | Effort | Status |
|----|------|--------|--------|--------|
| T048 | `.opencode/config.json` with Filesystem, Playwright, Godot MCP servers | High | Medium | todo |
| T049 | Godot MCP integration: scene creation, script writing, headless test, screenshots via MCP | High | High | todo |
| T050 | Playwright MCP integration: itch.io scraping + web export testing via MCP | High | Medium | todo |
| T051 | Ethical review checklist (hostile analysis): dark patterns, a11y, privacy, age-appropriate | High | Medium | todo |
| T052 | Accessibility test suite expansion (neurodivergent, motor, visual personas) | Medium | Medium | todo |
| T053 | Documentation: CLI reference, architecture, extending for new engines | Medium | Medium | todo |
| T054 | Example games: platformer, puzzle, educational (generated + verified) | High | High | todo |
| T055 | CI pipeline: `make check` runs all gates (pytest, ruff, graph validate, asset verify, test) | High | Medium | todo |
| T056 | Performance optimization: caching, parallel persona invocation, asset download resume | Medium | Medium | todo |

**Sprint 6 Definition of Done:**
- MCP servers configured and used in generation
- Ethical review passes (no dark patterns, a11y baseline met)
- 3 example games generated and verified
- `make check` passes on clean repo
- Documentation complete

---

## Backlog (Post-v1)

| ID | Idea | Impact | Effort |
|----|------|--------|--------|
| B001 | Support for Unity (C#) as target engine | High | Very High |
| B002 | Support for Phaser/PixiJS (JavaScript) as target engine | Medium | High |
| B003 | 3D asset pipeline (glTF, Blender integration via MCP) | Medium | High |
| B004 | AI-generated asset placeholders (Stable Diffusion via MCP) | Medium | High |
| B005 | Multiplayer backend scaffold (Nakama/GodotSteam) | Low | High |
| B006 | Game jam mode (48h scaffold with time-boxed AES) | Medium | Medium |
| B007 | Visual graph editor (web-based Mermaid editor for graphs) | Low | High |
| B008 | Plugin marketplace for persona/graph/template packs | Low | Very High |

---

## Priority Matrix

```
Impact\Effort | Low      | Medium   | High     | Very High
--------------|----------|----------|----------|----------
High          | T001-3   | T004-7   | T012-14  | B001-2
              | T009     | T010-11  | T020-23  |
              | T018-19  | T024-27  | T030-32  |
              | T028-29  | T038-40  | T034-35  |
              | T046     | T042-43  | T037     |
              |          | T048-50  | T044-45  |
              |          | T052-53  | T047     |
              |          | T055-56  | T054     |
Medium        |          | T008     | T016-17  | B003-4
              |          | T033     | T025-26  |
              |          | T041     | T036     |
              |          | T051     |          |
Low           |          |          | B005     | B007-8
              |          |          | B006     |
```

---

## Current Sprint: Sprint 1
**Active Tickets:** T004, T005, T006, T007, T008, T009, T010, T011
**Next Milestone:** `aes-game init` produces runnable Godot project with AES structure