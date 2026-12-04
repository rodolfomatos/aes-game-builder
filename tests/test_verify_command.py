"""Tests for the verify command (T018 AES pipeline verification)."""

from pathlib import Path

from typer.testing import CliRunner

from aes_game.commands.verify import _check_build_phase, _check_plan_phase, app


def test_list_phases_command() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["list-phases"])

    assert result.exit_code == 0, result.output
    assert "Plan" in result.output
    assert "Build" in result.output
    assert "Learn" in result.output


def test_hostile_lint_pass(tmp_path: Path) -> None:
    review_file = tmp_path / "review.md"
    review_file.write_text(
        "# Hostile Analysis\n\n"
        "## Risk\n"
        "The assumption that users will read docs is a risk.\n"
        "Cost if wrong: high.\n"
        "\n"
        "See src/aes_game/commands/test.py for implementation.\n",
        encoding="utf-8",
    )

    runner = CliRunner()
    result = runner.invoke(app, ["hostile-lint", str(review_file)])

    assert result.exit_code == 0, result.output
    assert "Hostile lint passed" in result.output


def test_hostile_lint_fail_no_code_ref(tmp_path: Path) -> None:
    review_file = tmp_path / "review.md"
    review_file.write_text(
        "# Hostile Analysis\n\n## Risk\nSome general risk without code references.\n",
        encoding="utf-8",
    )

    runner = CliRunner()
    result = runner.invoke(app, ["hostile-lint", str(review_file)])

    assert result.exit_code != 0


def test_hostile_lint_file_not_found() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["hostile-lint", "/tmp/nonexistent_review.md"])

    assert result.exit_code != 0


def test_check_plan_phase(tmp_path: Path) -> None:
    # No tickets dir
    assert _check_plan_phase(tmp_path / "nonexistent")[0] is False

    # With tickets
    tickets_dir = tmp_path / "aes" / "tickets"
    tickets_dir.mkdir(parents=True)
    (tickets_dir / "T001-plan.md").write_text("# Plan\nSome plan content", encoding="utf-8")

    passed, detail = _check_plan_phase(tmp_path)
    assert passed is True
    assert "plan" in detail.lower() or "ticket" in detail.lower()


def test_check_build_phase_no_diffstory(tmp_path: Path) -> None:
    tickets_dir = tmp_path / "aes" / "tickets"
    tickets_dir.mkdir(parents=True)
    (tickets_dir / "T001-other.md").write_text("# Other\nNo build content", encoding="utf-8")

    passed, detail = _check_build_phase(tmp_path)
    assert passed is False


def test_check_build_phase_with_diffstory(tmp_path: Path) -> None:
    tickets_dir = tmp_path / "aes" / "tickets"
    tickets_dir.mkdir(parents=True)
    (tickets_dir / "T001-build.md").write_text("# Build\nDiffstory: templates rendered\n", encoding="utf-8")

    passed, detail = _check_build_phase(tmp_path)
    assert passed is True
    assert "diffstory" in detail.lower()


def test_check_learn_phase_no_kanban(tmp_path: Path) -> None:
    from aes_game.commands.verify import _check_learn_phase

    passed, detail = _check_learn_phase(tmp_path)
    assert passed is False


def test_check_learn_phase_with_kanban_and_shadow(tmp_path: Path) -> None:
    from aes_game.commands.verify import _check_learn_phase

    aes_dir = tmp_path / "aes"
    aes_dir.mkdir()
    (aes_dir / "kanban.md").write_text("# Kanban\n- [x] Done ticket\n", encoding="utf-8")
    shadow_dir = aes_dir / "shadow"
    shadow_dir.mkdir()
    (shadow_dir / "SD-CI.md").write_text("# Shadow doc\n", encoding="utf-8")

    passed, detail = _check_learn_phase(tmp_path)
    assert passed is True
    assert "shadow" in detail.lower()


def test_verify_command_unknown_phase() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["verify", "--phase", "invalid"])

    assert result.exit_code != 0
    assert "Unknown phase" in result.output
