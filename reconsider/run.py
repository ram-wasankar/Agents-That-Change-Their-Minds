"""Replay the desk against its independent answer key."""
import argparse
import csv
import json
from pathlib import Path

from .desk import Desk, MODES, catalogue
from .fixtures import answer, workload


def score(entry, request, day):
    verdict, refs = answer(request, day)
    checks = entry["checks"]
    stale = any(c["state"] in ("pass", "fail") and set(c["sources"]) != ref
                for c, ref in zip(checks, refs))
    covered = all(set(c["sources"]) == ref and c["state"] != "defer"
                  for c, ref in zip(checks, refs))
    return {"correct": entry["verdict"] == verdict, "stale": stale, "grounded": covered, "expected": verdict}


def benchmark(mode, budget=5):
    desk = Desk(catalogue(), mode, budget)
    jobs = workload()
    records, recoveries = [], []

    def submit(req, phase):
        entry = desk.review(req, phase)
        entry["score"] = score(entry, req, desk.day)
        records.append(entry)

    for day in range(1, 17):
        queue = desk.advance(day)
        if queue:
            def outdated(key):
                old = desk.history[desk.latest[key]-1]
                s = score(old, desk.requests[key], day)
                return not (s["correct"] and s["grounded"])
            outstanding = {k for k in queue if outdated(k)}
            slots = 0 if not outstanding else None
            initial = len(outstanding)
            for n, key in enumerate(queue, 1):
                submit(desk.requests[key], "reopen")
                if outdated(key):
                    outstanding.add(key)
                else:
                    outstanding.discard(key)
                if not outstanding and slots is None:
                    slots = n
            recoveries.append(dict(day=day, queue=len(queue), initially_outdated=initial,
                                   slots=slots if not outstanding else None, remaining=len(outstanding)))
        for when, phase, req in jobs:
            if day == when:
                submit(req, phase)
    return records, recoveries


def summarize(records, recovery):
    reopened = [r for r in records if r["phase"] == "reopen"]
    transfer = [r for r in records if r["phase"] == "transfer"]
    return dict(reopened=len(reopened), stale=sum(r["score"]["stale"] for r in reopened),
                changes=len(recovery), recovered=sum(r["slots"] is not None for r in recovery),
                transfer=len(transfer), transfer_correct=sum(r["score"]["correct"] for r in transfer),
                transfer_complete=sum(r["score"]["grounded"] for r in transfer),
                transfer_calls=sum(len(r["calls"]) for r in transfer), recovery=recovery)


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2) + "\n")


def evaluate(out):
    out.mkdir(parents=True, exist_ok=True)
    summary, sensitivity = {}, []
    for mode in MODES:
        for budget in (4, 5, 6):
            records, recovery = benchmark(mode, budget)
            stats = summarize(records, recovery)
            sensitivity.append(dict(mode=mode, budget=budget, transfer_correct=stats["transfer_correct"],
                                    transfer_complete=stats["transfer_complete"],
                                    correct_complete=sum(r["score"]["correct"] and r["score"]["grounded"]
                                                         for r in records if r["phase"] == "transfer"),
                                    n=stats["transfer"]))
            if budget == 5:
                summary[mode] = stats
                with (out / f"{mode}.jsonl").open("w") as f:
                    for r in records:
                        print(json.dumps(r, separators=(",", ":")), file=f)
    write_json(out / "summary.json", summary)
    with (out / "budget.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sensitivity[0]))
        w.writeheader()
        w.writerows(sensitivity)
    return summary


def replay(events, mode, budget, docs):
    desk = Desk(docs, mode, budget)
    for n, line in enumerate(events, 1):
        if not line.strip():
            continue
        event = json.loads(line)
        queue = desk.advance(event["day"])
        for key in queue:
            yield desk.review(desk.requests[key], "reopen")
        if "request" in event:
            yield desk.review(event["request"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    ev = sub.add_parser("evaluate")
    ev.add_argument("--out", type=Path, default=Path("results"))
    demo = sub.add_parser("demo")
    demo.add_argument("--mode", choices=MODES, default="skills")
    rep = sub.add_parser("replay")
    rep.add_argument("events", type=Path)
    rep.add_argument("--policies", type=Path)
    rep.add_argument("--mode", choices=MODES, default="skills")
    rep.add_argument("--budget", type=int, default=5)
    args = parser.parse_args()
    if args.action == "evaluate":
        print(json.dumps(evaluate(args.out), indent=2))
    elif args.action == "replay":
        docs = json.loads(args.policies.read_text()) if args.policies else catalogue()
        with args.events.open() as f:
            for r in replay(f, args.mode, args.budget, docs):
                print(json.dumps(r))
    else:
        records, _ = benchmark(args.mode)
        for r in records:
            if r["request"] == "checkout-logs":
                c = r["checks"][0]
                print(f'Day {r["day"]:02} | {r["request"]} | {r["verdict"].upper()} | '
                      f'{c["value"]} days observed; maximum {c["limit"]} | {", ".join(c["sources"])}')


if __name__ == "__main__":
    main()
