import copy
import json
import unittest

from reconsider.desk import Desk, active, catalogue
from reconsider.model import classify
from reconsider.run import benchmark, replay, summarize

Q = "Check audit log retention for the checkout service."


def ticket(key="logs", value=60):
    return dict(id=key, questions=[Q], facts={"retention_days": value})


class DeskTests(unittest.TestCase):
    def test_effective_and_recorded_time(self):
        docs = catalogue()
        self.assertEqual(active(docs, "retention", 6), ("RET-01",))
        docs[3]["seen"] = 11
        self.assertEqual(active(docs, "retention", 10), ("RET-01",))
        self.assertEqual(active(docs, "retention", 11), ("RET-02",))

    def test_no_lower_authority_override(self):
        d = Desk(catalogue())
        d.advance(8)
        d.review(ticket())
        self.assertEqual(d.advance(9), [])
        self.assertEqual(d.review(ticket())["checks"][0]["sources"], ["RET-02"])
        docs = catalogue()
        docs[4]["replaces"] = ["RET-02"]
        with self.assertRaises(ValueError):
            Desk(docs)

    def test_targeted_reopen_and_immutable_approval(self):
        d = Desk(catalogue())
        d.advance(1)
        original = d.review(ticket())
        d.review(dict(id="backup", questions=["Check backup restore time"], facts={"restore_hours":2}))
        self.assertEqual(d.advance(6), [])
        self.assertEqual(d.advance(8), ["logs"])
        revision = d.review(d.requests["logs"])
        self.assertEqual((original["verdict"], revision["verdict"]), ("approve","revise"))
        self.assertEqual(revision["previous"], original["sequence"])
        self.assertEqual(original, d.history[0])

    def test_training_requires_distinct_tasks_and_rechecks_facts(self):
        d = Desk(catalogue())
        d.advance(1)
        d.review(ticket("a"))
        d.review(ticket("a"))
        self.assertFalse(d.skills)
        d.review(ticket("b"))
        new = d.review(ticket("c", 120))
        self.assertEqual((new["verdict"], new["calls"]), ("revise", ["inspect:retention_days"]))
        d.advance(8)
        self.assertFalse(d.skills)
        self.assertEqual(d.review(ticket("a"))["calls"][0], "read:RET-02")

    def test_conflict_before_and_after_resolution(self):
        req = dict(id="vault", questions=["Check credential rollover interval"], facts={"rotation_days":45})
        d = Desk(catalogue())
        d.advance(12)
        r = d.review(req)
        self.assertEqual((r["verdict"],r["calls"]), ("clarify",["read:KEY-01","read:KEY-02"]))
        self.assertEqual(d.advance(14), ["vault"])
        self.assertEqual(d.review(req)["verdict"], "approve")

    def test_agreeing_independent_sources(self):
        docs = catalogue()
        docs[6]["limit"] = 90
        d = Desk(docs)
        d.advance(12)
        r = d.review(dict(id="vault", questions=["Review signing key rotation."], facts={"rotation_days":90}))
        self.assertEqual((r["verdict"],len(r["checks"][0]["sources"])), ("approve",2))

    def test_boundary_missing_invalid_and_budget(self):
        d = Desk(catalogue(), mode="beliefs")
        d.advance(8)
        for n in (None, True, -1, "30", float("nan")):
            self.assertEqual(d.review(ticket(value=n))["verdict"], "clarify")
        self.assertEqual(d.review(ticket(value=30))["verdict"], "approve")
        poor = Desk(catalogue(), budget=1)
        poor.advance(1)
        self.assertEqual(poor.review(ticket())["verdict"], "defer")
        self.assertIsNone(classify("zyxwv"))

    def test_latest_scope_replaces_index_and_input_isolated(self):
        d = Desk(catalogue())
        d.advance(1)
        req = ticket()
        d.review(req)
        req["facts"]["retention_days"] = 3
        self.assertEqual(d.requests["logs"]["facts"]["retention_days"], 60)
        d.review(dict(id="logs", questions=["Check backup restore time"], facts={"restore_hours":2}))
        self.assertEqual(d.advance(8), [])
        with self.assertRaises(ValueError):
            d.advance(1)

    def test_replay_external_events(self):
        events = [json.dumps({"day":1,"request":ticket()}), '{"day":8}']
        events_copy = copy.deepcopy(events)
        out = list(replay(events, "skills", 5, catalogue()))
        self.assertEqual(events, events_copy)
        self.assertEqual([r["verdict"] for r in out], ["approve","revise"])


class EvaluationTests(unittest.TestCase):
    def test_budget_and_paired_workload(self):
        ids = []
        for mode in ("retrieval","beliefs","skills"):
            traces, recovery = benchmark(mode)
            self.assertTrue(all(len(r["calls"]) <= 5 for r in traces))
            ids.append([(r["day"],r["request"]) for r in traces])
            self.assertEqual([r["queue"] for r in recovery], [8]*4)
        self.assertEqual(ids[0],ids[1])
        self.assertEqual(ids[1],ids[2])

    def test_transfer_coverage_and_cost_ablation(self):
        stats = {}
        for mode in ("skills","beliefs"):
            traces, rec = benchmark(mode, 6)
            stats[mode] = summarize(traces, rec)
        self.assertEqual(stats["skills"]["transfer_correct"], stats["beliefs"]["transfer_correct"])
        self.assertEqual(stats["skills"]["transfer_complete"], 36)
        self.assertLess(stats["skills"]["transfer_calls"], stats["beliefs"]["transfer_calls"])
