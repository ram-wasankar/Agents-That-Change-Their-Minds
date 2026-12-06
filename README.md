# Agents That Change Their Minds

A checkout service keeps logs for 60 days. The review approves it when the limit is 90 days. When a 30-day limit takes effect, the same service needs a new decision. This project reopens the affected review and links the new verdict to the original approval and the policy that changed it.

## Try the checkout example

From the repository root, using Python 3.12:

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

The amendment arrives on day 6 and takes effect on day 8. To see the evidence and the link between the two decisions, run `python -m reconsider.run replay data/demo.jsonl`.

## Compare the approaches

The evaluation compares policy-text retrieval, date-aware policy selection, and date-aware selection with saved checks. A saved check reuses the procedure and source references while reading the measurements for the current design.

On the fictional workload, retrieval acted on stale or incomplete policy in 18 of 32 reopened reviews. Both date-aware approaches avoided those errors. On a separate set of 36 warehouse reviews, saved checks delivered 36 correct verdicts with five evidence calls allowed per review. The version without saved checks reached 26. Both reached 36 when allowed six calls.

See the [results](results/RESULTS.md), [evaluation method](METHOD.md), and [decision records](results/skills.jsonl).

## Try a different design

Edit [the example input](data/demo.jsonl). The review supports log retention, restore time, and key rotation. A small text classifier identifies which control each question refers to. The policy files provide the rules and dates. To use your own policy history, pass `--policies path/to/policies.json` to the replay command.

```sh
python -m reconsider.run replay data/demo.jsonl --mode beliefs --budget 5
python -m reconsider.run evaluate
python -m reconsider.figure
python -m unittest discover -s tests -v
```
