"""Cross-persona synthesis - Conflict detection and hostile analysis."""

from collections.abc import Callable
from typing import Any, TypedDict

from pydantic import BaseModel

from aes_game.asset_sources import (
    load_sources,
    search_github,
    suggest_for_concept,
)
from aes_game.personas.registry import PersonaInsight, PersonaOutput


class ConflictPattern(TypedDict):
    """A known cross-persona conflict pattern."""

    personas: list[str]
    topic: str
    detector: Callable[[str, str], bool]


class Conflict(BaseModel):
    """Detected conflict between personas."""

    personas: list[str]
    topic: str
    description: str
    severity: str  # "low", "medium", "high"
    suggested_resolution: str


class HostileAnalysis(BaseModel):
    """Hostile analysis output for a conflict."""

    conflict: Conflict
    assumptions: list[str]
    alternatives_considered: list[str]
    risk_if_wrong: str
    cost_of_being_wrong: str  # "low", "medium", "high"
    recommendation: str
    requires_user_confirmation: bool


class SynthesisOutput(BaseModel):
    """Complete synthesis output."""

    unified_insights: list[PersonaInsight]
    conflicts: list[Conflict]
    hostile_analyses: list[HostileAnalysis]
    merged_graphs: dict[str, str]  # graph_type -> mermaid content
    updated_docs: dict[str, str]  # doc_name -> content
    external_project_suggestions: list[dict[str, Any]] = []


class PersonaSynthesizer:
    """Synthesizes outputs from multiple personas into unified design."""

    # Known conflict patterns
    CONFLICT_PATTERNS: list[ConflictPattern] = [
        {
            "personas": ["educator", "child"],
            "topic": "complexity vs simplicity",
            "detector": lambda e, c: "complexity" in str(e).lower() and "simple" in str(c).lower(),
        },
        {
            "personas": ["parent", "player"],
            "topic": "monetization vs fun",
            "detector": lambda p, pl: "monetiz" in str(p).lower() and "replay" in str(pl).lower(),
        },
        {
            "personas": ["developer", "narrative"],
            "topic": "scope vs story depth",
            "detector": lambda d, n: "scope" in str(d).lower() and "branch" in str(n).lower(),
        },
        {
            "personas": ["accessibility", "player"],
            "topic": "challenge vs accessibility",
            "detector": lambda a, p: "alternative" in str(a).lower() and "challenge" in str(p).lower(),
        },
        {
            "personas": ["systems", "child"],
            "topic": "depth vs intuitiveness",
            "detector": lambda s, c: "formula" in str(s).lower() and "intuit" in str(c).lower(),
        },
    ]

    def __init__(self) -> None:
        self.conflicts: list[Conflict] = []
        self.hostile_analyses: list[HostileAnalysis] = []
        self.external_project_suggestions: list[dict[str, Any]] = []

    def synthesize(
        self,
        persona_outputs: dict[str, PersonaOutput],
        concept: str | None = None,
    ) -> SynthesisOutput:
        """Synthesize all persona outputs into unified design.

        Parameters
        ----------
        persona_outputs:
            Outputs from each persona.
        concept:
            Optional game concept description.  When provided, the catalogue of
            external projects is consulted and matching projects are recommended
            in the generated docs.
        """

        # 1. Collect all insights
        all_insights: list[PersonaInsight] = []
        for persona_name, output in persona_outputs.items():
            for insight in output.insights:
                insight_copy = insight.model_copy()
                insight_copy.claim = f"[{persona_name}] {insight_copy.claim}"
                all_insights.append(insight_copy)

        # 2. Detect conflicts
        self.conflicts = self._detect_conflicts(persona_outputs)

        # 3. Generate hostile analyses for conflicts
        self.hostile_analyses = [
            self._generate_hostile_analysis(conflict, persona_outputs) for conflict in self.conflicts
        ]

        # 4. Merge graph fragments
        merged_graphs = self._merge_graphs(persona_outputs)

        # 5. Recommend external projects that match the concept
        self.external_project_suggestions = []
        if concept:
            try:
                catalogue = load_sources()
                self.external_project_suggestions = suggest_for_concept(catalogue, concept)
                # If the static catalogue has no match, search GitHub as a
                # fallback (proposals only — nothing is installed).
                if not self.external_project_suggestions:
                    self.external_project_suggestions = search_github(concept)
            except Exception:
                # Catalogue or network problems must not break synthesis.
                self.external_project_suggestions = []

        # 6. Generate updated docs
        updated_docs = self._generate_docs(persona_outputs, merged_graphs, self.external_project_suggestions)

        return SynthesisOutput(
            unified_insights=all_insights,
            conflicts=self.conflicts,
            hostile_analyses=self.hostile_analyses,
            merged_graphs=merged_graphs,
            updated_docs=updated_docs,
            external_project_suggestions=self.external_project_suggestions,
        )

    def _detect_conflicts(self, outputs: dict[str, PersonaOutput]) -> list[Conflict]:
        """Detect conflicts between persona outputs."""
        conflicts: list[Conflict] = []

        for pattern in self.CONFLICT_PATTERNS:
            p1, p2 = pattern["personas"]
            if p1 in outputs and p2 in outputs:
                # Simple heuristic: check if both personas have insights on related topics
                insights1 = " ".join([i.claim for i in outputs[p1].insights])
                insights2 = " ".join([i.claim for i in outputs[p2].insights])

                if pattern["detector"](insights1, insights2):
                    conflicts.append(
                        Conflict(
                            personas=[p1, p2],
                            topic=pattern["topic"],
                            description=f"{p1} and {p2} have opposing views on {pattern['topic']}",
                            severity="medium",
                            suggested_resolution="Hostile analysis required - document tradeoffs explicitly",
                        )
                    )

        # Also check explicit conflicts reported by personas
        for persona_name, output in outputs.items():
            for conflict_desc in output.conflicts:
                conflicts.append(
                    Conflict(
                        personas=[persona_name],
                        topic="self-reported",
                        description=conflict_desc,
                        severity="high",
                        suggested_resolution="Address in hostile analysis",
                    )
                )

        return conflicts

    def _generate_hostile_analysis(self, conflict: Conflict, outputs: dict[str, PersonaOutput]) -> HostileAnalysis:
        """Generate hostile analysis for a conflict."""

        # Extract relevant insights from conflicting personas
        relevant_insights: list[PersonaInsight] = []
        for p in conflict.personas:
            if p in outputs:
                relevant_insights.extend(outputs[p].insights)

        assumptions = [f"{p} perspective is valid for {conflict.topic}" for p in conflict.personas]

        alternatives = [f"Prioritize {p} perspective" for p in conflict.personas] + [
            f"Find middle ground for {conflict.topic}",
            f"Defer {conflict.topic} to post-v1",
        ]

        risk = (
            f"If we choose wrong: {conflict.description}. "
            f"Could result in game that fails {', '.join(conflict.personas)} goals."
        )

        cost = "high" if conflict.severity == "high" else "medium"

        recommendation = conflict.suggested_resolution

        return HostileAnalysis(
            conflict=conflict,
            assumptions=assumptions,
            alternatives_considered=alternatives,
            risk_if_wrong=risk,
            cost_of_being_wrong=cost,
            recommendation=recommendation,
            requires_user_confirmation=cost == "high",
        )

    def _merge_graphs(self, outputs: dict[str, PersonaOutput]) -> dict[str, str]:
        """Merge graph fragments from all personas into complete graphs."""

        graph_fragments: dict[str, list[str]] = {}

        for output in outputs.values():
            for insight in output.insights:
                for graph_type, fragments in insight.graph_fragments.items():
                    if graph_type not in graph_fragments:
                        graph_fragments[graph_type] = []
                    graph_fragments[graph_type].extend(fragments)

        # Build complete mermaid graphs (simplified - real implementation would be smarter)
        merged: dict[str, str] = {}
        for graph_type, fragments in graph_fragments.items():
            if fragments:
                merged[graph_type] = self._build_graph(graph_type, fragments)
            else:
                merged[graph_type] = self._empty_graph(graph_type)

        return merged

    def _build_graph(self, graph_type: str, fragments: list[str]) -> str:
        """Build a complete mermaid graph from fragments."""

        headers: dict[str, str] = {
            "mechanic": "graph TD\n    Core[Core Mechanic]",
            "progression": "graph LR\n    Start[Start]",
            "asset": "graph TD\n    Assets[Assets]",
            "narrative": "graph TD\n    Intro[Intro Beat]",
            "economy": "graph LR\n    Sources[Sources]",
            "ux": "graph TD\n    Menu[Main Menu]",
        }

        header = headers.get(graph_type, f"graph TD\n    Root[{graph_type}]")

        # Deduplicate fragments
        unique_fragments = list(dict.fromkeys(fragments))

        body = "\n".join(f"    {frag}" for frag in unique_fragments if frag.strip())

        return f"{header}\n{body}"

    def _empty_graph(self, graph_type: str) -> str:
        """Return empty graph template."""
        nl = chr(10)
        templates = {
            "mechanic": "graph TD\n    Core[Core Mechanic] --> M1[Mechanic 1]\n    M1 --> M2[Mechanic 2]",
            "progression": "graph LR\n    Start[Start] --> L1[Level 1]\n    L1 --> L2[Level 2]",
            "asset": "graph TD\n    Assets[Assets] --> A1[Asset 1]\n    A1 -->|license: CC0| L1[License OK]",
            "narrative": (
                "graph TD"
                + nl
                + "    Intro[Intro] --> Beat1[Beat 1]"
                + nl
                + "    Beat1 -->|choice| Branch1[Branch A]"
                + nl
                + "    Beat1 -->|choice| Branch2[Branch B]"
            ),
            "economy": "graph LR\n    Source[Source] --> Pool[Pool]\n    Pool --> Sink[Sink]",
            "ux": "graph TD\n    Menu[Main Menu] --> Play[Gameplay]\n    Play --> Pause[Pause]\n    Pause --> Menu",
        }
        return templates.get(graph_type, f"graph TD\n    {graph_type.title()}[{graph_type}]")

    def _generate_docs(
        self,
        outputs: dict[str, PersonaOutput],
        graphs: dict[str, str],
        external_suggestions: list[dict[str, Any]] | None = None,
    ) -> dict[str, str]:
        """Generate updated documentation from synthesis."""
        external_suggestions = external_suggestions or []

        # VISION.md
        vision_sections: list[str] = []
        for persona_name, output in outputs.items():
            persona_display = persona_name.title()
            insights_summary = "\n".join([f"- {i.claim} (confidence: {i.confidence:.0%})" for i in output.insights[:3]])
            vision_sections.append(f"### {persona_display} Perspective\n{insights_summary}")

        nl = chr(10)
        vision = f"""# Vision

## Problem

[To be filled from synthesis]

## Solution

[To be filled from synthesis]

## Persona Insights

{chr(10).join(vision_sections)}

## Conflicts Identified

{chr(10).join([f"- **{c.topic}** ({', '.join(c.personas)}): {c.description}" for c in self.conflicts])}

## Hostile Analyses

{
            nl.join([
                f"### {ha.conflict.topic}"
                + nl
                + f"**Risk**: {ha.risk_if_wrong}"
                + nl
                + f"**Cost if wrong**: {ha.cost_of_being_wrong}"
                + nl
                + f"**Recommendation**: {ha.recommendation}"
                for ha in self.hostile_analyses
            ])
        }

## External Project Recommendations

{self._format_external_suggestions(external_suggestions)}
"""

        # REQUIREMENTS.md additions
        req_additions: list[str] = []
        for output in outputs.values():
            for insight in output.insights:
                if insight.confidence > 0.7:
                    req_additions.append(f"- [ ] {insight.claim}")

        req_fallback = "- [ ] Core gameplay mechanics" + nl + "- [ ] Progression system" + nl + "- [ ] Save/load"
        requirements = f"""# Requirements

## Functional

{nl.join(req_additions) if req_additions else req_fallback}

## Non-Functional

- Performance: 60 FPS on 5-year-old hardware
- Accessibility: WCAG AA
- Load time: < 3s on 3G (web)

## Constraints

- Engine: Godot 4.3+
- Assets: CC0, CC-BY, MIT, OGA-BY only

## External Project Recommendations

{self._format_external_suggestions(external_suggestions)}
"""

        # PERSONAS.md
        personas_content = "# Personas\n\n"
        for persona_name, output in outputs.items():
            display = persona_name.title()
            personas_content += f"## {display}\n\n"
            for insight in output.insights:
                personas_content += f"- **{insight.claim}** (confidence: {insight.confidence:.0%})\n"
                personas_content += f"  - Evidence: {insight.evidence}\n"
            personas_content += "\n"

        return {
            "VISION.md": vision,
            "REQUIREMENTS.md": requirements,
            "PERSONAS.md": personas_content,
        }

    def _format_external_suggestions(self, suggestions: list[dict[str, Any]]) -> str:
        """Format external project suggestions as markdown."""
        if not suggestions:
            return "_No external projects matched the concept. Consider searching GitHub for relevant libraries._"

        lines: list[str] = []
        for entry in suggestions:
            lines.append(f"### {entry.get('name', 'Unknown')}")
            lines.append(f"- **ID**: {entry.get('id', '-')}")
            lines.append(f"- **Type**: {entry.get('type', '-')}")
            lines.append(f"- **License**: {entry.get('license', '-')}")
            lines.append(f"- **Godot versions**: {', '.join(entry.get('godot_versions', [])) or '-'}")
            lines.append(f"- **Produces**: {', '.join(entry.get('produces', []))}")
            lines.append(f"- **Repo**: {entry.get('repo', '-')}")
            lines.append(f"- **Install**: {entry.get('install_hint', '-')}")
            lines.append(f"- **Status**: {entry.get('status', '-')}")
            notes = entry.get("notes")
            if notes:
                lines.append(f"- **Notes**: {notes}")
            lines.append("")
        return chr(10).join(lines)


def synthesize_personas(
    persona_outputs: dict[str, PersonaOutput],
    concept: str | None = None,
) -> SynthesisOutput:
    """Convenience function to synthesize persona outputs."""
    synthesizer = PersonaSynthesizer()
    return synthesizer.synthesize(persona_outputs, concept=concept)
