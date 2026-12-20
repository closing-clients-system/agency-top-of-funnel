# Copy rules

Write like a spoken coworker note. If you would not say the line out loud to a business owner, cut it.

## The baby boomer / Gen X owner test

Read the rendered email as if you are talking to a 50-year-old owner of a B2B company. They should know, in one pass:

1. Who you can put them in front of
2. What those buyers are doing right then
3. What the owner gets (more of the work they already sell)
4. That you would walk them through how the acquisition system works

If a stranger would ask "what does that mean?", rewrite it.

## Always

- Subject is `{{firstName}}`.
- Open with `{{firstName}},` then a blank line.
- Spoken sentences. Periods, commas, and. No em dashes.
- Use you / your team. Do not use `{{companyName}}` in the body.
- Light spintax only, on openers, a few verbs, and the CTA.
- Exactly 2 steps. Step 2 is one line: `{{firstName}} - bump`.
- Keep the proven mechanic: name the buyer, the buying trigger, and the outcome.
- Frame the offer as building or installing a client acquisition system.

## Never combine redundant variables

Do not put `custom_whotheysellto` and a second buyer phrase in the same sentence. Pick one buyer variable per line.

Wrong: `reach plant managers at food plants, meaning operations leaders that need cold storage`

Right: `reach plant managers at food plants launching a new product line`

Do not stack `custom_buyerplusneed` on top of `custom_whotheysellto` + `custom_trigger`. Those say the same thing twice.

## Banned phrases

- `quick call`
- `companies in your space`
- `track` / `tracking` / `we've been keeping track`
- Low-status vendor phrasing: `just following up`, `sorry to bother`, `I know you're busy`, `hope this finds you well`, `circling back`
- Hype: `unlock`, `synergy`, `cutting-edge`, `world-class`
- Fake proof and invented numbers

## Spintax by platform

Canonical copy in this repo uses PlusVibe style: `{{random|a|b}}`.

| Platform | Spintax | First name |
|---|---|---|
| PlusVibe | `{{random|a|b}}` | `{{firstName}}` |
| Smartlead | `{a\|b}` | `{{first_name}}` |
| Instantly | `{{a\|b}}` | `{{firstName}}` |

The upload scripts convert spintax and first-name tags for you.

## Step 2

```text
{{firstName}} - just bumping this in case it got buried.
```

No product recap. No second pitch.
