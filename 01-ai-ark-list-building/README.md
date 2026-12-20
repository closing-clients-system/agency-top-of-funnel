# 01. Build the AI Ark list

Goal: export a people CSV of decision-makers at B2B companies that could buy a client acquisition system.

Do this in the AI Ark UI. Do not people-export via API unless the owner asks.

## Fastest path

1. Open the default URL in [`ai-ark-presets.md`](ai-ark-presets.md).
2. Scan the first page. Titles should be owners, founders, CEOs, presidents, or sales leaders.
3. Export the people CSV (include emails).
4. Save it as `data/01-ai-ark-export.csv`.

## How to build a clickable people-search URL

1. Start from this skeleton and keep the parameter order:

```text
https://app.ai-ark.com/search/people?exclude_technologies=Outlook%5Emicrosoft+outlook%5Eoutlook+web+app&modality=UNSAVED&company_hq_include_location_region=LOCATION&contact_include_location_region=LOCATION&company_type_exclude=GOVERNMENT_AGENCY%5ENON_PROFIT%5EEDUCATIONAL&companies_include_keywords=KEYWORDS&current_job_include_job_title=TITLES&exact_match=current_job_include_job_title%3AWORD&employee_size_custom=MIN%3EMAX
```

2. Replace `LOCATION` with `United+States` or `United+States%5ECanada`.
3. Join titles and keywords with `^`, then encode `^` as `%5E` and spaces as `+`.
4. Headcount uses `employee_size_custom=MIN%3EMAX`. Default for this ICP is `11%3E500`.
5. Never auto-exclude industries. Only add an industry exclude if the owner asked.

Full presets, the default URL, and a place to save your own URLs: [`ai-ark-presets.md`](ai-ark-presets.md).

## How to build the JSON search payload

Use this when an agent or tool talks to AI Ark's people search API (`POST https://api.ai-ark.com/api/developer-portal/v1/people`). Students exporting from the UI can skip this.

The ready payload is in [`icp-filters.json`](icp-filters.json) under `json_search_payload`.

Rules:

- `page` is zero-based. `size` max is 100.
- Text filters take `mode`: `SMART` (related concepts), `WORD` (phrase must appear), `STRICT` (exact characters). Titles in this system use `WORD`.
- `any` = OR. `all` = AND.
- A search cannot be exclude-only.
- People search does **not** return emails. Email finding is a separate AI Ark step. For this repo, export from the UI so the CSV already has emails.

## How to enter filters manually in AI Ark

1. Open [AI Ark](https://app.ai-ark.com) and choose **People Search**.
2. **Location**: company HQ and contact location = United States, plus Canada unless the owner said US only.
3. **Company type**: exclude Government Agency, Non Profit, Educational.
4. **Employee size**: custom 11 to 500.
5. **Current job title**: paste the title list from the presets. Turn on exact/WORD match if the UI offers it.
6. **Company keywords**: paste the keyword list. Include, OR logic.
7. **Technologies**: exclude Outlook, microsoft outlook, outlook web app.
8. Leave industry include/exclude empty unless the owner named a vertical.
9. If you are starting from pre-vetted domains, paste those domains into company include / bulk domain, and keep the title filters.

## How to export the CSV

1. Confirm the result count looks sane (hundreds to a few thousand, not tens of thousands of random titles).
2. Export people **with emails**.
3. Keep these columns if AI Ark offers them:
   - Person: First Name, Last Name, Title, Email Business, LinkedIn, Location, LinkedIn Premium
   - Company: Company Name, Company Domain, Company Website, Company Size, Company Description, Company Product and Services, Company City, Company State
4. Save the file under `data/`. Do not commit it.

## Skip straight to domains

If you want pre-vetted company domains instead of building keywords from scratch, use the sibling repo [`closing-clients-system/pre-scored-data`](https://github.com/closing-clients-system/pre-scored-data). Paste those domains into AI Ark, apply the title filters, and export.

## Next step

Run the cleaner:

```bash
python3 02-clean-and-mx-filter/clean_and_filter_mx.py \
  --input data/01-ai-ark-export.csv \
  --output data/02-cleaned.csv
```
