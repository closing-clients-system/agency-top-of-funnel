#!/usr/bin/env python3
"""Create a DRAFT Instantly campaign, load copy, and upload leads.

Never activates the campaign. Never attaches or modifies inboxes.
"""

from __future__ import annotations

import argparse
import sys
from datetime import date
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

BASE = "https://api.instantly.ai/api/v2"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--timezone", default="America/New_York")
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def headers(api_key: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}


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

    api_key = require_env("INSTANTLY_API_KEY")
    variants = [
        {
            "subject": render_copy(variant["subject"], "instantly"),
            "body": html_body(render_copy(variant["body"], "instantly")),
        }
        for variant in sequences["variants"]
    ]
    today = date.today().isoformat()
    payload = {
        "name": args.name,
        "campaign_schedule": {
            "schedules": [
                {
                    "name": "Weekdays",
                    "timing": {"from": "09:00", "to": "17:00"},
                    "days": {"0": False, "1": True, "2": True, "3": True, "4": True, "5": True, "6": False},
                    "timezone": args.timezone,
                }
            ],
            "start_date": today,
        },
        "sequences": [
            {
                "steps": [
                    {
                        "type": "email",
                        "delay": 0,
                        "delay_unit": "days",
                        "variants": variants,
                    },
                    {
                        "type": "email",
                        "delay": sequences["step2_delay_days"],
                        "delay_unit": "days",
                        "variants": [
                            {
                                "subject": "{{firstName}}",
                                "body": html_body(render_copy(sequences["step2_body"], "instantly")),
                            }
                        ],
                    },
                ]
            }
        ],
        "stop_on_reply": True,
        "text_only": False,
    }
    # Intentionally omit email_list so this script never attaches inboxes.

    response = requests.post(f"{BASE}/campaigns", headers=headers(api_key), json=payload, timeout=60)
    if response.status_code >= 400:
        raise SystemExit(f"Instantly create campaign failed: HTTP {response.status_code} {response.text[:400]}")
    created = response.json()
    campaign_id = created.get("id")
    if not campaign_id:
        raise SystemExit(f"Instantly did not return a campaign id: {created}")

    uploaded = 0
    for batch in chunked(leads, 100):
        body = {
            "campaign_id": campaign_id,
            "skip_if_in_workspace": False,
            "leads": [],
        }
        for lead in batch:
            custom = {column: lead[column] for column in VARIABLE_COLUMNS}
            body["leads"].append(
                {
                    "email": lead["email"],
                    "first_name": lead["firstName"],
                    "last_name": lead["lastName"],
                    "company_name": lead["companyName"],
                    "website": lead["website"],
                    "custom_variables": custom,
                }
            )
        add = requests.post(f"{BASE}/leads/add", headers=headers(api_key), json=body, timeout=60)
        if add.status_code >= 400:
            raise SystemExit(f"Instantly lead upload failed: HTTP {add.status_code} {add.text[:400]}")
        uploaded += len(batch)

    print(f"campaign_id={campaign_id}")
    print(f"uploaded={uploaded}")
    print(f"campaign_status={created.get('status', 0)} (0 = draft)")
    print("Do not activate until a human reviews copy, leads, inboxes, and schedule.")


if __name__ == "__main__":
    main()
