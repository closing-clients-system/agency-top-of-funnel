# Email 1 variants: B2B client acquisition system

These are the tested Email 1 shapes, rewritten to sell a B2B client acquisition system. Each variant has the template and a filled-in example. Spintax in the examples is resolved to one option. Prospect details are fictional.

Subject on every variant: `{{firstName}}`

The upload scripts load these from `07-sequencer-upload/sequences.json`.

---

## Variant 1. Win + channel

**Template**

```text
{{firstName}},

{{random|If we could help you|If I could help you|If we could help your team}} {{custom_whattheywin}} by {{random|installing an acquisition system that puts you in front of|building you a direct channel to}} {{custom_whotheysellto}} {{custom_trigger}}, would you be open to us walking you through how we'd do it?

{{random|Thanks|Best}},
{{random|Alex|the team}}
```

**Example**

```text
Chris,

If we could help you book more dedicated freight lanes by installing an acquisition system that puts you in front of logistics managers at food manufacturers expanding distribution, would you be open to us walking you through how we'd do it?

Thanks,
Alex
```

---

## Variant 2. Qualified opportunity

**Template**

```text
{{firstName}},

{{random|If we could help you|If my team could help you}} {{custom_whattheywin}} by installing a client acquisition system aimed at {{custom_whotheysellto}} {{custom_trigger}}, would you be open to us walking you through how we'd do it?

P.S. We structure our engagements around qualified opportunities, meaning the ones who {{custom_qualifiedopp}}.

{{random|Thanks|Best}}
```

**Example**

```text
Morgan,

If we could help you land more custom enclosure orders by installing a client acquisition system aimed at project engineers at equipment makers launching a new product line, would you be open to us walking you through how we'd do it?

P.S. We structure our engagements around qualified opportunities, meaning the ones who send over drawings for a quote.

Thanks
```

---

## Variant 3. Buyer plus need

**Template**

```text
{{firstName}},

{{random|If we could|If we were able to}} get your team in front of {{custom_buyerplusneed}}, {{random|would it be worth a conversation?|would it be worth a brief intro?}}

We build the acquisition system that does that work for you, then hand your team the conversations.

{{random|Thanks|Best}}
```

**Example**

```text
Jordan,

If we could get your team in front of property managers that need code-compliant fire alarm and sprinkler services, would it be worth a conversation?

We build the acquisition system that does that work for you, then hand your team the conversations.

Thanks
```

---

## Variant 4. Introductions

**Template**

```text
{{firstName}},

If we could set up introductions to {{custom_buyerplusneed}} for your team, would it be worth a conversation?

{{random|Thanks|Best}}
```

**Example**

```text
Casey,

If we could set up introductions to quarry operators that need custom crushing and screening plants for your team, would it be worth a conversation?

Thanks
```

---

## Variant 5. Direct line

**Template**

```text
{{firstName}},

{{random|Would you like a better way to|Would it help if you could}} {{custom_whattheywin}}?

We can install an acquisition system that gives your team a direct line to {{custom_whotheysellto}} {{custom_trigger}}. {{random|Would you be open to us walking you through how we'd do it?|If this is a priority right now, can we show you how we'd do it?}}

{{random|Thanks|Best}}
```

**Example**

```text
Riley,

Would you like a better way to pick up more packaging accounts?

We can install an acquisition system that gives your team a direct line to operations managers at food and beverage brands launching a new product line. Would you be open to us walking you through how we'd do it?

Thanks
```

---

## Variant 6. How they win today

**Template**

```text
{{firstName}},

Could your team use introductions to {{custom_whotheysellto}} {{custom_trigger}}?

Curious how you are sourcing new business from them right now. We can put your team in front of them directly, instead of you having to rely on {{custom_howtheywin}}.

{{random|Would you be open to us walking you through how we'd do it?|Would you be open to seeing how we'd do it?}}

{{random|Thanks|Best}}
```

**Example**

```text
Casey,

Could your team use introductions to quarry and recycling operators opening a new quarry site?

Curious how you are sourcing new business from them right now. We can put your team in front of them directly, instead of you having to rely on a dealer network and trade shows.

Would you be open to us walking you through how we'd do it?

Thanks
```

---

## Variant 7. Core work

**Template**

```text
{{firstName}},

Would it help to have direct introductions to companies that need {{custom_corework}} and are actively looking right now?

We install the acquisition system that finds those buyers and starts the conversation for your team.

{{random|Would it be worth a conversation?|Would it be worth a brief intro?}}

{{random|Thanks|Best}}
```

**Example**

```text
Jamie,

Would it help to have direct introductions to companies that need tenant improvement construction and are actively looking right now?

We install the acquisition system that finds those buyers and starts the conversation for your team.

Would it be worth a conversation?

Thanks
```

---

## Variant 8. Finding them

**Template**

```text
{{firstName}},

Are {{custom_whotheysellto}} mostly finding you right now, or is your team going out and finding them?

We could get you in front of more of them right when they are {{custom_trigger}}. {{random|Would you be open to us walking you through how we'd do it?|Would you be open to seeing how we'd do it?}}

{{random|Thanks|Best}}
```

**Example**

```text
Casey,

Are quarry and recycling operators mostly finding you right now, or is your team going out and finding them?

We could get you in front of more of them right when they are opening a new quarry site. Would you be open to us walking you through how we'd do it?

Thanks
```

---

## Variant 9. Without headcount

**Template**

```text
{{firstName}},

{{random|If we could|If we were able to}} help you {{custom_whattheywin}} without adding headcount, {{random|would it be worth a conversation?|would it be worth a brief intro?}}

We would do that by installing an acquisition system that reaches {{custom_whotheysellto}} {{custom_trigger}}.

P.S. We structure our engagements around qualified opportunities, meaning the ones who {{custom_qualifiedopp}}.

{{random|Thanks|Best}}
```

**Example**

```text
Jamie,

If we could help you land more tenant improvement projects without adding headcount, would it be worth a conversation?

We would do that by installing an acquisition system that reaches commercial property owners planning a tenant build-out.

P.S. We structure our engagements around qualified opportunities, meaning the ones who ask for a formal quote.

Thanks
```

---

## Variant 10. Open the door

**Template**

```text
{{firstName}},

{{random|If we could|If we were able to}} open the door to {{custom_buyerplusneed}} for you, {{random|would it be worth a brief intro?|would it be worth a conversation?}}

The system we install is built to start those conversations and pass the real ones to your team.

{{random|Thanks|Best}}
```

**Example**

```text
Jamie,

If we could open the door to commercial property owners that need tenant improvement construction for you, would it be worth a brief intro?

The system we install is built to start those conversations and pass the real ones to your team.

Thanks
```

---

## Step 2

```text
{{firstName}} - just bumping this in case it got buried.
```

**Example**

```text
Jamie - just bumping this in case it got buried.
```
