# Design

## Estado real vs. planeado

Este documento descreve a arquitetura do **AES Game Builder**.
O estado verdadeiro está no código (`src/aes_game/`) e no `README.md`.

---

## Arquitetura (camadas)

### Comandos (Typer CLI)

Todos os 7 comandos estão registados em `src/aes_game/__main__.py`:
`init`, `brainstorm`, `assets`, `graph`, `test`, `build`, `verify`.

| Comando | Estado | Implementa |
|---------|--------|------------|
| `init` | ✅ **Real** | Cria projeto Godot 4.x + estrutura AES completa |
| `brainstorm` | ✅ **Real** | 8 personas, síntese, conflitos, análise hostil, 6 graphs Mermaid |
| `assets` | ✅ **Real** | Descobrir/baixar/verificar ativos itch.io; licença por heurística de texto |
| `graph` | ✅ **Real** | Validar + renderizar (SVG/PNG) grafos Mermaid (6 tipos) |
| `test` | ✅ **Real** | Playwright + Godot headless, UX FC-1..FC-9, categorias |
| `build` | ✅ **Real** | Render templates → projeto Godot (templates estáticos) |
| `verify` | ✅ **Real** | Pipeline AES 5 fases com gates BLOCKER |

### Core modules (estado real em `src/aes_game/`)

| Módulo | Existe? | O que faz atualmente |
|--------|---------|----------------------|
| `commands/` | ✅ | 7 comandos Typer — **todos funcionais** |
| `personas/registry.py` | ✅ | 8 definições de persona com prompt templates |
| `personas/synthesizer.py` | ✅ | Síntese, deteção de conflitos, análise hostil, merge de graphs |
| `personas/perspectives/` | ❌ [planeado] | Não existe (prompts inline no registry) |
| `graph/validators.py` | ✅ | Validação de grafos Mermaid (ciclos, reachabilidade, etc.) |
| `graph/types.py` | ✅ | Schemas Pydantic + parser `from_mermaid()` funcional |
| `graph/mermaid.py` | ❌ [planeado] | Não existe (render usa Playwright inline) |
| `scraping/itch.py` | ✅ | Scraper Playwright real: busca, licença, catálogo e download |
| `scraping/catalog.py` | ✅ | Catálogo SQLite de ativos |
| `scraping/license.py` | ✅ | Validação de licenças (CC0, CC-BY, MIT, OGA-BY, GPL, UNKNOWN) |
| `testing/playwright_runner.py` | ✅ | Runner Playwright real (chromium/firefox/webkit) |
| `testing/godot_headless.py` | ✅ | Runner Godot headless real (integração GUT) |
| `testing/ux_checks.py` | ✅ | Validação UX FC-1..FC-9 real |
| `aes/pipeline.py` | ✅ | Orquestração das 5 fases (execução real via `verify.py`) |
| `aes/kanban.py` | ❌ [planeado] | Não existe (kanban é markdown em `aes/kanban.md`) |
| `aes/shadow.py` | ❌ [planeado] | Não existe (shadow docs são ficheiros markdown) |
| `aes/hostile.py` | ❌ [planeado] | Não existe (análise hostil inline no `synthesizer.py`) |

---

## Fluxo de dados (real)

```
User Concept (genre, theme, age, mechanic)
        │
        ▼
┌───────────────────┐
│  aes-game init    │  ← Cria estrutura Godot + AES completa
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│  aes-game         │  ← 8 personas analisam o conceito (heurísticas)
│  brainstorm       │  ✅ 6 grafos + síntese + hostil + conflitos
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│  6 Mermaid Graphs │  ← Fonte de verdade (validados por graph.validate)
│  (mechanic,       │
│   progression,    │
│   asset,          │
│   narrative,      │
│   economy,        │
│   ux)             │  ✅ graph.validate --all funcional
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│  aes-game assets  │  ← itch.io real → catálogo SQLite → manifest.yaml
│  discover/download│  ✅ licença real, download real via browser flow
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│  aes-game build   │  ← Graphs + Assets → Templates Jinja2 → Projeto Godot
│  (template render)│  ✅ project.godot, scenes/, scripts/, export_presets.cfg
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│  aes-game test    │  ← Playwright (web) + Godot headless + UX FC-1..FC-9
│  ui / ux          │  ✅ categorias: smoke, mechanic, progression, a11y, perf, ux
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│  aes-game verify  │  ← Gates AES (Plan→Build→Verify→Review→Learn) BLOCKER
└───────────────────┘
```

---

## Estrutura de um projeto de jogo gerado (real — saída de `aes-game init` + `build`)

```
generated-game/
├── project.godot
├── scenes/
│   └── main_menu.tscn
├── scripts/
│   ├── autoloads/
│   │   └── game_manager.gd
│   └── components/
│       └── player_controller.gd
├── assets/
│   ├── sprites/
│   ├── audio/
│   ├── fonts/
│   ├── packages/
│   └── manifest.yaml
├── graphs/
│   ├── mechanic.mmd
│   ├── progression.mmd
│   ├── asset.mmd
│   ├── narrative.mmd
│   ├── economy.mmd
│   └── ux.mmd
├── docs/
│   ├── VISION.md
│   ├── REQUIREMENTS.md
│   ├── ROADMAP.md
│   ├── DESIGN.md
│   ├── CHECKLIST.md
│   ├── QUALITY_GATES.md
│   ├── PERSONAS.md
│   ├── HOSTILE_INSIGHTS.md
│   └── UX/pages/
├── aes/
│   ├── kanban.md
│   ├── sprints/
│   ├── tickets/
│   ├── handoffs/
│   ├── verification/
│   └── shadow/
├── CLAUDE.md
├── .gitignore
└── export_presets.cfg
```

> Esta é a estrutura de **saída** gerada, não a estrutura deste repositório
> (que é a ferramenta, não um jogo gerado).

---

## Schemas de grafos Mermaid

Os 6 tipos de grafo são definidos em `src/aes_game/graph/types.py` e validados por
`src/aes_game/graph/validators.py`. Exemplos:

### Mechanic Dependency Graph
```mermaid
graph TD
    A[Core Mechanic: Jump] --> B[Mechanic: Double Jump]
    A --> C[Mechanic: Wall Slide]
    B --> D[Mechanic: Air Dash]
    C --> D
```
**Validação:** sem ciclos; todas as folhas implementáveis; raiz = core mechanic.

### Progression Flow Graph
```mermaid
graph LR
    S[Start] --> T[Tutorial]
    T --> L1[Level 1]
    L1 -->|complete| L2[Level 2]
    L1 -->|fail| T
    L2 --> B[Boss]
    B -->|win| E[Ending]
    B -->|lose| L2
```
**Validação:** todos os nós alcançáveis a partir do Start; sem becos sem saída.

### Asset Pipeline Graph
```mermaid
graph TD
    A[Asset: player_idle] -->|tag: character| B[Import: Texture2D]
    A -->|license: CC0| C[License: OK]
```
**Validação:** cada ativo tem etiqueta de licença; licença ∈ conjunto permitido.

### Narrative Graph
```mermaid
graph TD
    N1[Beat: Intro] --> N2[Beat: Meet Mentor]
    N2 -->|choice: accept| N3[Beat: Quest Given]
    N2 -->|choice: refuse| N4[Beat: Mentor Leaves]
    N3 --> N5[Beat: First Trial]
    N4 --> N5
```
**Validação:** sem nós órfãos; todos os ramos convergem ou terminam explicitamente.

### System Economy Graph
```mermaid
graph LR
    S[Source: Coin Pickup] --> P[Pool: Player Coins]
    P --> K[Sink: Shop Purchase]
    P --> L[Sink: Upgrade Cost]
    K -->|feedback| P
```
**Validação:** conservação (fontes = poços + piscinas); sem ciclos infinitos sem ação do jogador.

### UX Flow Graph
```mermaid
graph TD
    M[Main Menu] -->|Start| T[Tutorial]
    T -->|Complete| L[Level Select]
    L -->|Select| G[Gameplay]
    G -->|Pause| P[Pause Menu]
    P -->|Resume| G
    P -->|Quit| M
```
**Validação:** conformidade FC-1..FC-9; todas as rotas declaradas.

---

## Engine de templates (Jinja2) — **parcial**

A renderização de templates Godot a partir de grafos e ativos funciona em
`aes-game build`, mas os templates são **estáticos** (não variam ainda pelos
dados dos grafos). Exemplo do template atual:

```jinja2
# scripts/components/player_controller.gd
extends CharacterBody2D

# PlayerController - Core mechanic
# Generated by aes-game build from graphs/mechanic.mmd

@export var speed: float = 300.0
@export var jump_velocity: float = -400.0
```

O trabalho T028d visa tornar os templates data-driven (ex.: `mechanic.name`,
`mechanic.signals`, `mechanic.base_class` vindos do grafo `mechanic`).

---

## Convenções de output da CLI (Rich)

| Função | Cor escura | Cor clara |
|--------|------------|-----------|
| Background | #0a0a0a | #ffffff |
| Surface | #171717 | #f5f5f5 |
| Border | #262626 | #e5e5e5 |
| Text primary | #fafafa | #171717 |
| Text muted | #737373 | #737373 |
| Accent | #22c55e | #22c55e |
| Destructive | #ef4444 | #ef4444 |
| Warning | #f59e0b | #f59e0b |
| Info | #3b82f6 | #3b82f6 |

- Fonte: `JetBrains Mono`, `Fira Code`, `SF Mono`, monospace (terminal)
- Rich markup para cores/estilos
- Ícones: ✅ ❌ ⚠️ ℹ️ 🔄 📊 🎮 🧠 🖼️ 🧪

### Regras (Do's / Don'ts)

**Do:** usar Rich para todo o output do terminal; logging estruturado (JSONL para máquinas, pretty para humanos); type hints em toda parte (mypy strict); modelos Pydantic para config/dados; async para I/O (Playwright, HTTP, ficheiros); Jinja2 para geração de templates.

**Don't:** usar emoji no código-fonte (só no output da CLI via Rich); `print` direto — usar logger estruturado; caminhos hardcoded — usar config/env; bloquear em I/O — usar async/await; pular validação — cada grafo validado antes de usar.
