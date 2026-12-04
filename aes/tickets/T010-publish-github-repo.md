# T010 — Publish repository to GitHub

- **Status:** Done
- **Owner:** agent (opencode/big-pickle)
- **Date:** 2026-12-04
- **Mode:** AES-light (operational)
- **Depends on:** T001, T002, T004

## Objective

Create `https://github.com/rodolfomatos/aes-game-builder`, push the existing
history and the T001/T002/T004 work, and keep commits/pushes current as work
moves forward.

## Phase 0 — Reconnaissance

- `git remote -v` → **no remote**.
- `gh auth status` → logged in as `rodolfomatos` with `repo` and `workflow` scopes.
- `gh repo view rodolfomatos/aes-game-builder` → repository does not exist.
- Branch: `master`, one commit (`fbadfe2`), 28 uncommitted paths.
- Secrets scan over `.aes/`, `.opencode/`, `scripts/`, `src/`, `tests/` → no
  credentials, tokens, or private keys found.
- Build artefacts (`.coverage`, `coverage.xml`, `__pycache__`) already ignored;
  `.mypy_cache/`, `.pytest_cache/`, `.ruff_cache/`, `*.egg-info/` were not.

## Phase 1 — Hostile Analysis

- **Risk:** committing generated caches or `egg-info` pollutes history.
  Mitigation: extend `.gitignore` before staging and verify `git status --ignored`.
- **Risk:** publishing a repo with no license. Mitigation: leave license choice
  to the human; do not invent a license.
- **Risk:** pre-commit hook blocks the first commit. Mitigation: hooks are not
  installed (`core.hooksPath` unset); install them with `make install-hooks` so
  future commits are gated, and verify the gate is non-blocking with no
  `current_ticket`.
- **Cost of wrong:** low; history can be rewritten before other collaborators exist.

## Phase 2 — Plan

1. Extend `.gitignore` for caches and `*.egg-info/`.
2. `make install-hooks`; confirm `make check` remains green.
3. Stage, inspect the staged file list, commit the T001/T002/T004 work.
4. `gh repo create rodolfomatos/aes-game-builder --public`, add `origin`, push.
5. Mark this ticket Done with the pushed commit SHA.
6. Commit + push every subsequent meaningful change.

## Acceptance Criteria

- [x] Repository exists at `https://github.com/rodolfomatos/aes-game-builder`
- [x] `origin` points to it and `master` tracks `origin/master`
- [x] No caches, `egg-info`, or secrets in the committed tree
- [x] `make check` green before the push
- [x] Working tree clean after the final push

## Phase 3 — Evidence

- `gh repo create rodolfomatos/aes-game-builder --public` → repository created.
- Initial push: `master -> master` at `6a5d18e6d76240fafac10dc097ac770873827d43`.
- `make check` → exit 0 immediately before the push.
- Staged tree: 70 files; grep for `mypy_cache|pytest_cache|ruff_cache|egg-info|.coverage|coverage.xml` → none.
- CI trigger fixed to include `master` and `pip install -e ".[dev]"`; GitHub Actions run
  [`47355707952`](https://github.com/rodolfomatos/aes-game-builder/actions/runs/47355707952) → **success**. 
