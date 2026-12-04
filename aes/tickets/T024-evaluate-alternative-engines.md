# T024 — Avaliar engines alternativas para a fase pós-v1 (Forma, etc.)

- **Status:** Backlog
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** (none — pós-v1)

## Objective

Avaliar engines alternativas ao Godot para inclusão como suporte opcional na fase pós-v1 do AES Game Builder, conforme backlog (B001: Unity, B002: Phaser/PixiJS). O foco imediato é avaliar o **Forma** e outras engines que possam complementar ou substituir o Godot em cenários específicos, mantendo o AES como "maestro" do pipeline.

## Scope

**In scope:**
- Pesquisar o Forma engine (https://forma.engine ou similar) e outras engines alternativas mencionadas no backlog pós-v1.
- Avaliar: licença, compatibilidade com pipeline AES (brainstorm → graphs → build → test → verify), facilidade de geração via templates, suporte a ativos 2D/3D, comunidade e manutenção.
- Documentar prós/contras de cada engine candidata em `docs/ENGINES_COMPARISON.md` (ou similar).
- Recomendar se deve haver suporte a engines alternativas na v2+ e quais.
- Não instalar nem integrar nenhuma engine alternativa ainda (apenas avaliação e recomendação).

**Out of scope:**
- Implementar suporte a engines alternativas no código (será v2+).
- Migrar o AES Game Builder de Godot para outra engine.

## Phase 0 — Reconnaissance

- `docs/ROADMAP.md` backlog pós-v1: B001 (Unity C#), B002 (Phaser/PixiJS JavaScript).
- O usuário mencionou o Forma engine especificamente.
- Nenhuma documentação existente sobre engines alternativas no repositório.
- `docs/DESIGN.md` (seção "Non-Goals") diz: "Build games for engines other than Godot in v1".

## Phase 1 — Hostile Analysis

- **Risco de escopo:** avaliar engines pode desviar foco da v1 (Godot). Mitigação: este ticket é explicitamente pós-v1, não afeta a v1.
- **Risco de licença:** algumas engines podem ter licenças restritivas (GPL, comercial). Mitigação: registrar licença de cada engine candidata.
- **Risco de manutenção:** engines abandonadas ou com comunidade pequena. Mitigação: avaliar atividade do repositório, últimas releases, issues.
- **Risco de integração:** o pipeline AES (graphs, templates, build, test) está acoplado ao Godot. Adicionar outra engine exige abstração. Mitigação: documentar pontos de acoplamento.

## Phase 2 — Plan

1. Criar `docs/ENGINES_COMPARISON.md` com tabela de engines candidatas (Forma, Unity, Phaser, PixiJS, etc.).
2. Para cada engine: licença, versão, status de manutenção, suporte a ativos, compatibilidade com pipeline AES, prós/contras.
3. Recomendar quais engines avaliar profundamente na v2+.
4. Criar ticket de follow-up para implementação (se recomendado).
5. Commit e push.

## Acceptance Criteria

- [ ] `docs/ENGINES_COMPARISON.md` existe com comparação de engines alternativas.
- [ ] Forma engine está incluído na comparação.
- [ ] Cada engine tem: licença, status de manutenção, prós, contras, recomendação.
- [ ] Recomendação clara sobre suporte a engines alternativas na v2+.
- [ ] `make lint`, `make format-check`, `make type-check` verdes (docs não afetam tests).
- [ ] Commit e push para `origin/master`.

## Falsifier

A comparação não recomenda nenhuma engine alternativa sem avaliar licença, manutenção e compatibilidade com o pipeline AES.

## Risks

- Baixo: avaliação documental, sem alteração de código.
- Mitigação: manter claro que é pós-v1, não afeta a v1.
