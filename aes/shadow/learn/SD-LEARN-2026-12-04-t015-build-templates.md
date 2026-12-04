---
id: SD-LEARN-2026-12-04-t015-build-templates
type: learn
date: 2026-12-04T17:30:00Z
ticket: T015
title: "Build template rendering — file count from data, not hardcoded"
score: 0.85
provenance: "aes/tickets/T015-build-template-rendering.md"
epistemic_state: validated
---

# Build template rendering — file count from data, not hardcoded

## Claim

User-facing success counts must be derived from the actual data (`len(written)`), never hardcoded. This is the same lesson as T004 (brainstorm reported "6 graphs" while none were written).

## Evidence

- `src/aes_game/commands/build.py` — `_render_templates` returns `written: list[str]`; build reports `f"{len(written)} file(s) written"`.
- `tests/test_build.py` — asserts `"5 file(s) written" in result.output`.
- `make check`: exit 0.

## Rule

1. Render templates and collect the list of actually-written files.
2. Report `len(written)` to the user — never a hardcoded expectation.
3. Validate inputs (graphs exist) before rendering — fail-fast.

## False positives avoided

- Hardcoded "5 files written" would be wrong if templates are added/removed. Using `len(written)` is self-correcting.
