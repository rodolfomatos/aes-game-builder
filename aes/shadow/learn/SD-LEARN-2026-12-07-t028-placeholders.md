---
id: SD-LEARN-2026-12-07-t028-placeholders
type: learn
date: 2026-12-07T12:00:00Z
ticket: T028
title: "Eliminating all remaining placeholders: code TODOs, docs, parser, build data-driven, optional LLM"
score: 0.9
provenance: "aes/tickets/T028-eliminar-placeholders-restantes.md"
epistemic_state: validated
---

# Eliminating all remaining placeholders

## Claim

All "placeholder", "TODO: In production", "not implemented", and aspirational status markers
in the codebase and documentation have been removed or corrected to reflect reality.

## Evidence

### Code (src/)
- `graph/types.py:75`: `from_mermaid()` implemented — parses nodes, edges, combined node+edge lines
- `personas/synthesizer.py:290`: fallback graph no longer returns `TODO`
- `commands/brainstorm.py:141-142,234-235`: misleading "TODO: In production...LLM" comments removed
- `commands/build.py`: added `_parse_mechanic_graph`, `_parse_progression_graph`, `_parse_asset_graph`
- `commands/graph.py:259`: `graph render` implemented via Playwright + mermaid.js CDN
- `commands/verify.py`: VERIFY gate timeout configurable (was hardcoded 60s)
- `llm.py` (new): LLMClient abstraction (OpenAI, Anthropic, Ollama) + factory + fallback

### Documentation
- `ROADMAP.md`: all sprint statuses updated to ✅/⚠️/❌ reflecting actual implementation
- `DESIGN.md`: command/module tables corrected; data flow is real; output structure is real
- `REQUIREMENTS.md`: all functional items checked; WIP section for post-v1.0 work
- `SKILL.md`/`README.md`: limitations updated (no longer claim placeholder)

### Functionality verified
- `graph render` → SVG/PNG via Playwright (no `mmdc` required)
- `build` data-driven: `mechanic.core_mechanic` varies output (tested Jump vs Shoot)
- `brainstorm --llm`: falls back to heuristics when no API key/Ollama; uses LLM when available
- `assets discover/download/verify`: real itch.io scraping, license detection, manifest, download

## Rule

1. Never leave "placeholder" or "TODO: In production" comments in production code
2. Documentation must reflect code reality, not aspirations
3. LLM integration is optional opt-in (`--llm`), not a requirement
4. Parser must handle the subset we generate (nodes, edges, labels) — permissive for unknown lines
5. Build templates receive structured data (`mechanic`, `progression`, `asset_pipeline`), not raw strings

## False positives avoided

- Did NOT claim LLM is "integrated" — it's optional with fallback
- Did NOT claim all 6 graph types drive build — only `mechanic` currently
- Did NOT remove heuristic personas — they are the production default
- Did NOT weaken quality gates — all `make check` still passes
