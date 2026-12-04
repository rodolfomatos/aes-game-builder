# AES Game Builder - Implementation TODO (estado real)

Este é o estado verdadeiro do trabalho. Itens que afirmavam estar concluídos
em versões anteriores mas que são placeholders no código foram corrigidos para
"pendente" ou "parcial".

## Fase 1: Infraestrutura e Qualidade (concluída)

- [x] Estrutura do repositório (src/, tests/, Makefile, pyproject.toml)
- [x] Estrutura AES (kanban, tickets, shadow, métricas, hooks)
- [x] Qualidade de código: lint, format, mypy strict, testes, graph-check
- [x] `make check` verde
- [x] Repositório Git publicado (origin/master) + CI verde

## Fase 2: CLI e Brainstorming (parcial)

- [x] 7 comandos Typer registados (`init`, `brainstorm`, `assets`, `graph`, `test`, `build`, `verify`)
- [x] `brainstorm` funciona com output placeholder (8 personas, síntese, conflitos, 6 graphs)
- [x] `graph validate --all` funciona (6 tipos de grafo)
- [x] `graph list-types` funciona
- [ ] `graph generate` — renderização real de grafos a partir do brainstorming
- [ ] `graph render` — renderização com mermaid-cli

## Fase 3: Asset Pipeline (pendente)

- [ ] `scraping/itch.py` — conexão real com itch.io (respeitando robots.txt e rate limits)
- [ ] `scraping/catalog.py` — já existe (esqueleto funcional)
- [ ] `scraping/license.py` — já existe (validação de licenças)
- [ ] `assets discover/download/verify` — comandos reais (atualmente placeholders)
- [ ] Asset manifest (assets/manifest.yaml)

## Fase 4: Build / Geração de Projeto Godot (pendente)

- [ ] Template engine Jinja2 conectado a grafos + ativos
- [ ] `build` — render templates → projeto Godot completo
- [ ] `render_templates`, `list_targets` — comandos reais
- [ ] Export presets e validação

## Fase 5: Testes (pendente)

- [ ] `test ui` — Playwright para exportações HTML5
- [ ] `test ux` — validação FC-1..FC-9
- [ ] `test list_categories` — categorias de teste
- [ ] Testes Godot headless (GUT)

## Fase 6: Verificação AES (pendente)

- [ ] `verify` — pipeline de 5 fases com gates
- [ ] `phase` — execução de fase individual
- [ ] `hostile_lint` — lint de análise hostil
- [ ] Diffstory na fase Build
- [ ] Shadow docs na fase Learn (para jogos gerados)

## Fase 8: MCP (parcial)

- [x] `.opencode/config.json` (filesystem, playwright, godot)
- [ ] Integração real com servidores MCP

## Fase 9: Integração e CI

- [x] CI no GitHub Actions (verde)
- [ ] `make check` passa num repositório limpo (já passa; manter)
- [ ] Testes de integração para todos os comandos (atualmente só brainstorm + main + graph validate)
