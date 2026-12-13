---
name: idea-brief
description: Turn a rough software or SaaS idea into a one-page brief and a ledger of testable assumptions. Use first, before interviews, pricing or economics, when someone says "validate my idea", "is this worth building" or "start a validation".
---

# idea-brief

## When to use

- The founder has an idea but no written problem, customer or alternative.
- Before any other skill in this pack; every later skill reads `validation/assumptions.json`.
- When the idea changed enough that old assumptions no longer fit (start a new brief, keep the old one).

## Inputs

- The founder's own description of the idea, in their words.
- Optional: notes, links, competitor names the founder already knows.

## Steps

1. Ask at most five questions, one at a time, and stop when you can fill the brief:
   - Who exactly has the problem? (role, company size, situation, not "everyone")
   - What do they do about it today? (the current workaround is the real competitor)
   - What does the problem cost them? (time, money, risk, in their units)
   - Why now? What changed that makes this solvable or urgent?
   - How would you reach the first ten of them?
2. Write `validation/idea.md` with these headings: Problem, Customer, Current alternatives, Cost of the problem, Why now, Reach, Riskiest unknowns.
3. Turn every belief the idea depends on into one assumption. Good assumptions are specific and falsifiable:
   - Weak: "developers want better logs".
   - Strong: "Backend leads at 10-50 person startups spend 2+ hours a week searching logs during incidents".
4. Cover four kinds: problem (it exists and hurts), customer (we can reach them), solution (our approach removes the pain), money (they will pay enough, often enough).
5. Mark an assumption `critical: true` only if the business fails when it is false. Usually three to six are critical.
6. For each assumption set `level: "assumed"`, `result: "untested"`, `sources: []`, and write the `threshold` now, before any test. Example: "at least 6 of 10 interviewees describe this pain unprompted".
7. Save the ledger to `validation/assumptions.json` using `templates/assumptions.json` as the shape, then check it:
   `python3 <pack>/shared/ledger.py validate validation/assumptions.json`
8. End by naming the next skill: usually `customer-interviews` for problem assumptions and `demand-signals` for quick public evidence.

## Output path

- `validation/idea.md`
- `validation/assumptions.json` (fields: `id`, `statement`, `critical`, `level`, `threshold`, `result`, `sources`)

## Never

- Never mark anything `passed` here; this skill only writes beliefs down.
- Never write a threshold after seeing results.
- Never pad the ledger with vague assumptions to look thorough.
- Never pitch the idea back to the founder or rate it; the evidence decides later.
