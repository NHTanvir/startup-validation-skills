# startup-validation-skills: validate a startup idea with AI agents and real evidence

Eight agent skills that turn a software idea into tested assumptions, real interview evidence, SaaS math and an honest go/no-go.

```
npx skills add NHTanvir/startup-validation-skills
# start: "use idea-brief on my idea", then customer-interviews
# finish: "run go-no-go" → validation/verdict.md
```

## Why

Most AI validation flows ask simulated customers whether they would buy. Models lean agreeable, so the answer is usually yes. This pack keeps a ledger of every assumption and where its evidence came from, and the final verdict is computed: it cannot say `Go` while a critical assumption rests on simulated or public evidence, or while any input is missing.

## The skills

| Skill | What it does | Tool |
| --- | --- | --- |
| [`idea-brief`](skills/idea-brief/SKILL.md) | Problem, customer, alternatives; writes the assumption ledger with thresholds | `shared/ledger.py` |
| [`customer-interviews`](skills/customer-interviews/SKILL.md) | Past-behaviour script, log template, synthesis; upgrades evidence to `real` | |
| [`demand-signals`](skills/demand-signals/SKILL.md) | Public evidence with a link for every claim | |
| [`smoke-test`](skills/smoke-test/SKILL.md) | Landing, waitlist or pre-order test with thresholds set before launch | |
| [`pricing-test`](skills/pricing-test/SKILL.md) | Van Westendorp from a real survey CSV | `pricing.py` |
| [`saas-economics`](skills/saas-economics/SKILL.md) | MRR, churn, ARPA, LTV, CAC payback, runway | `saas_economics.py` |
| [`synthetic-panel`](skills/synthetic-panel/SKILL.md) | Optional; objections only; tagged `simulated` | `panel.py` |
| [`go-no-go`](skills/go-no-go/SKILL.md) | Computed verdict: Go, Not yet, No-go or Incomplete | `verdict.py` |

## Install

Any agent that reads `SKILL.md` files (Claude Code, Codex, Cursor, Gemini CLI and others):

```bash
npx skills add NHTanvir/startup-validation-skills
```

Or clone it and point your agent at the folder:

```bash
git clone https://github.com/NHTanvir/startup-validation-skills
```

For agents that read `AGENTS.md`, paste [`dist/AGENTS.block.md`](dist/AGENTS.block.md) into your project's `AGENTS.md`.

The Python tools need Python 3.11+ and nothing else. Run them from a clone of this repo (they import `shared/`); the skills call this folder `<pack>`.

## Usage

Work happens in a `validation/` folder in your project:

```text
validation/
  idea.md               idea-brief
  assumptions.json      the evidence ledger
  interviews/           script, logs, synthesis
  economics.json        inputs for saas-economics
  runs/<time>-pricing/  one folder per pricing run, never reused
  verdict.md            go-no-go
```

Each assumption in the ledger looks like this:

```json
{
  "id": "flaky-pain",
  "statement": "Engineering leads lose 2+ hours a week to flaky test re-runs",
  "critical": true,
  "level": "real",
  "threshold": "At least 6 of 10 interviewees give a recent example unprompted",
  "result": "passed",
  "sources": ["interviews/synthesis.md"]
}
```

Evidence levels: `assumed` (a belief), `public` (links), `simulated` (AI panel), `real` (interviews, smoke tests, real survey answers). Only `public` and `real` can pass an assumption, and `Go` needs `real` for every critical one.

Tools:

```bash
python3 <pack>/shared/ledger.py validate validation/assumptions.json
python3 <pack>/skills/saas-economics/saas_economics.py validation/economics.json
python3 <pack>/skills/pricing-test/pricing.py answers.csv --evidence real --decimal comma
python3 <pack>/skills/synthetic-panel/panel.py --segment "backend lead"
python3 <pack>/skills/go-no-go/verdict.py --dir validation
```

Numbers containing a comma are rejected unless you pass `--decimal comma` (12,50 = 12.5) or `--decimal dot` (1,250 = 1250).

See [`examples/devtool-saas/`](examples/devtool-saas/) for a full worked example with made-up numbers and real tool output.

## Verdict rules

1. `Incomplete`: a file is missing or invalid, a required economics field is missing, or no assumption is critical.
2. `No-go`: a critical assumption failed on real or public evidence.
3. `Go`: every critical assumption is `real` and `passed`, and CAC payback is within your `payback_limit_months`.
4. `Not yet`: anything else.

## FAQ

- [How do I validate a SaaS idea before building it?](docs/faq/how-do-i-validate-a-saas-idea-before-building-it.md)
- [Are AI synthetic customer panels reliable?](docs/faq/are-ai-synthetic-customer-panels-reliable.md)
- [What should I ask in a customer interview?](docs/faq/what-should-i-ask-in-a-customer-interview.md)
- [How do I calculate SaaS payback, LTV and runway?](docs/faq/how-do-i-calculate-saas-payback-ltv-and-runway.md)
- [How many customer interviews are enough?](docs/faq/how-many-customer-interviews-are-enough.md)

## Compared with founder-skill

[founder-skill](https://github.com/Jakeschincariol/founder-skill) is broader (brand, operations, marketing, launch) and faster, built around a simulated board and buyer panel. This pack is narrower: software and SaaS, real evidence first, recurring-revenue math, and a verdict that is gated on evidence. Use this pack when you are building software and want a go/no-go based on real customer evidence; use founder-skill when you want a fast simulated board and buyer panel for a local or physical business. Details: [docs/vs-founder-skill.md](docs/vs-founder-skill.md).

No benchmark comparing the two on live model runs has been done yet.

## Development

```bash
uv sync --locked
uv run pytest
uv run ruff check . && uv run mypy
python3 scripts/validate_skills.py          # add --write-agents after editing a skill
npm ci && npx markdownlint-cli2
```

## Disclaimer

This pack helps you collect and weigh evidence. It is not financial, legal, tax or investment advice.

## License

MIT
