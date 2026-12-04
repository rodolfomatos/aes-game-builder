# T019 — Plan: Implementar geração de Mermaid graphs a partir do brainstorming

- **Ticket:** T019
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T012, T013

## Objective

Implementar `aes-game graph generate` para sintetizar 6 grafos Mermaid (mechanic, progression, asset, narrative, economy, ux) a partir do output do brainstorming e gravar em `graphs/*.mmd`.

## Design Decisions

1. **`commands/graph.py`** — já existe com `generate` como placeholder. Implementar para ler output do brainstorming (docs/VISION.md, PERSONAS.md, graph fragments) e sintetizar 6 grafos Mermaid válidos.
2. **Graph types**: mechanic, progression, asset, narrative, economy, ux — cada um com um template base.
3. **Fragments from brainstorming**: cada persona produz graph_fragments que são agregados nos gráficos finais.
4. **`graph validate --all`** após gerar para garantir que os gráficos são válidos (reutilizar T002).
5. **Mocks nos testes** — sem exigir brainstorming real; testar com fragmentos sintéticos.
6. **Nada instalado automaticamente** — apenas gravar arquivos graphs/*.mmd.

## Files to touch

- `src/aes_game/commands/graph.py` — implementar `generate` para real
- `tests/test_graph_generate.py` — novo (testar geração de graphs)
- `aes/tickets/T019-graph-generation.md` — marcar Phase 3/5
- `aes/shadow/learn/` — shadow doc de aprendizado (se houver lição)

## Acceptance Criteria

- [ ] `aes-game graph generate` produz graphs/*.mmd válidos.
- [ ] `graph validate --all` passa após o generate.
- [ ] Teste unitário cobre geração + validação.
- [ ] `make lint`, `make format-check`, `make type-check` verdes em arquivos alterados.
- [ ] Commit e push para `origin/master`.

## Falsifier

`aes-game graph generate` produz arquivos graphs/*.mmd que passam em `graph validate --all`.

## Risks

- Baixa: graph generation usa templates estáticos com fragmentos dos personas.
- Baixa: graph validate já funciona (T002).
