"""Async OpenRouter / OpenAI chat helper. Never logs API keys."""

from __future__ import annotations

import asyncio
import json
import os
import re
from typing import Any

import aiohttp

from lib.env_util import load_env, optional_env


OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENAI_URL = "https://api.openai.com/v1/chat/completions"
DEFAULT_OPENROUTER_MODEL = "deepseek/deepseek-chat"
DEFAULT_OPENAI_MODEL = "gpt-4o-mini"


def resolve_provider(explicit: str | None = None) -> tuple[str, str, str]:
    """Return (provider, api_key, model). Prefer OpenRouter when both keys exist."""
    load_env()
    provider = (explicit or optional_env("LLM_PROVIDER") or "").lower()
    openrouter_key = optional_env("OPENROUTER_API_KEY")
    openai_key = optional_env("OPENAI_API_KEY")

    if provider == "openai" or (not provider and not openrouter_key and openai_key):
        if not openai_key:
            raise SystemExit("OPENAI_API_KEY is not set.")
        model = optional_env("OPENAI_MODEL", DEFAULT_OPENAI_MODEL)
        return "openai", openai_key, model

    if not openrouter_key:
        raise SystemExit("Set OPENROUTER_API_KEY (preferred) or OPENAI_API_KEY in .env.")
    model = optional_env("OPENROUTER_MODEL", DEFAULT_OPENROUTER_MODEL)
    return "openrouter", openrouter_key, model


def extract_json(text: str) -> Any:
    raw = (text or "").strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        match = re.search(r"(\{.*\}|\[.*\])", raw, re.S)
        if not match:
            raise
        return json.loads(match.group(1))


async def chat(
    session: aiohttp.ClientSession,
    *,
    provider: str,
    api_key: str,
    model: str,
    system: str,
    user: str,
    temperature: float = 0.2,
    max_tokens: int = 2500,
    json_mode: bool = False,
    retries: int = 4,
) -> str:
    url = OPENROUTER_URL if provider == "openrouter" else OPENAI_URL
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    if provider == "openrouter":
        headers["HTTP-Referer"] = "https://closingclientsgroup.com"
        headers["X-Title"] = "Closing Clients System"

    payload: dict[str, Any] = {
        "model": model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}

    delay = 1.5
    last_error = "unknown error"
    for attempt in range(retries):
        try:
            async with session.post(url, headers=headers, json=payload, timeout=aiohttp.ClientTimeout(total=120)) as resp:
                body = await resp.text()
                if resp.status in {429, 500, 502, 503, 504}:
                    last_error = f"HTTP {resp.status}"
                    await asyncio.sleep(delay)
                    delay *= 2
                    continue
                if resp.status >= 400:
                    raise RuntimeError(f"LLM HTTP {resp.status}: {body[:400]}")
                data = json.loads(body)
                content = data["choices"][0]["message"]["content"]
                return content or ""
        except (aiohttp.ClientError, asyncio.TimeoutError, KeyError, json.JSONDecodeError) as exc:
            last_error = str(exc)
            await asyncio.sleep(delay)
            delay *= 2
    raise RuntimeError(f"LLM request failed after retries: {last_error}")
