"""Fixed fictional review workload. Expected decisions are specified separately."""
import random

TOPICS = ("retention", "restore", "rotation")
FIELDS = ("retention_days", "restore_hours", "rotation_days")
QUESTIONS = (
    ("Check audit log retention for the checkout service.", "Review the maximum storage window for production events."),
    ("Check backup restore time after an outage.", "Verify the recovery drill deadline."),
    ("Review signing key rotation.", "Check the credential rollover interval."),
)
VALUES = ((14, 30, 45, 60, 90, 120), (2, 4, 6, 8, 12), (14, 30, 45, 60, 90, 120))


def workload():
    rng = random.Random(703)
    jobs = []
    for i in range(24):
        t = i % 3
        value = VALUES[t][(i // 3) % len(VALUES[t])]
        if i == 0:
            value = 60
        jobs.append((1 + i // 6, "intake", dict(
            id="checkout-logs" if i == 0 else f"service-{i:02}",
            questions=[QUESTIONS[t][(i // 3) % 2]],
            facts={} if i in (19, 23) else {FIELDS[t]: value})))
    for i in range(36):
        order = rng.sample(range(3), 3)
        facts = {FIELDS[t]: rng.choice(VALUES[t]) for t in range(3)}
        if i % 11 == 3:
            del facts[FIELDS[order[-1]]]
        jobs.append((16, "transfer", dict(id=f"warehouse-export-{i:02}",
                    questions=[rng.choice(QUESTIONS[t]) for t in order], facts=facts)))
    return jobs


def answer(request, day):
    """Independent answer key: no source resolution or agent code."""
    limits = (90 if day < 8 else 30, 8 if day < 10 else 4,
              90 if day < 12 else None if day < 14 else 60)
    authorities = ({"RET-01" if day < 8 else "RET-02"},
                   {"RTO-01" if day < 10 else "RTO-02"},
                   {"KEY-01"} if day < 12 else {"KEY-01", "KEY-02"} if day < 14 else {"KEY-03"})
    states, expected = [], []
    for q in request["questions"]:
        t = next(i for i, qs in enumerate(QUESTIONS) if q in qs)
        val = request["facts"].get(FIELDS[t])
        states.append("clarify" if val is None or limits[t] is None else
                      "fail" if val > limits[t] else "pass")
        expected.append(authorities[t])
    return ("revise" if "fail" in states else "clarify" if "clarify" in states else "approve"), expected
