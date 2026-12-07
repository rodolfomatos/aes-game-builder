"""Graph type definitions and schemas."""

import re
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class GraphType(StrEnum):
    MECHANIC = "mechanic"
    PROGRESSION = "progression"
    ASSET = "asset"
    NARRATIVE = "narrative"
    ECONOMY = "economy"
    UX = "ux"


class GraphNode(BaseModel):
    """Graph node with metadata."""

    id: str
    label: str
    type: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class GraphEdge(BaseModel):
    """Graph edge with metadata."""

    from_id: str
    to_id: str
    label: str = ""
    type: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class Graph(BaseModel):
    """Complete graph structure."""

    type: GraphType
    nodes: list[GraphNode] = Field(default_factory=list)
    edges: list[GraphEdge] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)

    def to_mermaid(self) -> str:
        """Convert to Mermaid syntax."""
        lines = [
            "graph "
            + ("TD" if self.type in [GraphType.MECHANIC, GraphType.ASSET, GraphType.NARRATIVE, GraphType.UX] else "LR")
        ]

        # Nodes
        for node in self.nodes:
            if node.type == "start":
                lines.append(f"    {node.id}([{node.label}])")
            elif node.type == "end":
                lines.append(f"    {node.id}[[{node.label}]]")
            elif node.type == "decision":
                lines.append(f"    {node.id}{{{node.label}}}")
            else:
                lines.append(f"    {node.id}[{node.label}]")

        # Edges
        for edge in self.edges:
            if edge.label:
                lines.append(f"    {edge.from_id} -->|{edge.label}| {edge.to_id}")
            else:
                lines.append(f"    {edge.from_id} --> {edge.to_id}")

        return "\n".join(lines)

    @classmethod
    def from_mermaid(cls, graph_type: GraphType, mermaid: str) -> "Graph":
        """Parse from Mermaid — minimal parser for our generated graphs.

        Supports:
        - `graph TD` / `flowchart TD` headers
        - Node definitions: `ID[Label]` (on own line)
        - Edge definitions: `ID --> ID` or `ID -->|label| ID`
        - Combined node+edge: `ID[Label] --> ID2[Label2]`
        - Ignores comments (`%%...`) and empty lines

        Does NOT support indentation-based hierarchy (not valid Mermaid).
        """
        raw_lines = mermaid.splitlines()
        lines = []
        for ln in raw_lines:
            stripped = ln.strip()
            if stripped and not stripped.startswith("%%"):
                lines.append(stripped)

        if not lines or not lines[0].startswith(("graph ", "flowchart ")):
            raise ValueError("Mermaid must start with 'graph TD' or 'flowchart TD'")

        nodes: dict[str, GraphNode] = {}
        edges: list[GraphEdge] = []

        # Node pattern: ID[Label]
        node_re = re.compile(r"(\w+)\[([^\]]+)\]")
        # Edge pattern: A[Label] --> B[Label]  or  A -->|label| B
        edge_re = re.compile(r"(\w+)(?:\[[^\]]+\])?\s*-->\s*(?:\|([^|]+)\|\s*)?(\w+)(?:\[[^\]]+\])?")

        for line in lines[1:]:
            # First, extract all node definitions from the line
            for nid, label in node_re.findall(line):
                if nid not in nodes:
                    nodes[nid] = GraphNode(id=nid, label=label)

            # Then extract all edge definitions from the line
            for src, label, dst in edge_re.findall(line):
                if src not in nodes:
                    nodes[src] = GraphNode(id=src, label=src)
                if dst not in nodes:
                    nodes[dst] = GraphNode(id=dst, label=dst)
                edges.append(GraphEdge(from_id=src, to_id=dst, label=label))

        return cls(type=graph_type, nodes=list(nodes.values()), edges=edges)


# Graph-specific schemas


class MechanicNode(GraphNode):
    """Mechanic dependency node."""

    mechanic_type: str = "base"  # base, composite, unlockable
    implements: list[str] = Field(default_factory=list)
    requires: list[str] = Field(default_factory=list)


class ProgressionNode(GraphNode):
    """Progression flow node."""

    node_type: str = "level"  # start, level, boss, end, retry
    unlocks: list[str] = Field(default_factory=list)
    requires: list[str] = Field(default_factory=list)


class AssetNode(GraphNode):
    """Asset pipeline node."""

    asset_type: str  # sprite, audio, font, tileset, etc.
    license: str
    format: str
    tags: list[str] = Field(default_factory=list)
    source_url: str = ""
    attribution: str = ""


class NarrativeNode(GraphNode):
    """Narrative graph node."""

    beat_type: str = "beat"  # beat, choice, branch, convergence
    conditions: list[str] = Field(default_factory=list)
    chapter: str | None = None


class EconomyNode(GraphNode):
    """System economy node."""

    node_type: str  # source, sink, pool, converter
    resource: str = ""
    rate: float | None = None
    formula: str = ""


class UXNode(GraphNode):
    """UX flow node."""

    page_type: str  # menu, gameplay, overlay, settings
    route: str = ""
    components: list[str] = Field(default_factory=list)
    data_surface: list[str] = Field(default_factory=list)


# Template fragments for graph generation

MECHANIC_TEMPLATE = """graph TD
    Core[Core Mechanic: {core_mechanic}]
    {mechanic_nodes}
    {mechanic_edges}
"""

PROGRESSION_TEMPLATE = """graph LR
    Start[Start]
    {progression_nodes}
    {progression_edges}
"""

ASSET_TEMPLATE = """graph TD
    Assets[Assets]
    {asset_nodes}
    {asset_edges}
"""

NARRATIVE_TEMPLATE = """graph TD
    Intro[Intro: {intro_beat}]
    {narrative_nodes}
    {narrative_edges}
"""

ECONOMY_TEMPLATE = """graph LR
    Sources[Sources]
    {economy_nodes}
    {economy_edges}
"""

UX_TEMPLATE = """graph TD
    Menu[Main Menu]
    {ux_nodes}
    {ux_edges}
"""
