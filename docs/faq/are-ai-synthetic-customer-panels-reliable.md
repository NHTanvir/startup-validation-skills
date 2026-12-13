# Are AI synthetic customer panels reliable?

Not as evidence of demand. Language models tend to be agreeable, so a simulated panel overstates interest and willingness to pay. Even the most popular simulated-panel skill pack says in its own notes that the buy rate should be read as an upper bound.

A synthetic panel is still useful for one thing: finding objections and questions to bring to real interviews.

In this pack:

- `synthetic-panel` is optional, defaults to 20 personas, needs `--yes` above 50 and stops at 75.
- Its output is tagged `simulated`.
- The ledger and verdict never count `simulated` evidence as validation, and the verdict can never be `Go` while a critical assumption rests on it.
