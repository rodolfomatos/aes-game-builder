# T002 — Align graph gate / MCP config with AES quality gates

- **Status:** Done
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T001

## Objective

Make domain gates real and aligned: `aes-game graph validate --all` works (and actually validates graph files), MCP config exists, and Makefile gate uses the real CLI.

## Scope

**In scope:**
- Add `--all` flag to `graph validate` (and keep default-all behavior)
- Implement actual validation of `.mmd` files using `graph.validators.validate_all`
- Exit non-zero on BLOCKER/ERROR (and on warnings when `--strict`)
- Make `make graph-check` call the CLI meaningfully
- Ensure `.opencode/config.json` exists (MCP gate)
- Add tests

**Out of scope:**
- Full graph generation from brainstorming (existing placeholder ok)
- Godot/Playwright installation

## Phase 0 — Reconnaissance

- `docs/QUALITY_GATES.md` requires `aes-game graph validate --all` (BLOCKER).
- Current CLI: `graph validate` had no `--all` and was placeholder; Makefile `graph-check` used `$(AES_RUN) graph validate --all 2>/dev/null || true` (hid failures).
- `.opencode/config.json` missing though `make install-mcp` exists.

## Phase 1 — Hostile Analysis

**ASSUMPTIONS:**
- [KNOWN] Gate expects `--all`. 
- [KNOWN] Validators exist and are tested by smoke.
- [INFERRED] Graph files will live in `graphs/*.mmd`; missing dir should be a clear failure/warning.
- [ASSUMED] Making graph-check fail on errors won't break CI unnecessarily; but missing graphs dir in fresh repo is common.
- [RISK] If we make gate strict when no graphs exist, `make check` fails on empty projects. Mitigation: `--all` validates all selected types; when no files found, report clearly and exit 1 only if files were expected? Better: fail if directory missing or no .mmd files? For gate, prefer explicit "no graphs found" as BLOCKER with actionable message. Also allow `--input`.
- [COST OF WRONG] Low-medium: CI annoyance vs false confidence.

**Decision:** `graph validate --all` validates all 6 types; scans input dir for `<type>.mmd` (also accepts any *.mmd but maps by name). If no graph files found => BLOCKER error (honest). `--strict` controls warning-as-failure.

## Phase 2 — Plan

- Update `graph.py` validate command: add `--all` flag, load files, call `validate_all`, print table, exit 1 on errors/warnings per strict.
- Update Makefile `graph-check` to run real command (no `|| true`).
- Generate `.opencode/config.json`.
- Add tests with Typer runner.

## Phase 3 — Evidence (executed)

- `make graph-check` → all 6 types **PASS**, exit 0
- `PYTHONPATH=src python3 -m aes_game graph validate --all --input graphs` → exit 0
- `pytest tests/test_graph_validate.py` → **3 passed**
  - missing dir → non-zero + "No graph files"
  - reference graphs → exit 0 + PASS
  - invalid graphs → non-zero
- `make install-mcp` → `.opencode/config.json` written; JSON valid; servers `filesystem, godot, playwright`
- `make lint` → All checks passed
- `make format-check` → 30 files already formatted
- `make test` → **16 passed, coverage 44.25%**

## Phase 5 — Critical Review

**Fixed a real bug in the gate implementation I first wrote:** severity comparison used lowercase (`"error"`) while `Severity` values are uppercase (`"ERROR"`), so all failures were silently treated as PASS. Caught by tightening the test to assert a non-zero exit on invalid graphs.
**Mypy config fixed as prerequisite:** `[tool.mypy.plugins]` was malformed (dict instead of list), causing mypy to abort. Corrected to `plugins = ["pydantic.mypy"]` + `mypy_path = "src"`, and `type-check` now runs on `src/aes_game`. Real debt is 183 errors (T004), down from an aborted run.
**Parser limitation (pre-existing, out of scope):** `GraphValidator._parse_mermaid` ignores edges written on the same line as a node definition (e.g. `a[Label] --> b[Label]`). Documented as follow-up T009.
**Reference graphs:** added `graphs/*.mmd` + README so the domain gate has real inputs instead of being skipped with `|| true`.

## Acceptance Criteria

- [x] `aes-game graph validate --all --input <dir>` works
- [x] returns exit code 1 on invalid/missing graphs
- [x] returns exit code 0 on valid graphs
- [x] `.opencode/config.json` exists with filesystem/playwright/godot
- [x] tests pass
