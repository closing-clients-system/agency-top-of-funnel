# Agent instructions: CCS agency top of funnel

You are running the Closing Clients System top-of-funnel pipeline for a student. Follow these steps in order. Do not skip, shrink, or reorder a step.

Read this file fully before you run anything.

## Hard safety guardrails

- Never activate a campaign. Upload scripts create drafts only. Do not call any activate / start / status=ACTIVE endpoint.
- Never attach, remove, or modify inboxes or email accounts.
- Never print, log, or commit API keys, webhook URLs, or `.env` contents.
- Never commit prospect CSVs, scrape caches, or lead emails.
- Never drop a lead because it appeared in a past campaign or an older list. Dedupe only inside the current file.
- Never invent website facts, buyer names, or numbers.
- Stop and ask before spending a large unexpected LLM bill. Pilot with `--limit` when the list is new.

## Offer

Every script, prompt, and email sells a **B2B client acquisition system**. Name who we can connect them with, the buying trigger, and the business outcome.

## Pipeline

### 0. Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp -n .env.example .env
mkdir -p data
```

Confirm `.env` has `OPENROUTER_API_KEY` or `OPENAI_API_KEY`, plus the sequencer key the student uses. If keys are missing, stop and ask. Do not guess keys.

### 1. AI Ark list

Read `01-ai-ark-list-building/README.md` and `ai-ark-presets.md`.

- If `data/01-ai-ark-export.csv` exists, use it.
- Otherwise give the student the default clickable URL and wait for the export.
- Do not people-export via the AI Ark API unless the student asks.
- Pre-vetted domains: point them to `closing-clients-system/pre-scored-data`.

### 2. Clean and MX filter

```bash
python3 02-clean-and-mx-filter/clean_and_filter_mx.py \
  --input data/01-ai-ark-export.csv \
  --output data/02-cleaned.csv \
  --excluded data/02-excluded.csv
```

Report kept / excluded counts. Keep Google, Microsoft, and normal non-SEG providers. Drop true SEGs only.

### 3. Scrape websites

```bash
python3 03-website-scrape-and-lead-info/scrape_websites.py \
  --input data/02-cleaned.csv \
  --output data/03-scraped.csv
```

Scrape every unique domain. Do not skip thin sites without retrying once.

### 4. Lead info

Pilot first:

```bash
python3 03-website-scrape-and-lead-info/build_lead_info.py \
  --input data/03-scraped.csv \
  --output data/03-lead-info-pilot.csv \
  --limit 10
```

Read 10 profiles. They must stick to the scrape. Then run the full file to `data/03-lead-info.csv`.

Use the prompt in `03-website-scrape-and-lead-info/prompts/lead-info-prompt.md` unchanged.

### 5. ICP scoring

```bash
python3 04-icp-scoring/score_companies.py \
  --input data/03-lead-info.csv \
  --output data/04-icp-kept.csv \
  --excluded data/04-icp-cut.csv
```

ICP: B2B, ACV about $20K-$30K+, short-ish sales cycle. Hard excludes: government buyers, long procurement/RFP sellers (defense/aerospace), marketing/ad agencies, staffing/recruiting, IT consulting/MSPs, lenders/financial brokers.

Keep GOOD and BORDERLINE. Report GOOD / BORDERLINE / CUT counts. Stop and show the student those counts.

### 6. Custom variables

Pilot 30 companies if the list is large (`--limit 30`), render values into the copy in `06-email-copy/variants-acquisition-system.md`, and fix stiff lines before the full run.

```bash
python3 05-custom-variables/generate_variables.py \
  --input data/04-icp-kept.csv \
  --output data/05-variables.csv
```

Required columns: `custom_trigger`, `custom_corework`, `custom_howtheywin`, `custom_whattheywin`, `custom_qualifiedopp`, `custom_buyerplusneed`, `custom_whotheysellto`.

### 7. Copy check

Read `06-email-copy/copy-rules.md`. Confirm:

- spoken coworker note
- no "quick call", "companies in your space", or "track"
- no redundant who-they-sell-to + buyer-plus-need in the same sentence
- Step 2 is `{{firstName}} - bump`

### 8. Draft upload

Dry-run first, then upload to the student's sequencer:

```bash
python3 07-sequencer-upload/upload_smartlead.py --csv data/05-variables.csv --name "CCS acquisition system draft" --dry-run
python3 07-sequencer-upload/upload_smartlead.py --csv data/05-variables.csv --name "CCS acquisition system draft"
```

Use Instantly or PlusVibe scripts when that is the student's tool.

After upload, report the campaign id and tell the student to review the draft, attach inboxes themselves, and launch only when they say yes.

## Done means

- Cleaned list written
- Every kept company scraped and profiled
- CUT companies in the excluded file
- Seven variables filled
- Draft campaign created
- Campaign still draft
- Inboxes untouched
