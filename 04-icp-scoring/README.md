# 04. Score companies against the Acquisition System ICP

Score every company from `leadInfo`. Keep GOOD and BORDERLINE. Move CUT to the excluded file. Back up first. Never hard-delete.

## ICP

Keep a company when these hold:

- **B2B**
- **Relatively high ACV** (about $20K-$30K or more)
- **Short-ish sales cycle** (can close without a long formal procurement process)

Hard excludes:

- Government buyers
- Long procurement / RFP-driven sellers (for example defense or aerospace)
- Marketing / ad agencies
- Staffing / recruiting firms
- IT consulting / MSPs
- Lenders / financial brokers

When unsure, label **BORDERLINE** and keep the lead.

## Usage

```bash
python3 04-icp-scoring/score_companies.py \
  --input data/03-lead-info.csv \
  --output data/04-icp-kept.csv \
  --excluded data/04-icp-cut.csv
```

Pilot:

```bash
python3 04-icp-scoring/score_companies.py \
  --input data/03-lead-info.csv \
  --output data/04-icp-pilot.csv \
  --limit 20
```

Prompt: [`prompts/icp-scoring-prompt.md`](prompts/icp-scoring-prompt.md).

## Output columns

- `icp_score`: `GOOD`, `BORDERLINE`, or `CUT`
- `icp_reason`: one line citing the deciding fact
- `icp_exclusion`: `none` or the cut code

The keep file is ready for variable generation.

## Next step

```bash
python3 05-custom-variables/generate_variables.py \
  --input data/04-icp-kept.csv \
  --output data/05-variables.csv
```
