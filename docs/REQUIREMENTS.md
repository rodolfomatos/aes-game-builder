# Requirements

## Functional (planned for v1.0)

- [x] CLI entry point (`aes-game --help`) — 7 subcommands registered
- [x] AES project structure (kanban, tickets, shadow docs, hooks) for this tool
- [x] `aes-game brainstorm` — 8 personas, synthesis, conflict detection, hostile analysis, 6 Mermaid graphs (placeholder output)
- [x] `aes-game graph validate --all` — validates all 6 graph types in `graphs/`
- [ ] `aes-game init "Nome" --genre platformer` — cria projeto Godot + estrutura AES (esqueleto; geração real pendente)
- [x] `aes-game assets discover/download/verify` — itch.io scraping real (Playwright, rate limit ≥2 s, robots.txt), catálogo SQLite, licenças por heurística de texto, manifest e download
- [ ] `aes-game build` — renderização de templates → projeto Godot (placeholder)
- [ ] `aes-game test ui/ux` — Playwright + Godot headless, FC-1..FC-9 (placeholder)
- [ ] `aes-game verify --phase all` — pipeline AES de 5 fases (placeholder)

## Non-Functional

- Performance: 60 FPS em hardware de 5 anos (para jogos gerados)
- Acessibilidade: WCAG AA (para jogos gerados)
- Tempo de carregamento: < 3s em 3G (web, para jogos gerados)
- Engine: Godot 4.3+
- Ativos: apenas CC0, CC-BY, MIT, OGA-BY (com rastreamento de licença)

## Constraints

- Não gerar jogos para motores além do Godot em v1.
- Não hospedar serviço web ou backend multijogador.
- Não gerar ativos 3D (foco em pixel art 2D / vetor da itch.io).
- Não substituir o design de jogos humano — acelera e estrutura o processo.
- Nunca raspar a itch.io sem respeitar `robots.txt` e rate limits (mínimo 2s entre requisições).
- Nunca gerar jogos com ativos sem licença CC0/CC-BY/MIT/OGA-BY sem rastreamento explícito de licença.
- Nunca pular validação de fase AES (plan → build → verify → review → learn) para jogos gerados.

> **Nota:** os itens marcados `[ ]` acima ainda não estão implementados no código. Este documento descreve o alvo da v1.0, não o estado atual.
