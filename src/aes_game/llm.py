"""LLM client abstraction for persona invocation.

Supports OpenAI, Anthropic, and Ollama (local). Falls back gracefully if
unavailable or misconfigured.
"""

import json
import os
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

import httpx
from rich.console import Console

console = Console()


@dataclass
class LLMResponse:
    """Structured response from an LLM."""

    content: str
    raw: str
    provider: str
    model: str


class LLMClient(ABC):
    """Abstract LLM client."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Provider identifier (e.g., 'openai', 'anthropic', 'ollama')."""
        pass

    @property
    @abstractmethod
    def default_model(self) -> str:
        """Default model name for this provider."""
        pass

    @abstractmethod
    async def complete(
        self,
        prompt: str,
        model: str | None = None,
        temperature: float = 0.3,
        max_tokens: int = 1500,
        timeout: float = 30.0,
    ) -> LLMResponse:
        """Complete a prompt and return structured response."""
        pass


class OpenAIClient(LLMClient):
    """OpenAI API client."""

    @property
    def provider_name(self) -> str:
        return "openai"

    @property
    def default_model(self) -> str:
        return "gpt-4o-mini"

    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY") or os.environ.get("AES_LLM_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key not found (set OPENAI_API_KEY or AES_LLM_API_KEY)")

    async def complete(
        self,
        prompt: str,
        model: str | None = None,
        temperature: float = 0.3,
        max_tokens: int = 1500,
        timeout: float = 30.0,
    ) -> LLMResponse:
        model = model or self.default_model
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": "You are a game design expert. Output ONLY valid JSON."},
                        {"role": "user", "content": prompt},
                    ],
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                    "response_format": {"type": "json_object"},
                },
            )
            resp.raise_for_status()
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            return LLMResponse(content=content, raw=content, provider=self.provider_name, model=model)


class AnthropicClient(LLMClient):
    """Anthropic API client."""

    @property
    def provider_name(self) -> str:
        return "anthropic"

    @property
    def default_model(self) -> str:
        return "claude-3-haiku-20240307"

    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("AES_LLM_API_KEY")
        if not self.api_key:
            raise ValueError("Anthropic API key not found (set ANTHROPIC_API_KEY or AES_LLM_API_KEY)")

    async def complete(
        self,
        prompt: str,
        model: str | None = None,
        temperature: float = 0.3,
        max_tokens: int = 1500,
        timeout: float = 30.0,
    ) -> LLMResponse:
        model = model or self.default_model
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": self.api_key,  # type: ignore[arg-type]  # validated in __init__
                    "Content-Type": "application/json",
                    "anthropic-version": "2023-06-01",
                },
                json={
                    "model": model,
                    "max_tokens": max_tokens,
                    "temperature": temperature,
                    "system": "You are a game design expert. Output ONLY valid JSON.",
                    "messages": [{"role": "user", "content": prompt}],
                },
            )
            resp.raise_for_status()
            data = resp.json()
            content = data["content"][0]["text"]
            return LLMResponse(content=content, raw=content, provider=self.provider_name, model=model)


class OllamaClient(LLMClient):
    """Ollama local API client."""

    @property
    def provider_name(self) -> str:
        return "ollama"

    @property
    def default_model(self) -> str:
        return "llama3.1:8b"

    def __init__(self, base_url: str | None = None) -> None:
        self.base_url = base_url or os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")

    async def complete(
        self,
        prompt: str,
        model: str | None = None,
        temperature: float = 0.3,
        max_tokens: int = 1500,
        timeout: float = 60.0,
    ) -> LLMResponse:
        model = model or self.default_model
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": f"System: You are a game design expert. Output ONLY valid JSON.\n\nUser: {prompt}",
                    "format": "json",
                    "options": {"temperature": temperature, "num_predict": max_tokens},
                    "stream": False,
                },
            )
            resp.raise_for_status()
            data = resp.json()
            content = data.get("response", "")
            return LLMResponse(content=content, raw=content, provider=self.provider_name, model=model)


def get_llm_client(
    provider: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
) -> LLMClient | None:
    """Get an LLM client instance, or None if unavailable.

    Provider resolution order:
    1. Explicit `provider` argument
    2. `AES_LLM_PROVIDER` env var
    3. Auto-detect from available API keys (OpenAI → Anthropic → Ollama)
    """
    provider = (provider or os.environ.get("AES_LLM_PROVIDER") or "").lower()

    if provider == "openai" or (not provider and os.environ.get("OPENAI_API_KEY")):
        try:
            return OpenAIClient(api_key)
        except ValueError:
            pass
    if provider == "anthropic" or (not provider and os.environ.get("ANTHROPIC_API_KEY")):
        try:
            return AnthropicClient(api_key)
        except ValueError:
            pass
    if provider == "ollama" or not provider:
        try:
            return OllamaClient(base_url)
        except Exception:
            pass

    return None


async def invoke_persona_llm(
    client: LLMClient,
    persona_name: str,
    prompt: str,
    persona_def: Any,
    model: str | None = None,
) -> dict[str, Any]:
    """Invoke a persona via LLM and return parsed PersonaResult dict.

    Returns the same structure as the heuristic _invoke_persona.
    """
    # Build a strict JSON schema prompt
    graph_types = persona_def.graph_types
    schema = {
        "type": "object",
        "properties": {
            "insights": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "claim": {"type": "string"},
                        "confidence": {"type": "number", "minimum": 0, "maximum": 1},
                        "evidence": {"type": "string"},
                        "graph_fragments": {
                            "type": "object",
                            "additionalProperties": {"type": "array", "items": {"type": "string"}},
                        },
                    },
                    "required": ["claim", "confidence", "evidence", "graph_fragments"],
                },
            },
            "graph_fragments": {
                "type": "object",
                "additionalProperties": {"type": "array", "items": {"type": "string"}},
            },
            "summary": {"type": "string"},
        },
        "required": ["insights", "graph_fragments", "summary"],
    }

    system_prompt = (
        "You are a game design expert adopting a specific persona. "
        "Output ONLY valid JSON matching the provided schema. "
        "Do not include any markdown, commentary, or extra text."
    )

    full_prompt = (
        f"{system_prompt}\n\nPersona: {persona_name}\nPrompt:\n{prompt}\n\nJSON Schema:\n{json.dumps(schema, indent=2)}"
    )

    try:
        resp = await client.complete(full_prompt, model=model, temperature=0.3, max_tokens=2000)
        data: dict[str, Any] = json.loads(resp.content)
        # Ensure graph_fragments has all expected types
        for gt in graph_types:
            data.setdefault("graph_fragments", {}).setdefault(gt, [])
        return data
    except (json.JSONDecodeError, httpx.HTTPError, ValueError) as e:
        console.print(f"[yellow]⚠ LLM call failed for {persona_name}: {e}. Falling back to heuristics.[/yellow]")
        raise


def parse_llm_result(result: dict[str, Any], persona_name: str) -> dict[str, Any]:
    """Normalise LLM result to PersonaResult-compatible dict."""
    insights = []
    for ins in result.get("insights", []):
        insights.append({
            "claim": ins.get("claim", ""),
            "confidence": float(ins.get("confidence", 0.5)),
            "evidence": ins.get("evidence", ""),
            "graph_fragments": ins.get("graph_fragments", {}),
        })

    graph_fragments = {k: v for k, v in result.get("graph_fragments", {}).items() if v}
    for gt in result.get("graph_fragments", {}):
        graph_fragments.setdefault(gt, [])

    return {
        "insights": insights,
        "graph_fragments": graph_fragments,
        "summary": result.get("summary", f"{persona_name} analysis complete"),
    }
