"""Smoke tests to ensure modules import and basic structures work."""

from aes_game.graph.types import Graph, GraphEdge, GraphNode, GraphType
from aes_game.graph.validators import (
    AssetGraphValidator,
    EconomyGraphValidator,
    MechanicGraphValidator,
    NarrativeGraphValidator,
    ProgressionGraphValidator,
    UXGraphValidator,
    validate_all,
    validate_graph,
)
from aes_game.personas.registry import get_persona, get_persona_names
from aes_game.personas.synthesizer import PersonaSynthesizer
from aes_game.scraping.catalog import AssetCatalog
from aes_game.scraping.license import LicenseValidator


def test_personas_registered():
    names = get_persona_names()
    assert len(names) == 8
    for n in ["player", "educator", "parent", "developer", "accessibility", "narrative", "systems", "child"]:
        assert n in names
        p = get_persona(n)
        assert p.name == n
        assert p.prompt_template


def test_synthesizer_empty_graph():
    s = PersonaSynthesizer()
    g = s._empty_graph("mechanic")
    assert "graph TD" in g


def test_validators_instantiate():
    for v in [
        MechanicGraphValidator(),
        ProgressionGraphValidator(),
        AssetGraphValidator(),
        NarrativeGraphValidator(),
        EconomyGraphValidator(),
        UXGraphValidator(),
    ]:
        r = v.validate("graph TD\n    A[Start] --> B[End]")
        assert r.graph_type


def test_validate_graph_dispatch():
    r = validate_graph("mechanic", "graph TD\n    A[Core] --> B[Jump]")
    assert r.graph_type == "mechanic"


def test_validate_all_graphs():
    graphs = {
        "mechanic": "graph TD\n    A[Core] --> B[Jump]",
        "progression": "graph LR\n    A[Start] --> B[End]",
    }
    results = validate_all(graphs)
    assert "mechanic" in results
    assert "progression" in results


def test_game_graph_to_mermaid():
    g = Graph(
        type=GraphType.MECHANIC,
        nodes=[GraphNode(id="a", label="Core"), GraphNode(id="b", label="Jump")],
        edges=[GraphEdge(from_id="a", to_id="b")],
    )
    m = g.to_mermaid()
    assert "graph" in m
    assert "Core" in m
    assert "a --> b" in m


def test_license_validator():
    v = LicenseValidator()
    r = v.validate("CC0")
    assert r.allowed
    r2 = v.validate("GPL")
    assert not r2.allowed


def test_asset_catalog_tmp(tmp_path):
    db = tmp_path / "catalog.db"
    _cat = AssetCatalog(db)
    assert db.exists()
