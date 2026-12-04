# T013 — Busca autônoma no GitHub para projetos externos (Fase 2 do catálogo)

- **Status:** Done
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T012

## Objective

Quando `suggest_for_concept` não encontrar correspondência no catálogo estático, o AES deve buscar no GitHub (via browse/playwright) projetos que possam ser úteis, avaliar e **propor** — nunca instalar sem confirmação humana. As propostas devem incluir: nome, repo, licença, tipo provável, versão Godot compatível (se houver), o que produz, e um motivo da proposta.

## Phase 0 — Reconnaissance

- `src/aes_game/asset_sources.py` tem `suggest_for_concept` que retorna `[]` quando não há match.
- `src/aes_game/personas/synthesizer.py` já chama `suggest_for_concept` e anexa secção ao docs quando há sugestões.
- `browse` tools disponíveis via OpenCode; `.opencode/config.json` tem MCP playwright.
- GitHub busca pública sem token é rate-limited; respeitar `robots.txt` e rate limits (CLAUDE.md).
- Nenhuma chave de API pode ser commitada (CLAUDE.md: never commit secrets).

## Phase 1 — Hostile Analysis

- **Risco legal:** propor projetos com licença incompatível (ex. GPL) para jogo comercial. Mitigação: capturar licença do repo GitHub quando disponível; marcar como `license: unknown` se não puder ser determinada; exigir confirmação humana.
- **Risco de qualidade:** repositórios abandonados/incompatíveis com Godot 4.3. Mitigação: status `candidate` (não verificado); não marcar como `verified` sem uso real.
- **Risco de segurança:** nunca baixar/instalar automaticamente. Mitigação: apenas proposta com link; instalação requer ação humana explícita.
- **Risco de rate limit:** busca no GitHub sem token limitada. Mitigação: poucas pesquisas, apenas quando catálogo está vazio para o conceito.
- **Assumption:** busca proposta-only é suficiente; nenhuma alteração no projeto gerado sem confirmação humana.

## Phase 2 — Plan

1. Criar função `search_github(query)` em `asset_sources.py` usando `browse` para pesquisar no GitHub.
2. Extrair de cada resultado: nome, repo, licença (da página ou API), descrição.
3. Normalizar resultado para o mesmo formato de entrada do catálogo (`id`, `name`, `type`, `repo`, `license`, `godot_versions`, `produces`, `install_hint`, `status=candidate`).
4. Integrar no `synthesizer.py`: quando `suggest_for_concept` retornar `[]`, chamar `search_github` com palavras-chave do conceito.
5. Adicionar testes mockados (sem rede) para `search_github`.
6. `make check` verde; commit e push.

## Phase 3 — Evidence (executed)

| Gate | Command | Result |
|---|---|---|
| Type check | `make type-check` | Success: no issues found in 25 source files |
| Lint | `make lint` | All checks passed |
| Format | `make format-check` | 31 files already formatted |
| Unit tests | `make test` | 34 passed (24 previous + 10 new), coverage ~55% |
| Full gate | `make check` | exit 0 |

- `search_github` added to `asset_sources.py` — uses unauthenticated GitHub Search API, returns proposals only (status `candidate`, license `unknown` when not reported).
- `synthesizer.py` calls `search_github` as fallback when `suggest_for_concept` returns empty.
- `tests/test_asset_sources.py` — 10 new tests (search_github proposals, network failure, unknown license, synthesizer fallback integration).
- Suppression check: `grep -rn "type: ignore" src/aes_game` → 0 occurrences.
- Commit pushed to `origin/master`.

## Phase 5 — Critical Review

**Decisions made:**
- Unauthenticated GitHub Search API (rate-limited, ~10 req/hour) — no token committed, respects CLAUDE.md secret rule.
- Proposals only: `status=candidate`, `install_hint="review manually before installing"` — nothing installed without human confirmation.
- License captured from GitHub API SPDX id when available, else `"unknown"`.
- `godot_versions` and `produces` left empty for GitHub results (unknown without repo inspection); reviewer refines.

**Remaining (future follow-up):**
- Human confirmation workflow before any installation (`aes-game add <id>` command).
- Repo inspection to fill `godot_versions`/`produces` for GitHub results.

## Acceptance Criteria

- [x] `search_github` exists and returns proposals (does not install).
- [x] `synthesizer` calls `search_github` when catalogue is empty for the concept.
- [x] Proposals include license (or `unknown`) and status `candidate`.
- [x] Tests mockados para busca sem rede passam.
- [x] `make lint`, `make format-check`, `make type-check`, `make test`, `make check` verdes.
- [x] Commit e push para `origin/master`.
