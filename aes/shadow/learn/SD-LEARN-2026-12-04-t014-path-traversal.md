---
id: SD-LEARN-2026-12-04-t014-path-traversal
type: learn
date: 2026-12-04T17:00:00Z
ticket: T014
title: "Sanitize user input before composing file paths"
score: 0.9
provenance: "aes/tickets/T014-sanitize-init-path-traversal.md"
epistemic_state: validated
---

# Sanitize user input before composing file paths

## Claim

Any CLI command that accepts user-controlled names or paths and composes them into filesystem paths must sanitize and validate *before* the first write. Otherwise path traversal (e.g. `../evil`) can write files outside the intended directory.

## Evidence

- `src/aes_game/commands/init.py:31` (before fix): `project_dir = output / name.lower().replace(" ", "-")` — no validation.
- `tests/test_init.py`: 5 tests covering valid names, traversal rejection (`../evil`, `..\..\windows`, `a/b`, `a\b`, empty), normal creation, and relative output resolution.
- `make check`: exit 0 (lint, format, type-check strict, 37 tests).

## Rule

1. Sanitize the name (reject `..`, `/`, `\`, and anything outside `[a-z0-9._-]`).
2. Resolve `output` to an absolute path.
3. Verify `project_dir.relative_to(output_dir)` succeeds before writing.
4. Fail fast with `typer.Exit(code=1)` on invalid input.

## False positives avoided

- Conservative regex `[a-z0-9._-]+` rejects some valid names, but security > convenience here. Users can rename before running init.
