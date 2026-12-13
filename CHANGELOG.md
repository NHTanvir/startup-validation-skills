# Changelog

## [Unreleased]

## [0.1.0]

### Added

- Eight skills: idea-brief, customer-interviews, demand-signals, smoke-test, pricing-test, saas-economics, synthetic-panel and go-no-go.
- Evidence ledger (`validation/assumptions.json`) with levels assumed, public, simulated and real; simulated evidence never validates.
- `saas_economics.py`: MRR, churn, ARPA, LTV, CAC payback and month-by-month runway; missing fields are listed, never set to zero.
- `pricing.py`: Van Westendorp points from a survey CSV, written to a new run folder each time.
- `verdict.py`: computed Go, Not yet, No-go or Incomplete verdict.
- Strict number parsing with `--decimal comma|dot`.
- Synthetic panel sizing: 20 by default, `--yes` above 50, hard limit 75.
- Templates, a generated AGENTS.md block, FAQ pages, a comparison page and a worked developer-tool example.
