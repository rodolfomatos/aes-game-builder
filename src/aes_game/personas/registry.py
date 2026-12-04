"""Persona registry - Definitions and prompts for 8 brainstorming personas."""

from dataclasses import dataclass

from pydantic import BaseModel, Field


class PersonaInsight(BaseModel):
    """Structured insight from a persona."""

    claim: str = Field(..., description="The insight claim")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence 0-1")
    evidence: str = Field(..., description="Reasoning or evidence")
    graph_fragments: dict[str, list[str]] = Field(default_factory=dict, description="Mermaid graph fragments by type")


class PersonaOutput(BaseModel):
    """Complete output from a persona analysis."""

    persona: str
    insights: list[PersonaInsight]
    summary: str
    conflicts: list[str] = Field(default_factory=list)


@dataclass
class Persona:
    """Persona definition with prompt template."""

    name: str
    display_name: str
    focus: str
    prompt_template: str
    output_schema: str
    graph_types: list[str]


# Persona Definitions
PERSONAS = {
    "player": Persona(
        name="player",
        display_name="Player",
        focus="Fun, challenge, flow, replayability, 'juice'",
        prompt_template="""You are a PLAYER analyzing this game concept.

CONCEPT: {concept}
GENRE: {genre}
THEME: {theme}
TARGET AGE: {target_age}
CORE MECHANIC: {core_mechanic}

Analyze from a PLAYER'S perspective. What makes this fun? What creates flow?
What are the core loops? What difficulty curve? What gives replayability?

Output structured insights with confidence scores (0-1).
For each insight, provide relevant Mermaid graph fragments:
- mechanic: dependencies between mechanics
- progression: player advancement milestones
- ux: key user journeys

Be specific. Reference the concept details.""",
        output_schema="PersonaOutput",
        graph_types=["mechanic", "progression", "ux"],
    ),
    "educator": Persona(
        name="educator",
        display_name="Educator",
        focus="Learning objectives, scaffolding, assessment, transfer",
        prompt_template="""You are an EDUCATOR analyzing this game concept.

CONCEPT: {concept}
GENRE: {genre}
THEME: {theme}
TARGET AGE: {target_age}
CORE MECHANIC: {core_mechanic}

Analyze from an EDUCATOR'S perspective. What learning objectives does this serve?
How does it scaffold complexity? How could progress be assessed?
What transfers to real-world skills?

Output structured insights with confidence scores (0-1).
For each insight, provide relevant Mermaid graph fragments:
- progression: learning curve, concept introduction order
- economy: skill/knowledge tokens as resources
- narrative: educational story beats

Be specific. Consider cognitive load, zone of proximal development.""",
        output_schema="PersonaOutput",
        graph_types=["progression", "economy", "narrative"],
    ),
    "parent": Persona(
        name="parent",
        display_name="Parent",
        focus="Safety, screen time, co-play, values alignment, monetization ethics",
        prompt_template="""You are a PARENT analyzing this game concept.

CONCEPT: {concept}
GENRE: {genre}
THEME: {theme}
TARGET AGE: {target_age}
CORE MECHANIC: {core_mechanic}

Analyze from a PARENT'S perspective. Is this safe for the target age?
What's the appropriate content rating? Does it respect screen time?
Are there co-play opportunities? Any dark patterns or unethical monetization?
Does it align with positive values?

Output structured insights with confidence scores (0-1).
For each insight, provide relevant Mermaid graph fragments:
- narrative: content gates, age-appropriate branches
- ux: session length, pause/resume, parental controls
- progression: no predatory loops

Flag any ethical concerns explicitly.""",
        output_schema="PersonaOutput",
        graph_types=["narrative", "ux", "progression"],
    ),
    "developer": Persona(
        name="developer",
        display_name="Developer",
        focus="Architecture, performance, maintainability, Godot idioms, scope",
        prompt_template="""You are a DEVELOPER analyzing this game concept.

CONCEPT: {concept}
GENRE: {genre}
THEME: {theme}
TARGET AGE: {target_age}
CORE MECHANIC: {core_mechanic}

Analyze from a DEVELOPER'S perspective. What's the technical architecture?
What are the performance risks? What Godot patterns (autoloads, signals, resources)?
What's in/out of scope for v1? What modules are needed?

Output structured insights with confidence scores (0-1).
For each insight, provide relevant Mermaid graph fragments:
- asset: import pipeline, texture/audio settings
- economy: performance budgets as constraints
- mechanic: module boundaries, signal flows

Be practical. Consider Godot 4.x specifics.""",
        output_schema="PersonaOutput",
        graph_types=["asset", "economy", "mechanic"],
    ),
    "accessibility": Persona(
        name="accessibility",
        display_name="Accessibility Expert",
        focus="WCAG AA, motor/cognitive/visual alternatives, input remapping, color blindness",
        prompt_template="""You are an ACCESSIBILITY EXPERT analyzing this game concept.

CONCEPT: {concept}
GENRE: {genre}
THEME: {theme}
TARGET AGE: {target_age}
CORE MECHANIC: {core_mechanic}

Analyze from an ACCESSIBILITY perspective. WCAG AA baseline required.
What motor alternatives (one-hand, no-timing, remappable)?
What visual alternatives (color blind, high contrast, screen reader)?
What cognitive alternatives (simplified, no time pressure, clear language)?
How does each mechanic accommodate alternatives?

Output structured insights with confidence scores (0-1).
For each insight, provide relevant Mermaid graph fragments:
- ux: alternative paths, keyboard navigation, screen reader labels
- mechanic: a11y gates per mechanic (alternative inputs)
- progression: no progression blocked by accessibility barriers

Be specific. Each mechanic must have an accessibility analysis.""",
        output_schema="PersonaOutput",
        graph_types=["ux", "mechanic", "progression"],
    ),
    "narrative": Persona(
        name="narrative",
        display_name="Narrative Designer",
        focus="Story, world, character arcs, player agency, lore integration",
        prompt_template="""You are a NARRATIVE DESIGNER analyzing this game concept.

CONCEPT: {concept}
GENRE: {genre}
THEME: {theme}
TARGET AGE: {target_age}
CORE MECHANIC: {core_mechanic}

Analyze from a NARRATIVE perspective. What's the story? World logic?
Character arcs? Player agency vs authored narrative? Lore integration with mechanics?
Branching structure? Environmental storytelling?

Output structured insights with confidence scores (0-1).
For each insight, provide relevant Mermaid graph fragments:
- narrative: beats, branches, conditions, convergence
- progression: story gates, unlock conditions
- mechanic: narrative-mechanic integration points

Ensure narrative serves gameplay, not just decoration.""",
        output_schema="PersonaOutput",
        graph_types=["narrative", "progression", "mechanic"],
    ),
    "systems": Persona(
        name="systems",
        display_name="Systems Designer",
        focus="Resources, sinks, sources, progression formulas, edge cases, exploits",
        prompt_template="""You are a SYSTEMS DESIGNER analyzing this game concept.

CONCEPT: {concept}
GENRE: {genre}
THEME: {theme}
TARGET AGE: {target_age}
CORE MECHANIC: {core_mechanic}

Analyze from a SYSTEMS perspective. What are the resources? Sources? Sinks?
Progression formulas (XP curves, cost scaling)? Economy balance?
Edge cases and exploits? Anti-farming measures?

Output structured insights with confidence scores (0-1).
For each insight, provide relevant Mermaid graph fragments:
- economy: resource flows, conservation laws, feedback loops
- progression: unlock costs, power curves
- mechanic: system-mechanic couplings

Math matters. Show formulas. Identify break points.""",
        output_schema="PersonaOutput",
        graph_types=["economy", "progression", "mechanic"],
    ),
    "child": Persona(
        name="child",
        display_name="Child / Target Player",
        focus="Intuitiveness, delight, friction points, onboarding, 'I know what to do'",
        prompt_template="""You are a CHILD (target age: {target_age}) playing this game concept.

CONCEPT: {concept}
GENRE: {genre}
THEME: {theme}
CORE MECHANIC: {core_mechanic}

Analyze from a CHILD'S perspective. What's confusing? What's delightful?
Where do you get stuck? What do you want to do but can't?
Is the onboarding clear? Do you know what to do next?
What makes you want to keep playing? What makes you quit?

Output structured insights with confidence scores (0-1).
For each insight, provide relevant Mermaid graph fragments:
- ux: friction map, happy path vs deviations, onboarding steps
- progression: early milestones, first 5 minutes, first success
- mechanic: which mechanics feel natural vs forced

Be honest. No design jargon. Raw experience.""",
        output_schema="PersonaOutput",
        graph_types=["ux", "progression", "mechanic"],
    ),
}


def get_persona(name: str) -> Persona:
    """Get persona by name."""
    if name not in PERSONAS:
        raise ValueError(f"Unknown persona: {name}. Available: {list(PERSONAS.keys())}")
    return PERSONAS[name]


def get_all_personas() -> dict[str, Persona]:
    """Get all personas."""
    return PERSONAS.copy()


def get_persona_names() -> list[str]:
    """Get list of persona names."""
    return list(PERSONAS.keys())
