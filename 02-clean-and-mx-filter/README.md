# 02. Clean the list and drop secure email gateways

This step makes the AI Ark export safe to scrape and email.

## What gets removed

- Blank emails
- Invalid emails
- Duplicate emails **inside this file only**
- Emails or domains on an optional blocklist
- Leads whose MX records point at a true secure email gateway (Mimecast, Proofpoint, Barracuda, Cisco IronPort, Sophos, Trend Micro, and similar)

## What stays

- Google-hosted mail
- Microsoft / Outlook 365 mail
- Ordinary non-SEG providers
- Leads that appeared in a past campaign or an older list

Never dedupe against prior campaigns, workspace lists, or a master file. Overlap with earlier sends is the owner's call.

Blank-email rows that still have a LinkedIn URL are written to a separate file so they can be used as LinkedIn targets.

If the export has a LinkedIn Premium column, it is kept as `linkedin_premium` = yes/no.

## Usage

```bash
python3 02-clean-and-mx-filter/clean_and_filter_mx.py \
  --input data/01-ai-ark-export.csv \
  --output data/02-cleaned.csv
```

Optional flags:

```bash
python3 02-clean-and-mx-filter/clean_and_filter_mx.py \
  --input data/01-ai-ark-export.csv \
  --output data/02-cleaned.csv \
  --excluded data/02-excluded.csv \
  --linkedin-no-email data/02-linkedin-no-email.csv \
  --blocklist data/blocklist.txt \
  --workers 32
```

`blocklist.txt` is one email or domain per line.

## Output columns added

- `email`
- `companyDomain`
- `mx_hosts`
- `email_provider` (`google`, `microsoft`, `other`, `unknown`, or the SEG name)
- `linkedin_premium`

## Next step

```bash
python3 03-website-scrape-and-lead-info/scrape_websites.py \
  --input data/02-cleaned.csv \
  --output data/03-scraped.csv
```
