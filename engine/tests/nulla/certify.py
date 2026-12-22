"""Human rung N evidence. Record every empirical miss independently of plumbing tests."""

import csv
import io
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

from clips import render

OLD = Path("audit/native/cx/nulla-r")
DATA = OLD.with_name("human")
PASS, FAIL, NA = "PASS", "FAIL", "NOT POSSIBLE"


def verdict(ok):
    return PASS if ok else FAIL


def read(folder, key):
    with (folder / f"{key}.csv").open() as f:
        return list(csv.DictReader(f))


def write(rows):
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerows(rows)
    return out.getvalue()


def increasing(a):
    return all(x <= y + 1e-7 for x, y in zip(a, a[1:]))


def mid(r):
    return r["body"] == "1" and float(r["rating"]) == 0.7


def tabulate(base):
    runs = read(base, "runs")
    groups = defaultdict(list)
    for row in runs:
        groups[row["group"], row["action"]].append(row)
    schema = [
        "Group",
        "Action",
        "1 Outcome",
        "2 Optimum",
        "3 Error",
        "4 Monotone",
        "5 Anchor",
        "Evidence and failing stage",
    ]
    table = [schema]
    noise = read(base, "noise")

    def law(*names):
        tested = [r for r in noise if any(r["law"].startswith(a) for a in names)]
        assert len(tested) >= 21
        return verdict(
            all(
                abs(float(r["z"])) <= 4 and abs(float(r["ratio"]) - 1) <= 0.05
                for r in tested
            )
        )

    air = read(base, "air")
    assert len(air) == 72 and min(int(row["reachable"]) for row in air) >= 500
    for group in ["direct", "loft", "both"]:
        selected = [r for r in air if group == "both" or r["arc"] == group]
        n = sum(int(r["reachable"]) for r in selected)
        won = sum(int(r["secure"]) for r in selected)
        touch = sum(int(r["window"]) for r in selected)
        table.append(
            [
                "ball",
                "air " + group,
                verdict(touch == n),
                NA,
                law("Catching"),
                NA,
                verdict(won / n >= 0.90),
                f"{won}/{n} secured. {touch} in window. See air.csv",
            ]
        )
    results = read(base, "anchors")
    t2 = {
        round(float(x["rating"]), 1): float(x["result"])
        for x in results
        if x["test"] == "accuracy"
    }
    by_distance = [
        [
            "metres",
            "throws",
            "catchable",
            "uncatchable",
            "uncatchable_share",
            "secure",
            "secure_catchable",
            "status",
        ]
    ]
    for distance in ["5", "10", "15", "20", "all"]:
        sample = [
            row for row in air if distance == "all" or row["distance"] == distance
        ]
        n, a, h = [
            sum(int(row[k]) for row in sample)
            for k in ["attempts", "reachable", "secure"]
        ]
        by_distance.append(
            [distance, n, a, n - a, (n - a) / n, h, h / a, verdict(h / a >= 0.9)]
        )
    yield "catch", by_distance
    transfers = read(base, "exchanges")
    approach = read(base, "approach")
    comparisons = [
        [
            "path",
            "body",
            "intercept",
            "n",
            "attempt",
            "grip",
            "tackle",
            "loose_before_ground",
            "ground_no_credit",
            "no_ground",
        ]
    ]
    for path in ("straight", "curve", "cut"):
        for body in "012":
            for mode in "01":
                case = [
                    r
                    for r in approach
                    if r["path"] == path
                    and r["axis"] == "speed"
                    and r["body"] == body
                    and r["intercept"] == mode
                    and float(r["rating"]) == 0.7
                ]
                assert len(case) == 48
                comparisons.append(
                    [
                        path,
                        body,
                        mode,
                        len(case),
                        sum(int(r["attempt_ms"]) >= 0 for r in case),
                        sum(int(r["grip_ms"]) >= 0 for r in case),
                        sum(int(r["tackle"]) for r in case),
                        sum(
                            not int(r["tackle"])
                            and 0 <= int(r["loose_ms"]) <= int(r["ground_ms"])
                            for r in case
                        ),
                        sum(
                            not int(r["tackle"])
                            and int(r["ground_ms"]) >= 0
                            and (
                                int(r["loose_ms"]) < 0
                                or int(r["loose_ms"]) > int(r["ground_ms"])
                            )
                            for r in case
                        ),
                        sum(int(r["ground_ms"]) < 0 for r in case),
                    ]
                )
    ordered = [
        [
            "group",
            "action",
            "body",
            "axis",
            "metric",
            "direction",
            "ordered",
            "ratings",
            "values",
        ]
    ]
    target = read(base, "target")
    movement = read(base, "motion")
    anchors = {
        "sprint": all(x["status"] == PASS for x in results if x["test"] == "sprint"),
        "brake": all(
            abs(float(r["stop_s"]) / (0.72 / 0.631) - 1) <= 0.05
            and abs(float(r["stop_m"]) / (8.1 / 1.37) - 1) <= 0.05
            for r in movement
        ),
        "turn": all(
            abs(float(r["radius"]) / (14.8 / 1.37) - 1) <= 0.05 for r in movement
        ),
        "cut": all(float(r["cut_s"]) < 1.2 / 0.631 for r in movement),
        "accelerate": all(
            5 / 1.37 <= float(r["pass_m"]) <= 25 / 1.37
            and float(r["lead_m"]) >= 0.5 / 1.37
            for r in movement
        ),
    }
    for (group, n), rows in groups.items():
        sub = defaultdict(list)
        for r in rows:
            sub[r["body"], r["axis"]].append(r)
        assert len({b for b, _ in sub}) == 3
        count = sum(int(r["n"]) for r in rows)
        done = sum(int(r["done"]) for r in rows)
        outcome = verdict(count == done)
        perfect = [r for r in rows if float(r["rating"]) == 1]
        assert perfect
        match = all(
            float(r["residual"]) <= (1e-5 if "jump" in n else 1e-7) for r in perfect
        )
        optimum = verdict(match)
        precision = anchor = NA
        test = True
        for (body, key), data in sub.items():
            assert [float(r["rating"]) for r in data] in (
                [0.4, 0.7, 1],
                [0.65, 0.7, 0.8, 1],
            )
            inc = True
            metric = "metric"
            if n in ("straight", "curve") or group == "tackling" and n == "cut":
                metric = "approach ms"
                values = [
                    sum(
                        (int(t["attempt_ms"]) if int(t["attempt_ms"]) >= 0 else 6339)
                        for t in approach
                        if t["intercept"] == "1"
                        and t["repeat"] == "0"
                        and t["path"] == n
                        and t["body"] == body
                        and t["axis"] == key
                        and float(t["rating"]) == float(r["rating"])
                    )
                    / 8
                    for r in data
                ]
                inc = False
            elif n == "avoidance":
                values = [int(r["done"]) for r in data]
                metric = "cleared"
            elif n in (
                "planned",
                "signalled",
                "opportunity",
                "sustain",
                "swim",
                "rip",
            ) or (group == "evasion" and n not in ("descent", "escape")):
                values = [int(r["anchor_yes"]) / int(r["anchor_n"]) for r in data]
                inc = n not in ("swim", "rip")
                metric = "retained / secured / escaped"
            else:
                values = [float(r["metric"]) for r in data]
                inc = not (
                    n.startswith("load")
                    or n in ("aim", "abort", "draw")
                    or key == "Deceleration"
                    and n in ("brake", "set")
                    or group == "strips"
                    and key == "BallHandling"
                    or key == "BallHandling"
                    and (group == "throwing" or n == "distribute")
                    or n == "turn"
                    and key == "Speed"
                )
            ordered_ok = increasing(values if inc else values[::-1])
            test &= ordered_ok
            ordered.append(
                [
                    group,
                    n,
                    body,
                    key,
                    metric,
                    "up" if inc else "down",
                    int(ordered_ok),
                    " ".join(str(float(x["rating"])) for x in data),
                    " ".join(map(str, values)),
                ]
            )
        mono = verdict(test)
        rep = next(r for r in rows if mid(r))
        evidence = f"{done}/{count} commands"
        if n == "avoidance":
            evidence += " cleared stationary obstacle"
        if group == "evasion" and n == "escape":
            evidence += " matched overload verdict"
        if n == "retention":
            evidence += " matched tear verdict"
        if group == "locomotion" and n in anchors:
            anchor = verdict(anchors[n])
        if "jump" in n:
            anchor = verdict(
                all(
                    abs(float(r["metric"]) - 1.17) <= 0.02
                    for r in perfect
                    if r["axis"] == "Jump"
                )
            )
        if n == "get_up":
            anchor = verdict(match)
        if group == "ball" or n in ("keeper_catch", "parry", "reach"):
            # Entry and conditional secure are separate observations.
            outcome = verdict(all(int(r["n"]) == 1024 for r in rows))
            evidence = f"p50 {rep['done']}/1024 at contact"
            if n in ("swat", "tip", "parry"):
                precision = verdict(
                    all(
                        abs(float(r["bias"])) <= 4 / 32
                        and abs(float(r["ratio"]) - 1) <= 0.1
                        for r in rows
                    )
                )
            else:
                precision = law("Catching")
                if n == "pickup":
                    evidence += " from prone"
        if group == "throwing" or n == "distribute":
            precision = law(
                "yaw", "pitch", "command_", "pace", "full_speed", "spin_rate", "axis"
            )
            evidence = "Motor command and clipped delivery tested separately"
            if n == "over_standing":
                hits = [int(x["hits"]) for x in target if mid(x)]
                anchor = verdict(
                    0.15 <= t2[0.4] <= 0.25 and 0.4 <= t2[0.7] <= 0.5 and t2[1] >= 0.95
                )
                evidence += (
                    ". 18 m full-power T2. Additional .7 power and Touch trials follow"
                )
                evidence += f". Target hits {hits[0]} / {hits[1]} of 1024"
            if n.startswith("bounce"):
                evidence += ". Second flight measured, no destination oracle"
            if n.startswith("bounce") or n == "lob":
                optimum = NA
        if n in ("planned", "signalled", "opportunity"):
            precision = verdict(
                all(
                    abs(float(r["bias"])) <= 4 / math.sqrt(int(r["n"]))
                    and abs(float(r["ratio"]) - 1) <= 0.08
                    for r in rows
                )
            )
            actual = next(r for r in transfers if mid(r) and r["kind"] == n)
            # Gate both layers of the existing exchange check. Scripted
            # consent isolates the position test but cannot clear this gate.
            anchor = verdict(int(actual["compatible"]) / int(actual["clean"]) >= 0.95)
            evidence = f"{rep['done']}/{rep['n']} reachable and {actual['compatible']} compatible"
            if n == "opportunity":
                evidence += ". Willing transfers include separating velocity"
            # Named motor outcome is delivery on the sampled clock.
            outcome = verdict(
                all(
                    int(r["mechanical"]) == int(r["compatible"]) == int(r["clean"])
                    for r in transfers
                    if r["kind"] == n
                )
            )
            optimum = NA
        if group == "tackling":
            precision = law("Tackling") if n != "retention" else NA
            if n in ("straight", "curve", "cut"):
                anchor = verdict(int(rep["anchor_yes"]) / int(rep["anchor_n"]) >= 0.9)
                optimum = NA
                evidence = f"p50 {rep['done']} attempts, {rep['anchor_yes']}/48 tackles"
            elif n in ("hip", "ankle", "thigh", "wrist", "arm"):
                evidence += " at requested site, " + (
                    "lowered" if n in ("hip", "ankle", "thigh") else "upright"
                )
                if outcome == FAIL:
                    optimum = FAIL
            elif n in ("hit", "drag", "drive", "contain"):
                optimum = NA
        if group == "blocking":
            precision = law("force", "delay", "Blocking")
            if n == "sustain":
                p = int(rep["anchor_yes"]) / int(rep["anchor_n"])
                anchor = verdict(abs(p - 0.5) <= 0.05)
                evidence = f"{rep['anchor_yes']}/1024 retained past 2500 ms"
            if n in ("swim", "rip"):
                evidence += " cleared against a resisting set"
            if n in ("refit", "steer", "swim", "rip", "sustain"):
                optimum = NA
        if group == "strips":
            precision = law("Tackling")
            evidence += f" obeyed security threshold, p50 loose {rep['anchor_yes']}/1"
        if group == "evasion" and n not in ("escape", "descent"):
            counts = [
                sum(
                    int(r["anchor_yes"])
                    for r in rows
                    if r["axis"] == "technique" and float(r["rating"]) == i / 10
                )
                for i in (4, 7, 10)
            ]
            anchor = verdict(increasing(counts) and counts[-1] > counts[0])
            evidence = "Escapes of 36 by technique " + " ".join(map(str, counts))
            if n == "stiff_arm":
                precision = law("force", "delay")
        if n == "avoidance":
            witnesses = read(base, "avoid")
            assert witnesses and all(int(x["oracle_angle"]) > 0 for x in witnesses)
            optimum = verdict(
                all(
                    int(x["passed"]) and not int(x["contact"])
                    for x in witnesses
                    if float(x["rating"]) == 1
                )
            )
        table.append([group, n, outcome, optimum, precision, mono, anchor, evidence])
    old = {(x["Group"], x["Action"]): x for x in read(OLD, "certification")}
    changes = [schema]
    for row in table[1:]:
        prior = old.get(tuple(row[:2]), {})
        changes.append(
            row[:2]
            + [
                f"{prior.get(field,'NEW')} -> {value}"
                for field, value in zip(schema[2:7], row[2:7], strict=True)
            ]
            + row[7:]
        )
    yield "changes", changes
    yield "certification", table
    yield "ordering", ordered
    yield "tackles", comparisons


def report(base):
    for key, data in tabulate(base):
        (DATA / (key + ".csv")).write_text(write(data))
    for (
        name
    ) in "air blocks noise motion approach target exchanges avoid delayed dive_wrap jar ceiling runs anchors".split():
        raw = (base / (name + ".csv")).read_bytes()
        (DATA / (name + ".csv")).write_bytes(raw)
    cert = read(DATA, "certification")
    cover = set()
    for name, payload in render(base):
        target = DATA / "replays" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(payload)
        cover.add((name.split("/")[0], name.split("/")[1].rsplit("-", 2)[0]))
    missing = {
        (x["Group"], x["Action"]) for x in cert if not x["Action"].startswith("air ")
    } - cover
    assert not missing, missing
    # A fresh human bank replaces the discontinued mixed-floor replay.
    assert {
        ("air_bank", a + "_" + str(route) + "_" + str(side))
        for a in ("loft", "direct")
        for route in range(3)
        for side in (0, 2)
    } <= cover
    print(Counter(x for r in cert for x in list(r.values())[2:7]))


if __name__ == "__main__":
    report(Path(sys.argv[1]))
