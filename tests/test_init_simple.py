"""Coverage boost - init.py sanitize (T020)."""

from pathlib import Path

from typer.testing import CliRunner

from aes_game.commands.init import _sanitize_project_name
from aes_game.commands.init import app as init_app


def test_sanitize_project_name_all_cases() -> None:
    # Valid names
    assert _sanitize_project_name("My Game") == "my-game"
    assert _sanitize_project_name("Platformer 2D") == "platformer-2d"
    assert _sanitize_project_name("game_v1.0") == "game_v1.0"
    assert _sanitize_project_name("A.B-C_d") == "a.b-c_d"
    assert _sanitize_project_name("  Spaces  ") == "spaces"
    assert _sanitize_project_name("UPPER CASE") == "upper-case"
    # Invalid names
    assert _sanitize_project_name("../evil") is None
    assert _sanitize_project_name("..\\..\\windows") is None
    assert _sanitize_project_name("a/b") is None
    assert _sanitize_project_name("a\\b") is None
    assert _sanitize_project_name("") is None
    assert _sanitize_project_name("   ") is None
    assert _sanitize_project_name("A&B") is None
    assert _sanitize_project_name("Génération") is None


def test_init_command_names(tmp_path: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(init_app, ["../evil", "--output", str(tmp_path)])
    assert result.exit_code != 0
    result = runner.invoke(init_app, ["GoodName", "--output", str(tmp_path)])
    assert result.exit_code == 0
    result = runner.invoke(init_app, ["", "--output", str(tmp_path)])
    assert result.exit_code != 0
