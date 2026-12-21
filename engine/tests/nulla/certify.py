"""Recompute CX-6R evidence from raw bench trials. CI checks reproducibility,
not whether a behavioural anchor has been met. See CX6R_CHECKPOINT.md."""

import csv
import gzip
import io
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

from clips import render

OLD = Path("audit/native/cx/nulla")
DATA = OLD.with_name("nulla-r")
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
    all_bank = read(base, "bank")
    assert len(all_bank) == 23400
    bank = [r for r in all_bank if float(r["catching"]) == 0.7]
    skill = [
        ["catching", "reachable", "window", "secure", "body", "forearm", "hand", "none"]
    ]
    for level in range(4, 11):
        attempts = [
            r
            for r in all_bank
            if r["arm"] == "3"
            and float(r["catching"]) == level / 10
            and int(r["reachable"])
        ]
        c = Counter(r["first"] for r in attempts)
        skill.append(
            [
                level / 10,
                len(attempts),
                c["window"],
                sum(int(r["secure"]) for r in attempts),
                c["body"],
                c["forearm"],
                c["hand"],
                c["none"],
            ]
        )
    assert len({r[1] for r in skill[1:]}) == 1
    yield "skill", skill
    assert len(bank) == 12600
    summary = [
        [
            "route",
            "mode",
            "n",
            "reachable",
            "front_plan",
            "window",
            "secure",
            "forearm",
            "solid_hand",
            "other_body",
            "none",
            "blocked_before_radial",
        ]
    ]
    for route in ("all", "0", "1", "2"):
        for mode in range(7):
            trials = [
                r
                for r in bank
                if int(r["arm"]) == mode and route in ("all", r["route"])
            ]
            ok = [r for r in trials if int(r["reachable"])]
            c = Counter(r["first"] for r in ok)
            summary.append(
                [
                    route,
                    mode,
                    len(trials),
                    len(ok),
                    sum(int(r["front_plan"]) for r in ok),
                    c["window"],
                    sum(int(r["secure"]) for r in ok),
                    c["forearm"],
                    c["hand"],
                    c["body"],
                    c["none"],
                    sum(0 <= int(r["at_ms"]) < int(r["oracle_ms"]) for r in ok),
                ]
            )
    assert len({row[3] for row in summary[1:8]}) == 1
    N, secured = summary[4][3], summary[4][6]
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

    table.append(
        [
            "ball",
            "p50 bank",
            verdict(summary[4][5] == N),
            verdict(summary[5][5] == N),
            law("Catching"),
            verdict(increasing([r[3] for r in skill[1:]])),
            NA,
            f"{secured}/{N} secured. {summary[5][5]} centred windows. See first touches in catch.csv",
        ]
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
    t2 = {
        round(float(x["ta"]), 1): float(x["hit_rate"])
        for x in read(DATA, "T2")
        if float(x["share"]) == 1
        and float(x["lateral_mps"]) == 0
        and float(x["range_m"]) == 25
    }
    assert len(read(base, "toe")) == 61 and len(read(base, "reaim")) == 122
    impact = [["first", "n", "pre_radial", "after_floor", "no_front_solution"]]
    for first in ("window", "forearm", "hand", "body", "none"):
        members = [
            r
            for r in bank
            if r["arm"] == "3" and int(r["reachable"]) and r["first"] == first
        ]
        impact.append(
            [
                first,
                len(members),
                sum(0 <= int(r["at_ms"]) < int(r["oracle_ms"]) for r in members),
                sum(0 <= int(r["first_floor"]) <= int(r["at_ms"]) for r in members),
                sum(not int(r["front_plan"]) for r in members),
            ]
        )
    yield "interference", impact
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
            *[i / 10 for i in range(4, 11)],
        ]
    ]
    target = read(base, "target")
    movement = read(base, "motion")
    anchors = {
        "sprint": all(
            abs(float(row["t90"]) / 1.16 - 1) <= 0.05
            and abs(float(row["x90"]) / 15.8 - 1) <= 0.05
            and abs(float(row["fifty_s"]) / 3.7 - 1) <= 0.05
            for row in movement
        ),
        "accelerate": all(
            5 <= float(r["pass_m"]) <= 25 and float(r["lead_m"]) >= 0.5
            for r in movement
        ),
        "brake": all(
            abs(float(r["stop_s"]) / 0.72 - 1) <= 0.05
            and abs(float(r["stop_m"]) / 8.1 - 1) <= 0.05
            for r in movement
        ),
        "turn": all(abs(float(r["radius"]) / 14.8 - 1) <= 0.05 for r in movement),
        "cut": all(float(r["cut_s"]) < 1.2 for r in movement),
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
            assert [float(r["rating"]) for r in data] == [i / 10 for i in range(4, 11)]
            inc = True
            metric = "metric"
            if n in ("straight", "curve") or group == "tackling" and n == "cut":
                metric = "approach ms"
                values = [
                    sum(
                        (int(t["attempt_ms"]) if int(t["attempt_ms"]) >= 0 else 4000)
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
                    *values,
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
                    abs(float(r["metric"]) - 3) < 0.09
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
                evidence += ". T2 at 25 m. Withdrawn 20 m row follows"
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
                evidence = f"{rep['anchor_yes']}/1024 retained past 1580 ms"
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
                for i in range(4, 11)
            ]
            anchor = verdict(increasing(counts) and counts[-1] > counts[0])
            evidence = "Escapes of 36 by technique " + " ".join(map(str, counts))
            if n == "stiff_arm":
                precision = law("force", "delay")
        if n == "avoidance":
            witnesses = read(base, "avoid")
            assert len(witnesses) == 84 and all(
                int(x["oracle_angle"]) > 0 for x in witnesses
            )
            optimum = verdict(
                all(
                    int(x["passed"]) and not int(x["contact"])
                    for x in witnesses
                    if float(x["rating"]) == 1
                )
            )
        if n == "release":
            precision = verdict(
                all(
                    abs(float(r["bias"])) < 4 / math.sqrt(1536)
                    and abs(float(r["ratio"]) - 1) <= 0.08
                    for r in rows
                )
            )
            optimum = NA
            anchor = verdict(
                all(
                    increasing([float(x["metric"]) for x in sub[b, "BowAccuracy"]])
                    for b in "012"
                )
            )
            evidence = f"{rep['anchor_yes']}/1536 in band, p50"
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
    yield "catch", summary
    yield "tackles", comparisons


RAW = "reaim jar ceiling delayed dive_wrap toe avoid air air_trials approach arrows bank blocks engagement escape exchanges frames motion noise runs target".split()


def compare(name, observed, expected):
    if observed == expected:
        return
    for i, (a, b) in enumerate(
        zip(
            csv.reader(io.StringIO(observed)),
            csv.reader(io.StringIO(expected)),
            strict=True,
        ),
        1,
    ):
        for j, (x, y) in enumerate(zip(a, b, strict=True), 1):
            if x == y:
                continue
            try:
                ok = math.isclose(float(x), float(y), rel_tol=1e-7, abs_tol=1e-7)
            except ValueError:
                ok = False
            assert ok, (name, i, j, x, y)


def main(base, record):
    for name in RAW:
        dst = DATA / "raw" / f"{name}.csv.gz"
        raw = (base / f"{name}.csv").read_text()
        if record:
            dst.parent.mkdir(exist_ok=True)
            dst.write_bytes(gzip.compress(raw.encode(), mtime=0))
        else:
            compare(name, raw, gzip.decompress(dst.read_bytes()).decode())
    tables = dict(tabulate(base))
    cert = tables["certification"]
    old = {
        (row["Group"], row["Action"]): row
        for row in read(DATA.parent / "nulla", "certification")
    }
    changes = [cert[0]]
    for row in cert[1:]:
        prior = old.pop(tuple(row[:2]), {})
        cells = [
            f"{prior.get(label, 'NEW')} -> {value}"
            for label, value in zip(cert[0][2:7], row[2:7], strict=True)
        ]
        changes.append([*row[:2], *cells, row[-1]])
    assert not old, "a CX-6N action was omitted"
    tables["changes"] = changes
    for name, rows in tables.items():
        dst = DATA / (name + ".csv")
        if record:
            dst.write_text(write(rows))
        else:
            compare(name, write(rows), dst.read_text())
    assert len({tuple(r[:2]) for r in cert}) == len(cert)
    assert len(cert) == 101 and len({r[0] for r in cert[1:]}) == 12
    if record:
        md = [
            "# OWNER BRIEFING",
            "",
            "1. The table records the scripted action checks.",
            "2. Each row can be reproduced from the frozen trials.",
            "3. A pass covers the measured fixture and observable only.",
            "4. Any failure leaves that action open. NOT POSSIBLE indicates a missing comparison, including an unspecified anchor.",
            "5. Review the [checkpoint](../CX6R_CHECKPOINT.md) before advancing a rung.",
            "",
            "## Certification evidence",
            "",
            "The five columns test the motor outcome, a best-case reference, technique noise, ordered rating sweeps and the specified anchor. [Raw trials](raw) and [ordering by axis](ordering.csv) give the denominators and intermediate values.",
            "",
        ]
        for i, r in enumerate(cert):
            md.append("| " + " | ".join(map(str, r)) + " |")
            if i == 0:
                md.append("|" + "---|" * len(r))
        (DATA / "CERTIFICATION.md").write_text("\n".join(md) + "\n")
    import json

    clips = Counter()
    for name, data in render(base):
        dst = DATA / "replays" / name
        if record:
            dst.parent.mkdir(exist_ok=True, parents=True)
            dst.write_text(data + "\n")
        else:
            old = json.loads(dst.read_text())
            new = json.loads(data)
            assert old["source"] == new["source"]
            assert [r["t_ms"] for r in old["trace"]] == [
                r["t_ms"] for r in new["trace"]
            ]
            assert all(
                "gaze" in a and "intent" in a
                for r in old["trace"]
                for a in r["players"].values()
            )
        clips[name.split("/")[0]] += 1
    assert {row[0] for row in cert[1:]} <= set(clips)
    assert min(clips.values()) >= 12
    print(len(cert) - 1, "checks", clips)
    print(Counter(x for r in cert[1:] for x in r[2:7]))


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2:] == ["--record"])
