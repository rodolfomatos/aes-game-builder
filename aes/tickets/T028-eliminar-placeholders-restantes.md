# T028 — Eliminar todos os placeholders restantes (personas LLM, docs aspiracionais, build variável, parsers)

- **Status:** Done
- **Evidence:** `make check` verde; `graph.render` → SVG/PNG; `build` data-driven (mechanic.core_mechanic); `brainstorm --llm` fallback heurísticas; todos os docs sincronizados
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-07
- **Mode:** AES-standard
- **Depends on:** T027

## Objective
Remover cada resquício de "placeholder" do código e da documentação:
1. Personas LLM real (T005) — hoje heurísticas determinísticas
2. `graph/types.py` parser placeholder
3. `synthesizer.py` fallback TODO
5. `brainstorm.py` TODOs de LLM
6. `ROADMAP.md` / `DESIGN.md` / `REQUIREMENTS.md` status desatualizados
7. Build variável a partir dos grafos (templates estáticos → data-driven)

## Phase 0 — Reconnaissance
**Código com placeholders reais:**
- `src/aes_game/graph/types.py:75` — comment "placeholder for now"
- `src/aes_game/personas/synthesizer.py:290` — fallback `"A[{graph_type}] --> B[TODO]"`
- `src/aes_game/commands/brainstorm.py:141-142, 234-235` — TODOs "In production, send this to LLM"
- `docs/ROADMAP.md` — 15+ linhas com status ⚠️/❌ que não batem com o código
- `docs/DESIGN.md:21,25,26,27,69` — tabela de status desatualizada
- `docs/REQUIREMENTS.md:7,11,12,13` — checkboxes desatualizadas
- Build: templates Jinja2 estáticos; não usam dados dos grafos para variar conteúdo

**O que JÁ funciona (não é placeholder):**
- `aes-game init` — cria projeto Godot + AES completo
- `aes-game brainstorm` — 8 personas, síntese, conflitos, análise hostil, 6 graphs
- `aes-game assets discover/download/verify` — itch.io real, licença, manifest, download
- `aes-game graph validate/render` — 6 tipos, SVG/PNG
- `aes-game build` — project.godot, cena, autoload, player, export presets
- `aes-game test` — UX FC-1..FC-9, runner Playwright/Godot
- `aes-game verify --phase all` — 5 gates reais

## Phase 1 — Hostile Analysis
- **Risco:** LLM real introduz não-determinismo, custos, falhas de rede. Mitigação: manter heurísticas como fallback, LLM opcional via flag/env.
- **Risco:** Parsers de grafo (types.py) são complexos; quebram grafos válidos. Mitigação: implementar parser mínimo que aceite a sintaxe que *nós* geramos.
- **Risco:** Build data-driven exige refactor dos templates Jinja2. Mitigação: começar por um template (ex.: player_controller.gd) e expandir.
- **Risco:** Atualizar docs massivamente sem quebrar referências. Mitigação: editar em bloco, validar links.

## Phase 2 — Plan (sequencial, um ticket por item)
1. **T028a** — Limpar TODOs de código (`graph/types.py`, `synthesizer.py`, `brainstorm.py`)
2. **T028b** — Sincronizar `ROADMAP.md`, `DESIGN.md`, `REQUIREMENTS.md` com realidade
3. **T028c** — Parser de grafo Mermaid mínimo em `graph/types.py` (substituir placeholder)
4. **T028d** — Build data-driven: templates Jinja2 usam dados dos grafos (começar por mechanic)
5. **T028e** — Personas com LLM real opcional (flag `--llm`, fallback heurísticas) — fecha T005

Cada sub-item: ticket próprio → Plan → Build → Verify → Review → Learn → commit + push.

## Acceptance Criteria
- [ ] Zero ocorrências de "placeholder", "TODO: In production", "TODO: LLM" no `src/`
- [ ] `graph/types.py` tem parser funcional (não comment)
- [ ] `ROADMAP.md`, `DESIGN.md`, `REQUIREMENTS.md` reflectem estado real (✅/⚠️ honesto)
- [ ] `build` varia pelo menos `player_controller.gd` a partir do grafo `mechanic`
- [ ] `brainstorm --llm` opcional funciona (ou documentado como futuro)
- [ ] `make check` verde em cada passo
- [ ] Commits atómicos com diffstory

## Falsifier
Se após T028d o `player_controller.gd` gerado for *idêntico* para grafos `mechanic` diferentes, o build não é data-driven.
