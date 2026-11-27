# Agents That Change Their Minds

Checkout keeps its logs for 60 days. On Monday, that gets approved: the company limit is 90. A week later the limit drops to 30. Nobody changed the checkout service. Its approval still needs another look.

This is a small architecture review agent for exactly that problem. Give it the policy history and a design to review. It keeps the receipt for each decision: which source it used, what it checked, and what the limit was that day. When a rule changes, it reopens the affected reviews. The old approval stays on the record.

## Try the checkout case

From the repo root, using Python 3.12:

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m reconsider.run demo
```

```text
Day 01 | checkout-logs | APPROVE | 60 days observed; maximum 90 | RET-01
Day 08 | checkout-logs | REVISE | 60 days observed; maximum 30 | RET-02
```

The amendment lands on day 6. It takes effect on day 8. Those are two different dates, and the agent waits for the second one. Want the actual decision records? Run `python -m reconsider.run replay data/demo.jsonl`. The second decision points straight back to the first.

## What changed the outcome

I tried three ways to run the same desk: search the policy text, track which rules still apply, or track the rules **and** save checks the desk has already run twice. A saved check remembers how to inspect a design. It still has to read the new design’s numbers.

In the fictional review set, search acted on outdated or incomplete authority in **18 of 32 reopened reviews**. The versioned desk did that in **0 of 32**. Saving checks helped somewhere else: on a new warehouse review that needed three controls checked at once. At five evidence calls per review, saved checks got **36/36** verdicts right versus **26/36** without them. Give both six calls and they tie.

[Results and figure](results/RESULTS.md) · [How the comparison works](METHOD.md) · [Policy sources](data/policies.json) · [Decision trail](results/skills.jsonl)

## Run your own review

Edit [the three-line example](data/demo.jsonl). Put a review question in `questions` and the observed number in `facts`. The desk understands log retention in days, restoration time in hours, and key rotation in days. Omit a measurement to see what it asks for. Add a later day to trigger any reviews due for another look.

```sh
python -m reconsider.run replay data/demo.jsonl --mode beliefs --budget 5
python -m reconsider.run evaluate
python -m reconsider.figure
python -m unittest discover -s tests -v
```

Use `--policies path/to/policies.json` on `replay` to try your own amendments. Everything runs locally. The model is a small trained text classifier; the policy limits, dates and evidence checks are explicit.
