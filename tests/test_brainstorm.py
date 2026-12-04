"""Test for AES brainstorm command."""

from typer.main import get_command

from src.aes_game.commands.brainstorm import app


def test_brainstorm_command_exists():
    """Test that brainstorm command is registered."""
    cmd = get_command(app)
    assert "brainstorm" in cmd.commands


def test_list_personas_command_exists():
    """Test that list-personas command is registered."""
    cmd = get_command(app)
    assert "list-personas" in cmd.commands


def test_synth_command_exists():
    """Test that synth command is registered."""
    cmd = get_command(app)
    assert "synth" in cmd.commands
