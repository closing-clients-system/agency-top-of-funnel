"""CSV helpers that tolerate AI Ark export column names."""

from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Iterable
from urllib.parse import urlparse


EMAIL_ALIASES = (
    "email",
    "Email",
    "Email Business",
    "email_business",
    "Business Email",
    "Work Email",
)
FIRST_NAME_ALIASES = ("firstName", "first_name", "First Name", "First name")
LAST_NAME_ALIASES = ("lastName", "last_name", "Last Name", "Last name")
COMPANY_ALIASES = ("companyName", "company_name", "Company Name", "Organization", "Company")
DOMAIN_ALIASES = ("companyDomain", "company_domain", "Company Domain", "domain")
WEBSITE_ALIASES = ("companyWebsite", "company_website", "Company Website", "Website", "website")
TITLE_ALIASES = ("title", "Title", "Job Title", "job_title")
LINKEDIN_ALIASES = ("linkedin", "LinkedIn", "LinkedIn URL", "linkedin_url", "Person Linkedin Url")
PREMIUM_ALIASES = (
    "linkedin_premium",
    "LinkedIn Premium",
    "Premium",
    "Is Premium",
    "paid_member",
)


def read_csv(path: str | Path) -> tuple[list[str], list[dict[str, str]]]:
    path = Path(path)
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        fieldnames = list(reader.fieldnames or [])
        rows = [{k: (v or "").strip() for k, v in row.items()} for row in reader]
    return fieldnames, rows


def write_csv(path: str | Path, fieldnames: list[str], rows: Iterable[dict[str, str]]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({name: row.get(name, "") for name in fieldnames})


def first_value(row: dict[str, str], aliases: tuple[str, ...]) -> str:
    lower_map = {k.lower(): v for k, v in row.items()}
    for alias in aliases:
        if alias in row and row[alias]:
            return row[alias].strip()
        value = lower_map.get(alias.lower(), "")
        if value:
            return value.strip()
    return ""


def normalize_email(value: str) -> str:
    return (value or "").strip().lower()


EMAIL_RE = re.compile(r"^[A-Z0-9._%+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,}$", re.I)


def is_valid_email(value: str) -> bool:
    email = normalize_email(value)
    if not email or " " in email or email.count("@") != 1:
        return False
    return bool(EMAIL_RE.match(email))


def extract_domain(value: str) -> str:
    raw = (value or "").strip().lower()
    if not raw:
        return ""
    if "@" in raw and "://" not in raw:
        raw = raw.split("@", 1)[1]
    if "://" not in raw:
        raw = "https://" + raw
    host = urlparse(raw).hostname or ""
    host = host.lower().removeprefix("www.")
    return host


def company_domain(row: dict[str, str]) -> str:
    domain = extract_domain(first_value(row, DOMAIN_ALIASES))
    if domain:
        return domain
    website = extract_domain(first_value(row, WEBSITE_ALIASES))
    if website:
        return website
    email = normalize_email(first_value(row, EMAIL_ALIASES))
    if "@" in email:
        return extract_domain(email.split("@", 1)[1])
    return ""


def ensure_columns(fieldnames: list[str], extra: list[str]) -> list[str]:
    out = list(fieldnames)
    for name in extra:
        if name not in out:
            out.append(name)
    return out
