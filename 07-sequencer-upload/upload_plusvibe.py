#!/usr/bin/env python3
"""Create a DRAFT PlusVibe campaign, load copy, and upload leads.

Never activates the campaign. Never attaches or modifies inboxes.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from common import VARIABLE_COLUMNS, chunked, html_body, load_leads, load_sequences, render_copy  # noqa: E402
from lib.env_util import require_env  # noqa: E402

BASE = "https://api.plusvibe.ai/api/v1"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def headers(api_key: str) -> dict[str, str]:
    return {
        "x-api-key": api_key,
        "Content-Type": "application/json",
        "User-Agent": USER_AGENT,
    }


def main() -> None:
    args = parse_args()
    leads = load_leads(args.csv)
    sequences = load_sequences()
    print(f"leads={len(leads)}")
    print(f"variants={len(sequences['variants'])}")
    print("status=DRAFT (will not activate)")
    print("inboxes=untouched")
    if args.dry_run:
        print("dry_run=true")
        return

    api_key = require_env("PLUSVIBE_API_KEY")
    workspace_id = require_env("PLUSVIBE_WORKSPACE_ID")

    created = requests.post(
        f"{BASE}/campaign/add/campaign",
        headers=headers(api_key),
        json={"workspace_id": workspace_id, "camp_name": args.name},
        timeout=60,
    )
    if created.status_code >= 400:
        raise SystemExit(f"PlusVibe create campaign failed: HTTP {created.status_code} {created.text[:400]}")
    campaign_id = created.json().get("id")
    if not campaign_id:
        raise SystemExit(f"PlusVibe did not return a campaign id: {created.text[:400]}")

    variations = []
    for index, variant in enumerate(sequences["variants"], start=1):
        variations.append(
            {
                "variation": chr(64 + index) if index <= 26 else str(index),
                "subject": render_copy(variant["subject"], "plusvibe"),
                "name": variant["id"],
                "body": html_body(render_copy(variant["body"], "plusvibe")),
            }
        )

    update_body = {
        "workspace_id": workspace_id,
        "campaign_id": campaign_id,
        "first_wait_time": 60,
        "var_sel_type": "R_ROBIN",
        "sequences": [
            {"step": 1, "wait_time": 1, "variations": variations},
            {
                "step": 2,
                "wait_time": sequences["step2_delay_days"],
                "variations": [
                    {
                        "variation": "A",
                        "subject": "{{firstName}}",
                        "name": "bump",
                        "body": html_body(render_copy(sequences["step2_body"], "plusvibe")),
                    }
                ],
            },
        ],
    }
    # Intentionally omit email_accounts and status so this script never attaches inboxes or activates.
    updated = requests.patch(
        f"{BASE}/campaign/update/campaign",
        headers=headers(api_key),
        json=update_body,
        timeout=60,
    )
    if updated.status_code >= 400:
        raise SystemExit(f"PlusVibe sequence update failed: HTTP {updated.status_code} {updated.text[:400]}")

    uploaded = 0
    for batch in chunked(leads, 50):
        payload_leads = []
        for lead in batch:
            custom = {column: lead[column] for column in VARIABLE_COLUMNS}
            payload_leads.append(
                {
                    "email": lead["email"],
                    "first_name": lead["firstName"],
                    "last_name": lead["lastName"],
                    "company_name": lead["companyName"],
                    "company_website": lead["website"],
                    "custom_variables": custom,
                }
            )
        add = requests.post(
            f"{BASE}/lead/add",
            headers=headers(api_key),
            json={
                "workspace_id": workspace_id,
                "campaign_id": campaign_id,
                "skip_if_in_workspace": False,
                "skip_lead_in_active_pause_camp": False,
                "leads": payload_leads,
            },
            timeout=60,
        )
        if add.status_code >= 400:
            raise SystemExit(f"PlusVibe lead upload failed: HTTP {add.status_code} {add.text[:400]}")
        uploaded += len(batch)

    print(f"campaign_id={campaign_id}")
    print(f"uploaded={uploaded}")
    print("campaign_status=DRAFT")
    print("Do not activate until a human reviews copy, leads, inboxes, and schedule.")


if __name__ == "__main__":
    main()
