# T014 — Sanitizar name e output em init.py para prevenir path traversal

- **Status:** Done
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

## Phase 3 — Evidence (executed)

| Gate | Command | Result |
|---|---|---|
| Type check | `make type-check` | Success: no issues found in 24 source files |
| Lint | `make lint` | All checks passed |
| Format | `make format-check` | 31 files already formatted |
| Unit tests | `make test` | 37 passed (32 previous + 5 new), coverage ~55% |
| Full gate | `make check` | exit 0 |

- `_sanitize_project_name` added to `src/aes_game/commands/init.py`.
- `init` validates `name` (rejects `..`, `/`, `\`, non-alphanumeric) and `output` (resolved to absolute, `project_dir` contained inside).
- `tests/test_init.py` — 5 tests (sanitize valid/invalid, traversal rejection, normal creation, relative output resolution).
- Suppression check: `grep -rn "type: ignore" src/aes_game` → 0 occurrences.
- Commit pushed to `origin/master`.

## Phase 5 — Critical Review

**Decisions made:**
- Sanitization happens before any file is written — fail-fast on invalid names.
- `output` is resolved to absolute path to prevent relative-path tricks.
- `project_dir.relative_to(output_dir)` guarantees containment.
- `_init_git` is only reached after validation passes (defense in depth).

**Remaining risk:** The sanitization regex `[a-z0-9._-]+` is conservative — some valid project names with other characters will be rejected. This is intentional for security; users can rename before running init.

## Acceptance Criteria

- [x] `aes-game init "../evil" --output /tmp/alvo` sai com código != 0 e não cria nada fora de /tmp/alvo.
- [x] `aes-game init "Meu Jogo" --output /tmp/alvo` cria /tmp/alvo/meu-jogo/ normalmente.
- [x] Teste unitário cobre path traversal.
- [x] `make lint`, `make format-check`, `make type-check`, `make test`, `make check` verdes.
- [x] Commit e push para `origin/master`.

## Falsifier

`init` cria o projeto apenas dentro do diretório `output` informado, nunca escreve acima dele, e rejeita nomes com `..` ou caminhos que escapem de `output`.
