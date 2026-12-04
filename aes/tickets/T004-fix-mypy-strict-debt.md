# T004 — Fix `mypy --strict` typing debt

- **Status:** Done
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-04
- **Mode:** AES-standard
- **Depends on:** T001, T002

## Objective

Make `make type-check` pass under `mypy --strict` for `src/aes_game`, without silencing errors globally (`# type: ignore` only with a documented reason) and without changing runtime behavior except where a real bug is exposed.

## Phase 0 — Reconnaissance (measured, not assumed)

`mypy --strict src/aes_game` → **183 errors in 15 files**.

| Code | Count | Meaning |
|---|---|---|
| `no-untyped-def` | 73 | missing parameter/return annotations |
| `type-arg` | 41 | bare `dict`, `list`, `set` |
| `assignment` | 21 | implicit Optional defaults, incompatible assignments |
| `no-untyped-call` | 16 | calls into untyped own functions |
| `has-type` | 8 | loop vars inferred as `object` |
| `index` | 8 | indexing a `str` (real bug in brainstorm) |
| `arg-type` | 5 | wrong argument types (license, itch, catalog) |
| `var-annotated` | 5 | empty containers without annotation |
| `no-any-return` | 2 | returning `Any` from typed function |
| `misc` | 1 | `object` not iterable (brainstorm/synthesizer bug) |
| `operator` | 1 | `object` not callable |
| `attr-defined` | 1 | `PersonaOutput` not re-exported |
| `return-value` | 1 | `_prompt_concept` annotated `str`, returns `dict` |

By file: validators 51, playwright_runner 33, itch 17, brainstorm 17, catalog 13, synthesizer 12, license 8, init 7, pipeline 6, verify 4, assets 4, graph 4, test 3, build 3, `__main__` 1.

## Phase 1 — Hostile Analysis

- **Real bugs exposed (not just annotations):**
  - `brainstorm._prompt_concept` annotated `-> str` but returns `dict`; callers index it with string keys. Also uses `"prompt_data" in dir()` which is always false (locals are not in `dir()`), so interactive values were silently discarded.
  - `catalog.py:163` appends an `int` to a `list[str]`.
  - `license.py` passes `object` into `bool` fields.
  - `synthesizer.py:114` iterates an `object`.
- **Assumption:** strict typing can be achieved without changing behavior; risk: fixing apparent type errors may change semantics. Mitigation: after each file, run tests; for behavior fixes, add/adjust tests.
- **Cost of being wrong:** medium — typing refactors can introduce subtle runtime changes. Reversible with tests.
- **Out of scope:** adding exhaustive tests for uncovered paths (T003); new features.

## Phase 2 — Plan

1. `__main__.py`, `build.py`, `test.py`, `graph.py`, `assets.py`, `verify.py`, `init.py` — annotate typer commands `-> None`.
2. `brainstorm.py` — fix `_prompt_concept` return type + remove `dir()` hack; annotate.
3. `synthesizer.py` — fix loop var typing; annotate helpers.
4. `scraping/*.py` — Optional defaults, generic args, real arg-type bugs.
5. `aes/pipeline.py` — Optional fields, return types.
6. `graph/validators.py` — generic args + annotations (51 errors, largest).
7. `testing/playwright_runner.py` — generic args + Optional defaults + Popen typing.
8. Add `py.typed` already done; keep `disallow_any_generics` satisfied.

## Phase 3 — Evidence (executed)

| Gate | Command | Result |
|---|---|---|
| Type check | `make type-check` | **Success: no issues found in 23 source files** |
| Lint | `make lint` | All checks passed |
| Format | `make format-check` | 31 files already formatted |
| Unit tests | `make test` | **18 passed**, coverage 52.63% |
| Graph gate | `make graph-check` | 6/6 PASS |
| Full gate | `make check` | exits **0** |

Suppression check: `grep -rn "type: ignore" src/aes_game` → **0 occurrences**. No gate weakened; `mypy --strict` unchanged.

Behavior checks:
- `aes-game brainstorm brainstorm --concept "test game" --output /tmp/t004-bs2` → writes 6 graph files (`asset, economy, mechanic, narrative, progression, ux`) and reports the real count.
- New regression tests: `tests/test_brainstorm_command.py` → 2 passed.

## Phase 5 — Critical Review

**Type fixes were mostly mechanical, but two real defects surfaced:**

1. **Prompt defaults were discarded (fixed).** `_prompt_concept` returned a `dict` while annotated `-> str`, and the persona prompt used `concept`, `genre`, `theme`, ... raw CLI arguments guarded by `"prompt_data" in dir()`. That guard is always false (locals are not in `dir()`), so omitted options were formatted as the literal `None`. Now both branches resolve one `prompt_data` mapping and the prompt reads from it. Covered by `test_persona_prompt_receives_resolved_defaults`.
2. **Brainstorm claimed graphs that never reached disk (fixed).** `PersonaResult.graph_fragments` was never attached to a `PersonaInsight`, so `_merge_graphs` always returned `{}` while the CLI printed `6 Mermaid graphs written`. Fragments are now attached once per persona (excluding `conflicts`, which is not a graph type) and the message reports `len(merged_graphs)`. Covered by `test_brainstorm_writes_graphs_from_persona_fragments`.

**Non-defects, honestly recorded:**
- `catalog.py` "int appended to list[str]" was an inference artifact: `params` held mixed values and only needed `list[Any]`. No runtime change.
- `license.py` passing `object` into bool fields: fixed with a `LicenseInfo` TypedDict and explicit `| None` defaults; no behavior change.
- `playwright_runner` `Popen` typing: fixed with `subprocess.Popen[bytes] | None` and an explicit `Playwright | None` attribute, removing the `hasattr` fallback.

**Remaining risk:** the project has no tests exercising `playwright_runner` (browser required) or most `commands/*` modules, so typed-but-unexecuted code paths still carry regression risk. This is T003's scope, not silently assumed covered.

## Diffstory

**What changed:** added `py.typed`; annotated every public/private function in `src/aes_game` (`-> None` for typer commands, return types elsewhere); replaced bare `dict`/`list`/`set` with parameterised types (`NodeMap`, `EdgeList`, `LicenseInfo`, `ConflictPattern`, `TestFunc`); made implicit-`None` defaults explicit (`list[str] | None`, `set[LicenseType] | None`, `Popen[bytes] | None`); replaced the `dir()`-based prompt hack with a single resolved mapping; wired persona graph fragments into synthesis and made graph counts truthful.

**Why these files:** mypy errors were spread across 15 files; the largest were `graph/validators.py` (51) and `testing/playwright_runner.py` (33). Small command modules were fixed first because annotations were unambiguous; scraping/persona modules last because they carried the real bugs.

**Intentionally untouched:** `mypy` strictness, tests, CI config, Makefile gate definitions, graph fixtures, generated docs. No `# type: ignore`. No change to the `cli` interfaces or output schemas.

**How to review:** check the two behavioral diffs in `commands/brainstorm.py` (prompt mapping and fragment attachment), then confirm `make type-check` is clean and `make test` grew from 16 → 18.

## Acceptance Criteria

- [x] `make type-check` exits 0
- [x] `make lint`, `make format-check`, `make test` still pass
- [x] No global suppression added; any local `# type: ignore` has a reason (none used)
- [x] Real bugs (brainstorm prompt defaults, missing graph output) covered by tests
- [x] `make check` exits 0
