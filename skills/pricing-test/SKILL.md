---
name: pricing-test
description: Run a Van Westendorp price survey with real respondents and compute the acceptable price range with pricing.py. Use when the founder asks what to charge, wants to test a price, or has survey answers to analyse.
---

# pricing-test

## When to use

- After interviews, when you know who the customer is and what they pay for today.
- When a money assumption ("teams will pay at least 49 a month") is untested.

## Inputs

- A CSV of real answers with columns `too_cheap`, `cheap`, `expensive`, `too_expensive` (one row per respondent).
- The decimal style of the numbers if any contain a comma.

## Steps

1. Write the four questions, all about one clearly described product and billing period:
   - At what monthly price would it be so cheap you would doubt its quality? (`too_cheap`)
   - At what price would it be a bargain? (`cheap`)
   - At what price would it start to feel expensive, but you would still consider it? (`expensive`)
   - At what price would it be too expensive to consider? (`too_expensive`)
2. Send it only to people who match the customer in `validation/idea.md`. Aim for 30+ respondents per segment.
3. Run the tool. Every run writes a new folder, so a re-test never reuses old answers:
   `python3 <pack>/skills/pricing-test/pricing.py answers.csv --evidence real`
   Add `--decimal comma` for answers like `12,50`, or `--decimal dot` for `1,250`. Use `--delimiter ";"` for semicolon CSVs. Without a flag, any comma is an error, not a guess.
4. Read `validation/runs/<time>-pricing/pricing.md`. The acceptable range runs from marginal cheapness to marginal expensiveness; the optimal and indifference points sit inside it.
5. Compare with the threshold in the ledger. If real respondents put the planned price inside the range and the sample is big enough, set the money assumption to `real` and `passed`; add the run folder as a source.
6. Put the chosen price into `validation/economics.json` as `price_monthly`.

## Output path

- `validation/runs/<time>-pricing/` with `survey.csv`, `pricing.json`, `pricing.md`
- Updated `validation/assumptions.json` and `validation/economics.json`

## Never

- Never generate survey answers. If answers come from a synthetic panel, pass `--evidence simulated`; they never validate a price.
- Never mix segments or billing periods in one CSV.
- Never edit a past run folder; run again instead.
- Never present the range as what people will actually pay; it shows perceptions, and pre-orders are stronger evidence.
