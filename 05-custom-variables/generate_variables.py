#!/usr/bin/env python3
"""Generate the 7 custom variables for every kept company.

Reads websiteContent + leadInfo, writes once per domain, and joins the values
onto every contact at that company.
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

import aiohttp

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from lib.csv_util import COMPANY_ALIASES, company_domain, ensure_columns, first_value, read_csv, write_csv  # noqa: E402
from lib.llm import chat, extract_json, resolve_provider  # noqa: E402


VARIABLES = (
    "custom_whattheywin",
    "custom_whotheysellto",
    "custom_trigger",
    "custom_corework",
    "custom_howtheywin",
    "custom_qualifiedopp",
    "custom_buyerplusneed",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="ICP-kept CSV with leadInfo")
    parser.add_argument("--output", required=True, help="CSV ready for sequencer upload")
    parser.add_argument("--prompt", default=str(Path(__file__).parent / "prompts" / "custom-variables-prompt.md"))
    parser.add_argument("--provider", choices=("openrouter", "openai"), default="")
    parser.add_argument("--concurrency", type=int, default=6)
    parser.add_argument("--limit", type=int, default=0)
    return parser.parse_args()


def load_prompt(path: str) -> str:
    text = Path(path).read_text(encoding="utf-8")
    start = text.find("```text")
    end = text.rfind("```")
    if start != -1 and end > start:
        return text[start + len("```text") : end].strip()
    return text.strip()


def clean_phrase(value: str) -> str:
    text = (value or "").strip().strip('"').strip("'")
    text = text.replace("—", ", ").replace("–", ", ").replace("&", "and")
    return " ".join(text.split())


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

    generated: dict[str, dict[str, str]] = {}
    semaphore = asyncio.Semaphore(max(1, args.concurrency))

    async with aiohttp.ClientSession() as session:
        async def worker(domain: str) -> None:
            row = companies[domain]
            user = (
                prompt_template.replace("{{ company_name }}", first_value(row, COMPANY_ALIASES) or domain)
                .replace("{{ domain }}", domain)
                .replace("{{ lead_info }}", row.get("leadInfo") or row.get("lead_info") or "Not stated")
                .replace("{{ website_content }}", (row.get("websiteContent") or "")[:12000] or "Not stated")
            )
            async with semaphore:
                try:
                    content = await chat(
                        session,
                        provider=provider,
                        api_key=api_key,
                        model=model,
                        system="Return only the JSON object requested. No markdown.",
                        user=user,
                        temperature=0.3,
                        max_tokens=700,
                        json_mode=True,
                    )
                    data = extract_json(content)
                    generated[domain] = {key: clean_phrase(str(data.get(key, ""))) for key in VARIABLES}
                except Exception as exc:  # noqa: BLE001
                    generated[domain] = {key: "" for key in VARIABLES}
                    generated[domain]["variable_error"] = str(exc)

        await asyncio.gather(*(worker(domain) for domain in domains))

    missing = 0
    for row in rows:
        values = generated.get(row.get("companyDomain", ""), {})
        for key in VARIABLES:
            row[key] = values.get(key, "")
        row["variable_error"] = values.get("variable_error", "")
        if any(not row[key] for key in VARIABLES):
            missing += 1
        # Convenience aliases used by some sequencers
        row["firstName"] = row.get("firstName") or row.get("First Name") or row.get("first_name") or ""
        row["lastName"] = row.get("lastName") or row.get("Last Name") or row.get("last_name") or ""
        row["companyName"] = row.get("companyName") or first_value(row, COMPANY_ALIASES)
        row["email"] = row.get("email") or row.get("Email Business") or row.get("Email") or ""

    extra = [
        "email",
        "firstName",
        "lastName",
        "companyName",
        "companyDomain",
        *VARIABLES,
        "variable_error",
    ]
    write_csv(args.output, ensure_columns(fieldnames, extra), rows)
    print(f"rows={len(rows)}")
    print(f"companies={len(generated)}")
    print(f"rows_missing_a_variable={missing}")
    print(f"provider={provider}")
    print(f"model={model}")
    print(f"wrote={args.output}")


def main() -> None:
    asyncio.run(run(parse_args()))


if __name__ == "__main__":
    main()
