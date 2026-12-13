---
name: synthetic-panel
description: Optional. Role-play a small panel of 20 target customers to surface objections and questions to bring to real interviews. Output is tagged "simulated" and never validates an assumption. Use only when the founder asks for simulated feedback.
---

# synthetic-panel

## When to use

- To prepare for real interviews: find objections, confusing words and questions worth asking.
- When the founder explicitly asks for simulated or AI customer feedback.
- Not as a replacement for `customer-interviews` or `smoke-test`.

## Inputs

- `validation/idea.md` and the customer segments it names.

## Steps

1. Tell the founder up front: language models lean agreeable, so a simulated panel overstates interest. It is used here for objections only.
2. Create a run folder (20 personas by default; above 50 needs `--yes`; 75 is the hard limit):
   `python3 <pack>/skills/synthetic-panel/panel.py --segment "backend lead" --segment "solo founder"`
3. For each persona slot in `panel.json`, write a short persona grounded in `validation/idea.md` and any real interview logs. You can do this in one pass; sub-agents are not needed.
4. For each persona, list concrete objections only: why they would not switch, what they would need to see, what they use today. Do not record "would buy" answers.
5. Group the objections by theme in `panel.md` inside the run folder, with counts.
6. Turn the top themes into new interview questions in `validation/interviews/script.md`, and into new `assumed` assumptions if they reveal a risk.

## Output path

- `validation/runs/<time>-panel/panel.json` and `panel.md`, with `evidence: simulated`

## Never

- Never set an assumption to `passed` or `level: "real"` from panel output; at most `level: "simulated"`.
- Never report a simulated "buy rate" or willingness to pay.
- Never run more than one panel per question to shop for a better answer.
- Never use celebrity or famous-investor personas.
