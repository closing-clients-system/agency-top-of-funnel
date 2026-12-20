#!/usr/bin/env python3
"""Clean an AI Ark people export and drop leads behind true secure email gateways.

Removes only:
  - blank or invalid emails
  - duplicate emails inside THIS file
  - domains on an optional blocklist
  - leads whose MX records point at a true SEG (Mimecast, Proofpoint, Barracuda, ...)

Never drops a lead because it appeared in a past campaign or an older list.
Google, Microsoft, and ordinary non-SEG providers stay.
"""

from __future__ import annotations

import argparse
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import dns.exception
import dns.resolver

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from lib.csv_util import (  # noqa: E402
    EMAIL_ALIASES,
    LINKEDIN_ALIASES,
    PREMIUM_ALIASES,
    company_domain,
    ensure_columns,
    first_value,
    is_valid_email,
    normalize_email,
    read_csv,
    write_csv,
)

# Hostname fragments that identify a true secure email gateway.
SEG_MARKERS = (
    ("mimecast", "mimecast"),
    ("pphosted.com", "proofpoint"),
    ("ppe-hosted.com", "proofpoint"),
    ("proofpoint", "proofpoint"),
    ("barracuda", "barracuda"),
    ("barracudanetworks", "barracuda"),
    ("iphmx.com", "cisco_ironport"),
    ("ironport", "cisco_ironport"),
    ("sophos", "sophos"),
    ("trendmicro", "trend_micro"),
    ("tmes.trendmicro", "trend_micro"),
    ("messagelabs", "symantec"),
    ("symanteccloud", "symantec"),
    ("fireeyecloud", "fireeye"),
    ("fireeye.com", "fireeye"),
    ("forcepoint", "forcepoint"),
    ("mailcontrol.com", "forcepoint"),
    ("spamexperts", "spamexperts"),
    ("antispamcloud", "spamexperts"),
    ("hornetsecurity", "hornetsecurity"),
    ("antispam.hornetsecurity", "hornetsecurity"),
)

GOOGLE_MARKERS = ("google.com", "googlemail.com", "gmail.com")
MICROSOFT_MARKERS = (
    "outlook.com",
    "protection.outlook.com",
    "mail.protection.outlook.com",
    "hotmail.com",
    "office365.com",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="AI Ark CSV export")
    parser.add_argument("--output", required=True, help="Cleaned CSV path")
    parser.add_argument(
        "--excluded",
        default="",
        help="Optional path for dropped rows (defaults next to --output)",
    )
    parser.add_argument(
        "--linkedin-no-email",
        default="",
        help="Optional path for blank-email rows that still have LinkedIn",
    )
    parser.add_argument(
        "--blocklist",
        default="",
        help="Optional text file of blocked emails or domains, one per line",
    )
    parser.add_argument("--workers", type=int, default=32, help="Concurrent MX lookups")
    parser.add_argument("--timeout", type=float, default=5.0, help="DNS timeout seconds")
    return parser.parse_args()


def load_blocklist(path: str) -> set[str]:
    if not path:
        return set()
    items: set[str] = set()
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        value = line.strip().lower()
        if value and not value.startswith("#"):
            items.add(value)
    return items


def lookup_mx(domain: str, timeout: float) -> list[str]:
    resolver = dns.resolver.Resolver()
    resolver.lifetime = timeout
    resolver.timeout = timeout
    try:
        answers = resolver.resolve(domain, "MX")
    except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers, dns.exception.Timeout):
        return []
    except Exception:
        return []
    hosts = []
    for record in answers:
        host = str(record.exchange).rstrip(".").lower()
        if host:
            hosts.append(host)
    return hosts


def classify_provider(mx_hosts: list[str]) -> tuple[str, str]:
    """Return (email_provider, seg_name). seg_name is empty when the lead stays."""
    joined = " ".join(mx_hosts)
    for marker, name in SEG_MARKERS:
        if marker in joined:
            return name, name
    if any(marker in joined for marker in GOOGLE_MARKERS):
        return "google", ""
    if any(marker in joined for marker in MICROSOFT_MARKERS):
        return "microsoft", ""
    if not mx_hosts:
        return "unknown", ""
    return "other", ""


def premium_flag(row: dict[str, str]) -> str:
    raw = first_value(row, PREMIUM_ALIASES).strip().lower()
    if raw in {"yes", "y", "true", "1", "premium"}:
        return "yes"
    if raw in {"no", "n", "false", "0"}:
        return "no"
    return raw


def main() -> None:
    args = parse_args()
    fieldnames, rows = read_csv(args.input)
    blocklist = load_blocklist(args.blocklist)

    kept: list[dict[str, str]] = []
    excluded: list[dict[str, str]] = []
    linkedin_only: list[dict[str, str]] = []
    seen_emails: set[str] = set()

    candidates: list[dict[str, str]] = []
    for row in rows:
        email = normalize_email(first_value(row, EMAIL_ALIASES))
        row["email"] = email
        row["linkedin_premium"] = premium_flag(row)
        linkedin = first_value(row, LINKEDIN_ALIASES)
        if linkedin and "linkedin" not in row:
            row["linkedin"] = linkedin

        if not email:
            if linkedin:
                linkedin_only.append(row)
            excluded.append({**row, "drop_reason": "blank_email"})
            continue
        if not is_valid_email(email):
            excluded.append({**row, "drop_reason": "invalid_email"})
            continue
        if email in seen_emails:
            excluded.append({**row, "drop_reason": "duplicate_email_in_this_list"})
            continue
        seen_emails.add(email)

        domain = company_domain(row) or email.split("@", 1)[1]
        row["companyDomain"] = domain
        if email in blocklist or domain in blocklist:
            excluded.append({**row, "drop_reason": "blocklist"})
            continue
        candidates.append(row)

    domains = sorted({row["companyDomain"] for row in candidates if row.get("companyDomain")})
    mx_map: dict[str, list[str]] = {}
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = {pool.submit(lookup_mx, domain, args.timeout): domain for domain in domains}
        for future in as_completed(futures):
            domain = futures[future]
            mx_map[domain] = future.result()

    for row in candidates:
        domain = row["companyDomain"]
        mx_hosts = mx_map.get(domain, [])
        provider, seg = classify_provider(mx_hosts)
        row["mx_hosts"] = ";".join(mx_hosts)
        row["email_provider"] = provider
        if seg:
            excluded.append({**row, "drop_reason": f"secure_email_gateway:{seg}"})
            continue
        kept.append(row)

    extra_cols = ["email", "companyDomain", "linkedin", "linkedin_premium", "mx_hosts", "email_provider"]
    out_fields = ensure_columns(fieldnames, extra_cols)
    write_csv(args.output, out_fields, kept)

    excluded_path = args.excluded or str(Path(args.output).with_name(Path(args.output).stem + "_excluded.csv"))
    write_csv(excluded_path, ensure_columns(out_fields, ["drop_reason"]), excluded)

    if args.linkedin_no_email or linkedin_only:
        linkedin_path = args.linkedin_no_email or str(
            Path(args.output).with_name(Path(args.output).stem + "_linkedin_no_email.csv")
        )
        write_csv(linkedin_path, out_fields, linkedin_only)

    print(f"input_rows={len(rows)}")
    print(f"kept={len(kept)}")
    print(f"excluded={len(excluded)}")
    print(f"linkedin_no_email={len(linkedin_only)}")
    print(f"unique_domains_checked={len(domains)}")
    print(f"wrote={args.output}")


if __name__ == "__main__":
    main()
