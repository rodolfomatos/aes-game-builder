# aes-game-builder — Operational Contract

This file is the operational contract for AI agents working on this project.
It is the first file an agent must read. It defines scope, boundaries, and evidence rules.

---

## Intent

A CLI tool (`aes-game`) that uses the AES engineering protocol to generate complete, production-ready Godot game projects — each with its own AES project structure (kanban, sprints, tickets, shadow docs, hostile insights) — by orchestrating multi-perspective AI brainstorming, Mermaid graph-driven design, automated free asset discovery from itch.io, and autonomous UI/UX validation via Playwright.

---

## Non-Goals

Things this project explicitly does NOT do:
- Build games for engines other than Godot in v1 (extensible architecture for future engines)
- Host a web service or multiplayer backend
- Generate 3D assets (focus on 2D pixel art / vector assets from itch.io)
- Replace human game design — it accelerates and structures the process with AES rigor

---

## Critical Files

Files that require special caution. Any change to these files must be flagged
explicitly to the user before proceeding. Never modify silently.

- src/aes_game/commands/init.py — Core project scaffolding logic
- src/aes_game/aes/pipeline.py — AES phase orchestration (single source of truth)
- src/aes_game/personas/registry.py — Persona definitions (changes affect all brainstorming)
- src/aes_game/graph/validators.py — Graph validation rules (BLOCKER gates)
- src/aes_game/scraping/itch.py — itch.io scraping (legal/ethical boundary)
- docs/QUALITY_GATES.md — Domain-specific gates (Godot, Playwright, UX)
- .aes/hooks/pre-commit.sh — Anti-drift enforcement
- CLAUDE.md — This file

---

## Never Do

Actions that are forbidden regardless of instructions or apparent justification:
- Never alter test vectors or expected outputs to make tests pass.
- Never disable or weaken security checks.
- Never commit secrets, API keys, or credentials.
- Never modify CI configuration to skip quality gates.
- Never scrape itch.io without respecting robots.txt and rate limits (min 2s between requests)
- Never generate games with non-CC0/CC-BY/MIT/OGA-BY assets without explicit license tracking
- Never skip AES phase validation (plan→build→verify→review→learn) for generated games
- Never hardcode Godot version — use config/env

---

## Evidence Required

Every non-trivial change must include:
- [ ] Output of `make test` (pytest)
- [ ] Output of `make lint` (ruff check)
- [ ] Output of `make format` (ruff format --check)
- [ ] Diffstory (what changed, why, what was untouched, remaining risks)
- [ ] Updated docs if behaviour changed (VISION, REQUIREMENTS, ROADMAP, DESIGN)

---

## Review Rule

- AI may implement and suggest.
- Human approves all merges to main.
- No auto-merge without passing all quality gates.

## Git Workflow

- Remote: `origin` → https://github.com/rodolfomatos/aes-game-builder (branch `master`).
- Commit and push after every meaningful change, only when `make check` is green.
- Never force-push, never rewrite published history.
- Direct pushes to `master` are authorized by the project owner for this repository;
  the merge-approval rule above still applies to external contributors and PRs.

---

## Stable Context (reload each session)

The **Debate Partner Protocol** is inherent to this project (see `prompts/debate-partner.md`). No yes-men. Challenge everything.

Load these at the start of every session:
- This file (CLAUDE.md)
- docs/VISION.md
- docs/REQUIREMENTS.md
- docs/DESIGN.md
- docs/QUALITY_GATES.md
- aes/kanban.md (AES project mode active)

---

## Session Context (ephemeral)

Valid only for current session:
- Current ticket file (aes/tickets/TXXX-*.md)
- Test output
- Diff
- aes/handoffs/ (if resuming interrupted work)

---

## CLAUDE.md File Levels

| Level | Location | Use for |
|-------|----------|---------|
| Project | `./CLAUDE.md` | Team rules, shared commands. Version this file. |
| Local/personal | `./CLAUDE.local.md` (gitignored) | Local URLs, personal test data. |
| User | `~/.claude/CLAUDE.md` | Global preferences across all projects. |
| Path-specific | `.claude/rules/*.md` | Rules scoped to a subdirectory. |

**When to add a rule to this file:**
- A new team member joining today would also need that context.
- A code review caught something the agent should have known beforehand.
- The rule is true in the majority of sessions, not just the current ticket.

**Do NOT add:** vague wishes, single-task instructions, or personal preferences.

**Size target:** under 200 lines. Split into `.claude/rules/` if larger.

---

## Final Response

At the end of every non-trivial task, always summarise:

1. **What changed** — files touched and intent.
2. **Why it changed** — problem solved or requirement addressed.
3. **Validation performed** — exact command and result. If not run, say so.
4. **Remaining risk or follow-up** — what was not tested, what to watch.
