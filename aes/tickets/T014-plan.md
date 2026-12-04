# T014 — Plan: Sanitizar name e output em init.py para prevenir path traversal

- **Ticket:** T014
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T001

## Objective

Sanitizar os parâmetros `name` e `output` do comando `aes-game init` para prevenir path traversal (escrita de arquivos fora do diretório alvo) e inicialização de git em locais inesperados.

## Design Decisions

1. **Validação de `name`:** rejeitar nomes que contenham `..`, `/`, `\`, ou que sejam vazios após strip. Nomes válidos contêm apenas alfanuméricos, hífen, underline e ponto.
2. **Resolução de `output`:** converter para caminho absoluto com `Path.resolve()`.
3. **Verificação de contenção:** verificar que `project_dir = output / sanitized_name` está dentro de `output` usando `Path.is_relative_to()` (Python 3.9+).
4. **Falha:** se a validação falhar, `typer.Exit(code=1)` com mensagem clara em vermelho.
5. **`_init_git`:** só executar se `project_dir` estiver dentro de `output` (já garantido pela validação anterior).

## Files to touch

- `src/aes_game/commands/init.py` — adicionar `_sanitize_project_name`, validar `output` e `project_dir` antes de criar qualquer arquivo.
- `tests/test_init.py` — novo teste para path traversal (nome `../evil`, nome normal, output absoluto).
- `aes/tickets/T014-sanitize-init-path-traversal.md` — marcar Phase 3/5 com evidências.

## Acceptance Criteria

- [ ] `aes-game init "../evil" --output /tmp/alvo` sai com código != 0 e não cria nada fora de /tmp/alvo.
- [ ] `aes-game init "Meu Jogo" --output /tmp/alvo` cria /tmp/alvo/meu-jogo/ normalmente.
- [ ] Teste unitário cobre path traversal.
- [ ] `make lint`, `make format-check`, `make type-check`, `make test`, `make check` verdes.
- [ ] Commit e push para `origin/master`.

## Risks

- Baixo: mudança localizada em init.py, reversível.
- Mitigação: testes cobrem o caso de traversal e o caso normal.

## Falsifier

`init` cria o projeto apenas dentro do diretório `output` informado, nunca escreve acima dele, e rejeita nomes com `..` ou caminhos que escapem de `output`.
