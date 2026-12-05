# T006 — Implementar scraping real da itch.io + catálogo + verificação de licença

- **Status:** Done (implementação final em T027)
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-05
- **Mode:** AES-standard
- **Depends on:** T026

## Objective
Implementar `aes-game assets discover/download/verify` para buscar ativos reais da itch.io, filtrar por licença (CC0/CC-BY/MIT/OGA-BY), baixar para `assets/sprites/`, `audio/`, `fonts/`, registrar no catálogo SQLite e gerar `assets/manifest.yaml`.

## Phase 0 — Reconnaissance
- `src/aes_game/scraping/itch.py` existe com implementação quase completa (ItchScraper class, search_assets, _parse_asset_card, etc.)
- `src/aes_game/scraping/catalog.py` existe com AssetCatalog
- `src/aes_game/scraping/license.py` existe com LicenseValidator, validate_license
- `src/aes_game/commands/assets.py` existe com discover/download/verify commands placeholders
- Playwright está instalado no venv

## Phase 1 — Hostile Analysis
- **Risco:** Scraping sem rate limit pode ser bloqueado pela itch.io. Mitigação: MIN_DELAY=2.0 já implementado.
- **Risco:** Baixar ativos com licença não-permissiva. Mitigação: filtrar estritamente por CC0/CC-BY/MIT/OGA-BY.
- **Risco:** itch.io pode mudar estrutura HTML. Mitigação: seletores CSS específicos, fallback graceful.
- **Risco:** Rede não disponível no CI. Mitigação: testes com mock.

## Phase 2 — Plan
1. Testar scraping real com itch.io para verificar se funciona
2. Ajustar seletores CSS se necessário
3. Implementar `assets discover` comando real
4. Implementar `assets download` comando real
5. Implementar `assets verify` comando real
6. Testar tudo
7. Commit e push

## Acceptance Criteria
- [ ] `aes-game assets discover --tags platformer` retorna ativos reais da itch.io
- [ ] `aes-game assets verify` rejeita ativos com licença não-permissiva
- [ ] Rate limiting (≥2s entre requests) implementado
- [ ] Robots.txt compliance implementado
- [ ] `make lint`, `make format-check`, `make type-check` passam
- [ ] Commit e push

## Falsifier
`aes-game assets discover` busca e filtra ativos reais da itch.io; `aes-game assets verify` rejeita licenças não-permissivas.
