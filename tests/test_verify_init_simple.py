"""Coverage boost - verify hostile_lint, init sanitize (T020)."""

from pathlib import Path

from typer.testing import CliRunner

from aes_game.commands.init import app as init_app
from aes_game.commands.verify import app as verify_app


def test_verify_hostile_lint_pass(tmp_path: Path) -> None:
    review = tmp_path / "review.md"
    review.write_text(
        "# Hostile Analysis\n\n## Risk\nThe assumption is risky.\n"
        "Cost if wrong: high.\n"
        "See src/aes_game/commands/test.py\n",
        encoding="utf-8",
    )
    runner = CliRunner()
    result = runner.invoke(verify_app, ["hostile-lint", str(review)])
    assert result.exit_code == 0
    assert "Hostile lint passed" in result.output


def test_verify_hostile_lint_fail(tmp_path: Path) -> None:
    review = tmp_path / "review.md"
    review.write_text("Just some text without code references.\n", encoding="utf-8")
    runner = CliRunner()
    result = runner.invoke(verify_app, ["hostile-lint", str(review)])
    assert result.exit_code != 0


def test_init_sanitize_names(tmp_path: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(init_app, ["../evil", "--output", str(tmp_path)])
    assert result.exit_code != 0
    result = runner.invoke(init_app, ["GoodName", "--output", str(tmp_path)])
    assert result.exit_code == 0
    result = runner.invoke(init_app, ["", "--output", str(tmp_path)])
    assert result.exit_code != 0
