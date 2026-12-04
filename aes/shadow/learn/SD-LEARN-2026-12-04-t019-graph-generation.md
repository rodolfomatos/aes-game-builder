---
id: SD-LEARN-2026-12-04-t019-graph-generation
type: learn
date: 2026-12-04T19:30:00Z
ticket: T019
title: "Mermaid graph templates must match parser capabilities"
score: 0.8
provenance: "aes/tickets/T019-graph-generation.md"
epistemic_state: validated
---

# Mermaid graph templates must match parser capabilities

## Claim

Graph templates must be written in a format that the Mermaid parser in validators.py can actually parse. The parser only recognizes simple `ID --> ID` edges and `ID[Label]` node definitions — it does not handle `A[Label] --> B[Label]` on the same line.

## Evidence

- `src/aes_game/commands/graph.py` — initial templates used `A[Label] --> B[Label]` format which the parser couldn't parse as edges, causing ISOLATED_NODE and MULTIPLE_ROOTS errors.
- `src/aes_game/graph/validators.py` — parser regex `^(\w+)\s*-->\s*(\|.*?\|)?\s*(\w+)` only matches simple `ID --> ID` edges.
- `tests/test_graph_generate.py` — 5 tests pass, all 6 graph types validate.
- `make lint` + `make format-check` + `make type-check` pass on changed files.

## Rule

1. Write node definitions (`ID[Label]`) on separate lines from edges (`ID --> ID`).
2. Don't combine node definition and edge on the same Mermaid line.
3. Add concept text as `%% Comment` to avoid creating isolated nodes that break validation.
4. Always run `graph validate --all` after generating graphs.

## False positives avoided

- Templates that look valid to humans but fail the simple regex parser.
- Adding concept as a graph node creates isolated nodes → ORPHAN_NARRATIVE_NODE, ISOLATED_NODE errors.
