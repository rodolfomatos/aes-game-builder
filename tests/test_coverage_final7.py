"""Coverage boost - assets.py, init.py, test.py, verify.py (T020)."""

from pathlib import Path
from unittest.mock import patch

import yaml
from typer.testing import CliRunner

from aes_game.commands.assets import app as assets_app
from aes_game.commands.init import app as init_app
from aes_game.commands.test import app as test_app
from aes_game.commands.verify import app as verify_app
from aes_game.scraping.catalog import AssetCatalog


def test_assets_discover_empty(tmp_path: Path) -> None:
    from aes_game.scraping.itch import search_itch_assets_sync

    import aes_game.commands.assets as assets_mod

    original = assets_mod.search_itch_assets_sync
    assets_mod.search_itch_assets_sync = lambda *a, **k: []
    try:
        catalog = tmp_path / "catalog.db"
        runner = CliRunner()
        result = runner.invoke(
            assets_app,
            ["discover", "--tags", "platformer", "--output", str(catalog)],
        )
        assert result.exit_code == 0
        assert "0 raw asset(s) found" in result.output
    finally:
        assets_mod.search_itch_assets_sync = original


def test_assets_verify_full(tmp_path: Path) -> None:
    manifest = tmp_path / "assets" / "manifest.yaml"
    manifest.parent.mkdir(parents=True)
    manifest.write_text(
        yaml.safe_dump(
            {
                "assets": [
                    {"id": "a1", "license": "CC0", "download_url": "https://example.com/a.png"},
                    {"id": "a2", "license": "CC-BY", "download_url": "https://example.com/b.png"},
                ]
            }
        ),
        encoding="utf-8",
    )
    runner = CliRunner()
    result = runner.invoke(assets_app, ["verify", "--manifest", str(manifest)])
    assert result.exit_code == 0
    assert "Verification complete" in result.output


def test_verify_all_phases(tmp_path: Path) -> None:
    docs_dir = tmp_path / "docs"
    docs_dir.mkdir(parents=True)
    (docs_dir / "HOSTILE_INSIGHTS.md").write_text("# Hostile Insights", encoding="utf-8")

    shadow_dir = tmp_path / "aes" / "shadow"
    shadow_dir.mkdir(parents=True)
    (shadow_dir / "SD-CI.md").write_text("# Shadow doc", encoding="utf-8")

    tickets_dir = tmp_path / "aes" / "tickets"
    tickets_dir.mkdir(parents=True)
    (tickets_dir / "T001-plan.md").write_text("# Plan", encoding="utf-8")
    (tickets_dir / "T002-build.md").write_text("# Build\nDiffstory: templates rendered\n", encoding="utf-8")

    tests_dir = tmp_path / "tests"
    tests_dir.mkdir(parents=True)
    (tests_dir / "test_dummy.py").write_text("def test_dummy():\n    assert True\n", encoding="utf-8")

    aes_dir = tmp_path / "aes"
    aes_dir.mkdir(parents=True, exist_ok=True)
    (aes_dir / "kanban.md").write_text("# Kanban\n- [x] Done ticket\n", encoding="utf-8")

    runner = CliRunner()
    result = runner.invoke(verify_app, ["verify", "--phase", "all", "--project", str(tmp_path)])
    assert result.exit_code == 0
    assert "AES verification passed" in result.output


def test_init_various_names(tmp_path: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(init_app, ["../evil", "--output", str(tmp_path)])
    assert result.exit_code != 0
    result = runner.invoke(init_app, ["GoodName", "--output", str(tmp_path)])
    assert result.exit_code == 0
    result = runner.invoke(init_app, ["", "--output", str(tmp_path)])
    assert result.exit_code != 0


def test_assets_catalog_full(tmp_path: Path) -> None:
    db_path = tmp_path / "catalog.db"
    catalog = AssetCatalog(db_path)

    from aes_game.scraping.itch import AssetMetadata

    asset = AssetMetadata(
        id="t1",
        title="Test Asset",
        author="Author",
        author_url="https://itch.io/user",
        description="Description",
        license="CC0",
        tags=["pixel-art"],
        preview_images=["https://example.com/img.png"],
        download_url=None,
        page_url="https://itch.io/game/1",
        file_formats=[".png"],
        file_size="1MB",
        updated="2024-01-01",
    )
    catalog.add_asset(asset)
    catalog.mark_downloaded("t1", tmp_path / "sprite.png")
    catalog.record_usage("t1", "game1", "scene1", "player")

    a2 = catalog.get_asset("t1")
    assert a2 is not None
    assert a2.local_path == str(tmp_path / "sprite.png")

    results = catalog.search_assets(licenses=["CC0"])
    assert len(results) == 1
    results = catalog.search_assets(licenses=["MIT"])
    assert len(results) == 0
