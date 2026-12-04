"""aes-game init command - Project scaffolding with full AES structure."""

from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn

app = typer.Typer(name="init", help="Create new Godot project with full AES structure")
console = Console()


@app.command()
def init(
    name: str = typer.Argument(..., help="Game name"),
    genre: str = typer.Option("platformer", "--genre", "-g", help="Game genre"),
    target: str = typer.Option("godot", "--target", "-t", help="Target engine (godot)"),
    aes_full: bool = typer.Option(True, "--aes-full/--aes-minimal", help="Full AES structure"),
    output: Path = typer.Option(Path.cwd(), "--output", "-o", help="Output directory"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Show what would be created"),
    interactive: bool = typer.Option(False, "--interactive", "-i", help="Prompt for missing values"),
) -> None:
    """Initialize a new game project with AES structure."""

    if interactive:
        name = typer.prompt("Game name", default=name)
        genre = typer.prompt("Genre", default=genre)
        target = typer.prompt("Target engine", default=target)

    # Sanitize project name to prevent path traversal (e.g. "../evil").
    # Only allow alphanumeric characters, hyphens, underscores and dots.
    sanitized_name = _sanitize_project_name(name)
    if sanitized_name is None:
        console.print(
            f"[red]❌ Invalid project name: {name!r}[/red]\n"
            "Use only letters, digits, hyphens, underscores and dots. "
            "No '..' or path separators allowed."
        )
        raise typer.Exit(code=1)

    # Resolve output to an absolute path and ensure project_dir stays inside it.
    output_dir = output.resolve()
    project_dir = output_dir / sanitized_name
    try:
        project_dir.relative_to(output_dir)
    except ValueError as exc:
        console.print(f"[red]❌ Project directory {project_dir} is outside output {output_dir}[/red]")
        raise typer.Exit(code=1) from exc

    console.print(
        Panel(
            f"[bold]Project:[/bold] {name}\n"
            f"[bold]Genre:[/bold] {genre}\n"
            f"[bold]Target:[/bold] {target}\n"
            f"[bold]Output:[/bold] {project_dir}\n"
            f"[bold]AES:[/bold] {'Full' if aes_full else 'Minimal'}",
            title="[green]aes-game init[/green]",
            border_style="green",
        )
    )

    if dry_run:
        console.print("[yellow]DRY RUN - No files created[/yellow]")
        _show_structure(project_dir, aes_full)
        return

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("Creating project structure...", total=None)

        _create_godot_project(project_dir, name, genre)
        progress.update(task, description="Creating AES structure...")
        _create_aes_structure(project_dir, aes_full)
        progress.update(task, description="Generating documentation...")
        _generate_docs(project_dir, name, genre)
        progress.update(task, description="Writing CLAUDE.md...")
        _write_claude_md(project_dir, name, genre)
        progress.update(task, description="Initializing git...")
        _init_git(project_dir)

    console.print(f"\n[green]✅ Project created at[/green] {project_dir}")
    console.print("\n[bold]Next steps:[/bold]")
    console.print(f"  cd {project_dir}")
    console.print("  aes-game brainstorm")
    console.print("  aes-game assets discover --tags platformer,pixel-art")
    console.print("  aes-game graph generate --all")
    console.print("  aes-game build")
    console.print("  aes-game test ui --mode web")
    console.print("  aes-game verify --phase all")


def _show_structure(project_dir: Path, aes_full: bool) -> None:
    """Show what would be created."""
    console.print(f"\n[bold]Would create:[/bold] {project_dir}/")
    console.print("  ├── project.godot")
    console.print("  ├── scenes/")
    console.print("  ├── scripts/")
    console.print("  │   ├── autoloads/")
    console.print("  │   ├── components/")
    console.print("  │   └── systems/")
    console.print("  ├── assets/")
    console.print("  ├── graphs/")
    console.print("  ├── docs/")
    console.print("  │   ├── VISION.md")
    console.print("  │   ├── REQUIREMENTS.md")
    console.print("  │   ├── ROADMAP.md")
    console.print("  │   ├── DESIGN.md")
    console.print("  │   ├── CHECKLIST.md")
    console.print("  │   ├── QUALITY_GATES.md")
    console.print("  │   ├── PERSONAS.md")
    console.print("  │   └── UX/pages/")
    if aes_full:
        console.print("  ├── aes/")
        console.print("  │   ├── kanban.md")
        console.print("  │   ├── sprints/")
        console.print("  │   ├── tickets/")
        console.print("  │   ├── handoffs/")
        console.print("  │   └── verification/")
    console.print("  ├── CLAUDE.md")
    console.print("  ├── .gitignore")
    console.print("  └── export_presets.cfg")


def _create_godot_project(project_dir: Path, name: str, genre: str) -> None:
    """Create basic Godot 4.x project structure."""
    project_dir.mkdir(parents=True, exist_ok=True)

    # project.godot
    project_godot = f"""; Engine configuration file for Godot 4.x
; Generated by aes-game-builder

[application]
config/name="{name}"
config/icon="res://assets/icon.png"
run/main_scene="res://scenes/main_menu.tscn"

[display]
window/size/viewport_width=1280
window/size/viewport_height=720
window/size/resizable=true
window/mode=2
window/vsync_mode=1

[rendering]
renderer/rendering_method="forward_plus"
renderer/canvas_occlusion_culling=true

[physics]
common/physics_ticks_per_second=60

[input]
# Input map will be populated by templates

[autoload]
GameManager="res://scripts/autoloads/game_manager.gd"
ResourceManager="res://scripts/autoloads/resource_manager.gd"
Progression="res://scripts/autoloads/progression.gd"
AudioManager="res://scripts/autoloads/audio_manager.gd"

[editor]
theme/base_theme="dark"
"""
    (project_dir / "project.godot").write_text(project_godot)

    # Directory structure
    dirs = [
        "scenes",
        "scripts/autoloads",
        "scripts/components",
        "scripts/systems",
        "assets/sprites",
        "assets/audio",
        "assets/fonts",
        "graphs",
        "docs/UX/pages",
    ]
    for d in dirs:
        (project_dir / d).mkdir(parents=True, exist_ok=True)

    # .gitignore
    gitignore = """# Godot
.import/
*.translation
*.cfg~
*.tscn~
*.tres~
*.gd~
*.cs~
*.py~

# Python
__pycache__/
*.py[cod]
*$py.class
.pytest_cache/
.mypy_cache/
.ruff_cache/
*.egg-info/
dist/
build/

# AES
aes/verification/
aes/handoffs/
aes/shadow/

# OS
.DS_Store
Thumbs.db

# IDE
.vscode/
.idea/
*.swp
*.swo
"""
    (project_dir / ".gitignore").write_text(gitignore)

    # export_presets.cfg (minimal)
    export_presets = """[preset.0]
name="Web"
platform="Web"
export_path="build/web/index.html"
runnable=true
dedicated_server=false
custom_features=""

[preset.1]
name="Windows"
platform="Windows Desktop"
export_path="build/windows/game.exe"
runnable=true
dedicated_server=false
custom_features=""

[preset.2]
name="Linux"
platform="Linux/X11"
export_path="build/linux/game"
runnable=true
dedicated_server=false
custom_features=""

[preset.3]
name="macOS"
platform="macOS"
export_path="build/macos/game.app"
runnable=true
dedicated_server=false
custom_features=""
"""
    (project_dir / "export_presets.cfg").write_text(export_presets)


def _create_aes_structure(project_dir: Path, aes_full: bool) -> None:
    """Create AES project structure."""
    aes_dir = project_dir / "aes"
    aes_dir.mkdir(exist_ok=True)

    # kanban.md
    kanban = f"""---
project: {project_dir.name}
created: {{DATE}}
current_sprint: sprint-01
current_ticket: ""
---

# Kanban Board

## Backlog
| ID | Title | Priority | Status |
|----|-------|----------|--------|
| T001 | Core mechanic implementation | High | Pending |
| T002 | Asset pipeline integration | High | Pending |
| T003 | Progression system | High | Pending |
| T004 | UI/UX implementation | Medium | Pending |
| T005 | Testing & verification | High | Pending |

## Sprint 01 — Core Gameplay
**Period:** {{SPRINT_START}} → {{SPRINT_END}}
**Goal:** Playable core loop with basic progression

| ID | Title | Status |
|----|-------|--------|
| T001 | Core mechanic implementation | Pending |
| T002 | Asset pipeline integration | Pending |
| T003 | Progression system | Pending |

## Done
| ID | Title | Completed |
|----|-------|-----------|
"""
    (aes_dir / "kanban.md").write_text(kanban)

    # Sprint template
    (aes_dir / "sprints").mkdir(exist_ok=True)
    sprint_template = """---
sprint: sprint-01
period: {{SPRINT_START}} → {{SPRINT_END}}
status: active
---

# Sprint 01 — Core Gameplay

## Tickets
| ID | Title | Status |
|----|-------|--------|
| T001 | Core mechanic implementation | Pending |
| T002 | Asset pipeline integration | Pending |
| T003 | Progression system | Pending |

## Retrospective
*Filled at end of sprint.*

### What went well

### What went wrong

### What to change next sprint
"""
    (aes_dir / "sprints" / "sprint-01.md").write_text(sprint_template)

    # Tickets directory
    (aes_dir / "tickets").mkdir(exist_ok=True)
    ticket_template = """---
ticket: T001
title: Core mechanic implementation
sprint: sprint-01
priority: high
status: pending
created: {{DATE}}
---

# T001 — Core mechanic implementation

## Context
Implement the core mechanic defined in the mechanic dependency graph.

## Acceptance Criteria
- [ ] Player can move and jump
- [ ] Mechanic responds to input correctly
- [ ] Physics feel tuned per REQUIREMENTS.md

## Scope
**In scope:** Player controller, basic physics, input handling
**Out of scope:** Enemies, collectibles, level design

## Dependencies
- Asset pipeline (T002) for sprites
- Progression (T003) for unlocks

## Rollback
Revert player_controller.gd to empty template

## Known Risks
- Physics tuning may require iteration
- Input handling differs by platform

## Notes
See graphs/mechanic.mmd for dependency graph
"""
    (aes_dir / "tickets" / "T001-core-mechanic.md").write_text(ticket_template)
    (aes_dir / "tickets" / "T002-asset-pipeline.md").write_text(
        ticket_template.replace("T001", "T002").replace("Core mechanic", "Asset pipeline integration")
    )
    (aes_dir / "tickets" / "T003-progression.md").write_text(
        ticket_template.replace("T001", "T003").replace("Core mechanic", "Progression system")
    )

    # Handoffs & Verification
    (aes_dir / "handoffs").mkdir(exist_ok=True)
    (aes_dir / "verification").mkdir(exist_ok=True)
    (aes_dir / "shadow").mkdir(exist_ok=True)
    (aes_dir / "graphs").mkdir(exist_ok=True)


def _generate_docs(project_dir: Path, name: str, genre: str) -> None:
    """Generate documentation files."""
    docs_dir = project_dir / "docs"
    docs_dir.mkdir(exist_ok=True)

    # VISION.md
    vision = f"""# Vision

## Problem

[Describe the problem this game solves. Who is the player? What experience are they missing?]

## Solution

**{name}** is a {genre} game that [core concept].

Unique aspects:
- [Mechanic 1]
- [Mechanic 2]
- [Mechanic 3]

## Value

**Target audience:** [Age range, player type]
**Core experience:** [3-word description, e.g., "Flow, Discovery, Mastery"]
**Success metrics:**
- Session length: > 10 min
- Day-1 retention: > 40%
- Accessibility: WCAG AA compliant
"""
    (docs_dir / "VISION.md").write_text(vision)

    # REQUIREMENTS.md (minimal - brainstorming will expand)
    requirements = f"""# Requirements

## Functional

### Core Gameplay
- [ ] Player movement (move, jump, {genre}-specific)
- [ ] Core loop: [describe]
- [ ] Progression: [describe]
- [ ] Win/lose conditions

### Systems
- [ ] Save/load system
- [ ] Settings (audio, video, controls)
- [ ] Pause menu

### Content
- [ ] {genre.capitalize()} levels: [count]
- [ ] Enemy types: [count]
- [ ] Collectibles: [count]

## Non-Functional

- **Performance:** 60 FPS on 5-year-old hardware
- **Accessibility:** WCAG AA (contrast, keyboard, screen reader)
- **Load time:** < 3s on 3G (web export)
- **Languages:** EN (base), extensible

## Constraints

- Engine: Godot 4.3+
- Target platforms: Web, Windows, Linux, macOS
- Assets: CC0, CC-BY, MIT, OGA-BY only
- No external services required
"""
    (docs_dir / "REQUIREMENTS.md").write_text(requirements)

    # ROADMAP.md
    roadmap = """# Roadmap

## Sprint 1: Core Gameplay (Week 1-2)
- [ ] T001: Core mechanic implementation
- [ ] T002: Asset pipeline integration
- [ ] T003: Progression system

## Sprint 2: Content & Polish (Week 3-4)
- [ ] T004: Level design & implementation
- [ ] T005: Enemy AI & variety
- [ ] T006: UI/UX implementation

## Sprint 3: Testing & Release (Week 5-6)
- [ ] T007: Playtesting & iteration
- [ ] T008: Accessibility audit
- [ ] T009: Export & distribution prep

## Backlog
- [ ] Additional mechanics
- [ ] Co-op mode
- [ ] Level editor
- [ ] Mod support
"""
    (docs_dir / "ROADMAP.md").write_text(roadmap)

    # DESIGN.md (minimal)
    design = f"""# Design

## Visual Style

**Genre:** {genre}
**Art direction:** [Pixel art / Vector / Hand-drawn / 3D]
**Color palette:** [Define primary/secondary/accent]
**Resolution base:** 16x16 / 32x32 / 64x64

## Audio

**Music style:** [Chiptune / Orchestral / Ambient / None]
**SFX style:** [Retro / Realistic / Cartoon]
**Adaptive:** Yes/No

## Technical Architecture

See aes-game-builder/docs/DESIGN.md for CLI tool architecture.
This game follows the generated template structure.
"""
    (docs_dir / "DESIGN.md").write_text(design)

    # CHECKLIST.md
    checklist = """# Checklist

## Pre-Commit
- [ ] Tests pass
- [ ] Lint passes
- [ ] Format correct
- [ ] No TODO in src
- [ ] Docs updated

## Pre-Release
- [ ] Godot project valid
- [ ] GDScript lint passes
- [ ] GUT tests pass
- [ ] Playwright UI tests pass
- [ ] UX manifests FC-1..FC-9 pass
- [ ] Accessibility WCAG AA
- [ ] Asset licenses verified
- [ ] AES structure complete
"""
    (docs_dir / "CHECKLIST.md").write_text(checklist)

    # QUALITY_GATES.md
    quality_gates = """# Quality Gates

## Base Gates
| Gate | Command | Failure |
|------|---------|---------|
| Godot valid | `godot --check-only` | BLOCKER |
| GDScript lint | `gdscript-lint` | WARNING |
| GUT tests | `godot --headless -s res://addons/gut/gut_cmdln.gd` | BLOCKER |
| Playwright UI | `aes-game test ui --mode web` | BLOCKER |
| Godot headless | `aes-game test ui --mode headless` | BLOCKER |
| UX FC-1..FC-9 | `aes-game test ux` | BLOCKER |
| Asset licenses | `aes-game assets verify` | BLOCKER |
| AES structure | `test -f aes/kanban.md` | BLOCKER |
"""
    (docs_dir / "QUALITY_GATES.md").write_text(quality_gates)

    # PERSONAS.md
    personas = """# Personas

## Primary Player
**Profile:** [Age, experience, preferences]
**Goals:** [What they want from the game]
**Pain points:** [Frustrations with similar games]

## Accessibility Persona
**Profile:** [Motor/visual/cognitive considerations]
**Requirements:** [Specific needs]

## Educator (if educational)
**Profile:** [Teacher, parent, facilitator]
**Goals:** [Learning outcomes]
"""
    (docs_dir / "PERSONAS.md").write_text(personas)

    # UX Manifests (minimal templates)
    ux_pages = {
        "main_menu.yaml": """schema: aes/ux-v1
design_system: "@ilabuporto/design-system"
page: main_menu
title: Main Menu
route: /
estado: ESPECIFICADO
components:
  - name: PlayButton
    type: button
    action: start_game
  - name: SettingsButton
    type: button
    action: open_settings
  - name: QuitButton
    type: button
    action: quit_game
navigates_to:
  - gameplay
  - settings
data_surface: []
""",
        "gameplay.yaml": """schema: aes/ux-v1
design_system: "@ilabuporto/design-system"
page: gameplay
title: Gameplay
route: /game
estado: ESPECIFICADO
components:
  - name: HUD
    type: container
    children: [Score, Lives, PauseButton]
  - name: PauseButton
    type: button
    action: pause_game
navigates_to:
  - pause_menu
  - game_over
data_surface:
  - player_score
  - player_lives
  - level_progress
""",
        "pause_menu.yaml": """schema: aes/ux-v1
design_system: "@ilabuporto/design-system"
page: pause_menu
title: Pause Menu
route: /pause
estado: ESPECIFICADO
components:
  - name: ResumeButton
    type: button
    action: resume_game
  - name: RestartButton
    type: button
    action: restart_level
  - name: QuitButton
    type: button
    action: quit_to_menu
navigates_to:
  - gameplay
  - main_menu
data_surface: []
""",
        "game_over.yaml": """schema: aes/ux-v1
design_system: "@ilabuporto/design-system"
page: game_over
title: Game Over
route: /game-over
estado: ESPECIFICADO
components:
  - name: RetryButton
    type: button
    action: retry_level
  - name: MenuButton
    type: button
    action: quit_to_menu
  - name: ScoreDisplay
    type: text
    data: final_score
navigates_to:
  - gameplay
  - main_menu
data_surface:
  - final_score
  - high_score
""",
        "settings.yaml": """schema: aes/ux-v1
design_system: "@ilabuporto/design-system"
page: settings
title: Settings
route: /settings
estado: ESPECIFICADO
components:
  - name: AudioSlider
    type: slider
    data: master_volume
  - name: MusicSlider
    type: slider
    data: music_volume
  - name: BackButton
    type: button
    action: back
navigates_to:
  - main_menu
  - pause_menu
data_surface:
  - master_volume
  - music_volume
  - sfx_volume
  - fullscreen
  - vsync
""",
    }

    ux_dir = docs_dir / "UX" / "pages"
    ux_dir.mkdir(parents=True, exist_ok=True)
    for filename, content in ux_pages.items():
        (ux_dir / filename).write_text(content)


def _write_claude_md(project_dir: Path, name: str, genre: str) -> None:
    """Write CLAUDE.md for the generated game project."""
    claude_md = f"""# {name} — Operational Contract

This file is the operational contract for AI agents working on this game project.

---

## Intent

**{name}** is a {genre} game built with Godot 4.x, generated by aes-game-builder with full AES structure.

---

## Non-Goals

- Multiplayer (v1)
- 3D (this is 2D)
- Procedural generation (hand-crafted levels)
- Live service / monetization

---

## Critical Files

- scenes/main_menu.tscn — Entry point
- scripts/autoloads/game_manager.gd — Global state
- scripts/components/player_controller.gd — Core mechanic
- scripts/autoloads/progression.gd — Save/load/unlocks
- graphs/*.mmd — Source of truth for generation
- assets/manifest.yaml — Asset license tracking

---

## Never Do

- Never modify graphs/*.mmd without updating corresponding templates
- Never add non-permissive assets (CC0, CC-BY, MIT, OGA-BY only)
- Never skip AES phase gates (Plan→Build→Verify→Review→Learn)
- Never hardcode values that should be in graphs or autoloads
- Never commit without running `aes-game verify --phase all`

---

## Evidence Required

Every non-trivial change must include:
- [ ] `godot --check-only` passes
- [ ] `aes-game test ui --mode web` passes
- [ ] `aes-game test ui --mode headless` passes
- [ ] `aes-game test ux` passes (FC-1..FC-9)
- [ ] Asset manifest updated if assets changed
- [ ] Diffstory in aes/tickets/TXXX-build.md

---

## Review Rule

- AI may implement and suggest.
- Human approves all merges to main.
- No auto-merge without passing all quality gates.

---

## Stable Context (reload each session)

Load these at the start of every session:
- This file (CLAUDE.md)
- docs/VISION.md
- docs/REQUIREMENTS.md
- graphs/*.mmd
- aes/kanban.md

---

## Session Context (ephemeral)

- Current ticket (aes/tickets/TXXX-*.md)
- Test output
- Diff
- aes/handoffs/
"""
    (project_dir / "CLAUDE.md").write_text(claude_md)


def _init_git(project_dir: Path) -> None:
    """Initialize git repository."""
    import subprocess

    try:
        subprocess.run(["git", "init"], cwd=project_dir, capture_output=True, check=True)
        subprocess.run(["git", "add", "-A"], cwd=project_dir, capture_output=True, check=True)
        subprocess.run(
            ["git", "commit", "-m", f"feat: initialize {project_dir.name} with AES structure"],
            cwd=project_dir,
            capture_output=True,
            check=True,
        )
    except subprocess.CalledProcessError:
        pass  # Git not available or other error - non-fatal


def _sanitize_project_name(name: str) -> str | None:
    """Sanitize a project name to prevent path traversal.

    Returns the sanitized name (lowercase, spaces replaced by hyphens) or
    ``None`` if the name contains dangerous characters (``..``, path
    separators, or anything outside alphanumeric / hyphen / underscore / dot).
    """
    import re

    cleaned = name.strip().lower().replace(" ", "-")
    if not cleaned:
        return None
    if ".." in cleaned or "/" in cleaned or "\\" in cleaned:
        return None
    if not re.fullmatch(r"[a-z0-9._-]+", cleaned):
        return None
    return cleaned
