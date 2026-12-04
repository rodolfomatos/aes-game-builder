"""Tests for the build command (T015 template rendering)."""

from pathlib import Path

from typer.testing import CliRunner

from aes_game.commands.build import _load_assets_manifest, _load_graphs, _render_templates, app


def test_load_graphs_empty_dir(tmp_path: Path) -> None:
    assert _load_graphs(tmp_path / "graphs") == {}


def test_load_graphs_reads_mmd(tmp_path: Path) -> None:
    graphs_dir = tmp_path / "graphs"
    graphs_dir.mkdir()
    (graphs_dir / "mechanic.mmd").write_text("graph TD\n    A[Core] --> B[Mechanic]")
    (graphs_dir / "progression.mmd").write_text("graph LR\n    Start --> L1[Level 1]")

    graphs = _load_graphs(graphs_dir)
    assert set(graphs.keys()) == {"mechanic", "progression"}
    assert "graph TD" in graphs["mechanic"]
    assert "graph LR" in graphs["progression"]


def test_load_assets_manifest_missing(tmp_path: Path) -> None:
    assert _load_assets_manifest(tmp_path / "assets" / "manifest.yaml") == {}


def test_render_templates_writes_files(tmp_path: Path) -> None:
    templates_dir = Path(__file__).parent.parent / "src" / "aes_game" / "templates" / "godot"
    output_dir = tmp_path / "build"
    output_dir.mkdir(parents=True)

    context = {
        "game_name": "TestGame",
        "graphs": {
            "mechanic": "graph TD\n    A[Core] --> B[Mechanic]",
            "progression": "graph LR\n    Start --> L1[Level 1]",
        },
        "assets": {},
        "input_actions": [
            {"name": "ui_left", "key": "Left"},
            {"name": "ui_right", "key": "Right"},
        ],
        "autoloads": [
            {"name": "GameManager", "path": "scripts/autoloads/game_manager.gd"},
        ],
    }

    written = _render_templates(templates_dir, output_dir, context)

    assert len(written) == 5
    assert "project.godot" in written
    assert "scenes/main_menu.tscn" in written
    assert "scripts/autoloads/game_manager.gd" in written
    assert "scripts/components/player_controller.gd" in written
    assert "export_presets.cfg" in written

    project_godot = (output_dir / "project.godot").read_text()
    assert 'config/name="TestGame"' in project_godot
    assert "ui_left=Left" in project_godot
    assert "ui_right=Right" in project_godot


def test_build_command_requires_graphs(tmp_path: Path) -> None:
    """build must fail when no graphs exist."""
    project_dir = tmp_path / "project"
    project_dir.mkdir()

    runner = CliRunner()
    result = runner.invoke(app, ["build", "--project", str(project_dir), "--no-verify"])

    assert result.exit_code != 0


def test_build_command_creates_project(tmp_path: Path) -> None:
    """build creates a complete Godot project when graphs exist."""
    project_dir = tmp_path / "project"
    graphs_dir = project_dir / "graphs"
    graphs_dir.mkdir(parents=True)
    (graphs_dir / "mechanic.mmd").write_text("graph TD\n    A[Core] --> B[Mechanic]")
    (graphs_dir / "progression.mmd").write_text("graph LR\n    Start --> L1[Level 1]")

    runner = CliRunner()
    result = runner.invoke(
        app,
        ["build", "--project", str(project_dir), "--output", str(tmp_path / "build"), "--no-verify"],
    )

    assert result.exit_code == 0, result.output
    assert "5 file(s) written" in result.output

    build_dir = tmp_path / "build"
    assert (build_dir / "project.godot").is_file()
    assert (build_dir / "scenes" / "main_menu.tscn").is_file()
    assert (build_dir / "scripts" / "autoloads" / "game_manager.gd").is_file()
    assert (build_dir / "scripts" / "components" / "player_controller.gd").is_file()
    assert (build_dir / "export_presets.cfg").is_file()
