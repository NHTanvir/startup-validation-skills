# Worked example: a small developer-tool SaaS

Every number and name in this folder is made up to show how the files fit together. It is not research and not a real company.

The idea: "FlakyCI", a hosted service that detects flaky tests in CI runs and quarantines them automatically.

Files in `validation/`:

- `idea.md`: the brief written by `idea-brief`.
- `assumptions.json`: the ledger after one interview round and one smoke test.
- `interviews/synthesis.md`: the synthesis written by `customer-interviews`.
- `economics.json`: inputs for `saas-economics`.
- `pricing-survey.csv`: answers for `pricing-test`.
- `economics.md`, `economics.result.json`, `verdict.md`, `verdict.json`: real outputs of the tools on these inputs.

Re-create the outputs from the repo root:

```bash
python3 skills/saas-economics/saas_economics.py examples/devtool-saas/validation/economics.json
python3 skills/pricing-test/pricing.py examples/devtool-saas/validation/pricing-survey.csv --evidence real --base /tmp/flakyci
python3 skills/go-no-go/verdict.py --dir examples/devtool-saas/validation
```

The verdict here is "Not yet": one critical assumption (teams will pay 49 a month) has only public evidence so far.
