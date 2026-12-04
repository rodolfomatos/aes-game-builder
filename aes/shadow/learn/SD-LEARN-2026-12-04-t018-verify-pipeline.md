---
id: SD-LEARN-2026-12-04-t018-verify-pipeline
type: learn
date: 2026-12-04T19:00:00Z
ticket: T018
title: "AES pipeline verify — each phase gate calls a real command"
score: 0.85
provenance: "aes/tickets/T018-aes-pipeline-verify.md"
epistemic_state: validated
---

# AES pipeline verify — each phase gate calls a real command

## Claim

AES pipeline verification should not be a placeholder — each phase gate (PLAN, BUILD, VERIFY, REVIEW, LEARN) must call a real command and report PASS/FAIL. The `--strict` flag should exit != 0 on any failure.

## Evidence

- `src/aes_game/commands/verify.py` — `verify` command implements all 5 phases with `_check_*_phase` functions.
- `tests/test_verify_command.py` — 10 tests pass (list_phases, hostile_lint, plan/build/learn phases, unknown phase).
- `make lint` + `make format-check` + `make type-check` pass on changed files.

## Rule

1. Each phase gate calls a real command (pytest for VERIFY, file existence for PLAN/BUILD/REVIEW/LEARN).
2. `--strict=True` by default — exits != 0 on any phase failure.
3. `--strict/--lenient` flag available for non-blocking mode.
4. Phase check functions return `tuple[bool, str]` (passed, detail).

## False positives avoided

- Reporting all phases as PASS without actually checking anything (placeholder behavior).
- Exiting 0 even when a phase fails (false confidence).
