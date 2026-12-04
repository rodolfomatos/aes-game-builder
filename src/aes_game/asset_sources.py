"""External project sources catalogue for the AES Game Builder.

Loads ``src/aes_game/asset_sources.yaml`` and provides helpers to search for
projects that may complement a generated game (Godot extensions, external
tools, GDScript libraries, asset packs).

The catalogue is consulted during brainstorming so the AES ``maestro`` can
recommend existing projects instead of reinventing the wheel.  Entries are
*proposals only* — nothing is installed without explicit human confirmation.
"""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import yaml


class SourceNotFoundError(KeyError):
    """Raised when a source id is not present in the catalogue."""


def load_sources(path: Path | str | None = None) -> list[dict[str, Any]]:
    """Load the catalogue from ``asset_sources.yaml``.

    Parameters
    ----------
    path:
        Optional override for the YAML location.  Defaults to
        ``asset_sources.yaml`` next to this module.
    """
    if path is None:
        path = Path(__file__).with_name("asset_sources.yaml")
    else:
        path = Path(path)

    with path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if not isinstance(data, list):
        raise ValueError(f"Catalogue root must be a list, got {type(data)!r}")

    sources: list[dict[str, Any]] = []
    for entry in data:
        if not isinstance(entry, dict):
            raise ValueError(f"Catalogue entry must be a dict, got {type(entry)!r}")
        sources.append(entry)

    return sources


def find_by_id(sources: list[dict[str, Any]], source_id: str) -> dict[str, Any]:
    """Return the catalogue entry with the given ``id``."""
    for entry in sources:
        if entry.get("id") == source_id:
            return entry
    raise SourceNotFoundError(f"No source with id {source_id!r}")


def find_by_keyword(sources: list[dict[str, Any]], keyword: str) -> list[dict[str, Any]]:
    """Return entries whose ``name``, ``produces`` or ``repo`` match ``keyword``.

    Matching is case-insensitive and substring-based.
    """
    term = keyword.lower()
    matches: list[dict[str, Any]] = []
    for entry in sources:
        fields: list[str] = []
        fields.append(str(entry.get("name", "")))
        fields.extend(str(v) for v in entry.get("produces", []))
        fields.append(str(entry.get("repo", "")))
        fields.append(str(entry.get("type", "")))
        if any(term in field.lower() for field in fields):
            matches.append(entry)
    return matches


def find_by_type(sources: list[dict[str, Any]], source_type: str) -> list[dict[str, Any]]:
    """Return entries of the given ``type``."""
    return [e for e in sources if e.get("type") == source_type]


def find_by_license(sources: list[dict[str, Any]], license_id: str) -> list[dict[str, Any]]:
    """Return entries whose ``license`` matches ``license_id`` (case-insensitive)."""
    term = license_id.lower()
    return [e for e in sources if term in str(e.get("license", "")).lower()]


def suggest_for_concept(sources: list[dict[str, Any]], concept_text: str) -> list[dict[str, Any]]:
    """Suggest catalogue entries relevant to a game concept description.

    Splits ``concept_text`` into words and returns entries whose ``name`` or
    ``produces`` share any word with the concept.  Results are deduplicated by
    ``id`` and sorted so that exact ``name`` matches come first.
    """
    words = [w for w in concept_text.lower().split() if len(w) > 2]
    if not words:
        return []

    scored: list[tuple[dict[str, Any], int, bool]] = []
    for entry in sources:
        name = str(entry.get("name", "")).lower()
        produces = " ".join(str(v) for v in entry.get("produces", [])).lower()
        haystack = f"{name} {produces}"

        score = sum(1 for w in words if w in haystack)
        if score > 0:
            # Prefer entries whose name itself contains a concept word.
            name_bonus = any(w in name for w in words)
            scored.append((entry, score, name_bonus))

    scored.sort(key=lambda item: (item[2], item[1]), reverse=True)

    # Deduplicate by id, keeping the first (highest-scored) occurrence.
    seen: set[str] = set()
    results: list[dict[str, Any]] = []
    for entry, _score, _bonus in scored:
        entry_id = str(entry.get("id", ""))
        if entry_id and entry_id not in seen:
            seen.add(entry_id)
            results.append(entry)

    return results


def search_github(query: str, limit: int = 5) -> list[dict[str, Any]]:
    """Search GitHub public repositories for ``query``.

    Uses the unauthenticated GitHub Search API, which is rate-limited
    (typically 10 requests per hour per IP).  Results are *proposals only*:
    nothing is installed.  Each returned entry follows the same shape as a
    catalogue entry, with ``status`` set to ``"candidate"`` and ``license``
    set to ``"unknown"`` when GitHub does not report an SPDX id.

    Parameters
    ----------
    query:
        Free-text search query (e.g. ``"godot voxel terrain"``).
    limit:
        Maximum number of results to return.
    """
    url = "https://api.github.com/search/repositories?" + urllib.parse.urlencode({"q": query, "per_page": str(limit)})
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "aes-game-builder",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception:
        # Network failure, rate limit, or unexpected payload: return empty
        # so the caller can degrade gracefully.
        return []

    results: list[dict[str, Any]] = []
    for item in data.get("items", [])[:limit]:
        license_info = item.get("license") or {}
        results.append({
            "id": item.get("full_name", "").lower().replace("/", "-"),
            "name": item.get("name", ""),
            "type": "godot_extension",  # default assumption; reviewer refines
            "repo": item.get("html_url", ""),
            "license": license_info.get("spdx_id", "unknown") if license_info else "unknown",
            "godot_versions": [],  # unknown without inspecting the repo
            "produces": [],  # unknown without inspecting the repo
            "install_hint": "review manually before installing",
            "status": "candidate",
            "notes": item.get("description", "") or "",
        })
    return results
