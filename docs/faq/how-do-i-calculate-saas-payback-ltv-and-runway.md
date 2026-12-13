# How do I calculate SaaS payback, LTV and runway?

The formulas used by `skills/saas-economics/saas_economics.py`:

- Monthly gross profit per customer = price per month x gross margin.
- LTV = monthly gross profit per customer / monthly churn.
- CAC payback (months) = CAC / monthly gross profit per customer.
- Customers this month = customers last month x (1 - churn) + new customers.
- MRR = customers x price per month.
- Cash this month = cash last month + MRR x gross margin - fixed costs - new customers x CAC.
- Runway ends in the first month cash goes below zero.

Worked example (from the tests): price 50, margin 0.8, churn 0.04, CAC 200 gives monthly gross profit 40, LTV 1000 and payback 5 months.

Run it:

```bash
python3 skills/saas-economics/saas_economics.py validation/economics.json
```

All eight fields in `templates/economics.json` are required. A missing field is an error that lists every missing field; nothing defaults to zero. This is planning math, not financial advice.
