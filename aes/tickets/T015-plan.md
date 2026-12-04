# T015 — Plan: Implementar renderização de templates build.py → projeto Godot

- **Ticket:** T015
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T012, T013 (asset_sources catálogo), T014 (init sanitização)

## Objective

Implementar `aes-game build` para render templates Jinja2 a partir de `graphs/` + `assets/manifest.yaml` e gerar um projeto Godot completo (project.godot, scenes/, scripts/, autoloads/, assets/, export_presets.cfg).

## Design Decisions

1. **Templates Jinja2** em `src/aes_game/templates/godot/`:
   - `project.godot.j2` — configuração do projeto Godot
   - `scenes/main_menu.tscn.j2` — cena do menu principal
   - `scripts/autoloads/game_manager.gd.j2` — autoload global
   - `scripts/components/player_controller.gd.j2` — controlador do jogador
   - `export_presets.cfg.j2` — presets de exportação

2. **Fluxo do `build`:**
   a. Validar que `graphs/*.mmd` existem e são válidos (chamar `graph validate --all` logicamente).
   b. Carregar `assets/manifest.yaml` se existir.
   c. Render cada template com dados dos graphs + assets.
   d. Escrever arquivos no diretório do projeto Godot.
   e. Reportar quantos arquivos foram gerados (derivado dos dados, não hardcoded — lição de T004).

3. **Não instalar nada automaticamente** — apenas gerar arquivos no diretório alvo.

4. **mytypy strict** — todas as funções tipadas, nenhum `type: ignore`.

## Files to touch

- `src/aes_game/templates/godot/project.godot.j2` — novo
- `src/aes_game/templates/godot/scenes/main_menu.tscn.j2` — novo
- `src/aes_game/templates/godot/scripts/autoloads/game_manager.gd.j2` — novo
- `src/aes_game/templates/godot/scripts/components/player_controller.gd.j2` — novo
- `src/aes_game/templates/godot/export_presets.cfg.j2` — novo
- `src/aes_game/commands/build.py` — implementar renderização real
- `tests/test_build.py` — novo teste (renderização em tmp_path)
- `pyproject.toml` — garantir que `*.j2` esteja em package-data
- `aes/tickets/T015-build-template-rendering.md` — marcar Phase 3/5
- `aes/shadow/learn/` — shadow doc de aprendizado (se houver lição)

## Acceptance Criteria

- [ ] `aes-game build` renderiza templates e gera project.godot + scenes/ + scripts/ + autoloads/ + export_presets.cfg.
- [ ] Build exige graphs válidos (verifica existência de graphs/*.mmd).
- [ ] Teste unitário cobre geração de projeto em tmp_path.
- [ ] Contagem de arquivos gerados derivada dos dados (não hardcoded).
- [ ] `make lint`, `make format-check`, `make type-check`, `make test`, `make check` verdes.
- [ ] Commit e push para `origin/master`.

## Falsifier

`aes-game build` produz um diretório com project.godot, scenes/, scripts/, autoloads/ e export_presets.cfg a partir de graphs/*.mmd válidos.

## Risks

- Médio: templates Jinja2 podem gerar sintaxe GDScript inválida. Mitigação: templates simples, validação básica.
- Baixo: Jinja2 já é dependência do projeto.
