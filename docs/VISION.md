# Vision

## Problem

Game development with Godot is powerful but unstructured. Teams start coding without a
shared design, without validated mechanics, without asset-license tracking, and without
a defined process for iteration. The result: rework, legal risk on assets, and projects
that are hard to hand off or extend.

## Solution

**AES Game Builder** is a CLI tool (`aes-game`) that generates complete Godot game
projects using the AES engineering protocol. For each generated game it creates:

- An **AES project structure** (kanban, sprints, tickets, shadow docs, hostile insights).
- **Multi-persona brainstorming** (8 perspectives) that produces design docs and Mermaid
  graphs as the source of truth.
- **Asset pipeline**: discovery from itch.io, license validation (CC0, CC-BY, MIT,
  OGA-BY), catalog and manifest.
- **Graph-driven generation**: validated Mermaid graphs → Godot scenes, scripts, UI.
- **Autonomous testing**: Playwright (web export) + Godot headless, UX FC-1..FC-9,
  accessibility (WCAG AA), performance budgets.
- **AES pipeline verification**: Plan → Build → Verify → Review → Learn, with quality
  gates at every phase.

## Non-Goals (v1.0)

- Engines other than Godot.
- Web service or multiplayer backend.
- 3D asset generation (focus on 2D pixel art / vector assets from itch.io).
- Replacing human game design — it accelerates and structures the process.

## Persona Insights

This section is intentionally empty. It is filled by `aes-game brainstorm` when run
against a concrete game concept. The sample insights previously shown here were
placeholder output from `brainstorm`, not design decisions.

## Conflicts Identified

None yet. Conflicts are detected by `aes-game brainstorm` during synthesis and are
documented per project, not at the tool level.

## Hostile Analyses

None yet. Hostile analyses are produced per game concept by the synthesizer during
`aes-game brainstorm --synthesize`.
