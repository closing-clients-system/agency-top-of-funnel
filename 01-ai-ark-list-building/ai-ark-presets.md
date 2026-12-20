# AI Ark presets for the Acquisition System ICP

Use these presets when you want owners and sales leaders at B2B companies that can buy a client acquisition system.

Machine-readable filters live in [`icp-filters.json`](icp-filters.json).

## Default people-search recipe

- Location: United States + Canada, unless the owner asked for US only
- Company type exclude: government agencies, non-profits, educational
- Headcount: 11 to 500
- Title match: WORD (the phrase must appear, extra words around it are fine)
- Exclude Outlook / Microsoft Outlook / Outlook Web App technologies so more mail lands on Google or Microsoft
- Do **not** auto-exclude industries. Scoring happens later.

### Titles (paste as one comma-separated line)

```text
Owner, Founder, Co-Founder, CEO, President, Managing Partner, Managing Director, Principal, Partner, Chief Revenue Officer, VP of Sales, VP Sales, Head of Sales, Director of Sales, VP of Business Development, Head of Business Development, Director of Business Development
```

### Company keywords

```text
B2B, manufacturer, industrial, commercial, wholesale, distributor, logistics, engineering, fabrication, equipment
```

Tighten keywords when the owner names a vertical. Example for commercial HVAC contractors: `commercial HVAC, mechanical contractor, HVAC service`.

## URL encoding

| Character | Encode as |
|---|---|
| space | `+` |
| `^` (multi-value separator) | `%5E` |
| `::` | `%3A%3A` |
| `>` | `%3E` |

Always build the people-search URL in this parameter order:

```text
https://app.ai-ark.com/search/people?exclude_technologies=Outlook%5Emicrosoft+outlook%5Eoutlook+web+app&modality=UNSAVED&company_hq_include_location_region=...&contact_include_location_region=...&company_type_exclude=GOVERNMENT_AGENCY%5ENON_PROFIT%5EEDUCATIONAL&companies_include_keywords=...&current_job_include_job_title=...&exact_match=current_job_include_job_title%3AWORD&employee_size_custom=MIN%3EMAX
```

### Ready-to-click default URL (US + Canada, 11-500)

```text
https://app.ai-ark.com/search/people?exclude_technologies=Outlook%5Emicrosoft+outlook%5Eoutlook+web+app&modality=UNSAVED&company_hq_include_location_region=United+States%5ECanada&contact_include_location_region=United+States%5ECanada&company_type_exclude=GOVERNMENT_AGENCY%5ENON_PROFIT%5EEDUCATIONAL&companies_include_keywords=B2B%5Emanufacturer%5Eindustrial%5Ecommercial%5Ewholesale%5Edistributor%5Elogistics%5Eengineering%5Efabrication%5Eequipment&current_job_include_job_title=Owner%5EFounder%5ECo-Founder%5ECEO%5EPresident%5EManaging+Partner%5EManaging+Director%5EPrincipal%5EPartner%5EChief+Revenue+Officer%5EVP+of+Sales%5EVP+Sales%5EHead+of+Sales%5EDirector+of+Sales%5EVP+of+Business+Development%5EHead+of+Business+Development%5EDirector+of+Business+Development&exact_match=current_job_include_job_title%3AWORD&employee_size_custom=11%3E500
```

One-line summary: 17 titles, 10 company keywords, headcount 11-500, US+Canada.

## Saved Clickable AI Ark Search URLs (Add Yours Here)

Paste your own saved searches below. Keep one URL per line. Do not put API keys here.

```text
# Example:
# https://app.ai-ark.com/search/people?...

```

## Skip list-building with pre-vetted domains

If you already have company domains, open the sibling repo [`closing-clients-system/pre-scored-data`](https://github.com/closing-clients-system/pre-scored-data), copy the domains, and paste them into AI Ark company include / bulk domain. Then apply the title filters above and export people.
