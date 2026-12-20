# Closing Clients System: agency top of funnel

Plug-and-play pipeline for Closing Clients System (CCS) students. It takes an AI Ark people export and ends as a **draft** campaign in Smartlead, Instantly, or PlusVibe, selling a B2B client acquisition system.

An AI agent can run the whole path if you paste the prompt at the bottom of this file.

## What you get

1. AI Ark list-building presets and clickable search URLs
2. CSV clean + MX filter that drops true secure email gateways
3. Website scrape + structured `leadInfo`
4. ICP score: `GOOD` / `BORDERLINE` / `CUT`
5. Seven custom variables per company
6. Tested Email 1 variants + a one-line bump
7. Draft-only sequencer uploaders

## Prerequisites

- Python 3.10+
- An AI Ark account
- `OPENROUTER_API_KEY` (preferred) or `OPENAI_API_KEY`
- One sequencer key: `SMARTLEAD_API_KEY`, `INSTANTLY_API_KEY`, or `PLUSVIBE_API_KEY`
- PlusVibe also needs `PLUSVIBE_WORKSPACE_ID`

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env and add keys. Never commit .env.
```

## 5-minute quickstart

1. Export people from AI Ark using [`01-ai-ark-list-building/`](01-ai-ark-list-building/). Save as `data/01-ai-ark-export.csv`.
2. Run the commands below.
3. Open the draft campaign in your sequencer. Attach inboxes yourself. Launch only after you review.

```bash
mkdir -p data

python3 02-clean-and-mx-filter/clean_and_filter_mx.py \
  --input data/01-ai-ark-export.csv \
  --output data/02-cleaned.csv

python3 03-website-scrape-and-lead-info/scrape_websites.py \
  --input data/02-cleaned.csv \
  --output data/03-scraped.csv

python3 03-website-scrape-and-lead-info/build_lead_info.py \
  --input data/03-scraped.csv \
  --output data/03-lead-info.csv

python3 04-icp-scoring/score_companies.py \
  --input data/03-lead-info.csv \
  --output data/04-icp-kept.csv \
  --excluded data/04-icp-cut.csv

python3 05-custom-variables/generate_variables.py \
  --input data/04-icp-kept.csv \
  --output data/05-variables.csv

python3 07-sequencer-upload/upload_smartlead.py \
  --csv data/05-variables.csv \
  --name "CCS acquisition system draft"
```

Use `upload_instantly.py` or `upload_plusvibe.py` if that is your sequencer.

## Folder map

| Folder | Job |
|---|---|
| `01-ai-ark-list-building/` | Build the search, export the CSV |
| `02-clean-and-mx-filter/` | Drop bad emails and SEG domains |
| `03-website-scrape-and-lead-info/` | Scrape sites, write `leadInfo` |
| `04-icp-scoring/` | Keep GOOD and BORDERLINE |
| `05-custom-variables/` | Write the 7 variables |
| `06-email-copy/` | Rules and variants |
| `07-sequencer-upload/` | Draft campaign upload |

Agent instructions: [`AGENTS.md`](AGENTS.md) and [`CLAUDE.md`](CLAUDE.md).

## Safety

- Never activate a campaign automatically.
- Never attach or modify inboxes automatically.
- Never commit `.env`, CSVs with prospect data, or API keys.
- Never drop a lead just because it was in a past list.

## Tell your AI agent this

Paste this as one message:

```text
Read AGENTS.md and run the Closing Clients System top-of-funnel pipeline. Use the AI Ark export at data/01-ai-ark-export.csv if it exists; otherwise walk me through building the AI Ark URL from 01-ai-ark-list-building and wait for the CSV. Then clean and MX-filter, scrape every website, build leadInfo, score the Acquisition System ICP, generate the 7 custom variables, and upload a DRAFT campaign to my sequencer. Never activate the campaign. Never attach or modify inboxes. Never print API keys. Stop and show me counts after scoring and again after the draft upload.
```
