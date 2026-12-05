---
id: SD-LEARN-2026-12-05-t025-opencode-skill
type: learn
date: 2026-12-05T10:00:00Z
ticket: T025
title: "OpenCode skill files are simple markdown/YAML files in repo root"
score: 0.85
provenance: "aes/tickets/T025-create-opencode-skill.md"
epistemic_state: validated
---

# OpenCode skill files are simple markdown/YAML files in repo root

## Claim

Creating an OpenCode skill is straightforward — it only requires three plain files in the repository root: `SKILL.md` (documentation), `skill.yaml` (metadata), and `triggers.yaml` (activation triggers). No complex build process or special directory structure is needed.

## Evidence

- `SKILL.md` — skill documentation with name, version, description, author, repository, status, stage, runtime, commands, triggers file, documentation links, install command, limitations, tags, license
- `skill.yaml` — skill metadata with id, name, version, description, author, repository, status, stage, runtime language/version, dependencies, optional dependencies, commands with subcommands, triggers_file, documentation paths, install method/command/repository, limitations, tags, license
- `triggers.yaml` — activation triggers with pattern, description, priority (high/medium)
- `README.md` — updated with OpenCode skill installation section
- `make lint`, `make format-check`, `make type-check` all pass

## Rule

1. Skill files go in the repository root (not in a subdirectory)
2. `SKILL.md` is markdown documentation for humans
3. `skill.yaml` is YAML metadata for machine consumption
4. `triggers.yaml` maps natural language patterns to skill activation
5. The `triggers_file` field in skill.yaml references the triggers file

## False positives avoided

- Skill files do NOT need to be in a `.skills/` or `.opencode/skills/` directory
- Skill files do NOT need to be Python or JavaScript code
- Skill files do NOT need to be registered in a central registry (though publishing to a registry is optional)
