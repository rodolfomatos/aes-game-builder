# Requirements

## Functional (v1.0 — Dezembro 2026)

- [x] CLI entry point (`aes-game --help`) — 7 subcommands registados e funcionais
- [x] AES project structure (kanban, tickets, shadow docs, hooks) para esta ferramenta
- [x] `aes-game brainstorm` — 8 personas, síntese, deteção de conflitos, análise hostil, 6 grafos Mermaid
- [x] `aes-game graph validate --all` — valida todos os 6 tipos de grafo em `graphs/`
- [x] `aes-game graph render --input file.mmd --format svg|png` — renderiza via Playwright
- [x] `aes-game init "Nome" --genre platformer` — cria projeto Godot 4.x + estrutura AES completa
- [x] `aes-game assets discover` — scraping real itch.io (Playwright, rate limit ≥2 s, robots.txt), catálogo SQLite, licenças por heurística de texto, manifest
- [x] `aes-game assets download` — fluxo real `/purchase` → "No thanks" → botão JS capturado como Download Playwright; URLs diretas via HTTP
- [x] `aes-game assets verify` — validação de licenças no manifest (gate BLOCKER)
- [x] `aes-game build` — renderização de templates Jinja2 → projeto Godot (project.godot, scenes/, scripts/, export_presets.cfg)
- [x] `aes-game test` — Playwright (web) + Godot headless, categorias: smoke, mechanic, progression, accessibility, performance, ux
- [x] `aes-game test ux` — validação FC-1..FC-9 real
- [x] `aes-game verify --phase all` — pipeline AES 5 fases com gates BLOCKER (Plan/Build/Verify/Review/Learn)

## Non-Functional

- Performance: 60 FPS em hardware de 5 anos (para jogos gerados)
- Acessibilidade: WCAG AA (para jogos gerados)
- Tempo de carregamento: < 3s em 3G (web, para jogos gerados)
- Engine: Godot 4.3+
- Ativos: apenas CC0, CC-BY, MIT, OGA-BY (com rastreamento de licença no manifest)

## Constraints

- Não gerar jogos para motores além do Godot em v1.
- Não hospedar serviço web ou backend multijogador.
- Não gerar ativos 3D (foco em pixel art 2D / vetor da itch.io).
- Não substituir o design de jogos humano — acelera e estrutura o processo.
- Nunca raspar a itch.io sem respeitar `robots.txt` e rate limits (mínimo 2s entre requisições).
- Nunca gerar jogos com ativos sem licença CC0/CC-BY/MIT/OGA-BY sem rastreamento explícito de licença.
- Nunca pular validação de fase AES (plan → build → verify → review → learn) para jogos gerados.

## Work in Progress (pós-v1.0)

- [ ] Templates Jinja2 data-driven a partir dos grafos (T028d) — hoje são estáticos
- [ ] LLM real nas personas opcional (T005) — hoje heurísticas determinísticas
- [ ] Invocação paralela de personas (T014)
- [ ] Regressão visual (screenshots Playwright + comparação)
- [ ] Integração Godot/Playwright via MCP (T049, T050)
- [ ] Jogos de exemplo: platformer, puzzle, educacional (T054)
- [ ] Otimização: cache, paralelismo, resume de download (T056)
