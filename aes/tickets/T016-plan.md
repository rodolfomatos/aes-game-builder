# T016 — Plan: Implementar scraping real da itch.io + catálogo + verificação de licença

- **Ticket:** T016
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T006, T012 (catálogo asset_sources)

## Objective

Implementar `aes-game assets discover/download/verify` para buscar ativos reais na itch.io, filtrar por licença (CC0/CC-BY/MIT/OGA-BY), baixar para `assets/sprites/`, `audio/`, `fonts/`, registrar no catálogo SQLite e gerar `assets/manifest.yaml`.

## Design Decisions

1. **Playwright real** para scraping da itch.io (renderizado em JS).
2. **robots.txt compliance** — verificar `https://itch.io/robots.txt` antes de qualquer scraping.
3. **Rate limit** — mínimo 2s entre requisições (CLAUDE.md), `MAX_CONCURRENT=3`.
4. **Nenhuma requisição real nos testes** — mock de Playwright/page.
5. **Licenças permitidas:** CC0, CC-BY, MIT, OGA-BY apenas.
6. **Catálogo SQLite** existente (`scraping/catalog.py`) — já tipado (T004).
7. **`assets verify`** — checa licenças no manifest, rejeita não-permissivas.
8. **Nada instalado automaticamente** — apenas downloads para o diretório do projeto.

## Files to touch

- `src/aes_game/scraping/itch.py` — conectar à itch.io real (robots.txt, rate limit, busca, extração de metadados)
- `src/aes_game/commands/assets.py` — implementar discover/download/verify reais
- `src/aes_game/scraping/catalog.py` — já existe, pode precisar de pequenos ajustes
- `src/aes_game/scraping/license.py` — já existe, pode precisar de pequenos ajustes
- `tests/test_itch.py` — novo teste com mock de Playwright (sem rede real)
- `tests/test_assets_command.py` — novo teste para comandos assets
- `aes/tickets/T016-itchio-scraping-real.md` — marcar Phase 3/5
- `aes/shadow/learn/` — shadow doc de aprendizado (se houver lição)

## Acceptance Criteria

- [ ] `aes-game assets discover --tags platformer` busca ativos reais (mock no teste).
- [ ] `aes-game assets verify` rejeita ativos com licença não-permissiva.
- [ ] `itch.py` respeita robots.txt e rate limit ≥2s.
- [ ] Testes usam mock de Playwright (sem requisições reais à itch.io).
- [ ] `make lint`, `make format-check`, `make type-check`, `make test`, `make check` verdes.
- [ ] Commit e push para `origin/master`.

## Falsifier

`aes-game assets discover` busca e filtra ativos reais da itch.io; `aes-game assets verify` rejeita licenças não-permissivas; robots.txt e rate limit são respeitados.

## Risks

- Alta: scraping sem rate limit pode ser bloqueado pela itch.io. Mitigação: MIN_DELAY=2.0, robots.txt compliance.
- Alta: baixar ativos com licença não-permissiva. Mitigação: filtrar estritamente por CC0/CC-BY/MIT/OGA-BY.
- Média: itch.io pode mudar sua estrutura HTML. Mitigação: seletores CSS específicos, fallback graceful.
- Baixa: rede não disponível no CI. Mitigação: testes com mock.
