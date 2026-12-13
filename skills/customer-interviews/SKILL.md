---
name: customer-interviews
description: Plan, run and synthesise real customer interviews about past behaviour (Mom Test style) and upgrade assumptions to evidence level "real". Use when someone asks what to ask customers, needs an interview script, or has interview notes to analyse.
---

# customer-interviews

## When to use

- After `idea-brief`, to test problem and customer assumptions with real people.
- When the founder has interview notes or transcripts to synthesise.
- When the founder asks "how many interviews are enough?" (answer: keep going until the last three add nothing new, usually 8 to 15 per segment; set the number before starting).

## Inputs

- `validation/assumptions.json` (run `idea-brief` first if it is missing).
- Interview notes, one file per person, using `templates/interview-log.md`.

## Steps

1. Pick the untested assumptions this round will test. Re-read their thresholds; do not change them.
2. Write `validation/interviews/script.md`. Every question must ask about the past or present, never the future:
   - "Tell me about the last time this happened." "What did you do next?"
   - "What have you tried to fix it? What did that cost?" "What did you stop using, and why?"
   - "Who else was involved? Who pays for tools like this?"
   - "Can you show me how you do it today?"
3. Remove any question that pitches, describes the idea, or asks "would you use / buy". Compliments and hypotheticals are not evidence.
4. Add a short recruiting note: where to find people (communities, existing contacts, users of a competitor), and to exclude friends, family and investors.
5. After the interviews, read every log. For each assumption, count interviewees who showed the behaviour with a concrete past example, quote them, and note who did not.
6. Compare the count to the threshold written in advance. Set `result` to `passed` or `failed`; if fewer people than planned were interviewed, leave it `untested` and say so.
7. Only now set `level: "real"` and add sources like `"interview:2026-03-04-alex"` pointing to the log files.
8. Write `validation/interviews/synthesis.md`: per assumption the count, threshold, result and two quotes; then surprises and new assumptions (added as `assumed`, `untested`).
9. Run `python3 <pack>/shared/ledger.py summary validation/assumptions.json` and show the founder the table.

## Output path

- `validation/interviews/script.md`
- `validation/interviews/<date>-<name>.md` (one log per interview)
- `validation/interviews/synthesis.md`
- Updated `validation/assumptions.json`

## Never

- Never invent, summarise from memory or "simulate" an interview; only logs of real conversations count.
- Never mark an assumption `real` from a survey of "would you" questions or from praise.
- Never move a threshold to make a result pass.
- Never record personal data beyond a first name or alias in the logs.
