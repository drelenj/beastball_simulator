"""Fit PL3 participation and first-hand odds. No secured-ball or end labels."""
import csv
import sys
from pathlib import Path


def rows(d, name):
    with (d / (name + ".csv")).open() as f:
        yield from csv.DictReader(f)


def train(folder):
    evidence = []
    for d in sorted((folder / "front/c").glob("PL3-*")):
        attempts = {r["seed"] for r in rows(d, "responses") if int(r["attempt"])}
        touched = {r["seed"]: r["first"] for r in rows(d, "live_catch")}
        for r in rows(d, "training"):
            key = r["seed"]
            hand = touched[key] == r["partner"] + "_hand"
            w = float(r["scheduled"])
            # The call can also get a receiver ready outside his window.
            ready = w + (1 - w) * float(r["receipt"])
            evidence.append((key, float(r["opportunity"]), ready, key in attempts or hand, hand))
    assert len(set(x[0] for x in evidence)) == len(evidence) and evidence
    return evidence


def fit(data):
    # Binomial odds with a fixed logit offset from the physical forecast.
    # Soft counts for both states avoid binning borderline windows.
    for state in (0, 1):
        sample = [(p, w if state else 1-w, attempt, hand) for _, p, w, attempt, hand in data]
        total = sum(w for p, w, a, h in sample)
        attempts = sum(w for p, w, a, h in sample if a)
        hands = sum(w for p, w, a, h in sample if h)
        assert 0 < hands < attempts <= total
        lo, hi = 0., 1.
        def predicted(share):
            return sum(w * p * share / (p*share + (1-p)*(1-share))
                       for p, w, a, h in sample if a)
        for _ in range(60):
            x = (lo + hi) / 2
            if predicted(x) < hands:
                lo = x
            else:
                hi = x
        print(attempts / total, x)
        print(state, total, attempts, hands, file=sys.stderr)


if __name__ == "__main__":
    fit(train(Path(sys.argv[1])))
