---
id: SD-LEARN-2026-12-04-t016-itchio-scraping
type: learn
date: 2026-12-04T18:00:00Z
ticket: T016
title: "Robots.txt compliance and rate limiting must be real, not stubbed"
score: 0.85
provenance: "aes/tickets/T016-itchio-scraping-real.md"
epistemic_state: validated
---

# Robots.txt compliance and rate limiting must be real, not stubbed

## Claim

A web scraper must actually fetch and respect `robots.txt` and enforce rate limits. Stubbing these (returning `False`/`True` unconditionally) creates false confidence and legal/ethical risk.

## Evidence

- `src/aes_game/scraping/itch.py:203` (before fix): `_check_robots_compliance` returned `False` always — stubbed.
- `src/aes_game/scraping/itch.py` (after fix): `_ensure_robots_checked()` fetches `https://itch.io/robots.txt`, parses with `RobotFileParser`; `can_fetch(url)` checks per-URL; `_check_robots_compliance()` reports if search URL is disallowed.
- `MIN_DELAY = 2.0` enforced in `_rate_limit()` (CLAUDE.md requirement).
- `tests/test_assets_command.py`: 4 tests pass (no network).
- `make lint` + `make format-check` + `make type-check` pass on changed files.

## Rule

1. Fetch `robots.txt` lazily, once per scraper instance.
2. Use `RobotFileParser.can_fetch()` per URL before scraping.
3. Enforce `MIN_DELAY` between requests (async sleep).
4. Default to permissive (`True`) only if robots.txt is unreachable — document this choice; reviewer should consider deny-by-default.
5. Never commit API keys or tokens (CLAUDE.md).

## False positives avoided

- Returning `False` from `_check_robots_compliance` unconditionally would make the scraper think everything is allowed when it might not be.
- Returning `True` unconditionally would violate robots.txt and potentially the itch.io ToS.
