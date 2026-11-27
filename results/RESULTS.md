# What the desk got right

The change that mattered for stale decisions was tracking which source governed. The change that mattered for the new workload was remembering how to run a check.

| Five calls per review | Retrieval | Versioned beliefs | Beliefs + saved checks |
| --- | ---: | ---: | ---: |
| Reopened reviews with a stale action | 18 / 32 | 0 / 32 | 0 / 32 |
| Policy changes fully recovered | 0 / 4 | 4 / 4 | 4 / 4 |
| Correct warehouse verdicts | 20 / 36 | 26 / 36 | 36 / 36 |
| Warehouse reviews with complete evidence | 0 / 36 | 0 / 36 | 36 / 36 |
| Evidence calls across warehouse reviews | 180 | 180 | 108 |

## A decision worth reading

On day 1, the checkout service declares a 60-day log retention period. The desk reads the Records Council’s 90-day limit and approves it. On day 6 it has the amendment in hand, but the new limit is not yet in force. On day 8 it reopens checkout, checks the same 60-day observation against the new 30-day limit, and asks for a revision. The other sixteen designs in the restore and key-rotation queues stay put.

Day 12 is a different problem. Two equal-ranking issuers give incompatible key limits. A complete answer that day is a clarification naming both sources. Picking either one and making a confident call is an error. On day 14 the joint decision replaces both limits with 60 days, and the desk can decide again.

## How long did recovery take?

There were eight affected designs per change. Both versioned desks cleared each queue in eight review slots. Retrieval left **4, 4, 8 and 4** designs unresolved on days 8, 10, 12 and 14 respectively. It used every slot; it still had the wrong authority in some records. Saved checks did not shorten these queues.

## Where a saved check paid off

![Correct verdicts at five and six calls, split by whether the evidence was complete. At six calls retrieval got 31 verdicts right, but only four had complete evidence. Both versioned desks had 36 correct, fully evidenced verdicts.](transfer.svg)

*Figure 1. Each panel uses the same 36 warehouse reviews. Bar length counts correct verdicts; the dark portion counts those supported by complete, current evidence.*

A fresh three-control review normally takes six calls: read three sources and inspect three fields. At a cap of five, the desk can sometimes reach the right verdict early if a control already failed. That explains the 26 correct versioned verdicts with no fully finished reviews. Saved checks brought the work down to three manifest inspections per case. At a cap of six, both versioned desks completed all 36 reviews and agreed on every verdict. Retrieval also improved, to 31 correct verdicts, but had complete current evidence for only four.

[Budget sweep (CSV)](budget.csv) · [Summary and recovery counts (JSON)](summary.json) · [Retrieval trace](retrieval.jsonl) · [Belief trace](beliefs.jsonl) · [Saved-check trace](skills.jsonl) · [Protocol and limits](../METHOD.md)
