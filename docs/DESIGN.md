# Design

## Architecture Overview

```
aes-game-builder (CLI Tool)
├── Commands (Typer CLI)
│   ├── init.py           → Project scaffolding
│   ├── brainstorm.py     → Multi-persona AI brainstorming
│   ├── assets.py         → Asset discovery/download/verify
│   ├── graph.py          → Mermaid graph generation/validation
│   ├── test.py           → Playwright + Godot headless testing
│   ├── build.py          → Template rendering + Godot export
│   └── verify.py         → AES pipeline phase gates
├── Core Modules
│   ├── personas/
│   │   ├── registry.py       → Persona definitions + prompts
│   │   ├── synthesizer.py    → Cross-persona conflict resolution
│   │   └── perspectives/     → 8 persona implementations
│   ├── graph/
│   │   ├── mermaid.py        → Mermaid generation/rendering
│   │   ├── validators.py     → Graph validation rules (BLOCKER)
│   │   └── types.py          → Graph schemas (Pydantic models)
│   ├── scraping/
│   │   ├── itch.py           → Playwright itch.io scraper
│   │   ├── catalog.py        → SQLite asset catalog
│   │   └── license.py        → License validation
│   ├── testing/
│   │   ├── playwright_runner.py  → Web export testing
│   │   ├── godot_headless.py     → Godot headless testing
│   │   └── ux_checks.py          → FC-1..FC-9 validation
│   ├── aes/
│   │   ├── pipeline.py       → Phase orchestration
│   │   ├── kanban.py         → Kanban/ticket/sprint management
│   │   ├── shadow.py         → Shadow doc read/write
│   │   └── hostile.py        → Hostile analysis templates
│   └── templates/
│       ├── godot/            → Godot project templates (Jinja2)
│       ├── aes/              → AES structure templates
│       └── graphs/           → Mermaid graph templates
```

## Data Flow

```
User Concept (genre, theme, age, mechanic)
        │
        ▼
┌───────────────────┐
│  aes-game init    │  ← Creates empty Godot + AES structure
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│  aes-game         │  ← 8 personas analyze concept
│  brainstorm       │
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│  6 Mermaid Graphs │  ← Source of truth (validated)
│  (mechanic,       │
│   progression,    │
│   asset,          │
│   narrative,      │
│   economy,        │
│   ux)             │
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│  aes-game assets  │  ← itch.io scraping → catalog → manifest
│  discover/download│
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│  aes-game build   │  ← Graphs + Assets → Templates → Godot Project
│  (template render)│
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│  aes-game test    │  ← Playwright (web) + Godot headless
│  ui / ux          │
└─────────┬─────────┘
          │
          ▼
┌───────────────────┐
│  aes-game verify  │  ← AES Phase gates (Plan→Build→Verify→Review→Learn)
└───────────────────┘
```

## CLI Design (Typer)

```python
# Command structure
app = typer.Typer(name="aes-game", help="AES Game Builder - Generate Godot games with engineering rigor")

# Commands
@app.command()
def init(name: str, genre: str, target: str = "godot", aes_full: bool = True): ...

@app.command()
def brainstorm(personas: List[str] = None, interactive: bool = False): ...

@app.command()
def assets(action: str = typer.Argument(...), tags: List[str] = None, manifest: Path = None): ...

@app.command()
def graph(action: str = typer.Argument(...), types: List[str] = None): ...

@app.command()
def test(mode: str = "web", category: str = "all"): ...

@app.command()
def build(targets: List[str] = ["web"]): ...

@app.command()
def verify(phase: str = "all"): ...
```

## Generated Game Project Structure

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
│   │   ├── game_manager.gd
│   │   ├── resource_manager.gd
│   │   └── progression.gd
│   ├── components/
│   │   ├── player_controller.gd
│   │   ├── enemy.gd
│   │   └── collectible.gd
│   └── systems/
│       ├── economy.gd
│       └── dialogue.gd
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

## Mermaid Graph Schemas

### Mechanic Dependency Graph
```mermaid
graph TD
    A[Core Mechanic: Jump] --> B[Mechanic: Double Jump]
    A --> C[Mechanic: Wall Slide]
    B --> D[Mechanic: Air Dash]
    C --> D
    style A fill:#22c55e,color:#000
    style D fill:#ef4444,color:#fff
```
**Validation**: No cycles; all leaves implementable; root = core mechanic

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
**Validation**: All nodes reachable from Start; no dead ends; cycles only on retry edges

### Asset Pipeline Graph
```mermaid
graph TD
    A[Asset: player_idle] -->|tag: character| B[Import: Texture2D]
    A -->|license: CC0| C[License: OK]
    D[Asset: jump_sfx] -->|tag: sfx| E[Import: AudioStream]
    D -->|license: CC-BY| F[License: Attribution Required]
```
**Validation**: Every asset has license tag; license ∈ allowed set; format compatible

### Narrative Graph
```mermaid
graph TD
    N1[Beat: Intro] --> N2[Beat: Meet Mentor]
    N2 -->|choice: accept| N3[Beat: Quest Given]
    N2 -->|choice: refuse| N4[Beat: Mentor Leaves]
    N3 --> N5[Beat: First Trial]
    N4 --> N5
```
**Validation**: No orphan nodes; all branches converge or end explicitly; conditions typed

### System Economy Graph
```mermaid
graph LR
    S[Source: Coin Pickup] --> P[Pool: Player Coins]
    P --> K[Sink: Shop Purchase]
    P --> L[Sink: Upgrade Cost]
    K -->|feedback| P
```
**Validation**: Conservation (sources = sinks + pools); no infinite loops without player action

### UX Flow Graph
```mermaid
graph TD
    M[Main Menu] -->|Start| T[Tutorial]
    M -->|Settings| S[Settings]
    T -->|Complete| L[Level Select]
    L -->|Select| G[Gameplay]
    G -->|Pause| P[Pause Menu]
    P -->|Resume| G
    P -->|Quit| M
    G -->|Complete| L
    G -->|Game Over| O[Game Over]
    O -->|Retry| G
    O -->|Menu| M
```
**Validation**: FC-1..FC-9 compliance; all routes declared; components imported; stories exist

## Template Engine (Jinja2)

### Godot Template Example
```jinja2
# scripts/components/{{ mechanic.name | lower }}.gd
extends {{ mechanic.base_class }}

## {{ mechanic.description }}
{% for signal in mechanic.signals %}
signal {{ signal.name }}({{ signal.params | join(", ") }})
{% endfor %}

func _ready():
    {% for setup in mechanic.setup_steps %}
    {{ setup }}
    {% endfor %}
```

## Color Palette (CLI Tool Output)

| Role | Dark | Light |
|------|------|-------|
| Background | #0a0a0a | #ffffff |
| Surface | #171717 | #f5f5f5 |
| Border | #262626 | #e5e5e5 |
| Text primary | #fafafa | #171717 |
| Text muted | #737373 | #737373 |
| Accent | #22c55e | #22c55e |
| Destructive | #ef4444 | #ef4444 |
| Warning | #f59e0b | #f59e0b |
| Info | #3b82f6 | #3b82f6 |

## Typography (CLI Output)

Font: `JetBrains Mono`, `Fira Code`, `SF Mono`, monospace (terminal)
Rich markup for colors/styles

## Spacing (CLI Output)

- Section headers: blank line before, none after
- List items: 2-space indent
- Nested: +2 spaces per level
- Progress bars: `rich.progress`

## Icons (Rich / Terminal)

- ✅ Success
- ❌ Failure
- ⚠️ Warning
- ℹ️ Info
- 🔄 In Progress
- 📊 Graph
- 🎮 Game
- 🧠 Brainstorm
- 🖼️ Asset
- 🧪 Test
- ✅ Verify

## Do's
- Use Rich for all terminal output (colors, tables, progress, panels)
- Structured logging (JSONL for machine parsing, pretty for humans)
- Type hints everywhere (mypy strict)
- Pydantic models for all config/data
- Async for I/O (Playwright, HTTP, file ops)
- Jinja2 for all template generation

## Don'ts
- Use emoji in source code (only in CLI output via Rich)
- Print directly — use structured logger
- Hardcode paths — use config/env
- Block on I/O — use async/await
- Skip validation — every graph validated before use