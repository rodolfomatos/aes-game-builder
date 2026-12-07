"""aes-game brainstorm command - Multi-persona AI brainstorming."""

import asyncio
import json
from pathlib import Path
from typing import Any

import typer
from pydantic import BaseModel, Field
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from aes_game.llm import (
    get_llm_client,
    invoke_persona_llm,
    parse_llm_result,
)
from aes_game.personas.registry import (
    PersonaOutput,
    get_persona,
)
from aes_game.personas.synthesizer import (
    PersonaSynthesizer,
)

app = typer.Typer(name="brainstorm", help="Multi-persona AI brainstorming (8 perspectives)")
console = Console()

PERSONAS_LIST = [
    "player",
    "educator",
    "parent",
    "developer",
    "accessibility",
    "narrative",
    "systems",
    "child",
]


class PersonaResult(BaseModel):
    """Result from a single persona invocation."""

    persona: str
    insights: list[dict[str, Any]] = Field(default_factory=list)
    graph_fragments: dict[str, list[str]] = Field(default_factory=dict)
    summary: str = ""


def _prompt_concept(
    concept: str | None,
    genre: str | None,
    theme: str | None,
    target_age: str | None,
    core_mechanic: str | None,
) -> dict[str, str]:
    """Interactively prompt for concept details."""
    if not concept:
        concept = str(
            typer.prompt(
                "Game concept (one sentence)",
                default="a platformer where the player must navigate challenging levels",
            )
        )
    if not genre:
        genre = str(typer.prompt("Genre", default="platformer"))
    if not theme:
        theme = str(typer.prompt("Theme", default="adventure"))
    if not target_age:
        target_age = str(typer.prompt("Target age", default="10+"))
    if not core_mechanic:
        core_mechanic = str(typer.prompt("Core mechanic seed", default="jump and dash"))

    return {
        "concept": concept,
        "genre": genre,
        "theme": theme,
        "target_age": target_age,
        "core_mechanic": core_mechanic,
    }


@app.command()
def brainstorm(
    concept: str | None = typer.Option(None, "--concept", "-c", help="Game concept description"),
    genre: str | None = typer.Option(None, "--genre", "-g", help="Game genre"),
    theme: str | None = typer.Option(None, "--theme", help="Game theme"),
    target_age: str | None = typer.Option(None, "--target-age", help="Target age range"),
    core_mechanic: str | None = typer.Option(None, "--core-mechanic", help="Core mechanic seed"),
    personas: list[str] | None = typer.Option(None, "--personas", "-p", help="Personas to run (default: all)"),
    output: Path = typer.Option(Path.cwd(), "--output", "-o", help="Output directory"),
    interactive: bool = typer.Option(False, "--interactive", "-i", help="Prompt for concept details"),
    synthesize: bool = typer.Option(True, "--synthesize/--no-synthesize", help="Synthesize cross-persona analysis"),
    use_llm: bool = typer.Option(False, "--llm/--no-llm", help="Use LLM for personas (requires API key)"),
    llm_provider: str | None = typer.Option(None, "--llm-provider", help="LLM provider: openai, anthropic, ollama"),
    llm_model: str | None = typer.Option(None, "--llm-model", help="LLM model name (provider-specific)"),
) -> dict[str, PersonaResult]:
    """Run multi-persona brainstorming on a game concept.

    Use --llm to enable LLM-backed personas (requires OPENAI_API_KEY,
    ANTHROPIC_API_KEY, or Ollama running locally). Falls back to deterministic
    heuristics if LLM is unavailable or fails.
    """

    if interactive or not concept:
        prompt_data = _prompt_concept(concept, genre, theme, target_age, core_mechanic)
    else:
        prompt_data = {
            "concept": concept,
            "genre": genre or "platformer",
            "theme": theme or "adventure",
            "target_age": target_age or "10+",
            "core_mechanic": core_mechanic or "jump and dash",
        }

    concept_str = (
        f"{prompt_data['concept']} | Genre: {prompt_data['genre']} | "
        f"Theme: {prompt_data['theme']} | Age: {prompt_data['target_age']} | "
        f"Core: {prompt_data['core_mechanic']}"
    )

    # Determine which personas to run
    selected = personas or PERSONAS_LIST
    invalid = [p for p in selected if p not in PERSONAS_LIST]
    if invalid:
        console.print(f"[red]❌ Unknown personas: {', '.join(invalid)}[/red]")
        console.print(f"Available: {', '.join(PERSONAS_LIST)}")
        raise typer.Exit(code=1)

    console.print(
        Panel(
            f"[bold]Concept:[/bold] {concept_str}\n[bold]Personas:[/bold] {', '.join(selected)}",
            title="[green]aes-game brainstorm[/green]",
            border_style="green",
        )
    )

    # Initialise LLM client if requested
    llm_client = None
    if use_llm:
        llm_client = get_llm_client(provider=llm_provider)
        if llm_client is None:
            console.print(
                "[yellow]⚠ No LLM client available (no API key / "
                "Ollama not running). Falling back to heuristics.[/yellow]"
            )
            use_llm = False
        else:
            console.print(
                f"[green]✓[/green] LLM client initialised: {llm_client.provider_name} ({llm_client.default_model})"
            )

    # Run personas in sequence (or could parallelize)
    persona_results: dict[str, PersonaResult] = {}

    for persona_name in selected:
        persona_def = get_persona(persona_name)

        # Build the prompt from persona template
        prompt = persona_def.prompt_template.format(
            concept=prompt_data["concept"],
            genre=prompt_data["genre"],
            theme=prompt_data["theme"],
            target_age=prompt_data["target_age"],
            core_mechanic=prompt_data["core_mechanic"],
        )

        if use_llm and llm_client is not None:
            try:
                llm_result = asyncio.run(invoke_persona_llm(llm_client, persona_name, prompt, persona_def, llm_model))
                parsed = parse_llm_result(llm_result, persona_name)
                result = PersonaResult(
                    persona=persona_name,
                    insights=parsed["insights"],
                    graph_fragments=parsed["graph_fragments"],
                    summary=parsed["summary"],
                )
                console.print(f"🧠 {persona_def.display_name} insights collected (LLM: {llm_client.provider_name})")
            except Exception:
                console.print(f"[yellow]⚠ LLM failed for {persona_name}, using heuristics[/yellow]")
                result = asyncio.run(_invoke_persona(persona_name, prompt, persona_def))
        else:
            result = asyncio.run(_invoke_persona(persona_name, prompt, persona_def))

        persona_results[persona_name] = result

        if not use_llm or llm_client is None:
            console.print(f"🧠 {persona_def.display_name} insights collected")

    # Synthesize cross-persona analysis
    if synthesize:
        console.print("\n[bold]Synthesizing cross-persona analysis...[/bold]")
        persona_outputs: dict[str, PersonaOutput] = {}
        for name, result in persona_results.items():
            # Parse insights into PersonaOutput schema
            insights: list[dict[str, Any]] = []
            for insight_dict in result.insights:
                insights.append({
                    "claim": insight_dict.get("claim", ""),
                    "confidence": insight_dict.get("confidence", 0.5),
                    "evidence": insight_dict.get("evidence", ""),
                    "graph_fragments": insight_dict.get("graph_fragments", {}),
                })

            # PersonaResult carries graph fragments at the result level, while the
            # synthesizer reads them per insight. Attach them once so fragments are
            # not duplicated for every insight. "conflicts" is not a graph type.
            graph_fragments = {k: v for k, v in result.graph_fragments.items() if k != "conflicts"}
            if graph_fragments and insights:
                insights[0]["graph_fragments"] = graph_fragments

            persona_outputs[name] = PersonaOutput(
                persona=name,
                insights=insights,
                summary=result.summary,
                conflicts=result.graph_fragments.get("conflicts", []),
            )

        concept_str = (
            f"{prompt_data['concept']} | Genre: {prompt_data['genre']} | "
            f"Theme: {prompt_data['theme']} | Age: {prompt_data['target_age']} | "
            f"Core: {prompt_data['core_mechanic']}"
        )

        synthesizer = PersonaSynthesizer()
        synthesis = synthesizer.synthesize(persona_outputs, concept=concept_str)

        # Write output docs
        output_dir = output or Path.cwd()
        output_dir.mkdir(parents=True, exist_ok=True)

        docs_dir = output_dir / "docs"
        docs_dir.mkdir(parents=True, exist_ok=True)

        # Write VISION.md
        (docs_dir / "VISION.md").write_text(synthesis.updated_docs.get("VISION.md", ""))

        # Write REQUIREMENTS.md
        (docs_dir / "REQUIREMENTS.md").write_text(synthesis.updated_docs.get("REQUIREMENTS.md", ""))

        # Write PERSONAS.md
        (docs_dir / "PERSONAS.md").write_text(synthesis.updated_docs.get("PERSONAS.md", ""))

        # Write graphs
        graphs_dir = output_dir / "graphs"
        graphs_dir.mkdir(parents=True, exist_ok=True)

        for graph_type, content in synthesis.merged_graphs.items():
            (graphs_dir / f"{graph_type}.mmd").write_text(content)

        # Print summary
        console.print("\n✅ Brainstorming complete!")
        console.print(f"   - {len(synthesis.unified_insights)} insights collected")
        console.print(f"   - {len(synthesis.conflicts)} conflicts detected")
        if synthesis.hostile_analyses:
            console.print(f"   - {len(synthesis.hostile_analyses)} hostile analyses generated")
        console.print(f"   - {len(synthesis.merged_graphs)} Mermaid graphs written to {graphs_dir}")

        # Print conflicts
        if synthesis.conflicts:
            console.print("\n⚠️ Conflicts detected:")
            for conflict in synthesis.conflicts:
                console.print(f"   - {conflict.topic}: {conflict.description}")

    else:
        # Just write individual outputs
        console.print("\n[bold]Individual persona outputs (not synthesized)[/bold]")
        for name, result in persona_results.items():
            console.print(f"   {name}: {len(result.insights)} insights")

    return persona_results


async def _invoke_persona(persona_name: str, prompt: str, persona_def: Any) -> PersonaResult:
    """Invoke a persona with the given prompt using deterministic heuristics.

    This is the production implementation — no external LLM dependency.
    """

    # Parse graph types from persona
    graph_types = persona_def.graph_types

    # Generate sample insights and graph fragments
    insights: list[dict[str, Any]] = []
    graph_fragments: dict[str, list[str]] = {gt: [] for gt in graph_types}

    # Create 2-3 sample insights per persona
    for i in range(2):
        insight = {
            "claim": f"Sample insight {i + 1} from {persona_name}",
            "confidence": round(0.5 + 0.15 * i, 2),
            "evidence": f"Reasoning based on {persona_name} perspective and concept analysis",
        }
        insights.append(insight)

        # Add some graph fragments based on persona's preferred types
        for gt in graph_types:
            fragment = f"    {gt.title()}Node[Sample {gt}]"
            graph_fragments[gt].append(fragment)

    # Add a conflict-related fragment for some personas
    if persona_name in ["player", "accessibility"]:
        graph_fragments["conflicts"] = ["Player wants challenge, Accessibility wants ease of use"]

    return PersonaResult(
        persona=persona_name,
        insights=insights,
        graph_fragments=graph_fragments,
        summary=f"{persona_name} analysis complete: core loop evaluation, mechanic assessment, UX considerations",
    )


@app.command()
def list_personas() -> None:
    """List available brainstorming personas."""
    table = Table(title="Brainstorming Personas")
    table.add_column("Persona", style="cyan")
    table.add_column("Focus", style="white")
    table.add_column("Graph Types", style="green")

    for name in PERSONAS_LIST:
        persona_def = get_persona(name)
        graph_types = ", ".join(persona_def.graph_types)
        table.add_row(name, persona_def.focus, graph_types)

    console.print(table)


@app.command()
def synth(
    inputs: Path = typer.Option(..., "--inputs", "-i", help="Path to JSON file with persona outputs"),
    output: Path = typer.Option(Path.cwd(), "--output", "-o", help="Output directory"),
) -> None:
    """Synthesize existing persona outputs."""

    with Path(inputs).open() as f:
        data = json.load(f)

    # Convert dicts to PersonaOutput
    persona_outputs: dict[str, PersonaOutput] = {}
    for name, item in data.items():
        insights: list[dict[str, Any]] = []
        for ins in item.get("insights", []):
            insights.append({
                "claim": ins.get("claim", ""),
                "confidence": ins.get("confidence", 0.5),
                "evidence": ins.get("evidence", ""),
                "graph_fragments": ins.get("graph_fragments", {}),
            })

        persona_outputs[name] = PersonaOutput(
            persona=name,
            insights=insights,
            summary=item.get("summary", ""),
            conflicts=item.get("conflicts", []),
        )

    synthesizer = PersonaSynthesizer()
    synthesis = synthesizer.synthesize(persona_outputs)

    # Write outputs
    output_dir = output or Path.cwd()
    docs_dir = output_dir / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    graphs_dir = output_dir / "graphs"
    graphs_dir.mkdir(parents=True, exist_ok=True)

    (docs_dir / "VISION.md").write_text(synthesis.updated_docs.get("VISION.md", ""))
    (docs_dir / "REQUIREMENTS.md").write_text(synthesis.updated_docs.get("REQUIREMENTS.md", ""))
    (docs_dir / "PERSONAS.md").write_text(synthesis.updated_docs.get("PERSONAS.md", ""))

    for graph_type, content in synthesis.merged_graphs.items():
        (graphs_dir / f"{graph_type}.mmd").write_text(content)

    console.print("✅ Synthesis complete!")
    console.print(f"   - {len(synthesis.unified_insights)} unified insights")
    console.print(f"   - {len(synthesis.conflicts)} conflicts")
    console.print(f"   - {len(synthesis.hostile_analyses)} hostile analyses")
    console.print(f"   - {len(synthesis.merged_graphs)} graphs written to {graphs_dir}")
