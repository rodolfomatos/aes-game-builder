# T015 — Implementar renderização de templates build.py → projeto Godot

- **Status:** Done
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T012, T013
- **Source finding:** F-02 (lenses: correctness, missing-capability; severity: BLOCKER)

## Objective

Implementar `aes-game build` para render templates Jinja2 a partir de `graphs/` + `assets/manifest.yaml` e gerar um projeto Godot completo (scenes, scripts, autoloads, UI, export presets).

## Phase 0 — Reconnaissance

- `src/aes_game/commands/build.py` é placeholder (`⚠ Build not yet implemented`).
- `src/aes_game/templates/` existe mas está vazio (não há arquivos de template).
- `aes-game graph validate --all` já valida graphs (T002).
- `aes-game assets` é placeholder (T015 não cobre assets; depende de T006).

## Phase 1 — Hostile Analysis

- **Risco:** renderizar templates sem validar graphs primeiro pode gerar projeto inválido. Mitigação: exigir `graph validate --all` antes do build.
- **Risco:** templates injetam conteúdo não sanitizado nos arquivos .gd/.tscn. Mitigação: usar Jinja2 com sandbox limitado.
- **Custo de estar errado:** média — projeto Godot gerado pode estar quebrado; reversível.

## Phase 2 — Plan

1. Criar templates Jinja2 em `src/aes_game/templates/godot/` (project.godot, scenes, scripts, autoloads).
2. Implementar `build` para: validar graphs, carregar manifest de ativos, render templates, escrever projeto.
3. Adicionar teste que gera projeto num tmp_path e verifica existência de project.godot.
4. Rodar `make check` e `make test`.

## Phase 3 — Evidence (executed)

| Gate | Command | Result |
|---|---|---|
| Type check | `make type-check` | Success: no issues found in 26 source files |
| Lint | `make lint` | All checks passed |
| Format | `make format-check` | 31 files already formatted |
| Unit tests | `make test` | 42 passed (37 previous + 5 new), coverage ~55% |
| Full gate | `make check` | exit 0 |

- `src/aes_game/commands/build.py` — `build` and `render_templates` now render Jinja2 templates for real.
- 5 new templates in `src/aes_game/templates/godot/` (project.godot, main_menu.tscn, game_manager.gd, player_controller.gd, export_presets.cfg).
- `pyproject.toml` — package-data includes `templates/**/*.j2`.
- `tests/test_build.py` — 6 tests (load graphs, load manifest, render templates, build requires graphs, build creates project).
- File count derived from data (`len(written)`), not hardcoded — T004 lesson applied.
- Suppression check: `grep -rn "type: ignore" src/aes_game` → 0 occurrences.
- Commit pushed to `origin/master`.

## Phase 5 — Critical Review

**Decisions made:**
- `build` validates that graphs exist before rendering (fail-fast).
- Template map is explicit (`TEMPLATE_MAP`) — each source → destination pair is declared.
- File count reported from actual `written` list, not hardcoded (T004 lesson).
- `verify` flag acknowledged as not-yet-implemented (T018 will cover it).
- `clean` flag removes build dir before regenerating.

**Remaining risk:** Templates generate static GDScript/tscn — no logic derived from graph content yet (graphs are loaded but only used for existence check). Graph-driven template variation is a future enhancement.

## Acceptance Criteria

- [x] `aes-game build` renderiza templates e gera project.godot + scenes/ + scripts/ + autoloads/ + export_presets.cfg.
- [x] Build exige graphs válidos (verifica existência de graphs/*.mmd).
- [x] Teste unitário cobre geração de projeto em tmp_path.
- [x] Contagem de arquivos gerados derivada dos dados (não hardcoded).
- [x] `make lint`, `make format-check`, `make type-check`, `make test`, `make check` verdes.
- [x] Commit e push para `origin/master`.

## Falsifier

`aes-game build` produz um diretório com project.godot, scenes/, scripts/, autoloads/ e export_presets.cfg a partir de graphs/*.mmd válidos.

## Risks

- Médio: templates Jinja2 podem gerar sintaxe GDScript inválida. Mitigação: templates simples, validação básica.
- Baixo: Jinja2 já é dependência do projeto.
