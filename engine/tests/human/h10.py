"""Post-play measurements. Never imported by the simulation."""

from pathlib import Path
import csv
from collections import Counter, defaultdict

import sys


def read(d, name):
    file = d / (name + ".csv")
    if file.exists():
        with file.open() as f:
            for r in csv.DictReader(f):
                yield {k: num(v) for k, v in r.items()}


def num(v):
    try:
        return int(v)
    except ValueError:
        try:
            return float(v)
        except ValueError:
            return v


def write(path, rows):
    rows = list(rows)
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w") as file:
        out = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        out.writeheader()
        for r in rows:
            out.writerow(
                {k: round(x, 7) if type(x) is float else x for k, x in r.items()}
            )


def load(root, group):
    for f in sorted(root.glob(group + "*/*/plays.csv")):
        d = f.parent
        by = {}
        for name in ("plays", "leads", "live_catch", "thrown", "path", "paired"):
            by[name] = {r["seed"]: r for r in read(d, name)}
        for name in ("responses", "routes", "receivers", "bumps", "terms"):
            by[name] = defaultdict(list)
            for r in read(d, name):
                by[name][r["seed"]].append(r)
        for seed, play in by["plays"].items():
            yield {k: v.get(seed, []) for k, v in by.items()}


def detail(g):
    l, p, c, x, t = [g[k] for k in ("leads", "path", "live_catch", "plays", "thrown")]
    target = l["receiver"]
    terms = [
        r
        for r in g["terms"]
        if r["belief"] == t["belief"] and r["ms"] <= t["ms"] and r["id"] == target
    ]
    z = next((r for r in terms if r["ms"] == l["decision"]), terms[-1] if terms else {})
    if g["terms"] and not z:
        raise ValueError(("No matching throw", x["seed"]))
    active = [r for r in g["routes"] if r["ms"] >= l["release"]]
    rx = [r for r in active if r["id"] == target]
    hand = c["first"] == target + "_hand"
    effect = (rx[-1]["avoid_ms"] > rx[0]["avoid_ms"]) if rx else False
    call = l["delivery"] >= 0
    pose = [r for r in g["receivers"] if r["id"] == target and r["ms"] >= l["release"]]
    team = [r for r in g["receivers"] if r["id"] != target and r["ms"] >= l["release"]]

    def meet(rows):
        return {r["ms"] for r in rows if r["choice"] == 21 and r["active"]}

    my = meet(rx)
    his = meet([r for r in active if r["id"] != target])
    a = g["responses"]
    choices = Counter(r["choice"] for r in a)
    attempt = any(r["attempt"] == 1 for r in a)
    sample = c["sample_ms"] - l["release"]
    before = [r for r in a if r["elapsed"] <= sample]
    early = any(r["attempt"] == 1 for r in before)
    miss = "catch"
    if c["action"] != 1:
        if c["action"] == 2:
            miss = "swat"
        elif early:
            miss = "changed" if before[-1]["attempt"] != 1 else "motor"
        elif attempt:
            miss = "later"
        elif not before:
            miss = "no_read"
        elif all(r["meet"] == "NA" for r in before):
            miss = "no_meet"
        elif all(r["meet"] == "NA" or r["meet"] < r["ep"] for r in before):
            miss = "lower_value"
        else:
            miss = "rank"
    best = max([r["meet"] for r in a if r["meet"] != "NA"], default=-1e9)
    end = x["end"]
    seen = g["paired"]["first_ms"]
    left = [r for r in team if r["other"] and not r["call"] and not r["meet_count"]]
    backup_move = Counter(r["choice"] for r in left)
    returns = (
        any(r["attempt"] == 1 and r["ms"] > left[0]["ms"] for r in team)
        if left
        else False
    )
    return dict(
        seed=x["seed"],
        id=target,
        end=end,
        distance=t["distance"],
        belief=t["belief"],
        called=call,
        left=len(left),
        outlet=backup_move[8],
        shield=backup_move[9],
        returns=returns,
        aim_z=p["aim_z"],
        err_z=p["err_z"],
        meeting_z=p["mz"],
        sample_action=c["action"],
        reason=miss,
        assigned=l["route"],
        delay=l["release"] - l["decision"],
        seen=seen,
        spare=p["actual_ms"],
        reach=p["actual_ms"] >= 0,
        attempt=attempt,
        decision_meet=bool(choices[21]),
        executed=bool(my),
        overlap=bool(my & his),
        touch=c["first"],
        hand=hand,
        set=c["set"],
        ball_z=p["ball_z"],
        bumped=any(r["id"] == target and r["ms"] >= l["release"] for r in g["bumps"]),
        steer=effect,
        first_def=c["first"].startswith("B:"),
        untouched=p["first"] == "none" and end == "loose",
        other_call=any(r["other"] for r in pose),
        backup=any(r["other"] for r in team),
        last=before[-1]["choice"] if before else -1,
        pre_seen=any(r["age_ms"] >= 0 for r in before),
        decisions=len(a),
        job=choices.most_common(1)[0][0] if a else -1,
        offer=best > -1e8,
        best=best if best > -1e8 else "",
        caught=end == "target",
        **{k: v for k, v in z.items() if k not in ("seed", "id", "belief")},
        issued=z.get("belief", ""),
    )


def extract(folder, group):
    return [detail(g) for g in load(folder, group) if g["thrown"]]


def fit(data, folder):
    # Prior over whether the intended receiver actually gets into a
    # first-touch position given a playable route. Includes first hand contacts and
    # failed grasps. No outcome of a catch is used in this fit.
    lines = []
    for heard in (False, True):
        sample = [g for g in data if g["called"] == heard and not g["first_def"]]
        present = [g for g in sample if g["sample_action"] == 1 or g["hand"]]
        possible = [g for g in present if g["reach"] or g["hand"]]
        hands = [g for g in possible if g["hand"]]
        lines.append([len(a) for a in (sample, present, possible, hands)])
    path = folder / "presentation-v1.txt"
    path.write_text("".join(" ".join(map(str, row)) + "\n" for row in lines))


def opportunity_fit(data, policy, folder):
    """Estimate conditional presentation using the forecaster's own opportunity.

    Fit the two moments sum(x * (observed first hand - expected first hand)) = 0,
    x=(1-h,h). No completion labels or outcomes of selected validation plays.
    """
    rates = []
    for line in policy.read_text().splitlines():
        n, tries, possible, hand = map(int, line.split())
        rates.append((tries / n, tries / n * hand / possible))
    (a0, j0), (a1, j1) = rates
    m00 = m01 = m11 = y0 = y1 = 0.0
    for row in data:
        # Invert the training policy's mixture to recover h, including
        # its release deadline. Remove conditional grip and the old joint
        # prior from the logged estimate to leave the opportunity mass.
        h = (row["response"] - a0) / (a1 - a0)
        exposure = row["issued"] / (row["grip"] * ((1 - h) * j0 + h * j1))
        if not (0 <= h <= 1 and 0 <= exposure <= 1):
            raise ValueError((row["seed"], h, exposure))
        m00 += exposure * (1 - h) ** 2
        m01 += exposure * h * (1 - h)
        m11 += exposure * h * h
        y0 += (1 - h) * row["hand"]
        y1 += h * row["hand"]
    determinant = m00 * m11 - m01 * m01
    joint = ((y0 * m11 - y1 * m01) / determinant, (y1 * m00 - y0 * m01) / determinant)
    with (folder / "presentation-v2.txt").open("w") as out:
        for heard in (False, True):
            sample = [g for g in data if g["called"] == heard and not g["first_def"]]
            tries = sum(g["sample_action"] == 1 or g["hand"] for g in sample)
            palm = joint[heard] * len(sample) / tries
            if not 0 <= palm <= 1:
                raise ValueError("inconsistent conditional presentation fit")
            print(len(sample), tries, palm, file=out)
    print("opportunity", len(data), m00, m01, m11, y0, y1, joint)


if __name__ == "__main__":
    for build in ("H9", "base", "price", "mate", "combined", "update", "final"):
        root = Path(sys.argv[1]) / build
        for task in (
            "old",
            "lead",
            "ref",
            "tackle",
            "live",
            "pl",
            "duo",
            "regs",
            "cal",
            "train",
        ):
            if not list(root.glob(task + "*/*/plays.csv")):
                continue
            out = root / task
            a = list(
                g
                for p in sorted(root.glob(task + "*/*/plays.csv"))
                for g in read(p.parent, "plays")
            )
            print(build, task, len(a), Counter(g["end"] for g in a))
            if task in ("old", "train", "live", "pl"):
                b = extract(root, task)
                print(
                    "throws",
                    len(b),
                    "20+",
                    sum(r["distance"] >= 20 for r in b),
                    "untouched",
                    sum(r["untouched"] for r in b),
                )
                write(out.with_suffix(".csv"), b)
                if task == "train":
                    fit(b, root)
                    if build == "update":
                        opportunity_fit(
                            b, Path("audit/native/cx/h10/training-policy.txt"), root
                        )
