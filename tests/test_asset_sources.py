"""Tests for the external project sources catalogue (T012)."""

from pathlib import Path

import pytest

from aes_game.asset_sources import (
    SourceNotFoundError,
    find_by_id,
    find_by_keyword,
    find_by_license,
    find_by_type,
    load_sources,
    suggest_for_concept,
)

CATALOGUE_PATH = Path(__file__).parent.parent / "src" / "aes_game" / "asset_sources.yaml"


@pytest.fixture
def sources() -> list[dict]:
    return load_sources(CATALOGUE_PATH)


def test_load_sources_returns_list(sources: list[dict]) -> None:
    assert isinstance(sources, list)
    assert len(sources) == 12


def test_load_sources_entries_have_required_fields(sources: list[dict]) -> None:
    required = {"id", "name", "type", "repo", "license", "godot_versions", "produces", "install_hint", "status"}
    for entry in sources:
        assert required.issubset(entry.keys()), f"Missing fields in {entry}"


def test_find_by_id(sources: list[dict]) -> None:
    entry = find_by_id(sources, "jolt-physics")
    assert entry["name"] == "JoltPhysics"
    assert entry["type"] == "godot_extension"
    assert entry["license"] == "MIT"


def test_find_by_id_not_found(sources: list[dict]) -> None:
    with pytest.raises(SourceNotFoundError):
        find_by_id(sources, "does-not-exist")


def test_find_by_type(sources: list[dict]) -> None:
    extensions = find_by_type(sources, "godot_extension")
    assert len(extensions) >= 1
    assert all(e["type"] == "godot_extension" for e in extensions)

    tools = find_by_type(sources, "external_tool")
    assert len(tools) >= 1


def test_find_by_license(sources: list[dict]) -> None:
    mit = find_by_license(sources, "MIT")
    assert len(mit) >= 1
    assert all("MIT" in e["license"] for e in mit)

    gpl = find_by_license(sources, "GPL-3.0")
    assert len(gpl) >= 1


def test_find_by_keyword(sources: list[dict]) -> None:
    physics = find_by_keyword(sources, "physics")
    assert len(physics) >= 1
    assert any(e["id"] == "jolt-physics" for e in physics)

    voxel = find_by_keyword(sources, "voxel")
    assert any(e["id"] in ("godot-voxel", "terrain3d") for e in voxel)


def test_suggest_for_concept(sources: list[dict]) -> None:
    suggestions = suggest_for_concept(sources, "A voxel terrain game with physics")
    ids = [s["id"] for s in suggestions]
    assert "godot-voxel" in ids or "terrain3d" in ids
    assert "jolt-physics" in ids


def test_suggest_for_concept_empty(sources: list[dict]) -> None:
    assert suggest_for_concept(sources, "") == []
    assert suggest_for_concept(sources, "a") == []


def test_suggest_for_concept_dedupes(sources: list[dict]) -> None:
    suggestions = suggest_for_concept(sources, "physics physics physics physics")
    ids = [s["id"] for s in suggestions]
    assert len(ids) == len(set(ids))
