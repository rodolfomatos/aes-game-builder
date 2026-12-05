# Design

## Estado real vs. planeado

Este documento descreve a arquitetura pretendida do **AES Game Builder**.
Partes já existem no código (`src/aes_game`); outras estão planeadas para a v1.0 e
estão marcadas como **[planeado]**. Não considere nada como entregue apenas porque
aparece aqui — o estado verdadeiro está no código e no `README.md`.

---

## Arquitetura (camadas)

### Comandos (Typer CLI)

Todos os 7 comandos estão registados em `src/aes_game/__main__.py`:
`init`, `brainstorm`, `assets`, `graph`, `test`, `build`, `verify`.

| Comando | Estado | Implementa |
|---------|--------|------------|
| `init` | ⚠️ Esqueleto | Estrutura do projeto Godot + AES (geração real pendente) |
| `brainstorm` | ✅ Placeholder funcional | 8 personas, síntese, conflitos, hostil, 6 graphs |
| `assets` | ✅ Real (Playwright) | Descobrir/baixar/verificar ativos da itch.io; licença por heurística de texto |
| `graph` | ✅ `validate` funcional | Gerar e validar grafos Mermaid (6 tipos) |
| `test` | ⚠️ Placeholder | Playwright + Godot headless, FC-1..FC-9 |
| `build` | ⚠️ Placeholder | Render templates → projeto Godot |
| `verify` | ⚠️ Placeholder | Pipeline AES de 5 fases |

### Core modules (estado real em `src/aes_game/`)

| Módulo | Existe? | O que faz atualmente |
|--------|---------|----------------------|
| `commands/` | ✅ | 7 comandos Typer; `brainstorm` e `graph.validate` funcionam |
| `personas/registry.py` | ✅ | 8 definições de persona com prompt templates |
| `personas/synthesizer.py` | ✅ | Síntese, deteção de conflitos, análise hostil, merge de graphs |
| `personas/perspectives/` | ❌ [planeado] | Não existe |
| `graph/validators.py` | ✅ | Validação de grafos Mermaid (ciclos, reachabilidade, etc.) |
| `graph/types.py` | ✅ | Schemas Pydantic dos grafos |
| `graph/mermaid.py` | ❌ [planeado] | Não existe |
| `scraping/itch.py` | ✅ | Scraper Playwright real: busca, licença, catálogo e download |
| `scraping/catalog.py` | ✅ | Catálogo SQLite de ativos |
| `scraping/license.py` | ✅ | Validação de licenças (CC0, CC-BY, MIT, OGA-BY, GPL, UNKNOWN) |
| `testing/playwright_runner.py` | ✅ | Esqueleto do runner Playwright (não executa testes reais) |
| `testing/godot_headless.py` | ❌ [planeado] | Não existe |
| `testing/ux_checks.py` | ❌ [planeado] | Não existe |
| `aes/pipeline.py` | ✅ | Orquestração das 5 fases (estrutura; execução real pendente) |
| `aes/kanban.py` | ❌ [planeado] | Não existe (kanban é um ficheiro markdown gerido à mão) |
| `aes/shadow.py` | ❌ [planeado] | Não existe (shadow docs são ficheiros markdown escritos à mão) |
| `aes/hostile.py` | ❌ [planeado] | Não existe |

> Módulos marcados `[planeado]` aparecem no `docs/DESIGN.md` original como se existissem,
> mas não existem no código. São alvo da v1.0.

---

## Fluxo de dados (pretendido)

```
User Concept (genre, theme, age, mechanic)
        │
        ▼
┌───────────────────┐
│  aes-game init    │  ← Cria estrutura Godot + AES [planeado]
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│  aes-game         │  ← 8 personas analisam o conceito
│  brainstorm       │  ✅ funcional (output placeholder)
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│  6 Mermaid Graphs │  ← Fonte de verdade (validados)
│  (mechanic,       │
│   progression,    │
│   asset,          │
│   narrative,      │
│   economy,        │
│   ux)             │  ✅ graph.validate funciona
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│  aes-game assets  │  ← itch.io → catálogo → manifest [planeado]
│  discover/download│
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│  aes-game build   │  ← Graphs + Assets → Templates → Godot [planeado]
│  (template render)│
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│  aes-game test    │  ← Playwright + Godot headless [planeado]
│  ui / ux          │
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│  aes-game verify  │  ← Gates AES (Plan→Build→Verify→Review→Learn) [planeado]
└───────────────────┘
```

---

## Estrutura de um projeto de jogo gerado (planeado)

```
generated-game/
├── project.godot
├── scenes/
│   ├── main_menu.tscn
│   ├── level_01.tscn
│   ├── hud.tscn
│   └── pause_menu.tscn
├── scripts/
│   ├── autoloads/
│   ├── components/
│   └── systems/
├── assets/
│   ├── sprites/
│   ├── audio/
│   ├── fonts/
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
│   └── UX/pages/
├── aes/
│   ├── kanban.md
│   ├── sprints/
│   ├── tickets/
│   ├── handoffs/
│   └── verification/
├── CLAUDE.md
├── .gitignore
└── export_presets.cfg
```

> Esta é a estrutura de **saída** pretendida (`aes-game init` + `build`), não a
> estrutura deste repositório (que é a ferramenta, não um jogo gerado).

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

## Engine de templates (Jinja2) — [planeado]

A renderização de templates Godot a partir de grafos e ativos está prevista em
`aes-game build`, mas ainda não está implementada. Exemplo de intenção:

```jinja2
# scripts/components/{{ mechanic.name | lower }}.gd
extends {{ mechanic.base_class }}

## {{ mechanic.description }}
{% for signal in mechanic.signals %}
signal {{ signal.name }}({{ signal.params | join(", ") }})
{% endfor %}
```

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
