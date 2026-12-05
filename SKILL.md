# AES Game Builder — Skill do OpenCode

**ID:** aes-game-builder  
**Versão:** 0.1.0  
**Autor:** Rodolfo Matos  
**Repositório:** https://github.com/rodolfomatos/aes-game-builder  
**Status:** Experimental (pré-v1.0)

## Descrição

O AES Game Builder é uma ferramenta de linha de comando (`aes-game`) que gera projetos completos de jogos Godot usando o protocolo de engenharia AES (Ambrósio Engineering System). Cada jogo gerado recebe sua própria estrutura AES (kanban, sprints, tickets, shadow docs, hostile insights), orquestrando brainstorming multi-perspectiva, design baseado em grafos Mermaid, descoberta automatizada de ativos gratuitos da itch.io e validação autônoma de UI/UX via Playwright.

Esta skill expõe os comandos da CLI `aes-game` como ferramentas usáveis dentro do OpenCode.

## Pré-requisitos

- Python 3.11+
- Pip
- (Opcional) Godot 4.3+ — para testes headless e exportação de projetos
- (Opcional) Playwright — para testes de interface web
- (Opcional) Godot MCP, Playwright MCP — se usando via MCP

## Instalação como skill

### Opção 1: Instalar diretamente do GitHub

No OpenCode, adicione o repositório como uma skill:

```bash
# No OpenCode, use o comando de habilidade ou adicione manualmente
```

Ou clone e aponte o OpenCode para o diretório:

```bash
git clone https://github.com/rodolfomatos/aes-game-builder.git
cd aes-game-builder
pip install -e ".[dev]"
```

### Opção 2: Instalar localmente

```bash
cd aes-game-builder
pip install -e ".[dev]"
```

## Comandos disponíveis

A skill expõe os seguintes comandos via CLI `aes-game`:

| Comando | Descrição |
|---------|-----------|
| `aes-game init` | Cria novo projeto Godot com estrutura AES completa |
| `aes-game brainstorm` | Brainstorming multi-pessoa (8 perspectivas) |
| `aes-game assets` | Descobrir, baixar, verificar ativos da itch.io |
| `aes-game graph` | Gerar e validar grafos Mermaid (6 tipos) |
| `aes-game test` | Testes UI/UX (Playwright + Godot headless) |
| `aes-game build` | Render templates → projeto Godot completo |
| `aes-game verify` | Pipeline AES completo (5 fases) |

## Exemplos de uso

```bash
# Criar novo jogo
aes-game init "Meu Jogo" --genre platformer --output ./meu-jogo

# Brainstorm de conceito
aes-game brainstorm --concept "Um platformer 2D de desafio" --output ./meu-jogo

# Validar grafos Mermaid
aes-game graph validate --all --input ./meu-jogo/graphs

# Verificar ativos de licença
aes-game assets verify --manifest ./meu-jogo/assets/manifest.yaml

# Rodar pipeline AES completo
aes-game verify --phase all --project ./meu-jogo
```

## Estrutura de um jogo gerado

Cada jogo gerado pelo `aes-game init` inclui:

```
meu-jogo/
├── project.godot          # Configuração do Godot 4.x
├── scenes/                # Cenas Godot
├── scripts/               # GDScript
│   ├── autoloads/
│   ├── components/
│   └── systems/
├── assets/                # Sprites, áudio, fontes
│   ├── sprites/
│   ├── audio/
│   ├── fonts/
│   └── manifest.yaml      # Rastreamento de licenças
├── graphs/                # Grafos Mermaid (6 tipos)
│   ├── mechanic.mmd
│   ├── progression.mmd
│   ├── asset.mmd
│   ├── narrative.mmd
│   ├── economy.mmd
│   └── ux.mmd
├── docs/                  # Documentação do jogo
│   ├── VISION.md
│   ├── REQUIREMENTS.md
│   ├── ROADMAP.md
│   ├── DESIGN.md
│   ├── CHECKLIST.md
│   ├── QUALITY_GATES.md
│   ├── PERSONAS.md
│   └── UX/pages/
├── aes/                   # Estrutura AES do jogo
│   ├── kanban.md
│   ├── sprints/
│   ├── tickets/
│   ├── handoffs/
│   └── verification/
├── CLAUDE.md              # Contrato operacional para agentes
└── .gitignore
```

## Qualidade de código

O projeto segue o protocolo AES com rigor:

- `make lint` — ruff check
- `make format-check` — ruff format --check
- `make type-check` — mypy --strict (0 erros)
- `make test` — pytest com cobertura
- `make check` — todos os gates acima

## Limitações (v1.0)

- Personas usam heurísticas determinísticas, não um LLM (T005 em aberto).
- O scraping da itch.io é real (Playwright, rate limit ≥2 s, robots.txt), mas a licença é
  detetada por heurística sobre o texto da página; ativos sem licença reconhecível ficam
  `Unknown` e são rejeitados por omissão.
- `assets download` descarrega o primeiro ficheiro de ativos gratuitos / "pay what you want";
  ativos pagos não são descarregados.
- `build` renderiza templates estáticos (`project.godot`, cena principal, autoload, player,
  export presets); a variação fina a partir dos grafos ainda é limitada.
- Os testes UI/UX FC-1..FC-9 são reais; o E2E de jogo com Playwright/Godot exige um projeto
  gerado com export web.
- Cobertura de testes ~75%.

## Licença

Este projeto ainda não possui licença definida. Consulte o repositório para atualizações.

## Suporte

- Issues: https://github.com/rodolfomatos/aes-game-builder/issues
- Discussões: https://github.com/rodolfomatos/aes-game-builder/discussions