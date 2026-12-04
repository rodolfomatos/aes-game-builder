"""Graph validation rules for Mermaid graphs."""

import re
from enum import StrEnum
from typing import TypeAlias

from pydantic import BaseModel, Field

NodeMap: TypeAlias = dict[str, str]
EdgeList: TypeAlias = list[tuple[str, str, str]]


class Severity(StrEnum):
    ERROR = "ERROR"
    WARNING = "WARNING"
    INFO = "INFO"


class ValidationIssue(BaseModel):
    """A validation issue found in a graph."""

    graph_type: str
    severity: Severity
    rule_id: str
    message: str
    node_ids: list[str] = Field(default_factory=list)
    line_number: int | None = None


class ValidationResult(BaseModel):
    """Result of graph validation."""

    graph_type: str
    valid: bool
    issues: list[ValidationIssue]
    node_count: int
    edge_count: int


class GraphValidator:
    """Base class for graph validators."""

    def __init__(self, graph_type: str) -> None:
        self.graph_type = graph_type

    def validate(self, mermaid_content: str) -> ValidationResult:
        """Validate a Mermaid graph."""
        issues: list[ValidationIssue] = []

        # Parse graph
        nodes, edges = self._parse_mermaid(mermaid_content)

        # Run validation rules
        issues.extend(self._validate_structure(nodes, edges))
        issues.extend(self._validate_semantics(nodes, edges))
        issues.extend(self._validate_rules(nodes, edges))

        # Determine validity (ERROR = invalid)
        valid = not any(i.severity == Severity.ERROR for i in issues)

        return ValidationResult(
            graph_type=self.graph_type,
            valid=valid,
            issues=issues,
            node_count=len(nodes),
            edge_count=len(edges),
        )

    def _parse_mermaid(self, content: str) -> tuple[NodeMap, EdgeList]:
        """Parse Mermaid graph into nodes and edges."""
        nodes = {}
        edges = []

        lines = content.strip().split("\n")
        for _i, line in enumerate(lines):
            line = line.strip()

            # Match node definitions: ID[Label] or ID((Label)) etc.
            node_match = re.match(r"^(\w+)\s*[\[\(\{].*[\]\)\}]", line)
            if node_match:
                node_id = node_match.group(1)
                label = line
                nodes[node_id] = label
                continue

            # Match edges: A --> B or A -->|label| B
            edge_match = re.match(r"^(\w+)\s*-->\s*(\|.*?\|)?\s*(\w+)", line)
            if edge_match:
                from_id = edge_match.group(1)
                label = edge_match.group(2) or ""
                to_id = edge_match.group(3)
                edges.append((from_id, to_id, label.strip("|")))
                # Ensure nodes exist
                if from_id not in nodes:
                    nodes[from_id] = from_id
                if to_id not in nodes:
                    nodes[to_id] = to_id
                continue

            # Match edges with different arrow types
            edge_match2 = re.match(r"^(\w+)\s*--\s*(\|.*?\|)?\s*(\w+)", line)
            if edge_match2:
                from_id = edge_match2.group(1)
                label = edge_match2.group(2) or ""
                to_id = edge_match2.group(3)
                edges.append((from_id, to_id, label.strip("|")))
                if from_id not in nodes:
                    nodes[from_id] = from_id
                if to_id not in nodes:
                    nodes[to_id] = to_id

        return nodes, edges

    def _validate_structure(self, nodes: NodeMap, edges: EdgeList) -> list[ValidationIssue]:
        """Basic structural validation."""
        issues: list[ValidationIssue] = []

        # Check for empty graph
        if not nodes:
            issues.append(
                ValidationIssue(
                    graph_type=self.graph_type,
                    severity=Severity.ERROR,
                    rule_id="EMPTY_GRAPH",
                    message="Graph has no nodes",
                )
            )

        # Check for isolated nodes (no edges in or out)
        connected = set()
        for from_id, to_id, _ in edges:
            connected.add(from_id)
            connected.add(to_id)

        for node_id in nodes:
            if node_id not in connected and len(nodes) > 1:
                issues.append(
                    ValidationIssue(
                        graph_type=self.graph_type,
                        severity=Severity.WARNING,
                        rule_id="ISOLATED_NODE",
                        message=f"Node '{node_id}' has no connections",
                        node_ids=[node_id],
                    )
                )

        return issues

    def _validate_semantics(self, nodes: NodeMap, edges: EdgeList) -> list[ValidationIssue]:
        """Semantic validation - to be overridden."""
        return []

    def _validate_rules(self, nodes: NodeMap, edges: EdgeList) -> list[ValidationIssue]:
        """Graph-type specific rules - to be overridden."""
        return []

    def _has_cycle(self, edges: list[tuple[str, str, str]]) -> list[list[str]]:
        """Detect cycles in graph. Returns list of cycles found."""
        # Build adjacency list
        adj: dict[str, list[str]] = {}
        for from_id, to_id, _ in edges:
            if from_id not in adj:
                adj[from_id] = []
            adj[from_id].append(to_id)

        cycles = []
        visited = set()
        rec_stack = set()
        path = []

        def dfs(node: str) -> bool:
            visited.add(node)
            rec_stack.add(node)
            path.append(node)

            for neighbor in adj.get(node, []):
                if neighbor not in visited:
                    if dfs(neighbor):
                        return True
                elif neighbor in rec_stack:
                    # Found cycle
                    cycle_start = path.index(neighbor)
                    cycles.append(path[cycle_start:] + [neighbor])
                    return True

            rec_stack.remove(node)
            path.pop()
            return False

        for node in adj:
            if node not in visited:
                dfs(node)

        return cycles

    def _find_reachable(self, edges: list[tuple[str, str, str]], start: str) -> set[str]:
        """Find all nodes reachable from start."""
        adj: dict[str, list[str]] = {}
        for from_id, to_id, _ in edges:
            if from_id not in adj:
                adj[from_id] = []
            adj[from_id].append(to_id)

        reachable = set()
        stack = [start]

        while stack:
            node = stack.pop()
            if node in reachable:
                continue
            reachable.add(node)
            stack.extend(adj.get(node, []))

        return reachable

    def _find_dead_ends(self, nodes: NodeMap, edges: EdgeList) -> list[str]:
        """Find nodes with no outgoing edges (potential dead ends)."""
        has_outgoing = set()
        for from_id, _, _ in edges:
            has_outgoing.add(from_id)

        dead_ends = []
        for node_id in nodes:
            if node_id not in has_outgoing:
                dead_ends.append(node_id)

        return dead_ends


class MechanicGraphValidator(GraphValidator):
    """Validator for Mechanic Dependency graphs."""

    def __init__(self) -> None:
        super().__init__("mechanic")

    def _validate_semantics(self, nodes: NodeMap, edges: EdgeList) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []

        # Rule: No cycles in mechanic dependencies
        cycles = self._has_cycle(edges)
        for cycle in cycles:
            issues.append(
                ValidationIssue(
                    graph_type=self.graph_type,
                    severity=Severity.ERROR,
                    rule_id="MECHANIC_CYCLE",
                    message=f"Cycle detected in mechanic dependencies: {' -> '.join(cycle)}",
                    node_ids=cycle,
                )
            )

        # Rule: Must have a root/core mechanic
        has_incoming = set()
        for _, to_id, _ in edges:
            has_incoming.add(to_id)

        roots = [n for n in nodes if n not in has_incoming]
        if not roots:
            issues.append(
                ValidationIssue(
                    graph_type=self.graph_type,
                    severity=Severity.ERROR,
                    rule_id="NO_ROOT_MECHANIC",
                    message="No root mechanic found (all mechanics have dependencies)",
                )
            )
        elif len(roots) > 1:
            issues.append(
                ValidationIssue(
                    graph_type=self.graph_type,
                    severity=Severity.WARNING,
                    rule_id="MULTIPLE_ROOTS",
                    message=f"Multiple root mechanics: {', '.join(roots)}",
                    node_ids=roots,
                )
            )

        return issues

    def _validate_rules(self, nodes: NodeMap, edges: EdgeList) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []

        # Rule: Leaf mechanics should be implementable (have no outgoing edges = atomic)
        dead_ends = self._find_dead_ends(nodes, edges)
        for node in dead_ends:
            label = nodes.get(node, "").lower()
            if any(keyword in label for keyword in ["core", "base", "abstract"]):
                issues.append(
                    ValidationIssue(
                        graph_type=self.graph_type,
                        severity=Severity.WARNING,
                        rule_id="ABSTRACT_LEAF",
                        message=f"Leaf mechanic '{node}' appears abstract: {label}",
                        node_ids=[node],
                    )
                )

        return issues


class ProgressionGraphValidator(GraphValidator):
    """Validator for Progression Flow graphs."""

    def __init__(self) -> None:
        super().__init__("progression")

    def _validate_semantics(self, nodes: NodeMap, edges: EdgeList) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []

        # Rule: All nodes must be reachable from Start
        start_nodes = [n for n in nodes if "start" in n.lower() or "begin" in n.lower()]
        if not start_nodes:
            issues.append(
                ValidationIssue(
                    graph_type=self.graph_type,
                    severity=Severity.ERROR,
                    rule_id="NO_START_NODE",
                    message="No start node found (looking for 'start' or 'begin')",
                )
            )
        else:
            start = start_nodes[0]
            reachable = self._find_reachable(edges, start)
            unreachable = set(nodes.keys()) - reachable
            if unreachable:
                issues.append(
                    ValidationIssue(
                        graph_type=self.graph_type,
                        severity=Severity.ERROR,
                        rule_id="UNREACHABLE_NODES",
                        message=f"Nodes unreachable from start: {', '.join(unreachable)}",
                        node_ids=list(unreachable),
                    )
                )

        # Rule: No dead ends (except explicit end nodes)
        dead_ends = self._find_dead_ends(nodes, edges)
        end_nodes = [n for n in nodes if any(kw in n.lower() for kw in ["end", "finish", "complete", "gameover"])]

        for node in dead_ends:
            if node not in end_nodes:
                issues.append(
                    ValidationIssue(
                        graph_type=self.graph_type,
                        severity=Severity.ERROR,
                        rule_id="DEAD_END",
                        message=f"Dead end node (no outgoing edges): {node}",
                        node_ids=[node],
                    )
                )

        return issues

    def _validate_rules(self, nodes: NodeMap, edges: EdgeList) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []

        # Rule: Retry cycles should be explicit (contain "retry", "fail", "lose")
        cycles = self._has_cycle(edges)
        for cycle in cycles:
            cycle_str = " -> ".join(cycle).lower()
            if not any(kw in cycle_str for kw in ["retry", "fail", "lose", "repeat", "again"]):
                issues.append(
                    ValidationIssue(
                        graph_type=self.graph_type,
                        severity=Severity.WARNING,
                        rule_id="IMPLICIT_RETRY_CYCLE",
                        message=f"Cycle may be implicit retry: {' -> '.join(cycle)}",
                        node_ids=cycle,
                    )
                )

        return issues


class AssetGraphValidator(GraphValidator):
    """Validator for Asset Pipeline graphs."""

    def __init__(self) -> None:
        super().__init__("asset")

    ALLOWED_LICENSES = {"CC0", "CC-BY", "MIT", "OGA-BY", "CC-BY-SA", "GPL"}

    def _validate_semantics(self, nodes: NodeMap, edges: EdgeList) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []

        # Rule: Every asset node should have a license edge
        asset_nodes = [
            n
            for n in nodes
            if "asset" in n.lower() or "sprite" in n.lower() or "audio" in n.lower() or "font" in n.lower()
        ]

        for asset in asset_nodes:
            has_license = False
            for from_id, _to_id, label in edges:
                if from_id == asset and "license" in label.lower():
                    has_license = True
                    # Check license validity
                    license_match = re.search(r"license[:\s]+([A-Z0-9\-\+]+)", label, re.IGNORECASE)
                    if license_match:
                        lic = license_match.group(1).upper()
                        if lic not in self.ALLOWED_LICENSES:
                            issues.append(
                                ValidationIssue(
                                    graph_type=self.graph_type,
                                    severity=Severity.ERROR,
                                    rule_id="INVALID_LICENSE",
                                    message=f"Asset '{asset}' has non-allowed license: {lic}",
                                    node_ids=[asset],
                                )
                            )
                    break

            if not has_license:
                issues.append(
                    ValidationIssue(
                        graph_type=self.graph_type,
                        severity=Severity.ERROR,
                        rule_id="MISSING_LICENSE",
                        message=f"Asset '{asset}' missing license declaration",
                        node_ids=[asset],
                    )
                )

        return issues

    def _validate_rules(self, nodes: NodeMap, edges: EdgeList) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []

        # Rule: Format compatibility edges should exist for Godot
        format_keywords = [".png", ".ogg", ".wav", ".tres", ".tscn", ".glb", ".gltf", ".ttf"]

        for asset in nodes:
            label = nodes[asset].lower()
            if any(kw in label for kw in format_keywords):
                # Check for import edge
                has_import = any(from_id == asset and "import" in label.lower() for from_id, _, label in edges)
                if not has_import:
                    issues.append(
                        ValidationIssue(
                            graph_type=self.graph_type,
                            severity=Severity.WARNING,
                            rule_id="MISSING_IMPORT",
                            message=f"Asset '{asset}' has format but no import declaration",
                            node_ids=[asset],
                        )
                    )

        return issues


class NarrativeGraphValidator(GraphValidator):
    """Validator for Narrative graphs."""

    def __init__(self) -> None:
        super().__init__("narrative")

    def _validate_semantics(self, nodes: NodeMap, edges: EdgeList) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []

        # Rule: No orphan nodes (all nodes must have at least one connection)
        connected = set()
        for from_id, to_id, _ in edges:
            connected.add(from_id)
            connected.add(to_id)

        for node_id in nodes:
            if node_id not in connected and len(nodes) > 1:
                issues.append(
                    ValidationIssue(
                        graph_type=self.graph_type,
                        severity=Severity.ERROR,
                        rule_id="ORPHAN_NARRATIVE_NODE",
                        message=f"Narrative node '{node_id}' is isolated",
                        node_ids=[node_id],
                    )
                )

        # Rule: Branches should have conditions
        branch_nodes = [n for n in nodes if "choice" in n.lower() or "branch" in n.lower()]
        for branch in branch_nodes:
            outgoing = [(to, label) for from_id, to, label in edges if from_id == branch]
            for to_node, label in outgoing:
                if not label and len(outgoing) > 1:
                    issues.append(
                        ValidationIssue(
                            graph_type=self.graph_type,
                            severity=Severity.WARNING,
                            rule_id="UNLABELED_BRANCH",
                            message=f"Branch from '{branch}' to '{to_node}' has no condition label",
                            node_ids=[branch, to_node],
                        )
                    )

        return issues

    def _validate_rules(self, nodes: NodeMap, edges: EdgeList) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []

        # Rule: All branches should converge or end explicitly
        # (Complex check - simplified)
        return issues


class EconomyGraphValidator(GraphValidator):
    """Validator for System Economy graphs."""

    def __init__(self) -> None:
        super().__init__("economy")

    def _validate_semantics(self, nodes: NodeMap, edges: EdgeList) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []

        # Identify node types from labels
        sources = [
            n for n in nodes if any(kw in nodes[n].lower() for kw in ["source", "gain", "earn", "pickup", "reward"])
        ]
        sinks = [
            n for n in nodes if any(kw in nodes[n].lower() for kw in ["sink", "spend", "cost", "purchase", "upgrade"])
        ]
        pools = [
            n
            for n in nodes
            if any(kw in nodes[n].lower() for kw in ["pool", "balance", "currency", "inventory", "wallet"])
        ]

        # Rule: Every source should connect to a pool
        for source in sources:
            outgoing = [to for from_id, to, _ in edges if from_id == source]
            if not any(to in pools for to in outgoing):
                issues.append(
                    ValidationIssue(
                        graph_type=self.graph_type,
                        severity=Severity.WARNING,
                        rule_id="SOURCE_NO_POOL",
                        message=f"Source '{source}' doesn't connect to a pool",
                        node_ids=[source],
                    )
                )

        # Rule: Every sink should connect from a pool
        for sink in sinks:
            incoming = [from_id for from_id, to, _ in edges if to == sink]
            if not any(from_id in pools for from_id in incoming):
                issues.append(
                    ValidationIssue(
                        graph_type=self.graph_type,
                        severity=Severity.WARNING,
                        rule_id="SINK_NO_POOL",
                        message=f"Sink '{sink}' doesn't connect from a pool",
                        node_ids=[sink],
                    )
                )

        return issues

    def _validate_rules(self, nodes: NodeMap, edges: EdgeList) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []

        # Rule: No infinite loops without player action
        cycles = self._has_cycle(edges)
        for cycle in cycles:
            cycle_labels = []
            for i, node in enumerate(cycle[:-1]):
                next_node = cycle[i + 1]
                for from_id, to_id, label in edges:
                    if from_id == node and to_id == next_node:
                        cycle_labels.append(label.lower())

            # Check if cycle has player action
            has_player_action = any(
                any(kw in label for kw in ["player", "click", "press", "action", "input", "choice"])
                for label in cycle_labels
            )

            if not has_player_action:
                issues.append(
                    ValidationIssue(
                        graph_type=self.graph_type,
                        severity=Severity.ERROR,
                        rule_id="INFINITE_LOOP",
                        message=f"Potential infinite loop without player action: {' -> '.join(cycle)}",
                        node_ids=cycle,
                    )
                )

        return issues


class UXGraphValidator(GraphValidator):
    """Validator for UX Flow graphs (FC-1..FC-9)."""

    def __init__(self) -> None:
        super().__init__("ux")

    def _validate_semantics(self, nodes: NodeMap, edges: EdgeList) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []

        # FC-1: Route exists (check for route declarations)
        route_nodes = [
            n
            for n in nodes
            if "route" in nodes[n].lower() or n.lower() in ["menu", "gameplay", "pause", "settings", "gameover"]
        ]
        if not route_nodes:
            issues.append(
                ValidationIssue(
                    graph_type=self.graph_type,
                    severity=Severity.WARNING,
                    rule_id="FC1_NO_ROUTES",
                    message="No obvious route nodes found (FC-1)",
                )
            )

        # FC-4: Navigation closure - all targets should exist
        all_targets = {to for _, to, _ in edges}
        for target in all_targets:
            if target not in nodes:
                issues.append(
                    ValidationIssue(
                        graph_type=self.graph_type,
                        severity=Severity.ERROR,
                        rule_id="FC4_NAV_CLOSURE",
                        message=f"Navigation target '{target}' has no node (FC-4)",
                        node_ids=[target],
                    )
                )

        return issues

    def _validate_rules(self, nodes: NodeMap, edges: EdgeList) -> list[ValidationIssue]:
        issues: list[ValidationIssue] = []

        # FC-7: Sitemap freshness (would need external check)
        # FC-8: Schema valid (would need YAML check)
        # FC-9: Design system consistency (would need DESIGN.md check)

        return issues


# Validator registry
VALIDATORS = {
    "mechanic": MechanicGraphValidator(),
    "progression": ProgressionGraphValidator(),
    "asset": AssetGraphValidator(),
    "narrative": NarrativeGraphValidator(),
    "economy": EconomyGraphValidator(),
    "ux": UXGraphValidator(),
}


def get_validator(graph_type: str) -> GraphValidator:
    """Get validator for graph type."""
    if graph_type not in VALIDATORS:
        raise ValueError(f"Unknown graph type: {graph_type}. Available: {list(VALIDATORS.keys())}")
    return VALIDATORS[graph_type]


def validate_all(graphs: dict[str, str]) -> dict[str, ValidationResult]:
    """Validate all graphs."""
    results = {}
    for graph_type, content in graphs.items():
        if graph_type in VALIDATORS:
            validator = VALIDATORS[graph_type]
            results[graph_type] = validator.validate(content)
    return results


def validate_graph(graph_type: str, content: str) -> ValidationResult:
    """Validate a single graph."""
    validator = get_validator(graph_type)
    return validator.validate(content)
