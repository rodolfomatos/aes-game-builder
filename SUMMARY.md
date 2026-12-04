# AES Game Builder - Estado atual (honesto)

Este resumo reflete o que está **realmente implementado** no código, e não o
estado aspiracional. Itens marcados como concluídos em documentos anteriores
que ainda são placeholders foram corrigidos aqui.

## ✅ Concluído (funciona no código)

### Infraestrutura AES deste repositório
- Estrutura AES completa: `aes/kanban.md`, `aes/tickets/`, `aes/sprints/`, `aes/handoffs/`, `aes/shadow/`, `aes/metrics/`, `aes/verification/`
- Hooks de pré-commit AES (`.aes/hooks/`)
- Tickets AES: T001, T002, T004, T010, T011

### Qualidade de código
- `make lint` — ruff check: passa
- `make format-check` — ruff format --check: passa (31 ficheiros)
- `make type-check` — mypy --strict: 0 erros em 23 ficheiros
- `make test` — pytest: 18 testes passando, cobertura ~53%
- `make graph-check` — `aes-game graph validate --all`: 6/6 PASS
- `make check` — todos os gates acima: exit 0
- CI no GitHub: verde (run 47355865817)

### CLI `aes-game` (7 comandos registados)
| Comando | Estado |
|---------|--------|
| `init` | Esqueleto (command existe; geração real pendente) |
| `brainstorm` | ✅ Placeholder funcional (8 personas, síntese, conflitos, 6 graphs) |
| `assets` | Placeholder ("not yet implemented") |
| `graph` | ✅ `validate --all` funcional; `generate`/`render` placeholders |
| `test` | Placeholder ("not yet implemented") |
| `build` | Placeholder ("not yet implemented") |
| `verify` | Placeholder ("not yet implemented") |

### Módulos implementados em `src/aes_game/`
- `commands/` — 7 comandos Typer
- `personas/registry.py` — 8 personas com prompt templates
- `personas/synthesizer.py` — síntese, conflitos, análise hostil, merge de graphs
- `graph/validators.py` — validação de grafos Mermaid
- `graph/types.py` — schemas Pydantic
- `scraping/itch.py` — esqueleto do scraper (não conectado à itch.io real)
- `scraping/catalog.py` — catálogo SQLite de ativos
- `scraping/license.py` — validação de licenças (CC0, CC-BY, MIT, OGA-BY, GPL, UNKNOWN)
- `testing/playwright_runner.py` — esqueleto do runner (não executa testes reais)
- `aes/pipeline.py` — orquestração das 5 fases (estrutura; execução pendente)

## ❌ Não implementado (placeholders no código)

- Integração com LLM real nas personas
- Scraping real da itch.io (respeitando robots.txt e rate limits)
- Renderização de templates Godot (`aes-game build`)
- Testes Playwright / Godot headless reais (`aes-game test`)
- Pipeline AES completo de 5 fases (`aes-game verify`)
- Geração de projeto Godot a partir de grafos (`aes-game init` + `build`)
- Módulos `perspectives/`, `godot_headless.py`, `ux_checks.py`, `shadow.py`, `hostile.py`, `kanban.py`

## Documentação revisada (T011)

- `README.md` — criado, estado honesto do projeto
- `docs/VISION.md` — reescrito (removeu texto de exemplo do brainstorm)
- `docs/REQUIREMENTS.md` — reescrito (marca feito vs. planeado)
- `docs/PERSONAS.md` — marcado como amostra/placeholder
- `docs/DESIGN.md` — reescrito (removeu referências a módulos inexistentes)
- `docs/ROADMAP.md` — Status real por tarefa (feito vs. pendente)
- `docs/QUALITY_GATES.md` — mantém os gates; reflete que vários comandos ainda são placeholder
- `docs/HOSTILE_INSIGHTS.md` — entradas reais de análise hostil (T001, T004)

## Qualidade atual

- Cobertura de testes: ~53% (meta v1.0: 80%)
- Nenhuma chave de API, token ou segredo commitado
- Nenhum `# type: ignore` no código-fonte
- Build caches ignorados pelo `.gitignore`
