"""Tests for UX manifest validation FC-1..FC-9 (T017)."""

from pathlib import Path

import yaml

from aes_game.testing.ux_checks import UXValidator


def _write_manifest(tmp_path: Path, filename: str, data: dict) -> Path:
    path = tmp_path / filename
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return path


def test_ux_validator_loads_manifests(tmp_path: Path) -> None:
    _write_manifest(
        tmp_path,
        "main_menu.yaml",
        {
            "schema": "aes/ux-v1",
            "page": "main_menu",
            "title": "Main Menu",
            "route": "/",
            "estado": "ESPECIFICADO",
            "components": [{"name": "PlayButton", "type": "button"}],
            "navigates_to": ["gameplay"],
            "data_surface": [],
            "design_system": "@ilabuporto/design-system",
        },
    )
    _write_manifest(
        tmp_path,
        "gameplay.yaml",
        {
            "schema": "aes/ux-v1",
            "page": "gameplay",
            "title": "Gameplay",
            "route": "/game",
            "estado": "ESPECIFICADO",
            "components": [{"name": "HUD", "type": "container"}],
            "navigates_to": ["pause_menu"],
            "data_surface": ["player_score"],
            "design_system": "@ilabuporto/design-system",
        },
    )

    validator = UXValidator(tmp_path)
    assert len(validator.manifests) == 2
    routes = {m.route for m in validator.manifests}
    assert routes == {"/", "/game"}


def test_fc_1_route_exists(tmp_path: Path) -> None:
    _write_manifest(
        tmp_path,
        "ok.yaml",
        {
            "schema": "aes/ux-v1",
            "page": "Ok",
            "route": "/ok",
            "estado": "ESPECIFICADO",
            "components": [],
            "navigates_to": [],
            "data_surface": [],
            "design_system": "ds",
        },
    )
    _write_manifest(
        tmp_path,
        "no_route.yaml",
        {
            "schema": "aes/ux-v1",
            "page": "NoRoute",
            "route": "",
            "estado": "ESPECIFICADO",
            "components": [],
            "navigates_to": [],
            "data_surface": [],
            "design_system": "ds",
        },
    )

    validator = UXValidator(tmp_path)
    result = validator._fc_1_route_exists()
    assert result.passed is False
    assert result.severity == "BLOCKER"
    assert "NoRoute" in result.detail


def test_fc_4_navigation_closure(tmp_path: Path) -> None:
    _write_manifest(
        tmp_path,
        "a.yaml",
        {
            "schema": "aes/ux-v1",
            "page": "A",
            "route": "/a",
            "estado": "ESPECIFICADO",
            "components": [],
            "navigates_to": ["/b"],
            "data_surface": [],
            "design_system": "ds",
        },
    )
    _write_manifest(
        tmp_path,
        "b.yaml",
        {
            "schema": "aes/ux-v1",
            "page": "B",
            "route": "/b",
            "estado": "ESPECIFICADO",
            "components": [],
            "navigates_to": [],
            "data_surface": [],
            "design_system": "ds",
        },
    )
    _write_manifest(
        tmp_path,
        "c.yaml",
        {
            "schema": "aes/ux-v1",
            "page": "C",
            "route": "/c",
            "estado": "ESPECIFICADO",
            "components": [],
            "navigates_to": ["/nonexistent"],
            "data_surface": [],
            "design_system": "ds",
        },
    )

    validator = UXValidator(tmp_path)
    result = validator._fc_4_navigation_closure()
    assert result.passed is False
    assert "nonexistent" in result.detail


def test_fc_8_yaml_schema(tmp_path: Path) -> None:
    _write_manifest(
        tmp_path,
        "valid.yaml",
        {
            "schema": "aes/ux-v1",
            "page": "Valid",
            "route": "/valid",
            "estado": "ESPECIFICADO",
            "components": [],
            "navigates_to": [],
            "data_surface": [],
            "design_system": "ds",
        },
    )
    _write_manifest(
        tmp_path,
        "invalid.yaml",
        {
            "schema": "other/v2",
            "page": "Invalid",
            "route": "/invalid",
            "estado": "ESPECIFICADO",
            "components": [],
            "navigates_to": [],
            "data_surface": [],
            "design_system": "ds",
        },
    )

    validator = UXValidator(tmp_path)
    result = validator._fc_8_yaml_schema()
    assert result.passed is False
    assert "Invalid" in result.detail


def test_fc_9_design_system(tmp_path: Path) -> None:
    _write_manifest(
        tmp_path,
        "with_ds.yaml",
        {
            "schema": "aes/ux-v1",
            "page": "WithDS",
            "route": "/with-ds",
            "estado": "ESPECIFICADO",
            "components": [],
            "navigates_to": [],
            "data_surface": [],
            "design_system": "@ds",
        },
    )
    _write_manifest(
        tmp_path,
        "without_ds.yaml",
        {
            "schema": "aes/ux-v1",
            "page": "WithoutDS",
            "route": "/without-ds",
            "estado": "ESPECIFICADO",
            "components": [],
            "navigates_to": [],
            "data_surface": [],
            "design_system": "",
        },
    )

    validator = UXValidator(tmp_path)
    result = validator._fc_9_design_system()
    assert result.passed is False
    assert "WithoutDS" in result.detail


def test_run_all_returns_all_fc(tmp_path: Path) -> None:
    _write_manifest(
        tmp_path,
        "main.yaml",
        {
            "schema": "aes/ux-v1",
            "page": "Main",
            "route": "/",
            "estado": "ESPECIFICADO",
            "components": [],
            "navigates_to": [],
            "data_surface": [],
            "design_system": "ds",
        },
    )

    validator = UXValidator(tmp_path)
    results = validator.run_all()
    fc_ids = {r.fc_id for r in results}
    assert fc_ids == {"FC-1", "FC-2", "FC-3", "FC-4", "FC-5", "FC-6", "FC-7", "FC-8", "FC-9"}


def test_empty_manifests_dir(tmp_path: Path) -> None:
    validator = UXValidator(tmp_path)
    results = validator.run_all()
    # All checks should pass or be skipped gracefully with no manifests
    assert len(results) == 9
