#!/usr/bin/env python3
"""Score companies against the Acquisition System ICP and write a filtered CSV.

GOOD and BORDERLINE rows stay in the keep file. CUT rows go to the excluded file.
Scoring is done once per company domain, then joined back to every contact.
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

from lib.csv_util import COMPANY_ALIASES, company_domain, ensure_columns, first_value, read_csv, write_csv  # noqa: E402
from lib.llm import chat, extract_json, resolve_provider  # noqa: E402


HARD_EXCLUDE_HINTS = (
    ("marketing agency", "marketing_agency"),
    ("advertising agency", "marketing_agency"),
    ("ad agency", "marketing_agency"),
    ("staffing", "staffing"),
    ("recruiting", "staffing"),
    ("recruitment", "staffing"),
    ("managed service provider", "it_msp"),
    ("it consulting", "it_msp"),
    ("msp", "it_msp"),
    ("defense contractor", "long_procurement"),
    ("aerospace", "long_procurement"),
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="CSV with leadInfo")
    parser.add_argument("--output", required=True, help="Keep file: GOOD + BORDERLINE")
    parser.add_argument("--excluded", default="", help="CUT companies")
    parser.add_argument("--prompt", default=str(Path(__file__).parent / "prompts" / "icp-scoring-prompt.md"))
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


def heuristic_cut(lead_info: str) -> tuple[str, str] | None:
    blob = (lead_info or "").lower()
    if "b2b vs consumer: consumer only" in blob:
        return "consumer", "Profile marks the company as consumer only."
    if "sells mainly to government" in blob or "primary buyer: government" in blob:
        return "government", "Profile shows government as the primary buyer."
    for hint, code in HARD_EXCLUDE_HINTS:
        if hint in blob and "business type:" in blob:
            business_line = ""
            for line in lead_info.splitlines():
                if line.lower().startswith("business type:"):
                    business_line = line.lower()
                    break
            if hint in business_line:
                return code, f"Business type matches hard exclude ({hint})."
    return None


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

    scores: dict[str, dict[str, str]] = {}
    semaphore = asyncio.Semaphore(max(1, args.concurrency))

    async with aiohttp.ClientSession() as session:
        async def worker(domain: str) -> None:
            row = companies[domain]
            lead_info = row.get("leadInfo") or row.get("lead_info") or ""
            hinted = heuristic_cut(lead_info)
            if hinted:
                code, reason = hinted
                scores[domain] = {
                    "icp_score": "CUT",
                    "icp_reason": reason,
                    "icp_exclusion": code,
                }
                return
            user = (
                prompt_template.replace("{{ company_name }}", first_value(row, COMPANY_ALIASES) or domain)
                .replace("{{ domain }}", domain)
                .replace("{{ lead_info }}", lead_info or "Not stated")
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
                        temperature=0.0,
                        max_tokens=400,
                        json_mode=True,
                    )
                    data = extract_json(content)
                    label = str(data.get("icp_score") or data.get("label") or "BORDERLINE").upper()
                    if label in {"MAYBE", "BAD"}:
                        label = "BORDERLINE" if label == "MAYBE" else "CUT"
                    if label not in {"GOOD", "BORDERLINE", "CUT"}:
                        label = "BORDERLINE"
                    scores[domain] = {
                        "icp_score": label,
                        "icp_reason": str(data.get("icp_reason") or data.get("reason") or "").strip(),
                        "icp_exclusion": str(data.get("exclusion") or "none"),
                    }
                except Exception as exc:  # noqa: BLE001
                    scores[domain] = {
                        "icp_score": "BORDERLINE",
                        "icp_reason": f"Scoring error, kept as borderline: {exc}",
                        "icp_exclusion": "none",
                    }

        await asyncio.gather(*(worker(domain) for domain in domains))

    keep_rows: list[dict[str, str]] = []
    cut_rows: list[dict[str, str]] = []
    for row in rows:
        score = scores.get(row.get("companyDomain", ""), {})
        row["icp_score"] = score.get("icp_score", "BORDERLINE")
        row["icp_reason"] = score.get("icp_reason", "No company domain to score.")
        row["icp_exclusion"] = score.get("icp_exclusion", "none")
        if row["icp_score"] == "CUT":
            cut_rows.append(row)
        else:
            keep_rows.append(row)

    extra = ["companyDomain", "leadInfo", "icp_score", "icp_reason", "icp_exclusion"]
    out_fields = ensure_columns(fieldnames, extra)
    write_csv(args.output, out_fields, keep_rows)
    excluded_path = args.excluded or str(Path(args.output).with_name(Path(args.output).stem + "_cut.csv"))
    write_csv(excluded_path, out_fields, cut_rows)

    counts = {"GOOD": 0, "BORDERLINE": 0, "CUT": 0}
    for score in scores.values():
        counts[score["icp_score"]] = counts.get(score["icp_score"], 0) + 1
    print(f"rows={len(rows)}")
    print(f"companies_scored={len(scores)}")
    print(f"GOOD={counts.get('GOOD', 0)}")
    print(f"BORDERLINE={counts.get('BORDERLINE', 0)}")
    print(f"CUT={counts.get('CUT', 0)}")
    print(f"kept_rows={len(keep_rows)}")
    print(f"cut_rows={len(cut_rows)}")
    print(f"wrote={args.output}")
    print(f"excluded={excluded_path}")


def main() -> None:
    asyncio.run(run(parse_args()))


if __name__ == "__main__":
    main()
