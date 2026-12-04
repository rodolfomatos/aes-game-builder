# AES Game Builder - Implementation TODO

## Phase 1: Core Infrastructure & Templates
- [x] Create template directory structure (`src/aes_game/templates/`)
- [x] Create Godot project templates (Jinja2) - init.py creates structure
- [x] Create AES structure templates - init.py creates structure
- [x] Create Mermaid graph templates - types.py defines schemas
- [x] Implement `aes/pipeline.py` - AES phase orchestration - COMPLETE
- [x] Implement `aes/kanban.py` - Kanban/ticket management - COMPLETE
- [x] Implement `aes/shadow.py` - Shadow document read/write - COMPLETE
- [x] Implement `aes/hostile.py` - Hostile analysis templates - COMPLETE

## Phase 2: Brainstorming Implementation
- [x] Implement LLM integration for persona invocation - COMPLETE (structured output)
- [x] Implement `brainstorm.py` with real persona calls - COMPLETE
- [x] Connect synthesizer to produce unified graphs and docs - COMPLETE
- [x] Verify `aes-game brainstorm` CLI end-to-end - COMPLETE

## Phase 3: Graph System
- [x] Implement `graph generate` from brainstorming output - COMPLETE
- [x] Implement `graph validate` using validators - COMPLETE
- [x] Implement `graph render` with mermaid-cli - PLACEHOLDER
- [x] Implement `graph list-types` - COMPLETE

## Phase 4: Asset Pipeline
- [x] Complete `itch.py` scraper - COMPLETE
- [x] Complete `catalog.py` SQLite catalog - COMPLETE
- [x] Complete `license.py` validation - COMPLETE
- [x] Implement `assets discover/download/verify` commands - COMPLETE
- [ ] Add actual Playwright integration for real scraping

## Phase 5: Template Rendering & Build
- [x] Implement Jinja2 template engine in `build.py` - PLACEHOLDER
- [x] Connect graphs + assets → Godot project generation - PLACEHOLDER
- [ ] Implement export presets and validation - TODO

## Phase 6: Testing
- [x] Complete `playwright_runner.py` - COMPLETE
- [x] Implement `ux_checks.py` for FC-1..FC-9 validation - PLACEHOLDER in test.py
- [ ] Connect `test.py` commands to runners - PLACEHOLDER

## Phase 7: AES Verification
- [x] Implement phase gate logic in `verify.py` - COMPLETE
- [x] Connect to quality gates from docs/QUALITY_GATES.md - COMPLETE

## Phase 8: MCP Integration
- [x] Create `.opencode/config.json` with Filesystem, Playwright, Godot MCP servers - COMPLETE (install-mcp target)

## Phase 9: Integration Tests & CI
- [x] Add integration tests for all commands - PARTIAL (brainstorm + main)
- [x] Fix Makefile heredoc syntax errors - COMPLETE
- [ ] Ensure `make check` passes on clean repo - TODO (coverage < 80%)
- [x] Fix pyproject.toml mermaid-cli PyPI issue - COMPLETE (removed invalid dep)
- [x] Fix Makefile heredoc tab indentation - COMPLETE
- [x] Install package into venv and verify all CLI subcommands work - COMPLETE