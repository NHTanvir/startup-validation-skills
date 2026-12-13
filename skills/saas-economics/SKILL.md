---
name: saas-economics
description: Compute SaaS unit economics (MRR, churn, ARPA, LTV, CAC payback, LTV:CAC) and month-by-month runway from economics.json with saas_economics.py. Use when the founder asks if the numbers work, what LTV or payback is, or how long cash lasts.
---

# saas-economics

## When to use

- When a price is known (ideally from `pricing-test`) and the founder can estimate churn, CAC and costs.
- Before `go-no-go`, which needs `validation/economics.json`.

## Inputs

`validation/economics.json` with all of these fields (copy `templates/economics.json`):

| Field | Meaning |
| --- | --- |
| `price_monthly` | average revenue per account per month |
| `gross_margin` | fraction, 0.8 = 80% (after hosting, support, payment fees) |
| `monthly_churn` | fraction of customers lost per month, 0.03 = 3% |
| `cac` | cost to acquire one customer |
| `new_customers_per_month` | list, one number per month of the plan |
| `fixed_costs_monthly` | salaries, tools, rent per month |
| `starting_cash` | cash in the bank at month 0 |
| `payback_limit_months` | longest CAC payback you accept, set before computing |

## Steps

1. Ask for each number and where it comes from. Write the source next to it in `validation/economics-notes.md` (interview, competitor benchmark, guess).
2. When a number is a guess, say so and prefer the cautious end: higher churn, higher CAC.
3. Set `payback_limit_months` with the founder before running the tool.
4. Run: `python3 <pack>/skills/saas-economics/saas_economics.py validation/economics.json`
   Any missing field is an error that lists all missing fields at once. Text numbers with a comma need `--decimal comma` or `--decimal dot`.
5. Explain the result in plain words: LTV = monthly gross profit per customer / churn; payback = CAC / monthly gross profit per customer; customers each month = last month after churn + new; cash = last month + MRR x margin - fixed costs - new x CAC.
6. Show which input moves the result most (usually churn and CAC) and the month cash goes below zero, if it does.

## Output path

- `validation/economics.md` and `validation/economics.result.json`
- `validation/economics-notes.md` (sources for each number)

## Never

- Never fill a missing field with 0 or a default to get a result.
- Never present the output as a forecast, valuation or financial advice; it is planning math.
- Never use per-sale (one-off) economics for a subscription product.
