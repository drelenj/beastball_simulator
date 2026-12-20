"""CX-6K ledgers and viewer motion checks. Angles are in radians."""

import csv
import gzip
import math
import json
from pathlib import Path
from contextlib import ExitStack
from collections import Counter, defaultdict
from statistics import mean, median
from itertools import combinations
from layers import save, rows

families = (
    "carry pass shot exchange hold protect reset duel run block release chase "
    "mark look signal contain help zone commit finish shed meet loose stay "
    "guard draw aim hold_draw arrow abort none"
).split()
ratings = (
    "Speed Acceleration Deceleration Agility Strength Balance Jump ThrowPower "
    "Stamina Durability Injury Vision Awareness Clarity Focus Reaction Instinct "
    "Anticipation Reflex Playmaking Defending ZoneCoverage InAirPursuit LiveBallPursuit "
    "Passing Finishing Evasion Takedown Tackling Blocking BallHandling ThrowAccuracy Touch "
    "Catching Juke Spin Hurdle StiffArm Truck Goalkeeping Archery Disruption Suppression BowAccuracy"
).split()


def unpack(field):
    if not field:
        return None
    f, target, ep, owner, ranked, x, y, shadow = field.split("/")
    return dict(
        family=families[int(f)],
        target=target or None,
        ep=float(ep),
        rating=ratings[int(owner)],
        ranked=float(ranked),
        point=[float(x), float(y)],
        shadow=float(shadow),
    )


def intent(row):
    return dict(
        plan=int(row["plan"]),
        action=unpack(row["intent"]),
        follow_up=families[int(row["next"])] if row["next"] != "30" else None,
        suspended=unpack(row["paused"]),
        movement=row["mode"],
    )


def decisions(log):
    by = defaultdict(list)
    for r in log:
        options = [unpack(x) for x in r["alternatives"].split("|") if x]
        selected = unpack(r["intent"])
        if r["id"].endswith(":12") and selected in options:
            options.remove(selected)
        by[r["id"]].append(dict(ms=int(r["ms"]), **intent(r), alternatives=options[:3]))
    return by


def angle(a, b):
    return abs(math.remainder(a - b, math.tau))


def scan(folder, out):
    table = []
    for name in sorted(folder.glob("*.json")):
        clip = json.loads(name.read_text())
        frames = clip["trace"]
        overlaps = 0
        for frame in frames[1:]:
            for a, b in combinations(frame["players"].values(), 2):
                overlaps += math.hypot(a["x"] - b["x"], a["y"] - b["y"]) < 0.5
        for side in "AB":
            paths, everyone = [], []
            reversals = flips = 0
            peak = ratio = gaze = 0
            for who, p in frames[0]["players"].items():
                if p["team"] != side:
                    continue
                length = 0
                old = (0, 0)
                for f, g in zip(frames, frames[1:]):
                    a, b = f["players"][who], g["players"][who]
                    d = b["x"] - a["x"], b["y"] - a["y"]
                    step = math.hypot(*d)
                    length += step
                    speed = 1000 * step / (g["t_ms"] - f["t_ms"])
                    peak = max(peak, speed)
                    ratio = max(ratio, speed / b.get("top", 15.6464))
                    flips += angle(a["facing"], b["facing"]) > math.pi / 2
                    if "gaze" in b:
                        gaze = max(gaze, angle(b["facing"], b["gaze"]))
                    prod = math.hypot(*old) * step
                    reversals += (
                        prod > 0.05**2 and old[0] * d[0] + old[1] * d[1] < -0.5 * prod
                    )
                    old = d
                everyone.append(length)
                if p["role"] == "field":
                    paths.append(length)
            if not paths:
                continue
            table.append(
                dict(
                    clip=name.stem,
                    side=side,
                    n=len(paths),
                    median=median(paths),
                    maximum=max(paths),
                    share_over_m=mean(x > 1 for x in paths),
                    all_median=median(everyone),
                    all_maximum=max(everyone),
                    all_share_over_m=mean(x > 1 for x in everyone),
                    max_speed=peak,
                    ratio=ratio,
                    flips=flips,
                    reversals=reversals,
                    overlap_pair_frames_all=overlaps,
                    gaze_max_deg=math.degrees(gaze),
                )
            )
    save(out, "scan_" + folder.parent.name, table)


def release_prior(out):
    """The old menu had no scalar windup estimate. Use public snap depth and
    elapsed time to report a comparison clock from disjoint training plays.
    Condition on a first release still outstanding. Never use this play's future.
    """
    from bisect import bisect_left
    from functools import lru_cache

    times = defaultdict(list)
    for folder in sorted((out.parent / "cx6j/training").glob("r*")):
        first = {}
        for key, field in [("leads", "release"), ("shots", "release_ms")]:
            for r in rows(folder, key):
                t = int(r[field])
                first[r["seed"]] = min(t, first.get(r["seed"], t))
        for r in rows(folder, "plays"):
            if r["seed"] in first:
                times[r["snap40"]].append(first[r["seed"]])
    for values in times.values():
        values.sort()

    @lru_cache(None)
    def remaining(snap, ms):
        values = times[snap]
        k = bisect_left(values, ms)
        return (median(values[k:]) - ms) / 1000 if k < len(values) else -1

    return remaining


def trace(root, out, version):
    schedule = release_prior(out)
    public = {r["seed"]: r["snap40"] for r in rows(out.parent / "cx6j", "plays")}

    per = []
    totals = Counter()
    archers = Counter()
    family = lambda r: (
        families[int(r["intent"].split("/")[0])] if r["intent"] else "locked"
    )
    with ExitStack() as stack:
        for i in range(10):
            if i == 0 or version == "current":
                dest = (
                    out / (version + "_intent.csv.gz")
                    if version == "baseline"
                    else out / "intent" / f"{i}.csv.gz"
                )
                dest.parent.mkdir(exist_ok=True)
                log = stack.enter_context(gzip.open(dest, "wt"))
                header = True
            groups = defaultdict(list)
            logname = "log" if version == "baseline" else "trace"
            with gzip.open(root / f"r{i}/{logname}.gz", "rt") as src:
                for row in csv.DictReader(src):
                    if row["seed"] == "seed":
                        continue
                    row["reference_release_s"] = str(
                        schedule(public[row["seed"]], int(row["ms"]))
                    )
                    if header:
                        print(",".join(row), file=log)
                        header = False
                    totals["decisions"] += 1
                    who = row["id"]
                    bow = who.endswith(":12")
                    if version != "baseline" or int(row["ms"]) <= 1500:
                        print(",".join(row.values()), file=log)
                    if bow:
                        archers[who, family(row)] += 1
                    if int(who[-2:]) <= 10 and who != "A:01" and int(row["ms"]) <= 1500:
                        groups[row["seed"], who].append(row)
            for (seed, who), g in groups.items():
                first = [x for x in g if int(x["ms"]) <= 600]
                last = g[-1]
                moved = float(last["path"])
                drive = [x for x in g if float(x["drive"]) > 0]
                missing = [x for x in g if x["ball_seen"] == "0"]
                zero = [
                    x
                    for x in g
                    if family(x) in ("meet", "loose", "stay") and float(x["drive"]) == 0
                ]
                # Classify by the most common observed symptom. These are
                # flags for review, not counterfactual causal estimates.
                races = [
                    float(x["arrival"]) > float(x["reference_release_s"])
                    for x in g
                    if min(float(x["arrival"]), float(x["reference_release_s"])) >= 0
                ]
                reason = "moving"
                if moved <= 1:
                    if len(drive) > len(g) / 2:
                        reason = "c"
                    elif len(missing) > len(g) / 2:
                        reason = "b"
                    elif len(zero) > len(g) / 2:
                        reason = "a"
                    elif races and all(races):
                        reason = "d"
                    else:
                        reason = "a"
                angles = [angle(float(x["torso"]), float(x["ball_dir"])) for x in first]
                per.append(
                    dict(
                        seed=seed,
                        id=who,
                        side=who[0],
                        decisions=len(g),
                        path=moved,
                        diagnosis=reason,
                        races=len(races),
                        late=sum(races),
                        drives=len(drive),
                        no_recent_ball=len(missing),
                        idle_contests=len(zero),
                        opening=" ".join(family(x) for x in first),
                        modes=" ".join(x["mode"] for x in first),
                        turn_ms=next(
                            (x["turn_ms"] for x in g if int(x["ms"]) >= 600),
                            last["turn_ms"],
                        ),
                        away=any(z > math.pi / 2 for z in angles),
                        ball_all=all(int(x["ball_seen"]) for x in first),
                        carrier_all=all(int(x["carrier_seen"]) for x in first),
                    )
                )
    save(out, version + "_opening", per)
    print(version, len(per), totals, archers)
    for side in "AB":
        group = [x for x in per if x["side"] == side]
        print(
            side,
            Counter(r["diagnosis"] for r in group),
            median(x["path"] for x in group),
            sum(x["away"] for x in group),
            sum(x["ball_all"] for x in group),
        )


def motion(root, out):
    by = defaultdict(list)
    reasons = Counter()
    with (
        gzip.open(out / "commands.csv.gz", "wt") as f,
        (out / "bows.csv").open("w") as bows,
    ):
        print("seed,setup_ms,id,family,drawing,ready,limit", file=bows)
        header = True
        for i in range(10):
            src = root / f"r{i}"
            with gzip.open(src / "bow.gz", "rt") as f0:
                for line in f0:
                    bows.write(line)
            with gzip.open(src / "step.gz", "rt") as inp:
                for r in csv.DictReader(inp):
                    if r["seed"] == "seed":
                        continue
                    if header:
                        print(",".join(r), file=f)
                        header = False
                    print(",".join(r.values()), file=f)
                    if (
                        r["id"].startswith("B")
                        and int(r["id"][-2:]) < 11
                        and int(r["ms"]) <= 600
                    ):
                        by[r["seed"], r["id"]].append(r)
    folder = defaultdict(list)
    for file in sorted((out / "intent").glob("*.gz")):
        for r in rows(file.parent, file.name.split(".")[0]):
            if int(r["ms"]) <= 600:
                folder[r["seed"], r["id"]].append(r)
            if r["id"].endswith(":12"):
                decision = unpack(r["intent"])
                family = decision["family"] if decision else "no decision"
                reason = (
                    "offence"
                    if r["id"] == "A:12"
                    else (
                        family
                        if family not in ["aim", "hold_draw"]
                        else (
                            "drawing"
                            if int(r["ms"]) < int(r["ready"])
                            else (
                                "aiming"
                                if int(r["ms"]) < int(r["aimed"])
                                else "re-aim/hold"
                            )
                        )
                    )
                )
                reasons[r["id"], family, reason] += 1
    save(
        out,
        "bow_choices",
        [dict(id=k[0], choice=k[1], reason=k[2], n=n) for k, n in reasons.items()],
    )
    summary = []
    for (seed, id), g in sorted(by.items()):
        decisions = folder[seed, id]
        modes = Counter(x["mode"] for x in g)
        last = g[-1]
        summary.append(
            dict(
                seed=seed,
                id=id,
                turn_ms=last["turn_ms"],
                away=any(
                    angle(float(x["torso"]), float(x["ball_dir"])) > math.pi / 2
                    for x in g
                ),
                ball_all=all(int(x["ball_seen"]) for x in g),
                carrier_all=(
                    all(int(x["carrier_seen"]) for x in g if x["held"] == "1")
                    if any(x["held"] == "1" for x in g)
                    else ""
                ),
                samples=len(g),
                ball_visible=sum(int(x["ball_seen"]) for x in g),
                carrier_frames=sum(int(x["held"]) for x in g),
                carrier_visible=sum(int(x["carrier_seen"]) for x in g),
                mode=modes.most_common(1)[0][0],
                path=last["path"],
                intents="|".join(x["intent"] for x in decisions),
            )
        )
    save(out, "defenders", summary)
    print(len(summary), Counter(x["mode"] for x in summary))
    for key in ("pressure", "grips", "delayed", "bow_events"):
        data = [r for i in range(10) for r in rows(root / f"r{i}", key)]
        if data:
            save(out, key, data)
    assert len(summary) == 420 * 11


def prices(out, prefix):
    by = defaultdict(list)
    for x in rows(out, prefix + "pressure"):
        if int(x["ms"]) == 0:
            by[int(x["line"]), int(x["depth"])].append(x)
    records = []
    for (line, depth), g in sorted(by.items()):
        denial = [float(x["denial"]) for x in g]
        records.append(
            dict(
                line=line,
                depth=depth,
                n=len(g),
                median_shot=median(float(x["shot_ep"]) for x in g),
                median_other=median(float(x["other_ep"]) for x in g),
                better=sum(float(x["shot_ep"]) > float(x["other_ep"]) for x in g),
                median_denial=(
                    median([x for x in denial if x > 0]) if max(denial) > 0 else ""
                ),
                no_crossing=sum(x < 0 or x > 1 for x in denial),
            )
        )
    save(out, prefix + "pressure_by_line", records)


def baseline_motion(root, out):
    for ext, label in (("step", "commands"), ("price", "pressure")):
        with gzip.open(out / f"baseline_{label}.csv.gz", "wt") as f:
            header = False
            for i in range(10):
                with gzip.open(root / f"r{i}/{ext}.gz", "rt") as inp:
                    for line in inp:
                        if line.startswith("seed,"):
                            if header:
                                continue
                            header = True
                        f.write(line)
    prices(out, "baseline_")


def diagnostics(out):
    prices(out, "")
    paired = []
    for k in ("grips", "delayed"):
        history = defaultdict(list)
        for r in rows(out, k):
            history[r["seed"], r["id"], r["carrier"]].append(r)
        for (seed, id, carrier), g in history.items():
            held = [int(x["ms"]) for x in g if int(x["active"])]
            intervals = sum(b != a + 1 for a, b in zip(held, held[1:])) + bool(held)
            paired.append(
                dict(
                    arm=k,
                    seed=seed,
                    id=id,
                    carrier=carrier,
                    touched=int(any(int(x["contact"]) for x in g)),
                    wrap=int(any(x["wrap"] in ("2", "3", "4") for x in g)),
                    first_ms=min(held) if held else -1,
                    held_ms=len(held),
                    holds=intervals,
                )
            )
    save(out, "grip_pairs", paired)
    table = []
    for k in ("grips", "delayed"):
        g = [x for x in paired if x["arm"] == k]
        held = [x["held_ms"] for x in g if x["held_ms"]]
        table.append(
            dict(
                arm=k,
                pairs=len(g),
                wraps=sum(x["wrap"] for x in g),
                acquired=len(held),
                holds=sum(x["holds"] for x in g),
                median_held_ms=median(held) if held else "",
            )
        )
    save(out, "grip_summary", table)


if __name__ == "__main__":
    import sys

    cmd, root, out = sys.argv[1:]
    root, out = Path(root), Path(out)
    if cmd == "scan":
        scan(root, out)
    else:
        trace(root, out, cmd)
        if cmd == "current":
            motion(root, out)
            diagnostics(out)
        elif cmd == "baseline":
            baseline_motion(root, out)
