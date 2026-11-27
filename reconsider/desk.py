"""Event-time source resolution, append-only reviews and guarded check recipes."""
import json
import math
from collections import defaultdict
from copy import deepcopy
from dataclasses import dataclass

from .model import ROOT, classify, nearest

MODES = ("retrieval", "beliefs", "skills")


def catalogue():
    return json.loads((ROOT / "data/policies.json").read_text())


def predicate(doc):
    return (doc["field"], doc["op"], doc["limit"])


def active(docs, topic, day):
    visible = [d for d in docs if d["topic"] == topic and max(d["seen"], d["effective"]) <= day]
    retired = {old for d in visible for old in d["replaces"]}
    live = [d for d in visible if d["id"] not in retired]
    rank = max((d["rank"] for d in live), default=None)
    return tuple(sorted(d["id"] for d in live if d["rank"] == rank))


@dataclass(frozen=True)
class Recipe:
    sources: tuple
    field: str
    op: str
    limit: float


class Desk:
    def __init__(self, docs, mode="skills", budget=5):
        if mode not in MODES or budget < 1:
            raise ValueError("unknown mode or invalid evidence budget")
        self.docs = deepcopy(docs)
        self.by_id = {d["id"]: d for d in self.docs}
        if len(self.docs) != len(self.by_id):
            raise ValueError("source IDs must be unique")
        for d in self.docs:
            if d["op"] not in ("le", "ge"):
                raise ValueError("unsupported comparison")
            for old in d["replaces"]:
                prior = self.by_id.get(old)
                if (prior is None or prior["topic"] != d["topic"] or prior["rank"] > d["rank"]
                        or prior["effective"] >= d["effective"]):
                    raise ValueError("invalid supersession: " + old)
        self.mode, self.budget, self.day = mode, budget, 0
        self.history, self.latest, self.requests = [], {}, {}
        self.dependencies = defaultdict(set)
        self.skills, self.observed = {}, defaultdict(dict)

    def advance(self, day):
        """Return current decisions to reopen; never mutate old decisions."""
        if day < self.day:
            raise ValueError("replay must move forward")
        topics = {d["topic"] for d in self.docs}
        changed = {t for t in topics if active(self.docs, t, self.day) != active(self.docs, t, day)}
        self.day = day
        for t in changed:
            self.skills.pop(t, None)
        return sorted({key for t in changed for key in self.dependencies[t]})

    def review(self, request, phase="review"):
        req = deepcopy(request)
        key = req["id"]
        clauses = [(q, classify(q)) for q in req["questions"]]
        if not clauses:
            raise ValueError("at least one review question is required")
        calls, checks, pending = [], [], []
        for q, topic in clauses:
            row = {"question": q, "topic": topic, "sources": [], "state": "clarify"}
            checks.append(row)
            if topic is None:
                row.update(reason="Unknown control; ask the reviewer to name it.")
                continue
            if self.mode == "retrieval":
                pool = tuple((d["id"], d["text"]) for d in self.docs
                             if d["topic"] == topic and d["seen"] <= self.day)
                winner = nearest(q, pool)
                ids = (winner,) if winner else ()
            else:
                ids = active(self.docs, topic, self.day)
            recipe = self.skills.get(topic)
            if not ids:
                row.update(reason="No source available; ask the policy owner.")
                continue
            if recipe and recipe.sources == ids:
                rule = (recipe.field, recipe.op, recipe.limit)
                row.update(sources=list(ids), via="recipe",
                           learned_from=list(self.observed[(topic, recipe)].values())[:2])
            else:
                rules = []
                for ref in ids:
                    if len(calls) == self.budget:
                        break
                    calls.append("read:" + ref)
                    row["sources"].append(ref)
                    rules.append(predicate(self.by_id[ref]))
                if len(rules) != len(ids):
                    row.update(state="defer", reason="Evidence budget exhausted.")
                    continue
                if len(set(rules)) != 1:
                    owners = " / ".join(self.by_id[i]["issued_by"] for i in ids)
                    row.update(reason=f"Conflicting rules. Ask {owners}: which limit governs this review?")
                    continue
                rule = rules[0]
                row["via"] = "source"
            field, op, limit = rule
            if len(calls) == self.budget:
                row.update(state="defer", reason="Evidence budget exhausted.")
                continue
            calls.append("inspect:" + field)
            value = req["facts"].get(field)
            row.update(field=field, value=value, op=op, limit=limit)
            if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
                row.update(reason=f"Supply a nonnegative numeric observation for {field}.")
                continue
            passed = value <= limit if op == "le" else value >= limit
            row.update(state="pass" if passed else "fail")
            if self.mode == "skills" and row["via"] == "source":
                pending.append((topic, Recipe(ids, *rule)))
        states = {row["state"] for row in checks}
        verdict = ("revise" if "fail" in states else "clarify" if "clarify" in states else
                   "defer" if "defer" in states else "approve")
        previous = self.latest.get(key)
        entry = dict(sequence=len(self.history) + 1, request=key, day=self.day, phase=phase,
                     previous=previous, verdict=verdict, checks=checks, calls=calls)
        if previous is not None:
            for row in self.history[previous-1]["checks"]:
                self.dependencies[row["topic"]].discard(key)
        for _, t in clauses:
            self.dependencies[t].add(key)
        for topic, recipe in set(pending):
            self.observed[(topic, recipe)].setdefault(key, entry["sequence"])
            if len(self.observed[(topic, recipe)]) >= 2:
                self.skills[topic] = recipe
        self.latest[key], self.requests[key] = entry["sequence"], req
        self.history.append(entry)
        return deepcopy(entry)
