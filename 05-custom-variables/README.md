# 05. Generate the 7 custom variables

Write variables once per company from `websiteContent` + `leadInfo`. Every contact at that company gets the same values.

## The 7 variables

| Column | What it is | Example |
|---|---|---|
| `custom_whattheywin` | Verb phrase for the work they want more of | `land more custom hydraulic system projects` |
| `custom_whotheysellto` | One plural buyer type | `plant engineers at industrial manufacturers` |
| `custom_trigger` | One -ing buying moment after the buyer | `upgrading their production line` |
| `custom_corework` | The work they sell, buyer-free | `custom hydraulic systems` |
| `custom_howtheywin` | How they find work today, after "rely on" | `dealer network and trade shows` |
| `custom_qualifiedopp` | Step right before a deal turns real, after "the ones who" | `send over drawings for a quote` |
| `custom_buyerplusneed` | Buyer + the thing they buy | `plant engineers that need custom hydraulic systems` |

## Usage

```bash
python3 05-custom-variables/generate_variables.py \
  --input data/04-icp-kept.csv \
  --output data/05-variables.csv
```

Pilot 30 random companies, render each value into the live copy in `06-email-copy/variants-acquisition-system.md`, and read every line. Fix stiff or doubled phrases before running the full list.

Prompt: [`prompts/custom-variables-prompt.md`](prompts/custom-variables-prompt.md). Do not invent a new spec.

## Good vs bad

**custom_whattheywin**
- Good: `land more custom enclosure orders`
- Bad: `grow your pipeline` / `win more customers`

**custom_whotheysellto**
- Good: `operations managers at food plants`
- Bad: `decision makers` / `engineers and buyers`

**custom_trigger**
- Good: `launching a new product line`
- Bad: `who are looking for a vendor` / `expanding or hiring or moving`

**custom_corework**
- Good: `commercial roofing`
- Bad: `roofing for property managers` (buyer leaked in)

**custom_howtheywin**
- Good: `industry trade shows`
- Bad: `relying on referrals` / `their website contact form`

**custom_qualifiedopp**
- Good: `ask for a formal quote`
- Bad: `book a demo` / `the plant manager asks for a quote`

**custom_buyerplusneed**
- Good: `warehouse operators that need forklift camera systems`
- Bad: `companies that need solutions` / restating the trigger

## Render QA

A variable is done only when the rendered sentence sounds like something you would say out loud to a business owner.

## Next step

Read `06-email-copy/`, then upload a draft campaign from `07-sequencer-upload/`.
