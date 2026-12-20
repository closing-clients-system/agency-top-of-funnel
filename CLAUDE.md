# Claude / Cursor / Grok Bot instructions

Follow [`AGENTS.md`](AGENTS.md) exactly. That file is the executable pipeline.

## How to start

When the student says "run the pipeline" or pastes the README prompt:

1. Read `AGENTS.md`.
2. Read the README in the current step folder before running that step.
3. Run the commands. Do not rewrite the prompts.
4. Stop after ICP scoring and show counts.
5. Stop after draft upload and show the campaign id.

## Guardrails Claude must not "helpfully" break

- Do not activate a campaign to "save the student a click".
- Do not attach inboxes because the API allows it.
- Do not skip scraping and write variables from AI Ark descriptions.
- Do not dedupe against old campaign files.
- Do not put secrets in commits, logs, or screenshots.

## If a command fails

Report the exact command, the error, and the file involved. Fix missing packages with `pip install -r requirements.txt`. If a key is missing, ask the student to put it in `.env`. Do not invent a workaround that sends mail.
