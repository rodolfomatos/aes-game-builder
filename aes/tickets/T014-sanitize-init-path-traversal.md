# T014 — Sanitizar name e output em init.py para prevenir path traversal

- **Status:** Backlog
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T001
- **Source finding:** F-01 (lenses: security, correctness; severity: BLOCKER)

## Objective

Sanitizar os parâmetros `name` e `output` do comando `aes-game init` para prevenir path traversal (escrita de arquivos fora do diretório alvo) e inicialização de git em locais inesperados.

## Phase 0 — Reconnaissance

- `src/aes_game/commands/init.py:481`: `project_dir = output / name.lower().replace(" ", "-")` — não há validação de `..` nem de caminhos absolutos fora de `output`.
- `src/aes_game/commands/init.py:_init_git`: executa `git init`/`git add -A`/`git commit` no `project_dir` sem validar se está dentro de `output`.
- `tests/` não cobre `init` com nomes maliciosos.

## Phase 1 — Hostile Analysis

- **Risco:** um atacante (ou usuário descuidado) passando `name="../evil"` poderia fazer o `init` escrever arquivos fora do diretório alvo e até inicializar um repositório git em locais sensíveis.
- **Decisão:** rejeitar nomes que contenham `..`, `/`, `\` ou que resultem em caminho fora de `output`; resolver `output` para caminho absoluto e verificar que `project_dir` está dentro dele.
- **Custo de estar errado:** alta — escrita arbitrária de arquivos no sistema.

## Phase 2 — Plan

1. Adicionar função `_sanitize_project_name(name)` que rejeita caracteres perigosos.
2. Resolver `output` para caminho absoluto com `Path.resolve()`.
3. Verificar que `project_dir` está dentro de `output` (usando `Path.is_relative_to` ou equivalente).
4. Se a validação falhar, `typer.Exit(code=1)` com mensagem clara.
5. Adicionar teste que tenta init com `../traversal` e verifica que não cria nada fora do alvo.
6. Rodar `make check` e `make test`.

## Acceptance Criteria

- [ ] `aes-game init "../evil" --output /tmp/alvo` sai com código != 0 e não cria nada fora de /tmp/alvo.
- [ ] `aes-game init "Meu Jogo" --output /tmp/alvo` cria /tmp/alvo/meu-jogo/ normalmente.
- [ ] Teste unitário cobre path traversal.
- [ ] `make lint`, `make format-check`, `make type-check`, `make test`, `make check` verdes.
- [ ] Commit e push para `origin/master`.

## Falsifier

`init` cria o projeto apenas dentro do diretório `output` informado, nunca escreve acima dele, e rejeita nomes com `..` ou caminhos que escapem de `output`.
