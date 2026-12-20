# 07. Upload a draft campaign

Last step. Create a **draft** campaign, load the variants, upload the enriched CSV. A human attaches inboxes, checks the schedule, and launches.

## Hard stops

- Never activate a campaign.
- Never attach, remove, or modify inboxes.
- Never print API keys.
- Never upload until the owner has approved the copy and the list.

## CSV column mapping

| CSV column | Smartlead | Instantly | PlusVibe |
|---|---|---|---|
| `email` | `email` | `email` | `email` |
| `firstName` | `first_name` | `first_name` | `first_name` |
| `lastName` | `last_name` | `last_name` | `last_name` |
| `companyName` | `company_name` | `company_name` | `company_name` |
| `custom_whattheywin` | `custom_fields.custom_whattheywin` | `custom_variables.custom_whattheywin` | `custom_variables.custom_whattheywin` |
| `custom_whotheysellto` | same pattern | same pattern | same pattern |
| `custom_trigger` | same pattern | same pattern | same pattern |
| `custom_corework` | same pattern | same pattern | same pattern |
| `custom_howtheywin` | same pattern | same pattern | same pattern |
| `custom_qualifiedopp` | same pattern | same pattern | same pattern |
| `custom_buyerplusneed` | same pattern | same pattern | same pattern |

Copy uses `{{custom_whattheywin}}` and the other six tags. Smartlead first-name tags are converted to `{{first_name}}` at upload.

Every lead must have a value for every variable the copy uses. Empty cells pause or blank the email.

## Dry run first

```bash
python3 07-sequencer-upload/upload_smartlead.py \
  --csv data/05-variables.csv \
  --name "CCS acquisition system draft" \
  --dry-run
```

Swap in `upload_instantly.py` or `upload_plusvibe.py` for the other platforms.

## Upload

Smartlead:

```bash
python3 07-sequencer-upload/upload_smartlead.py \
  --csv data/05-variables.csv \
  --name "CCS acquisition system draft"
```

Instantly:

```bash
python3 07-sequencer-upload/upload_instantly.py \
  --csv data/05-variables.csv \
  --name "CCS acquisition system draft"
```

PlusVibe (also needs `PLUSVIBE_WORKSPACE_ID`):

```bash
python3 07-sequencer-upload/upload_plusvibe.py \
  --csv data/05-variables.csv \
  --name "CCS acquisition system draft"
```

## Launch checklist (human only)

1. Open the draft campaign in the sequencer UI.
2. Read every variant with 10 real rendered leads.
3. Confirm Step 2 is the one-line bump.
4. Attach warmed inboxes yourself.
5. Set schedule, daily limits, and stop-on-reply yourself.
6. Confirm the campaign is still draft.
7. Launch only after the owner says yes.
