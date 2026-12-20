"""Shared draft-upload helpers. Never activates a campaign. Never touches inboxes."""

from __future__ import annotations

import json
import re
from pathlib import Path

from lib.csv_util import EMAIL_ALIASES, first_value, normalize_email, read_csv

VARIABLE_COLUMNS = (
    "custom_whattheywin",
    "custom_whotheysellto",
    "custom_trigger",
    "custom_corework",
    "custom_howtheywin",
    "custom_qualifiedopp",
    "custom_buyerplusneed",
)

SEQUENCES_PATH = Path(__file__).resolve().parent / "sequences.json"


def load_sequences() -> dict:
    return json.loads(SEQUENCES_PATH.read_text(encoding="utf-8"))


def convert_spintax(text: str, platform: str) -> str:
    """Canonical copy uses {{random|a|b}}. Convert per platform."""
    if platform == "plusvibe":
        return text
    if platform == "smartlead":
        return re.sub(r"\{\{random\|([^}]+)\}\}", r"{\1}", text)
    if platform == "instantly":
        return re.sub(r"\{\{random\|([^}]+)\}\}", r"{{\1}}", text)
    return text


def convert_first_name(text: str, platform: str) -> str:
    if platform == "smartlead":
        return text.replace("{{firstName}}", "{{first_name}}")
    return text


def render_copy(text: str, platform: str) -> str:
    return convert_first_name(convert_spintax(text, platform), platform)


def html_body(text: str) -> str:
    escaped = (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
    return "<div>" + escaped.replace("\n", "<br>") + "</div>"


def load_leads(path: str) -> list[dict[str, str]]:
    _, rows = read_csv(path)
    leads = []
    missing = 0
    for row in rows:
        email = normalize_email(row.get("email") or first_value(row, EMAIL_ALIASES))
        if not email:
            continue
        lead = {
            "email": email,
            "firstName": row.get("firstName") or row.get("First Name") or row.get("first_name") or "",
            "lastName": row.get("lastName") or row.get("Last Name") or row.get("last_name") or "",
            "companyName": row.get("companyName") or row.get("Company Name") or "",
            "website": row.get("companyWebsite") or row.get("Company Website") or row.get("companyDomain") or "",
        }
        for column in VARIABLE_COLUMNS:
            lead[column] = row.get(column, "")
            if not lead[column]:
                missing += 1
        leads.append(lead)
    if missing:
        print(f"warning: {missing} empty custom-variable cells across {len(leads)} leads")
    return leads


def chunked(items: list, size: int):
    for index in range(0, len(items), size):
        yield items[index : index + size]
