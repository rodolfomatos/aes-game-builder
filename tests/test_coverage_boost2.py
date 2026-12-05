"""Additional coverage boost tests (T020)."""

from pathlib import Path

from typer.testing import CliRunner

from aes_game.commands.init import _sanitize_project_name
from aes_game.commands.init import app as init_app
from aes_game.scraping.catalog import AssetCatalog
from aes_game.scraping.license import (
    LicenseType,
    validate_license,
)
from aes_game.testing.godot_headless import GodotHeadlessConfig, GodotHeadlessRunner


def test_sanitize_project_name_edge_cases() -> None:
    assert _sanitize_project_name("A.B-C_d") == "a.b-c_d"
    assert _sanitize_project_name("  Spaces  ") == "spaces"
    assert _sanitize_project_name("UPPER CASE") == "upper-case"
    assert _sanitize_project_name("!!!") is None


def test_license_validate_all_types() -> None:
    for lt in LicenseType:
        result = validate_license(lt.value)
        assert result.license == lt


def test_catalog_mark_downloaded(tmp_path: Path) -> None:
    db_path = tmp_path / "catalog.db"
    catalog = AssetCatalog(db_path)

    from aes_game.scraping.itch import AssetMetadata

    asset = AssetMetadata(
        id="test123",
        title="Test",
        author="Author",
        author_url="https://itch.io/user",
        description="Test asset",
        license="CC0",
        tags=[],
        preview_images=[],
        download_url=None,
        page_url="https://itch.io/game",
        file_formats=[],
    )
    catalog.add_asset(asset)
    catalog.mark_downloaded("test123", tmp_path / "assets" / "sprite.png")

    asset2 = catalog.get_asset("test123")
    assert asset2 is not None
    assert asset2.local_path == str(tmp_path / "assets" / "sprite.png")


def test_godot_headless_not_available(tmp_path: Path) -> None:
    config = GodotHeadlessConfig(project_dir=tmp_path, godot_binary="nonexistent-godot")
    runner = GodotHeadlessRunner(config)
    result = runner.run_gut_tests()
    assert result.passed is False
    assert result.error == "Godot binary not found"

    result2 = runner.run_single_test("some_test")
    assert result2.passed is False
    assert result2.error == "Godot binary not found"


def test_init_sanitize_in_command(tmp_path: Path) -> None:
    """Test that init rejects bad names via the CLI."""
    runner = CliRunner()
    result = runner.invoke(init_app, ["../evil", "--output", str(tmp_path)])
    assert result.exit_code != 0

    result2 = runner.invoke(init_app, ["GoodName", "--output", str(tmp_path)])
    assert result2.exit_code == 0
