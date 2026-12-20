# 03. Scrape websites and build lead info

Two scripts. Run them in order. Do not skip sites, and do not write variables from AI Ark descriptions alone.

## 1. Scrape every company website

```bash
python3 03-website-scrape-and-lead-info/scrape_websites.py \
  --input data/02-cleaned.csv \
  --output data/03-scraped.csv
```

What it does:

- Builds one scrape per unique domain. Contacts at the same company reuse the cache in `data/scrape-cache/`.
- Fetches the homepage, then key pages such as `/about`, `/services`, `/case-studies`, `/industries`, plus other about/service/industry links.
- Extracts clean text into `websiteContent`.
- Marks `scrape_status` as `ok`, `thin`, `failed`, `parked`, or `redirect`.

Useful flags: `--concurrency 12`, `--max-inner 8`, `--cache-dir data/scrape-cache`.

If a site is thin or failed, re-run the same command. Cached domains are skipped. You can also open the site by hand and paste extra text into `websiteContent` before the next step.

## 2. Build leadInfo

Needs `OPENROUTER_API_KEY` (preferred) or `OPENAI_API_KEY` in `.env`.

```bash
python3 03-website-scrape-and-lead-info/build_lead_info.py \
  --input data/03-scraped.csv \
  --output data/03-lead-info.csv
```

Pilot 10 companies first:

```bash
python3 03-website-scrape-and-lead-info/build_lead_info.py \
  --input data/03-scraped.csv \
  --output data/03-lead-info-pilot.csv \
  --limit 10
```

Default model: OpenRouter `deepseek/deepseek-chat`. Override with `OPENROUTER_MODEL` or pass `--provider openai`.

The prompt is [`prompts/lead-info-prompt.md`](prompts/lead-info-prompt.md). Do not rewrite it from scratch. The model may only use the AI Ark fields and `websiteContent`. If a fact is not in the input, the profile says `Not stated`.

## Next step

```bash
python3 04-icp-scoring/score_companies.py \
  --input data/03-lead-info.csv \
  --output data/04-icp-kept.csv
```
