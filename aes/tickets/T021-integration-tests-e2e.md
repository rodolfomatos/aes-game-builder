# T021 — Adicionar testes de integração end-to-end para o pipeline completo

- **Status:** Backlog
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T015, T016, T017, T018, T019
- **Source finding:** F-08 (lenses: tests; severity: MAJOR)

## Objective

Adicionar testes de integração que exercitem o pipeline completo (init → brainstorm → build → test → verify) gerando um projeto completo e validando com `godot --check-only` (quando disponível) ou verificação estrutural.

## Phase 0 — Reconnaissance

- `tests/` não contém testes de integração end-to-end.
- Cada comando é testado isoladamente (se testado).
- Não há teste que gere um projeto completo e valide a estrutura resultante.

## Phase 1 — Hostile Analysis

- **Risco:** testes de integração são lentos e frágeis. Mitigação: usar tmp_path, mocks para rede/navegador, e verificar estrutura de arquivos em vez de executar Godot real.
- **Risco:** dependência de ferramentas externas (Godot, Playwright) não instaladas no CI. Mitigação: pular ou mockar quando não disponíveis.
- **Custo de estar errado:** baixa — teste de integração falho não bloqueia desenvolvimento; ajustável.

## Phase 2 — Plan

1. Criar `tests/test_integration.py` com teste de pipeline completo.
2. Teste: init projeto em tmp_path → brainstorm → build → verifica estrutura (project.godot, scenes/, scripts/, graphs/, docs/, aes/).
3. Mock para brainstorm (output placeholder) e build (renderização real de templates).
4. Pular se Godot não estiver instalado.
5. Rodar `make check` e `make test`.

## Acceptance Criteria

- [ ] Existe pelo menos um teste de integração end-to-end.
- [ ] Teste gera projeto via init e valida estrutura de arquivos.
- [ ] Teste usa mock para componentes externos (rede, navegador, Godot).
- [ ] `make lint`, `make format-check`, `make type-check`, `make test`, `make check` verdes.
- [ ] Commit e push para `origin/master`.

## Falsifier

Existe pelo menos um teste de integração que gera um projeto via `aes-game init` e valida a estrutura de arquivos resultante.
