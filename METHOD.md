# Inside the review desk

A review is a dated request with one or more questions and a manifest of observations. A character n-gram classifier trained on [18 short examples](data/routing_examples.json) maps each question to one of three controls. All desks use the same frozen classifier; an unrecognized question with confidence below 0.50 goes to a reviewer. The classifier identifies the subject. It does not decide whether the design passes.

## The three desks

| Desk | Where a check comes from |
| --- | --- |
| Retrieval | Rank all *received* documents for the predicted control by TF-IDF cosine similarity to the question. Read the top hit. Ties go to the first document in file order. |
| Versioned beliefs | From the sources both received and in effect, follow explicit replacement links, then take the highest remaining authority rank. Read all tied sources. If their checks disagree, ask the named owners for a ruling. |
| Beliefs + saved checks | Same resolution. After two distinct reviews successfully execute the same procedure, save its field, comparison, limit and exact source IDs. Reuse it only while those IDs still govern. Each reuse cites the two earlier review records and inspects the new observation. |

The policies are structured fixtures. Each includes an issuer, rank, dates, replacement links, prose and a machine-readable check. The agent does not extract these fields from arbitrary policy PDFs. It can build bounded comparison tools from its review traces; it never executes generated source code.

### Two clocks, one history

A source becomes usable on the later of its arrival and effective dates. An authority cannot supersede a higher-ranked source. A newer operations note can be on file and still lose to an older council ruling. An unresolved conflict stays open until an authoritative replacement arrives.

The desk indexes the *latest* review of each design by control. Advancing the clock compares the old and new controlling source sets. Only designs that depend on a changed set enter the queue; old procedures for that control are dropped. Each new decision stores the previous decision’s sequence number. The old record retains the source, rule and observation used at the time. For a replay, input one event at each date you want observed; a jump goes straight to the destination date.

### What counts as work

Every desk can read a policy and inspect a manifest field. Each operation costs one logical call. The primary cap is five per review. Scope classification, metadata lookup, indexing and local arithmetic are free in this accounting. A saved check avoids rereading a source; it cannot avoid inspecting the manifest. Two agreeing sources require two reads unless already bound to a valid recipe. These are tool counts, not dollars, tokens or wall-clock latency.

A failed control is enough to request revision. With no known failure, an unresolved conflict or missing measurement requests clarification; otherwise an unfinished check yields a deferral. Approval requires every check to pass. That is why verdict accuracy and completion of all checks are reported separately.

## Evaluation design

[The workload](reconsider/fixtures.py) creates 24 single-control service reviews, then 36 warehouse export reviews with a previously unseen three-control combination. The warehouse cases reuse the same control vocabulary, with shuffled question order, observations around the thresholds and occasional missing fields (seed 703). This tests composition under a fixed budget, not generalization to a new policy domain.

Eight policy documents cover four governing changes on days 8, 10, 12 and 14. All desks receive the same **change notification and reopen queue**, including retrieval. This gives the baseline a fair chance to recover; the comparison isolates what each desk does *after* notification. Each desk starts fresh for every budget. None receives evaluator feedback. An independent answer key encodes each day’s active limits, authorities and expected verdict.

- **Stale action:** a reopened review passes or fails at least one check using a source set different from the governing set. Clarifications and deferrals are not actions for this metric.
- **Recovery:** count review slots after a change until all affected designs have the correct verdict, current citations and no unfinished controls. A queue that still has errors after its last slot is reported as unresolved.
- **Transfer verdict:** exact agreement with the answer key on a warehouse review. A correct verdict may be possible before every control has been inspected.
- **Evidence complete:** every control has the full current source set and was resolved or explicitly routed for clarification. Running out of calls does not qualify.

The fixtures have one catalog, one vocabulary and four policy changes. Counts describe this replay; they are not population estimates. The unseen combination is deliberately close to the original work. A production rollout would need independently authored cases and real document ingestion.
