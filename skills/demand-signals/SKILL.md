---
name: demand-signals
description: Collect public evidence that a problem exists and people pay to solve it, with a link for every claim (forums, GitHub issues, reviews, job posts, search trends). Use for quick desk research before or alongside customer interviews.
---

# demand-signals

## When to use

- Early, to see if a problem shows up in public before spending time on interviews.
- To find competitors and the complaints their users write about them.
- To find where the target customers talk, which helps recruiting for interviews.

## Inputs

- `validation/idea.md` and `validation/assumptions.json`.
- Web access through the normal browsing or fetch tool of the agent.

## Steps

1. For each problem or money assumption, list the searches you will run, for example:
   - Complaints: `"<workaround tool>" alternative`, `"<task>" is painful`, community forums, GitHub issues on popular tools in the space.
   - Paying signals: competitor pricing pages, review sites (one-star and three-star reviews are the most useful), job posts that mention the task.
   - Volume: search trend tools or keyword tools the founder already has.
2. Open each page normally and read it. Record only what the page says, with the URL and the date you read it.
3. Write each signal as: claim, quote or number, URL, date, and which assumption it supports or weakens.
4. Count weakening signals as carefully as supporting ones.
5. Public evidence can move an assumption to `level: "public"` and add the URLs to `sources`. It may mark a non-critical assumption `passed` if its threshold was written for public evidence. Critical assumptions still need `customer-interviews` or `smoke-test` for a Go.
6. List the five most promising places to recruit interviewees.

## Output path

- `validation/demand-signals.md`
- Updated `validation/assumptions.json` (levels and sources only)

## Never

- Never scrape, bulk download or bypass logins or paywalls; read pages one at a time like a person.
- Never state a number or quote without its URL.
- Never treat upvotes, stars or search volume as proof that people will pay.
- Never invent competitors or their prices.
