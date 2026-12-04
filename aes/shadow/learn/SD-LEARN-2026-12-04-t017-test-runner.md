---
id: SD-LEARN-2026-12-04-t017-test-runner
type: learn
date: 2026-12-04T18:30:00Z
ticket: T017
title: "Typer sync commands need asyncio.run() for async Playwright runner"
score: 0.8
provenance: "aes/tickets/T017-test-runner-playwright-godot.md"
epistemic_state: validated
---

# Typer sync commands need asyncio.run() for async Playwright runner

## Claim

Typer CLI commands are synchronous functions, but Playwright's API is async. To call an async function from a sync Typer command, wrap it with `asyncio.run()`.

## Evidence

- `src/aes_game/commands/test.py` — `ui` command calls `asyncio.run(run_playwright_tests(...))` because `run_playwright_tests` is async.
- `tests/test_test_command.py` — 4 tests pass (no real browser needed).
- `make lint` + `make format-check` pass.

## Rule

1. Sync Typer command → wrap async calls with `asyncio.run()`.
2. Don't make Typer commands `async def` (Typer doesn't support async commands natively).
3. Mock async dependencies in tests (avoid real browser/Godot in CI).

## False positives avoided

- Making the Typer command `async def` would not work with `typer.run()` or `CliRunner().invoke()`.
- Calling `await` in a sync function is a syntax error.
