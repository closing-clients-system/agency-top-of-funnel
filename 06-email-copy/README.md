# 06. Email copy

This folder holds the rules and the tested Email 1 variants for selling a B2B client acquisition system.

Read in this order:

1. [`copy-rules.md`](copy-rules.md)
2. [`variants-acquisition-system.md`](variants-acquisition-system.md)

The upload scripts in `07-sequencer-upload/` load the same variants from `sequences.json`. If you edit copy, update both the markdown examples and `sequences.json`.

## What the email is doing

Name who we can connect them with, the buying situation those buyers are in, and the business outcome. The offer is installing a client acquisition system, not a vague advisory conversation.

## Sequence

- Step 1: Email 1, subject `{{firstName}}`, 10 variants
- Step 2: one line, `{{firstName}} - bump`

Nothing sends until a human reviews the draft campaign.
