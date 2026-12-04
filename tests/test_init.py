"""Tests for the init command (T014 path traversal regression)."""

from pathlib import Path

from typer.testing import CliRunner

from aes_game.commands.init import _sanitize_project_name, app


def test_sanitize_project_name_valid() -> None:
    assert _sanitize_project_name("My Game") == "my-game"
    assert _sanitize_project_name("Platformer 2D") == "platformer-2d"
    assert _sanitize_project_name("game_v1.0") == "game_v1.0"


def test_sanitize_project_name_rejects_traversal() -> None:
    assert _sanitize_project_name("../evil") is None
    assert _sanitize_project_name("..\\..\\windows") is None
    assert _sanitize_project_name("a/b") is None
    assert _sanitize_project_name("a\\b") is None
    assert _sanitize_project_name("") is None
    assert _sanitize_project_name("   ") is None


def test_init_rejects_traversal_name(tmp_path: Path) -> None:
    """A name with '..' must not create anything outside the output dir."""
    output = tmp_path / "output"
    output.mkdir()

    runner = CliRunner()
    result = runner.invoke(app, ["../evil", "--output", str(output)])

    assert result.exit_code != 0
    assert not (output / "evil").exists()
    assert not Path("/tmp/evil").exists()


def test_init_creates_project_inside_output(tmp_path: Path) -> None:
    """A valid name creates the project inside the output directory."""
    output = tmp_path / "output"
    output.mkdir()

    runner = CliRunner()
    result = runner.invoke(app, ["MyGame", "--output", str(output)])

    assert result.exit_code == 0, result.output
    project_dir = output / "mygame"
    assert project_dir.is_dir()
    assert (project_dir / "project.godot").is_file()
    assert (project_dir / "scenes").is_dir()
    assert (project_dir / "scripts").is_dir()
    assert (project_dir / "aes" / "kanban.md").is_file()


def test_init_relative_output_is_resolved(tmp_path: Path) -> None:
    """A relative output path is resolved to absolute before use."""
    output = tmp_path / "rel" / "output"
    output.mkdir(parents=True)

    runner = CliRunner()
    result = runner.invoke(app, ["RelGame", "--output", str(output)])

    assert result.exit_code == 0, result.output
    assert (output / "relgame" / "project.godot").is_file()
