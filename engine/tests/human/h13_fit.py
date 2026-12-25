"""Pool training starts. The only events here are response and first hand."""

import csv
import sys
from pathlib import Path

import numpy as np


def read(path, key):
    with (path / (key + ".csv")).open() as f:
        yield from csv.DictReader(f)


def observations(path):
    for label in ("called-a", "called-c", "real-a", "real-c", "jog-c", "live-x"):
        for d in sorted((path / label).glob("*")):
            attempted = {
                (r["seed"], r["release"]) for r in read(d, "responses") if int(r["attempt"])
            }
            contacts = {(r["seed"], r["release_ms"]): r["first"] for r in read(d, "live_catch")}
            for row in read(d, "training"):
                k = (row["seed"], row["ms"])
                # A dropped pass that hits the hand counts just as much.
                hand = contacts[k] == row["partner"] + "_hand"
                yield dict(
                    source=label,
                    seed=int(k[0]),
                    release_ms=int(k[1]),
                    attempt=int(hand or k in attempted),
                    hand=int(hand),
                    **{
                        key: float(row[key])
                        for key in (
                            "scheduled",
                            "receipt",
                            "opportunity",
                            "survival",
                            "spread",
                            "offset",
                            "width",
                            "bend",
                            "motion_gap",
                            "mark",
                            "route_known",
                            "flight",
                        )
                    }
                )


def matrix(rows):
    x = np.array(
        [
            [
                1,
                r["scheduled"],
                r["receipt"],
                r["spread"] / (r["spread"] + r["width"]),
                r["offset"] / (r["offset"] + r["width"]),
                r["bend"],
                r["motion_gap"],
                r["mark"],
                r["route_known"],
                r["flight"],
                r["flight"] * r["scheduled"],
            ]
            for r in rows
        ]
    )
    return x


def fit(rows):
    # Two nested physical events. For attempted receptions, learn the
    # log odds of presenting the palms with log(spatial opportunity) as
    # offset. The upper bound is the probability of surviving the lane.
    # Unit normal prior for normalized covariates, no penalty on intercept.
    x = matrix(rows)
    y = np.array([r["attempt"] for r in rows])
    h = np.array([r["hand"] for r in rows])
    surv = np.array([r["survival"] for r in rows])
    avail = np.array([r["opportunity"] for r in rows])

    def solve(target, eligible, opportunity, ceiling):
        coef = np.zeros(x.shape[1])
        penalty = np.eye(x.shape[1])
        penalty[0, 0] = 0
        for _ in range(80):
            p = opportunity / (opportunity + np.exp(-(x @ coef)))
            q = p * ceiling
            weight = eligible * (1 - p) / (1 - q)
            score = x.T @ ((target - q) * weight) - penalty @ coef
            information = (x.T * (weight * q * (1 - p))) @ x + penalty
            change = np.linalg.solve(information, score)
            coef += change
            if np.linalg.norm(change) < 1e-10:
                return coef
        raise RuntimeError("fit did not converge")

    return np.array([solve(y, 1, 1, 1), solve(h, y, avail / np.maximum(surv, 1e-15), surv)])


def estimate(data, coef):
    a, b = (matrix(data) @ coef.T).T
    p = 1 / (1 + np.exp(-a))
    s = np.array([r["survival"] for r in data])
    z = np.array([r["opportunity"] for r in data])
    return p, p * s * z / (z + s * np.exp(-b))


if __name__ == "__main__":
    root = Path(sys.argv[1])
    data = list(observations(root))
    model = fit(data)
    for row in model:
        print(*row)
    # Keep all variants of a seed in the same fold.
    for fold in range(5):
        part = [r for r in data if r["seed"] % 5 == fold]
        train = [r for r in data if r["seed"] % 5 != fold]
        attempt, hand = estimate(part, fit(train))
        # Diagnostic collapsed readiness pair, with the same exposure law.
        pooled = [
            dict(
                r,
                scheduled=0,
                flight=0,
                route_known=0,
                spread=0,
                offset=0,
                bend=0,
                motion_gap=0,
                mark=0,
            )
            for r in train
        ]
        _, base = estimate(
            [
                dict(
                    r,
                    scheduled=0,
                    flight=0,
                    route_known=0,
                    spread=0,
                    offset=0,
                    bend=0,
                    motion_gap=0,
                    mark=0,
                )
                for r in part
            ],
            fit(pooled),
        )
        flat = [dict(r, bend=0, motion_gap=0, mark=0) for r in train]
        _, no_cut = estimate([dict(r, bend=0, motion_gap=0, mark=0) for r in part], fit(flat))
        short = [dict(r, flight=0) for r in train]
        _, static = estimate([dict(r, flight=0) for r in part], fit(short))
        for i, r in enumerate(part):
            r.update(
                no_horizon=static[i],
                pair=base[i],
                no_cut=no_cut[i],
                pred_attempt=attempt[i],
                pred_hand=hand[i],
            )
    for label in sorted(set(r["source"] for r in data)):
        g = [r for r in data if r["source"] == label]
        print(
            label,
            len(g),
            {
                k: round(float(np.mean([r[k] for r in g])), 4)
                for k in (
                    "attempt",
                    "hand",
                    "pair",
                    "no_cut",
                    "pred_attempt",
                    "pred_hand",
                    "scheduled",
                    "receipt",
                    "opportunity",
                    "spread",
                )
            },
            file=sys.stderr,
        )
    if len(sys.argv) > 3:
        with Path(sys.argv[3]).open("w") as fp:
            w = csv.writer(fp, lineterminator="\n")
            w.writerow(
                [
                    "bank",
                    "throws",
                    "attempt",
                    "predicted",
                    "first_hand",
                    "predicted_hand",
                    "brier_no_time",
                    "brier_with_time",
                ]
            )
            for label in ["all"] + sorted(set(r["source"] for r in data)):
                g = [r for r in data if label == "all" or r["source"] == label]

                def rate(k):
                    return round(float(np.mean([r[k] for r in g])), 6)

                def error(k):
                    return round(float(np.mean([(r[k] - r["hand"]) ** 2 for r in g])), 6)

                w.writerow(
                    [
                        label,
                        len(g),
                        rate("attempt"),
                        rate("pred_attempt"),
                        rate("hand"),
                        rate("pred_hand"),
                        error("no_horizon"),
                        error("pred_hand"),
                    ]
                )
    if len(sys.argv) > 2:
        with Path(sys.argv[2]).open("w") as f:
            w = csv.DictWriter(f, fieldnames=data[0], lineterminator="\n")
            w.writeheader()
            w.writerows(data)
