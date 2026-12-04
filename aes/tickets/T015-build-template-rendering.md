# T015 — Implementar renderização de templates build.py → projeto Godot

- **Status:** Backlog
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

## Acceptance Criteria

- [ ] `aes-game build` renderiza templates e gera project.godot + scenes/ + scripts/.
- [ ] Build exige graphs válidos (graph validate --all passa primeiro).
- [ ] Teste unitário cobre geração de projeto em tmp_path.
- [ ] `make lint`, `make format-check`, `make type-check`, `make test`, `make check` verdes.
- [ ] Commit e push para `origin/master`.

## Falsifier

`aes-game build` produz um diretório com project.godot, scenes/ e scripts/ a partir de graphs/ + assets/manifest.yaml válidos.
