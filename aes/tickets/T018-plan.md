# T018 — Plan: Implementar verificação de pipeline AES de 5 fases com gates

- **Ticket:** T018
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T001, T015, T017

## Objective

Implementar `aes-game verify --phase all` para executar o pipeline AES completo (Plan→Build→Verify→Review→Learn) com gates BLOCKER em cada fase, reportando PASS/FAIL e código de saída apropriado.

## Design Decisions

1. **`commands/verify.py`** — já existe como placeholder. Implementar cada fase chamando o comando real correspondente.
2. **Cada fase tem um gate BLOCKER** verificado com comando real:
   - PLAN → verificar hostile analysis e kanban (arquivos existem)
   - BUILD → verificar templates renderizados (build output existe)
   - VERIFY → rodar `make test` + graph-check
   - REVIEW → rodar hostile-lint + verificar simplicidade
   - LEARN → verificar shadow docs + kanban atualizado
3. **Código de saída != 0** se qualquer fase falhar.
4. **`aes/pipeline.py`** — já existe com orquestração de fases. Pode ser usado ou o verify.py pode ser independente.
5. **Mocks nos testes** — sem executar comandos reais no CI; mockar subprocess.

## Files to touch

- `src/aes_game/commands/verify.py` — implementar verify command para real
- `tests/test_verify_command.py` — novo (mock subprocess)
- `aes/tickets/T018-aes-pipeline-verify.md` — marcar Phase 3/5
- `aes/shadow/learn/` — shadow doc de aprendizado (se houver lição)

## Acceptance Criteria

- [ ] `aes-game verify --phase all` executa as 5 fases e reporta PASS/FAIL.
- [ ] Cada fase tem gate BLOCKER verificado com comando real.
- [ ] Código de saída != 0 se qualquer fase falhar.
- [ ] `make lint`, `make format-check`, `make type-check` verdes em arquivos alterados.
- [ ] Commit e push para `origin/master`.

## Falsifier

`aes-game verify --phase all` executa todas as 5 fases com gates reais e sai com código != 0 se alguma falhar.

## Risks

- Média: verify pode chamar comandos que demoram (make test). Mitigação: timeout, opção --lenient.
- Baixa: gates que não são realmente verificados. Mitigação: cada gate chama comando real.
