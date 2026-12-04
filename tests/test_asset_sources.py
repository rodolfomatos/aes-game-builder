"""Tests for the external project sources catalogue (T012/T013)."""

import json
from pathlib import Path

import pytest

from aes_game.asset_sources import (
    SourceNotFoundError,
    find_by_id,
    find_by_keyword,
    find_by_license,
    find_by_type,
    load_sources,
    search_github,
    suggest_for_concept,
)

CATALOGUE_PATH = Path(__file__).parent.parent / "src" / "aes_game" / "asset_sources.yaml"

GITHUB_SEARCH_PAYLOAD = {
    "total_count": 1,
    "items": [
        {
            "full_name": "someuser/godot-voxel-terrain",
            "name": "godot-voxel-terrain",
            "html_url": "https://github.com/someuser/godot-voxel-terrain",
            "license": {"spdx_id": "MIT"},
            "description": "Voxel terrain for Godot 4",
        }
    ],
}


class _FakeResponse:
    def __init__(self, payload: dict) -> None:
        self._payload = payload

    def read(self) -> bytes:
        return json.dumps(self._payload).encode("utf-8")

    def __enter__(self) -> "_FakeResponse":
        return self

    def __exit__(self, *args: object) -> None:
        return None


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


def test_search_github_returns_proposals(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_urlopen(req: object, timeout: object = None) -> _FakeResponse:
        assert "github.com" in req.full_url
        return _FakeResponse(GITHUB_SEARCH_PAYLOAD)

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)

    results = search_github("godot voxel terrain", limit=5)

    assert len(results) == 1
    entry = results[0]
    assert entry["name"] == "godot-voxel-terrain"
    assert entry["repo"] == "https://github.com/someuser/godot-voxel-terrain"
    assert entry["license"] == "MIT"
    assert entry["status"] == "candidate"
    assert entry["type"] == "godot_extension"


def test_search_github_network_failure_returns_empty(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(req: object, timeout: object = None) -> None:
        raise OSError("network down")

    monkeypatch.setattr("urllib.request.urlopen", boom)

    results = search_github("anything")
    assert results == []


def test_search_github_unknown_license(monkeypatch: pytest.MonkeyPatch) -> None:
    payload_no_license = {
        "total_count": 1,
        "items": [
            {
                "full_name": "someuser/no-license-repo",
                "name": "no-license-repo",
                "html_url": "https://github.com/someuser/no-license-repo",
                "license": None,
                "description": None,
            }
        ],
    }

    def fake_urlopen(req: object, timeout: object = None) -> _FakeResponse:
        return _FakeResponse(payload_no_license)

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)

    results = search_github("no license repo")
    assert len(results) == 1
    assert results[0]["license"] == "unknown"
    assert results[0]["notes"] == ""


def test_synthesizer_uses_github_fallback_when_catalogue_empty(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """When the static catalogue has no match, search_github is used as fallback."""
    from aes_game.personas.registry import PersonaInsight, PersonaOutput
    from aes_game.personas.synthesizer import PersonaSynthesizer

    def fake_search_github(query: str, limit: int = 5) -> list[dict]:
        return [
            {
                "id": "someuser/quantum-engine",
                "name": "Quantum Engine",
                "type": "godot_extension",
                "repo": "https://github.com/someuser/quantum-engine",
                "license": "MIT",
                "godot_versions": ["4.3"],
                "produces": ["quantum", "physics"],
                "install_hint": "review manually",
                "status": "candidate",
                "notes": "Quantum physics engine",
            }
        ]

    import aes_game.personas.synthesizer as synth_mod

    monkeypatch.setattr(synth_mod, "search_github", fake_search_github)

    insight = PersonaInsight(
        claim="Quantum mechanics are fun",
        confidence=0.8,
        evidence="Player perspective",
        graph_fragments={},
    )
    output = PersonaOutput(
        persona="player",
        insights=[insight],
        summary="Player likes quantum",
        conflicts=[],
    )

    synthesizer = PersonaSynthesizer()
    synthesis = synthesizer.synthesize({"player": output}, concept="quantum blockchain metaverse")

    assert len(synthesis.external_project_suggestions) == 1
    assert synthesis.external_project_suggestions[0]["name"] == "Quantum Engine"
    assert synthesis.external_project_suggestions[0]["status"] == "candidate"

    # Docs should include the external recommendations section.
    vision = synthesis.updated_docs["VISION.md"]
    assert "External Project Recommendations" in vision
    assert "Quantum Engine" in vision
