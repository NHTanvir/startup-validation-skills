---
name: go-no-go
description: Compute an honest Go, Not yet, No-go or Incomplete verdict from the assumption ledger and SaaS economics with verdict.py, then explain what to do next. Use when the founder asks "should I build this?", "run go-no-go" or wants a final decision.
---

# go-no-go

## When to use

- After the critical assumptions have been tested and `validation/economics.json` exists.
- Any time the founder wants to see where the validation stands; Incomplete and Not yet are useful answers.

## Inputs

- `validation/assumptions.json`
- `validation/economics.json`

## Steps

1. Run: `python3 <pack>/skills/go-no-go/verdict.py --dir validation`
2. The verdict is computed, not judged. The rules, in order:
   - Incomplete: the ledger or economics file is missing, invalid, has missing fields, or no assumption is critical.
   - No-go: a critical assumption failed on real or public evidence.
   - Go: every critical assumption is `real` and `passed`, and CAC payback is within `payback_limit_months`.
   - Not yet: everything else, for example a critical assumption that is untested or backed only by public or simulated evidence.
3. Read `validation/verdict.md` to the founder as it is. Do not soften or upgrade it.
4. Give the next steps from the reasons list: which assumption to test next and with which skill, or which number blocks payback.
5. For No-go, help the founder see what they learned and which part (customer, problem, price) could be changed for a new brief with `idea-brief`.

## Output path

- `validation/verdict.md` and `validation/verdict.json`

## Never

- Never override the computed verdict with your own opinion.
- Never edit the ledger to change the verdict; re-test instead.
- Never call the verdict financial, legal or investment advice.
