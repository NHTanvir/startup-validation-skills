# startup-validation-skills vs founder-skill

[founder-skill](https://github.com/Jakeschincariol/founder-skill) is a popular Claude skill pack (MIT, Python) that tests a business idea with a simulated board, competitor scout, a consumer panel of simulated buyers, pricing, unit economics, marketing, launch and a business-plan verdict.

## Where founder-skill is stronger

- Broader: it covers brand, operations, marketing and launch, which this pack does not.
- Faster: a simulated panel gives an answer in one session, before you talk to anyone.
- Better fit for local and physical businesses (its example is a café).

## Where this pack is different

| Topic | founder-skill | startup-validation-skills |
| --- | --- | --- |
| Evidence tracking | No record of which claims are simulated vs real | Every assumption has a level: assumed, public, simulated, real |
| Simulated buyers | Core of the flow, 100 sub-agents | Optional, objections only, 20 by default, never validates |
| Real customers | First appear at launch | Interviews come first, with script, log and synthesis |
| Economics | Per-sale | Subscription: MRR, churn, LTV, CAC payback, runway |
| Missing numbers | An open audit issue reports a "Profitable" verdict when cost fields are missing | Any missing input gives `Incomplete` |
| Decimal parsing | The same issue reports "12,50" read as 1250 | Comma numbers need `--decimal comma` or `--decimal dot` |
| Re-tests | The same issue reports re-tests reusing old panel answers | Each run writes a new folder |
| Agents | Claude | Any agent that reads `SKILL.md` files; stdlib Python tools |

## Which to use

Use this pack when you are building software and want a go/no-go based on real customer evidence and recurring-revenue math. Use founder-skill when you want a fast simulated board and buyer panel for a local or physical business.

The founder-skill details above come from its README and its issue tracker as of 2026-12-13.
