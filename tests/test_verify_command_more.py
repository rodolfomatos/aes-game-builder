"""Additional tests for commands/verify.py (T020 coverage)."""

from pathlib import Path

from typer.testing import CliRunner

from aes_game.commands.verify import (
    _check_build_phase,
    _check_plan_phase,
    _check_review_phase,
    _check_verify_phase,
)


def test_check_verify_phase_tests_pass(tmp_path: Path) -> None:
    # Create a dummy test so pytest has something to run
    (tmp_path / "tests").mkdir(parents=True)
    (tmp_path / "tests" / "test_dummy.py").write_text("def test_dummy():\n    assert True\n", encoding="utf-8")
    passed, detail = _check_verify_phase(tmp_path)
    assert passed is True
    assert "passed" in detail.lower()


def test_check_review_phase(tmp_path: Path) -> None:
    # Create docs/HOSTILE_INSIGHTS.md and aes/shadow/
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir(parents=True)
    (docs_dir / "HOSTILE_INSIGHTS.md").write_text("# Hostile Insights\nSome content", encoding="utf-8")

    shadow_dir = tmp_path / "aes" / "shadow"
    shadow_dir.mkdir(parents=True)
    (shadow_dir / "SD-CI.md").write_text("# Shadow doc", encoding="utf-8")

    passed, detail = _check_review_phase(tmp_path)
    assert passed is True
    assert "shadow" in detail.lower()


def test_check_review_phase_no_hostile(tmp_path: Path) -> None:
    shadow_dir = tmp_path / "aes" / "shadow"
    shadow_dir.mkdir(parents=True)
    (shadow_dir / "SD-CI.md").write_text("# Shadow doc", encoding="utf-8")

    passed, detail = _check_review_phase(tmp_path)
    assert passed is False


def test_check_review_phase_no_shadow(tmp_path: Path) -> None:
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir(parents=True)
    (docs_dir / "HOSTILE_INSIGHTS.md").write_text("# Hostile Insights\nSome content", encoding="utf-8")

    passed, detail = _check_review_phase(tmp_path)
    assert passed is False


def test_check_plan_phase_no_tickets(tmp_path: Path) -> None:
    passed, detail = _check_plan_phase(tmp_path)
    assert passed is False


def test_check_build_phase_no_tickets(tmp_path: Path) -> None:
    passed, detail = _check_build_phase(tmp_path)
    assert passed is False


def test_verify_command_phase_all(tmp_path: Path) -> None:
    from aes_game.commands.verify import app

    # Create minimal project structure
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir(parents=True)
    (docs_dir / "HOSTILE_INSIGHTS.md").write_text("# Hostile Insights\nSome content", encoding="utf-8")

    shadow_dir = tmp_path / "aes" / "shadow"
    shadow_dir.mkdir(parents=True)
    (shadow_dir / "SD-CI.md").write_text("# Shadow doc", encoding="utf-8")

    tickets_dir = tmp_path / "aes" / "tickets"
    tickets_dir.mkdir(parents=True)
    (tickets_dir / "T001-plan.md").write_text("# Plan", encoding="utf-8")
    (tickets_dir / "T002-build.md").write_text("# Build\nDiffstory: templates rendered\n", encoding="utf-8")

    # Create tests dir for pytest to find
    tests_dir = tmp_path / "tests"
    tests_dir.mkdir(parents=True)
    (tests_dir / "test_dummy.py").write_text("def test_dummy():\n    assert True\n", encoding="utf-8")

    # Create kanban.md for LEARN phase
    aes_dir = tmp_path / "aes"
    aes_dir.mkdir(parents=True, exist_ok=True)
    (aes_dir / "kanban.md").write_text("# Kanban\n- [x] Done ticket\n", encoding="utf-8")

    runner = CliRunner()
    result = runner.invoke(app, ["verify", "--phase", "all", "--project", str(tmp_path)])

    assert result.exit_code == 0, result.output
    assert "AES verification passed" in result.output
