.PHONY: setup run test lint format build check doctor help \
        docs-check code-check test-check lint-check format-check type-check premise-check \
        graph-check godot-check playwright-check aes-verify asset-verify \
        hostile-lint shadow-count kanban-check diffstory-check \
        install-hooks install-mcp install-skill uninstall-skill configure-tokens clean

AES_LANGUAGE ?= python
AES_LINT ?= ruff check
AES_TEST ?= pytest --cov=src --cov-fail-under=10
AES_FORMAT ?= ruff format
AES_BUILD ?= python -m build
AES_RUN ?= python -m src.main || python src/main.py
AES_PYTHON ?= python3
AES_CLI ?= $(AES_PYTHON) -m aes_game
AES_MYPY ?= mypy --strict

export AES_LANGUAGE AES_LINT AES_TEST AES_FORMAT AES_BUILD AES_RUN AES_CLI AES_MYPY
export PYTHONPATH := src:$(PYTHONPATH)

# ============================================================================
# Basic Commands
# ============================================================================

setup:
	@echo "Setting up $(AES_LANGUAGE)..."
	uv sync 2>/dev/null || pip install -e ".[dev]"

install: install-pip install-skill
	@echo ""
	@echo "🎉 aes-game fully installed!"
	@echo "  CLI:    aes-game"
	@echo "  Skills: ~/.config/opencode/skills/aes-game-builder/"
	@echo ""
	@echo "Usage:"
	@echo "  aes-game init "My Game" --genre platformer"
	@echo "  aes-game brainstorm --concept "Neon platformer""
	@echo "  aes-game graph validate --all --input graphs"
	@echo "  make check"

install-pip:
	@echo "📦 Installing Python package..."
	@if pip install -e ".[dev]" 2>/dev/null; then \
		echo "✅ aes-game CLI installed"; \
	else \
		echo "⚠️  pip install failed — checking if externally managed..."; \
		if python3 -m pip install -e ".[dev]" 2>&1 | grep -q "externally-managed-environment"; then \
			echo "🔧 Detected externally-managed environment — creating virtualenv..."; \
			python3 -m venv .venv 2>/dev/null || python3 -m venv venv 2>/dev/null || { \
				echo "❌ Failed to create virtualenv. Install python3-venv first."; \
				exit 1; \
			}; \
			. .venv/bin/activate 2>/dev/null || . venv/bin/activate 2>/dev/null || { \
				echo "❌ Failed to activate virtualenv."; \
				exit 1; \
			}; \
			pip install -e ".[dev]"; \
			echo "✅ aes-game CLI installed in .venv"; \
		else \
			echo "❌ pip install failed for an unknown reason."; \
			exit 1; \
		fi; \
	fi
	@echo "🔗 Creating aes-game command in PATH..."
	@mkdir -p ~/.local/bin
	@echo '#!/usr/bin/env bash' > ~/.local/bin/aes-game
	@echo "PROJECT_DIR=$(shell pwd)" >> ~/.local/bin/aes-game
	@echo 'exec "$$PROJECT_DIR/.venv/bin/aes-game" "$$@"' >> ~/.local/bin/aes-game
	@chmod +x ~/.local/bin/aes-game
	@echo "✅ aes-game CLI available at ~/.local/bin/aes-game"
	@echo "   Make sure ~/.local/bin is in your PATH (e.g., add 'export PATH=$$HOME/.local/bin:$$PATH' to ~/.bashrc)"

run:
	@$(AES_RUN)

test:
	@$(AES_TEST)

lint:
	@$(AES_LINT) src tests

format:
	@$(AES_FORMAT) src tests

build:
	@$(AES_BUILD)

# ============================================================================
# Quality Gates
# ============================================================================

lint-check:
	@$(AES_LINT) src tests

format-check:
	@$(AES_FORMAT) --check src tests

type-check:
	@$(AES_MYPY) src/aes_game

test-check:
	@$(AES_TEST)

# ============================================================================
# AES Gates
# ============================================================================

graph-check:
	@echo "🔍 Running graph validation..."
	@$(AES_CLI) graph validate --all --input graphs

godot-check:
	@echo "🎮 Checking Godot..."
	@which godot 2>/dev/null && echo "✅ Godot found" || echo "⚠️ Godot not installed"

playwright-check:
	@echo "🎭 Checking Playwright..."
	@which playwright 2>/dev/null || npx playwright --version 2>/dev/null || echo "⚠️ Playwright not installed"

aes-verify:
	@echo "🔐 Running AES pipeline verification..."
	@$(AES_CLI) verify verify --phase all

asset-verify:
	@echo "📦 Verifying assets..."
	@$(AES_CLI) assets verify

hostile-lint:
	@echo "🛡️ Running hostile lint..."
	@$(AES_CLI) verify hostile-lint --file

shadow-count:
	@echo "📁 Counting shadow docs..."
	@find aes/shadow -type f -name "*.md" 2>/dev/null | wc -l || echo "0"

kanban-check:
	@echo "📋 Checking kanban..."
	@test -f aes/kanban.md && echo "✅ Kanban exists" || echo "⚠️ Kanban not found"

diffstory-check:
	@echo "📝 Checking diffstory..."
	@test -f aes/verification/*.json 2>/dev/null && echo "✅ Verification artifacts found" || echo "⚠️ No verification artifacts"

# ============================================================================
# CI
# ============================================================================

check: test lint format type-check graph-check godot-check playwright-check aes-verify asset-verify kanban-check

# ============================================================================
# Docs
# ============================================================================

docs-check:
	@echo "📚 Checking documentation..."
	@test -f docs/VISION.md && echo "✅ VISION.md" || echo "❌ VISION.md missing"
	@test -f docs/REQUIREMENTS.md && echo "✅ REQUIREMENTS.md" || echo "❌ REQUIREMENTS.md missing"
	@test -f docs/DESIGN.md && echo "✅ DESIGN.md" || echo "❌ DESIGN.md missing"
	@test -f docs/QUALITY_GATES.md && echo "✅ QUALITY_GATES.md" || echo "❌ QUALITY_GATES.md missing"

doctor:
	@echo "👨‍⚕️ Running doctor checks..."
	@python --version
	@pip --version
	@which ruff 2>/dev/null || echo "⚠️ ruff not installed"
	@which pytest 2>/dev/null || echo "⚠️ pytest not installed"

# ============================================================================
# Hooks & Install
# ============================================================================

install-hooks:
	@echo "🪝 Installing git hooks..."
	@mkdir -p .git/hooks
	@cp .aes/hooks/pre-commit.sh .git/hooks/pre-commit 2>/dev/null || echo "⚠️ Pre-commit hook source not found"
	@chmod +x .git/hooks/pre-commit
	@echo "✅ Git hooks installed"

install-mcp:
	@echo "🔌 Installing MCP config..."
	@mkdir -p .opencode
	@{ \
		echo '{'; \
		echo '  "mcpServers": {'; \
		echo '    "filesystem": { "command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", "."] },'; \
		echo '    "playwright": { "command": "npx", "args": ["-y", "@playwright/mcp"] },'; \
		echo '    "godot": { "command": "npx", "args": ["-y", "@volkorn-games/godot-mcp"] }'; \
		echo '  }'; \
		echo '}'; \
		} > .opencode/config.json
		@echo "✅ MCP config written to .opencode/config.json"

install-skill:
	@echo "📦 Installing OpenCode skill..."
	@mkdir -p ~/.config/opencode/skills/aes-game-builder
	@cp SKILL.md ~/.config/opencode/skills/aes-game-builder/
	@cp skill.yaml ~/.config/opencode/skills/aes-game-builder/
	@cp triggers.yaml ~/.config/opencode/skills/aes-game-builder/
	@echo "✅ AES Game Builder skill installed to ~/.config/opencode/skills/aes-game-builder/"
	@echo "   Trigger commands: aes-game init, brainstorm, assets, graph, test, build, verify"
	@echo "   Run: make uninstall-skill to remove"

uninstall-skill:
	@echo "🗑️ Removing OpenCode skill..."
	@rm -rf ~/.config/opencode/skills/aes-game-builder
	@echo "✅ AES Game Builder skill removed"

configure-tokens:
	@echo "🔧 Configuring API tokens for AES Game Builder..."
	@echo ""
	@echo "This will create ~/.config/aes-game/config.yaml with your API tokens."
	@echo "You can also set them via environment variables:"
	@echo "  AES_GAME_GOOGLE_FONTS_API_KEY=..."
	@echo "  AES_GAME_FREESOUND_TOKEN=..."
	@echo ""
	@$(AES_PYTHON) scripts/configure_tokens.py
	@echo ""
	@echo "✅ Token configuration complete!"
	@echo "Test with: aes-game assets discover --source google-fonts --tags sans-serif --max 1"

clean:
	@echo "🧹 Cleaning..."
	@rm -rf build/ dist/ *.egg-info/ .pytest_cache/ .mypy_cache/ .ruff_cache/ __pycache__/ src/__pycache__/ tests/__pycache__/
	@echo "✅ Cleaned"
