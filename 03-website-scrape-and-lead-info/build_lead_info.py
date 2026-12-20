#!/usr/bin/env python3
"""Build a structured leadInfo profile for every unique company domain.

Uses OpenRouter by default (deepseek/deepseek-chat) or OpenAI when requested.
Companies that share a domain are profiled once, then the profile is joined
back onto every contact row.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from lib.csv_util import (  # noqa: E402
    COMPANY_ALIASES,
    company_domain,
    ensure_columns,
    first_value,
    read_csv,
    write_csv,
)
from lib.llm import chat, resolve_provider  # noqa: E402


AI_ARK_FIELDS = (
    "Company Name",
    "Organization",
    "Company Domain",
    "Company Website",
    "Company Size",
    "Company Product and Services",
    "Company Description",
    "Company SEO Description",
    "Company City",
    "Company State",
    "companyName",
    "companyDomain",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="CSV with websiteContent")
    parser.add_argument("--output", required=True, help="CSV with leadInfo added")
    parser.add_argument("--prompt", default=str(Path(__file__).parent / "prompts" / "lead-info-prompt.md"))
    parser.add_argument("--provider", choices=("openrouter", "openai"), default="")
    parser.add_argument("--concurrency", type=int, default=6)
    parser.add_argument("--limit", type=int, default=0, help="Optional cap on unique companies (for pilots)")
    return parser.parse_args()


def load_prompt(path: str) -> str:
    text = Path(path).read_text(encoding="utf-8")
    start = text.find("```text")
    end = text.rfind("```")
    if start != -1 and end > start:
        return text[start + len("```text") : end].strip()
    return text.strip()


def ark_payload(row: dict[str, str]) -> dict[str, str]:
    payload = {}
    for key in AI_ARK_FIELDS:
        if row.get(key):
            payload[key] = row[key]
    if "Company Name" not in payload:
        name = first_value(row, COMPANY_ALIASES)
        if name:
            payload["Company Name"] = name
    return payload


async def run(args: argparse.Namespace) -> None:
    fieldnames, rows = read_csv(args.input)
    prompt_template = load_prompt(args.prompt)
    provider, api_key, model = resolve_provider(args.provider or None)

    companies: dict[str, dict[str, str]] = {}
    for row in rows:
        domain = company_domain(row)
        row["companyDomain"] = domain
        if domain and domain not in companies:
            companies[domain] = row

    domains = list(companies)
    if args.limit:
        domains = domains[: args.limit]

    profiles: dict[str, str] = {}
    semaphore = asyncio.Semaphore(max(1, args.concurrency))

    async with aiohttp.ClientSession() as session:
        async def worker(domain: str) -> None:
            row = companies[domain]
            website = (row.get("websiteContent") or "")[:24000]
            user = prompt_template.replace("{{ ai_ark_json }}", json.dumps(ark_payload(row), indent=2)).replace(
                "{{ websiteContent }}", website or "Not stated"
            )
            async with semaphore:
                try:
                    content = await chat(
                        session,
                        provider=provider,
                        api_key=api_key,
                        model=model,
                        system="You write factual company research profiles. Follow the user instructions exactly.",
                        user=user,
                        temperature=0.1,
                        max_tokens=3500,
                    )
                    profiles[domain] = content.strip()
                except Exception as exc:  # noqa: BLE001
                    profiles[domain] = f"LEAD_INFO_ERROR: {exc}"

        await asyncio.gather(*(worker(domain) for domain in domains))

    for row in rows:
        domain = row.get("companyDomain", "")
        if domain in profiles:
            row["leadInfo"] = profiles[domain]
        elif domain:
            row["leadInfo"] = row.get("leadInfo", "")
        else:
            row["leadInfo"] = ""

    out_fields = ensure_columns(fieldnames, ["companyDomain", "websiteContent", "leadInfo"])
    write_csv(args.output, out_fields, rows)
    errors = sum(1 for value in profiles.values() if value.startswith("LEAD_INFO_ERROR:"))
    print(f"rows={len(rows)}")
    print(f"companies_profiled={len(profiles)}")
    print(f"errors={errors}")
    print(f"provider={provider}")
    print(f"model={model}")
    print(f"wrote={args.output}")


def main() -> None:
    asyncio.run(run(parse_args()))


if __name__ == "__main__":
    main()
