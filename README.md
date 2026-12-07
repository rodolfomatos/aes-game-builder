# AES Game Builder

CLI tool (`aes-game`) that generates complete, production-ready Godot game projects using the AES engineering protocol — each with its own AES project structure (kanban, sprints, tickets, shadow docs, hostile insights) — by orchestrating multi-persona AI brainstorming, Mermaid graph-driven design, automated free asset discovery from itch.io, and autonomous UI/UX validation via Playwright.

**Version:** 0.1.0  
**License:** none yet (decide before v1.0)

---

## Estado atual (honesto)

| Área | Status |
|------|--------|
| Infraestrutura AES (kanban, tickets, shadow docs, hooks) | ✅ Feito |
| Qualidade de código (lint, format, mypy strict, testes) | ✅ `make check` verde |
| CLI `aes-game` com 7 comandos | ✅ Existe (`init`, `brainstorm`, `assets`, `graph`, `test`, `build`, `verify`) |
| `brainstorm` (8 personas, síntese, conflitos, 6 graphs) | ✅ Heurísticas determinísticas (LLM opcional via `--llm`) |
| `graph validate --all` (6 tipos de grafo Mermaid) | ✅ Funciona |
| `init` — scaffolding do projeto Godot + estrutura AES | ✅ Cria projeto Godot 4.x + estrutura AES completa |
| `assets` (discover/download/verify itch.io) | ✅ Scraping real + licenças + manifest + download |
| `build` (render templates → Godot project) | ✅ Renderiza projeto Godot a partir de templates |
| `test` (Playwright + Godot headless) | ✅ UX FC-1..FC-9; runner Playwright/Godot implementado |
| `verify` (5 fases do pipeline AES) | ✅ Gates reais por fase |
| LLM real nas personas | ❌ Não integrado (heurísticas determinísticas) |
| Scraping real da itch.io | ✅ Playwright; licença detetada por heurística de texto |

> **Não confie em `docs/SUMMARY.md`, `docs/TODO.md` nem em partes de `docs/DESIGN.md`/`docs/ROADMAP.md` como fonte da verdade: eles ainda refletem o estado aspiracional (pré-v1), não o código real.** Este README é a fonte honesta do que está implementado hoje.

---

## Instalação

```bash
# Clone
git clone https://github.com/rodolfomatos/aes-game-builder.git
cd aes-game-builder

# Crie um ambiente virtual e instale as dependências de desenvolvimento
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Ou com `uv`:

```bash
uv sync --dev
```

---

## Instalação como skill do OpenCode

O AES Game Builder pode ser usado como uma skill do OpenCode. Os arquivos de skill estão na raiz do repositório:

- `SKILL.md` — documentação completa da skill
- `skill.yaml` — metadados da skill
- `triggers.yaml` — gatilhos de ativação

### Instalar como skill

```bash
# Clone o repositório
git clone https://github.com/rodolfomatos/aes-game-builder.git
cd aes-game-builder

# Instale as dependências
pip install -e ".[dev]"

# O OpenCode detectará automaticamente os arquivos de skill
# na raiz do repositório.
```

Após a instalação, os seguintes comandos estarão disponíveis via `aes-game`:

| Comando | Gatilho (trigger) |
|---------|-------------------|
| `aes-game init` | `criar jogo godot`, `novo jogo godot`, `aes-game init` |
| `aes-game brainstorm` | `brainstorm jogo`, `brainstorm conceito`, `aes-game brainstorm` |
| `aes-game assets` | `descobrir ativos`, `verificar licença ativo`, `aes-game assets` |
| `aes-game graph` | `validar grafo mermaid`, `gerar grafo`, `aes-game graph` |
| `aes-game test` | `testar jogo godot`, `validar ux jogo`, `aes-game test` |
| `aes-game build` | `build jogo godot`, `aes-game build` |
| `aes-game verify` | `verificar pipeline aes`, `aes-game verify` |

---

## Uso rápido

```bash
# Help da CLI
python -m aes_game --help
# ou, após instalar:
aes-game --help

# Brainstorm de um conceito de jogo (heurísticas determinísticas; LLM opcional via `--llm`)
python -m aes_game brainstorm --concept "Um platformer 2D de desafio" --output ./meu-jogo

# Validar todos os grafos Mermaid em graphs/
python -m aes_game graph validate --all --input graphs

# Rodar todos os gates de qualidade
make check
```

### Comandos disponíveis

| Comando | Descrição | Estado |
|---------|-----------|--------|
| `aes-game init` | Cria novo projeto Godot com estrutura AES | ✅ Completo |
| `aes-game brainstorm` | Brainstorm multi-pessoa (8 perspetivas) | ✅ Heurísticas determinísticas |
| `aes-game assets` | Descobrir, baixar, verificar ativos da itch.io | ✅ Real (Playwright) |
| `aes-game graph` | Gerar e validar grafos Mermaid (6 tipos) | ✅ `validate` funcional |
| `aes-game test` | Testes UI/UX (Playwright + Godot headless) | ✅ UX FC-1..FC-9 |
| `aes-game build` | Render templates → projeto Godot completo | ✅ Templates Godot |
| `aes-game verify` | Pipeline AES completo (5 fases) | ✅ Gates por fase |

---

## Qualidade de código

Todos os gates locais (`make check`) passam:

```bash
make test        # pytest — 241 testes passando (cobertura ~70%)
make lint        # ruff check — sem erros
make format-check  # ruff format --check — já formatado
make type-check  # mypy --strict — 0 erros (23 ficheiros)
make graph-check # aes-game graph validate — 6/6 PASS
make check       # todos os gates acima — exit 0
```

---

## Estrutura do repositório

```
aes-game-builder/
├── aes/                  # Infraestrutura AES deste projeto (kanban, tickets, shadow, métricas)
│   ├── kanban.md
│   ├── tickets/          # T001, T002, T004, T010, T011 ...
│   ├── shadow/           # Shadow docs (reflex, CI)
│   └── metrics/
├── docs/                 # Documentação de domínio (VISION, REQUIREMENTS, DESIGN, ROADMAP, ...)
├── graphs/               # Grafos Mermaid de referência (mechanic, progression, asset, narrative, economy, ux)
├── src/aes_game/         # Código-fonte da CLI (comandos, personas, graph, scraping, testing, aes)
├── tests/                # Testes pytest
├── .opencode/config.json # Configuração MCP (filesystem, playwright, godot)
├── .aes/hooks/           # Hooks de pré-commit AES
├── Makefile              # Gates de qualidade (test, lint, format, type-check, graph-check, check)
├── pyproject.toml        # Dependências e configuração (ruff, mypy, pytest, coverage)
└── README.md             # Este ficheiro
```

---

## Roadmap (aspiracional, não implementado)

Consulte `docs/ROADMAP.md` para o plano de 6 sprints (foundation → brainstorming → asset pipeline → graph-driven generation → testing → MCP integration). A maioria das tarefas ainda está pendente; este repositório cobre apenas a fase de fundação.

---

## Contribuir

1. Crie um ticket em `aes/tickets/` (ou use um existente).
2. Siga as fases AES: Plan → Build → Verify → Review → Learn.
3. Antes de commitar, rode `make check` e garanta que está verde.
4. Não adicione segredos, chaves de API ou credenciais.
5. O `make check` deve ser verde antes de qualquer push para `main`/`master`.
6. Não use `force-push` nem reescreva histórico publicado.

---

## Limitações conhecidas (v1.0)

- Personas usam heurísticas determinísticas, não um LLM (T005 em aberto).
- O scraping da itch.io é real, mas a licença é detetada por heurística de texto; ativos sem
  licença reconhecível ficam `Unknown` e são rejeitados por omissão.
- `assets download` descarrega o primeiro ficheiro de ativos gratuitos / "pay what you want";
  ativos pagos não são descarregados.
- `build` renderiza templates estáticos; a variação fina a partir dos grafos é limitada.
- Cobertura de testes ~75%; meta é 80% (T003).
