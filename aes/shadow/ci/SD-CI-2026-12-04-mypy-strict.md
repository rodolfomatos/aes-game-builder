---
id: SD-CI-2026-12-04-mypy-strict
type: ci
date: 2026-12-04T14:40:00Z
ticket: T004
title: "Strict typing exposes behaviour, not just annotations"
score: 0.8
provenance: "aes/tickets/T004-fix-mypy-strict-debt.md"
epistemic_state: validated
---

# Strict typing exposes behaviour, not just annotations

## Claim

Running `mypy --strict` over a scaffold is not cosmetic work: it surfaces real
defects where annotations and runtime disagree. In T004 it exposed two:

1. `commands/brainstorm.py` annotated `_prompt_concept -> str` but returned a
   `dict`, and the persona prompt read raw CLI options behind
   `"prompt_data" in dir()`. Locals are not in `dir()`, so the guard was always
   false and omitted options became the literal string `None`.
2. `PersonaResult.graph_fragments` was typed but never consumed. The
   synthesizer therefore produced no graphs while the CLI printed
   `6 Mermaid graphs written`.

## Evidence

- `make type-check` before: 183 errors in 15 files; after: 0.
- `make check` exits 0.
- `tests/test_brainstorm_command.py` asserts resolved prompt defaults and that
  graph files exist on disk.
- `grep -rn "type: ignore" src/aes_game` → 0.

## Rule

When a strict-type error is more than a missing annotation, stop and write the
behavior down before fixing it. If a success message carries a number that is
not derived from the collection it describes, treat it as a bug.
