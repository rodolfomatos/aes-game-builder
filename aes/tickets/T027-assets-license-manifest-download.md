# T027 — itch.io: licenças reais, manifest e download funcional

- **Status:** Done
- **Evidence:** `make check` verde; `discover --tags platformer --max 3` → 3 candidatos, 1 CC0 aceite, 2 rejeitados; `download` real de um `.rar` (42 477 bytes) via Playwright.
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-05
- **Mode:** AES-standard
- **Depends on:** T006, T016

## Objective
Fechar o fluxo real de assets: `discover` deve devolver ativos com licença detetada na página
do ativo, gravar `assets/manifest.yaml`, e `download`/`verify` devem operar sobre esse manifest.
Corrigir a regressão de `_detect_license` que deixou `make test` vermelho.

## Phase 0 — Reconnaissance
- `search_assets` extrai cards mas nunca chama `get_asset_details`, logo `license="unknown"`.
- `discover` chama `search_itch_assets_sync(licenses=None)` e depois filtra; como tudo é
  `unknown`, `compliant` fica sempre a 0. (Sintoma reportado pelo utilizador.)
- `discover` grava `catalog.db` mas **não** grava `assets/manifest.yaml`; `download` e `verify`
  leem o manifest → cadeia quebrada.
- `_detect_license_from_text` devolve `"unknown"` minúsculo, mas `tests/test_scraping_itch.py`
  fixa `"Unknown"` → `test_detect_license` falha. Regressão introduzida na T006.
- `_detect_license_from_text` usa substring `"mit"` → falsos positivos (`submit`, `permit`,
  `limited`, `transmit`). Precisa de word-boundary.
- `_get_asset_details` abre um browser novo por ativo → lento; precisa reutilizar um browser.

## Phase 1 — Hostile Analysis
- **Risco:** enriquecer 50 páginas a 2 s = 100 s+. Mitigação: parar assim que houver
  `max_results` ativos compatíveis; `enrich_limit` configurável.
- **Risco:** falsos positivos de licença (ex.: "MIT" dentro de "submit") fazem aceitar ativos
  não conformes. Mitigação: regex com `\b`, ordem de prioridade e só primeiras N linhas.
- **Risco:** atribuição perdida. Mitigação: manifest guarda `author`, `author_url`, `page_url`.
- **Risco:** download direto da itch.io exige interação (modal pay-what-you-want). Mitigação:
  extrair o link `/file/...` quando existir; caso contrário registar `download_url` da página e
  falhar de forma explícita e honesta, sem inventar ficheiros.
- **Risco:** quebrar test vectors. Mitigação: não alterar testes; alinhar implementação ao
  contrato existente (`"Unknown"`).

## Phase 2 — Plan
1. `_detect_license_from_text`: word-boundary, prioridade CC-BY-SA > CC-BY > CC0, `"Unknown"`.
2. `search_assets(enrich=True, max_results=..., licenses=...)`: reutiliza um browser, enrich
   sequencial com rate limit, filtra por licença e para cedo.
3. `discover`: passar licenças permitidas ao scraper e escrever `assets/manifest.yaml`.
4. `download`: usar `download_url` do manifest; documentar limite quando a itch.io exige
   interação.
5. Testes unitários novos (mock, sem rede) para enrichment/filtro/manifest.
6. `make check` verde; commit + push.

## Acceptance Criteria
- [x] `test_detect_license` passa (contrato `"Unknown"` restaurado).
- [x] `search_assets` com `licenses=["CC0"]` devolve apenas ativos cuja licença detetada é CC0.
- [x] `discover` escreve `assets/manifest.yaml` com os ativos compatíveis e as suas autorias.
- [x] `download` lê o manifest e tenta descarregar; URLs em falta são reportadas, não inventadas.
- [x] Testes novos cobrem deteção de licença e wiring do manifest (sem rede).
- [x] `make lint`, `make format-check`, `make type-check`, `make test` verdes.
- [x] Commit e push.

## Falsifier
Se `aes-game assets discover --tags platformer --licenses CC0` produzir um manifest cujas
licenças foram todas detetadas como CC0 **sem** visitar as páginas dos ativos, a implementação
falhou (estaria a inventar licenças a partir dos cards).

## Diffstory

### O que mudou
- `src/aes_game/scraping/itch.py` (ficheiro crítico, alteração sinalizada):
  - `_detect_license_from_text`: regex com word-boundaries e prioridade
    `CC-BY-SA > OGA-BY > CC-BY > CC0 > MIT > GPL`; devolve `Unknown` quando incerto.
  - Novo `_enrich_asset_on_page` (reutiliza uma página) e `_enrich_assets` (browser único,
    rate-limited, limite de páginas). `search_assets` ganhou `enrich`, `max_results`,
    `enrich_limit`; filtra licenças após enriquecer.
  - Novo `download_asset` / `download_itch_asset_sync`: fluxo real
    `/purchase` → "No thanks" → botão JS → evento `Download` do Playwright.
  - `file_formats` deixou de usar `[class*='format']` (capturava descrições inteiras).
- `src/aes_game/commands/assets.py`: `discover` grava `assets/manifest.yaml` com autor/URL;
  `download` faz HTTP direto para ficheiros reais e fallback Playwright quando só há página.
- `src/aes_game/commands/verify.py`: gate VERIFY usa `sys.executable` (venv) e timeout
  configurável (`AES_VERIFY_TIMEOUT`, default 900 s) em vez de `python3` + 60 s impossíveis.
- `src/aes_game/commands/brainstorm.py`, `src/aes_game/testing/playwright_runner.py`:
  correções de narrowing para `mypy --strict` (sem alterar comportamento).
- `tests/test_t027_assets_manifest.py`: 8 testes offline (deteção, manifest, routing).
- Docs: `SKILL.md`, `README.md`, `docs/DESIGN.md`, `docs/REQUIREMENTS.md` atualizados;
  kanban + shadow doc de aprendizagem.

### Porquê
O utilizador reportou "0 assets reais": os cards da itch.io não têm licença, o scraper nunca
visitava a página do ativo e `discover` não escrevia manifest, pelo que `download`/`verify`
liam um ficheiro inexistente.

### O que não foi tocado
- `init.py`, `personas/registry.py`, `graph/validators.py`, `docs/QUALITY_GATES.md`,
  `.aes/hooks/pre-commit.sh`.
- Limiares de cobertura e gates de CI (não enfraquecidos).
- Test vectors existentes (o contrato `"Unknown"` foi restaurado, não alterado).

### Riscos remanescentes
- A licença é heurística de texto: descrições ambíguas podem falhar para `Unknown` (rejeitado)
  ou, em casos raros, escolher a licença mais específica mencionada, não a do pacote inteiro.
- `download` obtém o primeiro ficheiro do pacote; packs multi-ficheiro exigem extração manual.
- Ativos pagos não são descarregados (sem `direct_download_btn`).
