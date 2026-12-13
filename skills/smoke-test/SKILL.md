---
name: smoke-test
description: Design a landing page, waitlist or pre-order test with pass/fail thresholds set before launch, then record the real results as evidence. Use when the founder wants to test demand or willingness to pay with real visitors before building.
---

# smoke-test

## When to use

- After interviews confirm the problem, to test whether people take a real action (sign up, book a call, pre-pay).
- When a critical money or reach assumption is still `untested`.

## Inputs

- `validation/idea.md`, `validation/assumptions.json`, interview synthesis if any.
- The traffic source the founder can actually use (community post, newsletter, small ad budget, outbound email).

## Steps

1. Pick one assumption and one action. Stronger actions are better evidence: pre-order or deposit > booked call > email sign-up > click.
2. Write the plan to `validation/smoke-test/plan.md` before anything goes live:
   - Hypothesis, traffic source, expected visitors, the action, the metric.
   - Threshold, for example "at least 5% of 300+ visitors from the target community join the waitlist" or "3 pre-orders at the planned price".
   - Stop date and minimum sample. Copy the threshold into the assumption.
3. Draft the page copy from interview language: the problem in the customer's words, who it is for, the planned price if testing money, one call to action. Say plainly if the product is not built yet.
4. After the stop date, record raw counts (visitors, actions, source) in `validation/smoke-test/results.md`. Do not round in your favour.
5. Compare with the threshold. Update the assumption: `level: "real"`, `result: "passed"` or `"failed"`, source `"smoke-test:<date>"`. If the minimum sample was not reached, keep it `untested`.

## Output path

- `validation/smoke-test/plan.md`
- `validation/smoke-test/results.md`
- Updated `validation/assumptions.json`

## Never

- Never take money for something you do not intend to deliver; offer refunds for pre-orders.
- Never hide that the product is not built yet.
- Never change the threshold, sample or stop date after launch.
- Never count traffic from friends or the founder's own team.
