#!/usr/bin/env python3
"""Create a DRAFT Smartlead campaign, load copy, and upload leads.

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

BASE = "https://server.smartlead.ai/api/v1"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", required=True, help="Enriched CSV with the 7 custom variables")
    parser.add_argument("--name", required=True, help="Draft campaign name")
    parser.add_argument("--dry-run", action="store_true", help="Print counts and exit without calling the API")
    return parser.parse_args()


def api(method: str, path: str, api_key: str, **kwargs):
    params = kwargs.pop("params", {})
    params["api_key"] = api_key
    response = requests.request(method, f"{BASE}{path}", params=params, timeout=60, **kwargs)
    if response.status_code >= 400:
        raise SystemExit(f"Smartlead {method} {path} failed: HTTP {response.status_code} {response.text[:400]}")
    if not response.text:
        return {}
    return response.json()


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

    api_key = require_env("SMARTLEAD_API_KEY")
    created = api("POST", "/campaigns/create", api_key, json={"name": args.name})
    campaign_id = created.get("id")
    if not campaign_id:
        raise SystemExit(f"Smartlead did not return a campaign id: {created}")

    variants = []
    for index, variant in enumerate(sequences["variants"], start=1):
        variants.append(
            {
                "subject": render_copy(variant["subject"], "smartlead"),
                "email_body": html_body(render_copy(variant["body"], "smartlead")),
                "variant_label": chr(64 + index) if index <= 26 else str(index),
            }
        )

    payload = {
        "sequences": [
            {
                "seq_number": 1,
                "seq_delay_details": {"delay_in_days": 0},
                "seq_variants": variants,
            },
            {
                "seq_number": 2,
                "seq_delay_details": {"delay_in_days": sequences["step2_delay_days"]},
                "subject": "{{first_name}}",
                "email_body": html_body(render_copy(sequences["step2_body"], "smartlead")),
            },
        ]
    }
    api("POST", f"/campaigns/{campaign_id}/sequences", api_key, json=payload)

    uploaded = 0
    for batch in chunked(leads, 100):
        lead_list = []
        for lead in batch:
            custom_fields = {column: lead[column] for column in VARIABLE_COLUMNS}
            custom_fields["firstName"] = lead["firstName"]
            lead_list.append(
                {
                    "email": lead["email"],
                    "first_name": lead["firstName"],
                    "last_name": lead["lastName"],
                    "company_name": lead["companyName"],
                    "website": lead["website"],
                    "custom_fields": custom_fields,
                }
            )
        api(
            "POST",
            f"/campaigns/{campaign_id}/leads",
            api_key,
            json={
                "lead_list": lead_list,
                "settings": {
                    "ignore_duplicate_leads_in_other_campaign": True,
                    "return_lead_ids": False,
                },
            },
        )
        uploaded += len(lead_list)

    print(f"campaign_id={campaign_id}")
    print(f"uploaded={uploaded}")
    print("campaign_status=DRAFTED")
    print("Do not activate until a human reviews copy, leads, inboxes, and schedule.")


if __name__ == "__main__":
    main()
