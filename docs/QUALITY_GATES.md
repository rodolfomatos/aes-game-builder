# Quality Gates

Base gates run via `make check`. Extend this file with domain-specific gates.

## Base Gates (All Projects)

| Gate | Command | Failure Action |
|------|---------|----------------|
| Docs check | `make docs-check` | BLOCKER — docs missing or stale |
| Code check | `make code-check` | BLOCKER — TODOs or structure issues |
| Test check | `make test-check` | BLOCKER — tests fail |
| Lint check | `make lint-check` | BLOCKER — lint errors |
| Format check | `make format-check` | BLOCKER — format changes needed |
| Type check | `make type-check` | BLOCKER — mypy errors |
| Premise check | `make premise-check` | BLOCKER — premise propagation failure |

## Domain-Specific Gates (aes-game-builder)

### CLI Tool Gates

| Gate | Command | Failure Action | Description |
|------|---------|----------------|-------------|
| CLI smoke test | `aes-game --help` | BLOCKER | CLI entry point works |
| Init command | `aes-game init "Test" --genre platformer --dry-run` | BLOCKER | Project scaffolding works |
| Graph validation | `aes-game graph validate --all` | BLOCKER | All 6 graph types validate |
| Asset verify | `aes-game assets verify` | BLOCKER | License compliance |
| MCP config | `cat .opencode/config.json \| jq -e '.mcpServers.filesystem and .mcpServers.playwright and .mcpServers.godot'` | WARNING | MCP servers configured |

### Generated Game Gates (run on example/test games)

| Gate | Command | Failure Action | Description |
|------|---------|----------------|-------------|
| Godot project valid | `godot --check-only` | BLOCKER | Godot project loads without errors |
| GDScript lint | `gdscript-lint` (if installed) | WARNING | GDScript style/issues |
| Unit tests (GUT) | `godot --headless -s res://addons/gut/gut_cmdln.gd` | BLOCKER | Game logic tests pass |
| Playwright UI tests | `aes-game test ui --mode web` | BLOCKER | Web export UI tests pass |
| Godot headless tests | `aes-game test ui --mode headless` | BLOCKER | Headless logic tests pass |
| UX manifest FC-1..FC-9 | `aes-game test ux` | BLOCKER | UX manifests validated |
| Accessibility (WCAG AA) | `aes-game test ui --mode web --category accessibility` | BLOCKER | Contrast, keyboard, labels |
| Performance budgets | `aes-game test ui --mode web --category performance` | WARNING | FPS, memory, load time |
| Asset license check | `aes-game assets verify --manifest generated/assets/manifest.yaml` | BLOCKER | All assets licensed correctly |
| AES structure check | `test -f generated/aes/kanban.md && test -d generated/aes/tickets` | BLOCKER | AES structure present |

### AES Pipeline Gates (for the tool itself)

| Gate | Command | Failure Action | Description |
|------|---------|----------------|-------------|
| Hostile analysis lint | `python3 scripts/hostile_analysis_lint.py < review.md` | WARNING (→ BLOCKER after v1.0) | Hostile analysis references real code |
| Diffstory present | `test -f aes/tickets/TXXX-build.md && grep -q "Diffstory" aes/tickets/TXXX-build.md` | BLOCKER | Build phase produced diffstory |
| Shadow docs created | `ls aes/shadow/SD-*.md 2>/dev/null | wc -l` | WARNING | Learn phase produced shadow docs |
| Kanban updated | `grep -q "done" aes/kanban.md` | BLOCKER | Tickets moved to done |

### CI Pipeline (`.github/workflows/ci.yml`)

```yaml
# Required jobs (all must pass)
jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v3
      - run: uv sync --dev
      - run: make lint-check      # ruff check
      - run: make format-check    # ruff format --check
      - run: make type-check      # mypy strict

  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v3
      - run: uv sync --dev
      - run: make test-check      # pytest with coverage

  graph-validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v3
      - run: uv sync --dev
      - run: aes-game graph validate --all

  godot-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Setup Godot
        uses: firebelley/setup-godot@v2
        with:
          version: 4.3
      - run: aes-game init "CI Test" --genre platformer --dry-run
      - run: cd generated && godot --check-only

  playwright-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v3
      - run: uv sync --dev
      - run: npx playwright install --with-deps chromium
      - run: aes-game init "CI Test" --genre platformer
      - run: cd generated && aes-game test ui --mode web

  aes-verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v3
      - run: uv sync --dev
      - run: aes-game init "CI Test" --genre platformer
      - run: cd generated && aes-game verify --phase all
```

### Gate Severity Summary

| Severity | Gates | Action |
|----------|-------|--------|
| **BLOCKER** | All base gates, CLI smoke, init, graph validate, asset verify, Godot valid, GUT tests, Playwright UI, headless tests, UX FC-1..9, accessibility, AES structure, diffstory, kanban | Must fix before commit/merge |
| **WARNING** | GDScript lint, MCP config, performance budgets, shadow docs, hostile analysis lint (pre-v1.0) | Fix before release, note in PR |

### Local Development

```bash
# Run all gates locally (equivalent to CI)
make check

# Run specific gate categories
make lint-check      # ruff check
make format-check    # ruff format --check
make type-check      # mypy strict
make test-check      # pytest
make graph-check     # aes-game graph validate --all
make godot-check     # godot --check-only on generated
make playwright-check # aes-game test ui --mode web
make aes-verify      # aes-game verify --phase all
```

### Adding New Gates

1. Add gate to appropriate table above
2. Add `make <gate>-check` target to Makefile
3. Add job to `.github/workflows/ci.yml`
4. Set severity (BLOCKER/WARNING)
5. Document in this file