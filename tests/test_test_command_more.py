"""Additional tests for commands/test.py (T020 coverage)."""

from pathlib import Path

from typer.testing import CliRunner

from aes_game.commands.test import app


def test_test_ui_headless_mocked(tmp_path: Path, monkeypatch) -> None:
    from aes_game.testing.godot_headless import GodotTestResult

    def fake_run_godot_headless_tests(project_dir, godot_binary="godot"):
        return GodotTestResult(
            name="godot_headless",
            passed=True,
            duration_ms=500.0,
            output="All tests passed",
        )

    import aes_game.commands.test as test_mod

    monkeypatch.setattr(test_mod, "run_godot_headless_tests", fake_run_godot_headless_tests)

    runner = CliRunner()
    result = runner.invoke(
        app,
        ["ui", "--mode", "headless", "--project", str(tmp_path)],
    )

    assert result.exit_code == 0, result.output
    assert "PASSED" in result.output


def test_test_ui_headless_failed(tmp_path: Path, monkeypatch) -> None:
    from aes_game.testing.godot_headless import GodotTestResult

    def fake_run_godot_headless_tests(project_dir, godot_binary="godot"):
        return GodotTestResult(
            name="godot_headless",
            passed=False,
            duration_ms=500.0,
            output="",
            error="Test failed",
        )

    import aes_game.commands.test as test_mod

    monkeypatch.setattr(test_mod, "run_godot_headless_tests", fake_run_godot_headless_tests)

    runner = CliRunner()
    result = runner.invoke(
        app,
        ["ui", "--mode", "headless", "--project", str(tmp_path)],
    )

    assert result.exit_code != 0


def test_test_ui_unknown_mode() -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["ui", "--mode", "invalid"])

    assert result.exit_code != 0
    assert "Unknown mode" in result.output


def test_test_ui_web_no_project(tmp_path: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(
        app,
        ["ui", "--mode", "web", "--project", str(tmp_path / "nonexistent")],
    )

    # Should fail because no graphs exist
    assert result.exit_code != 0
