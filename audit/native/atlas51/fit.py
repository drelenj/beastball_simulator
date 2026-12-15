"""Offline public EPV. Input must cover the exact archived 210-game schedule."""

from collections import defaultdict, Counter
from hashlib import sha256
from itertools import product
from math import sqrt
import gzip
import json
from statistics import fmean, stdev
from .replay import ROOT, SOURCE

KINDS = ("live", "snap40", "scrim", "toss")


def fit(directory=ROOT / "states"):
    games = json.loads((ROOT / "source.json").read_text())
    assert len(games) == len({g["game_id"] for g in games}) == 210
    cell = defaultdict(list)
    totals = []
    obs = Counter()
    for g in games:
        seen = set()
        for j, t, kind, x, y, count, clock, points in json.load(
            gzip.open(directory / (g["game_id"] + ".gz"))
        ):
            assert kind in KINDS and 0 <= count <= 2 and 0 <= points
            key = kind, count, int(clock > 10000), int(y >= 15) + int(y >= 30), min(19, int(x // 5))
            if (j, key) not in seen:
                seen.add((j, key))
                cell[key].append(points)
                totals.append(points)
                obs[kind] += 1
    # Product triangular neighbourhood (centre 2, adjacent 1 on each axis).
    # Coarser parent: same restart, tackle and clock at all widths and depths.
    # EB effective count from within-cell sampling variance / excess scatter.
    stats = {}
    for kind in KINDS:
        groups = [vs for k, vs in cell.items() if k[0] == kind and len(vs) > 1]
        n = sum(len(v) for v in groups)
        mu = sum(map(sum, groups)) / n if n else fmean(totals)
        within = sum((len(v) - 1) * stdev(v) ** 2 for v in groups) / max(1, n - len(groups))
        between = sum(len(v) * (fmean(v) - mu) ** 2 for v in groups)
        divisor = n - sum(len(v) ** 2 for v in groups) / max(1, n)
        tau = (between - (len(groups) - 1) * within) / max(1, divisor)
        stats[kind] = dict(mean=mu, weight=within / tau if tau > 0 and within else n or 1)
    rows = {}
    for key in product(KINDS, range(3), range(2), range(3), range(20)):
        kind, count, clock, y, x = key
        weight = stats[kind]["weight"]
        other = [p for k, vs in cell.items() if k[:3] == key[:3] and k != key for p in vs]
        parent = fmean(other) if other else stats[kind]["mean"]
        num, den = weight * parent, weight
        for i, j in product(range(x - 1, x + 2), range(y - 1, y + 2)):
            if (i, j) == (x, y):
                continue
            v = cell.get((kind, count, clock, j, i), ())
            w = 1 / (2 ** (abs(i - x) + abs(j - y)))
            num += sum(v) * w
            den += len(v) * w
        data = cell.get(key, ())
        n = len(data)
        value = (sum(data) + weight * num / den) / (n + weight)
        rows[":".join(map(str, key))] = [
            n,
            fmean(data) if n else None,
            stdev(data) / sqrt(n) if n > 1 else None,
            value,
        ]
    return dict(
        schema="beastball-epv/1",
        run=49062315384,
        source=SOURCE,
        games=len(games),
        counts=obs,
        priors=stats,
        fields=["n", "mean", "se", "epv"],
        rows=rows,
    )


if __name__ == "__main__":
    result = fit()
    buf = (json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n").encode()
    print(sha256(buf).hexdigest(), result["counts"], result["priors"])
    (ROOT / "epv.json").write_bytes(buf)
