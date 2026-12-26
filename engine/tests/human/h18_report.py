"""Reduce H18 motor tests. Run at the repo root with BUILD [paired-artifacts-root]."""

import csv
import gzip
import statistics as st
import sys
from collections import Counter, defaultdict
from pathlib import Path

root = Path("audit/native/cx/h18")
root.mkdir(exist_ok=True)
build = Path(sys.argv[1])


def read(file):
    with gzip.open(file, "rt") if file.suffix == ".gz" else file.open() as stream:
        return list(csv.DictReader(stream))


def dump(name, fields, rows):
    with (root / (name + ".csv")).open("w", newline="") as out:
        data = csv.writer(out, lineterminator="\n")
        data.writerow(fields.split())
        data.writerows(rows)


def archive(folder, stem):
    path = build / folder / (stem + ".csv")
    (root / (stem + ".csv.gz")).write_bytes(gzip.compress(path.read_bytes(), mtime=0))
    return read(path)


def groups(rows, fields):
    result = defaultdict(list)
    for row in rows:
        result[tuple(row[k] for k in fields.split())].append(row)
    return sorted(result.items())


def tally(rows, key):
    return sum(int(row[key]) for row in rows)


def present(rows, key):
    return sum(int(row[key]) >= 0 for row in rows)


def count(rows, field):
    return " ".join(
        f"{k}={v}" for k, v in sorted(Counter(x[field] for x in rows).items())
    )


def med(rows, key):
    return round(st.median(float(row[key]) for row in rows), 4) if rows else ""


def regress(data):
    pairs = []

    def load(bank, fixture, test):
        directory = data / bank / fixture.split("_")[0]
        paths = [
            d
            for d in directory.iterdir()
            if (int(d.name) >= 10) == fixture.endswith("_lead")
        ]
        return {r["seed"]: r for d in paths for r in read(d / (test + ".csv"))}

    for fixture in "cal pl1 duo jog tl pair t2 solo tl_lead duo_lead jog_lead".split():
        what = (
            "goal"
            if fixture == "solo"
            else "tackle" if fixture.split("_")[0] in ("tl", "t2", "pair") else "target"
        )
        sides = []
        logs = []
        for bank in ["base", "front"]:
            starts = load(bank, fixture, "plays")
            logs.append(starts)
            heard = (
                load(bank, fixture, "caught") if fixture.startswith("jog") else starts
            )
            sides.append(
                [
                    heard.get(s, {}).get(
                        "outcome" if fixture.startswith("jog") else "end"
                    )
                    == what
                    for s in sorted(starts)
                ]
            )
        assert starts and logs[0].keys() == logs[1].keys()
        pairs.append(
            [
                fixture,
                what,
                len(starts),
                *map(sum, sides),
                round(100 * (sum(sides[1]) - sum(sides[0])) / len(starts), 3),
                sum(x != y for x, y in zip(*sides)),
                sum(logs[0][i] != logs[1][i] for i in starts),
            ]
        )
    dump(
        "regression",
        "test metric n base_ef1c2bd H18_ee6175a delta_pp changed_results changed_play_rows",
        pairs,
    )
    for test in ("tl", "pair", "t2", "duo", "jog", "pl1"):
        a, b = [load(bank, test, "plays") for bank in ("base", "front")]
        diff = []
        for seed in sorted(a):
            for field in a[seed]:
                if a[seed][field] != b[seed][field]:
                    diff.append([seed, field, a[seed][field], b[seed][field]])
        dump("diff_" + test, "seed field base_ef1c2bd H18_ee6175a", diff)
    costs = []
    for mode in ("base", "front"):
        times = [
            [float(read(data / f"{b}-{mode}-{i}.csv")[0]["cpu_s"]) for i in (1, 2, 3)]
            for b in ("old", "new")
        ]
        costs.append(
            [
                mode,
                *times[0],
                *times[1],
                round(st.median(times[1]) / st.median(times[0]), 4),
            ]
        )
    dump("cost", "fixture base_1 base_2 base_3 H18_1 H18_2 H18_3 ratio", costs)
    for tag, path in [("lead", "local/tl"), ("hosted", "front/tl")]:
        rows = [
            r for f in sorted((data / path).glob("*/lost_grips.csv")) for r in read(f)
        ]
        assert rows and all(r["reason"] for r in rows)
        dump("grips_" + tag, " ".join(rows[0]), [r.values() for r in rows])
        dump(
            "reasons_" + tag,
            "two reason n grounded falling last_force_N_median limit_N_median",
            [
                [
                    *k,
                    len(a),
                    tally(a, "grounded"),
                    tally(a, "falling"),
                    med(a, "last_load_N"),
                    med(a, "capacity_N"),
                ]
                for k, a in groups(rows, "two reason")
            ],
        )


def leftovers():
    clear = archive("abilities", "clearance")
    dump(
        "clearance_control",
        "exact control drill motion n secured gap_median_m failure_counts",
        [
            [
                *k,
                len(a),
                sum(r["result"] == "secured" for r in a),
                med(a, "closest"),
                count([x for x in a if x["result"] != "secured"], "result"),
            ]
            for k, a in groups(clear, "exact control drill motion")
        ],
    )
    save = archive("abilities", "saves")
    total = []
    for k, a in groups(save, "exact form"):
        held, parried, kept = [tally(a, v) for v in ("held", "parried", "saved")]
        assert all(int(x["held"]) + int(x["parried"]) <= int(x["saved"]) for x in a)
        total.append(
            [
                *k,
                len(a),
                tally(a, "on_frame"),
                tally(a, "palm"),
                held,
                parried,
                kept - held - parried,
                kept,
                tally(a, "goal"),
            ]
        )
    dump(
        "keeper",
        "exact form n on_frame palm held parried other_saved saved goal",
        total,
    )
    jumps = [
        x for x in read(build / "abilities/jump.csv") if x["action"] == "catch_release"
    ]
    clock = []
    for x in jumps:
        if x["result"] != "late_load":
            continue
        shortfall = int(x["catch_ms"]) - float(x["windup"])
        slack = int(x["landing"]) - int(x["slot"]) - shortfall
        assert shortfall > 0
        clock.append(
            [
                *[x[c] for c in "exact seed distance phase share tenths".split()],
                round(shortfall, 2),
                round(slack, 2),
            ]
        )
    dump(
        "shortfall",
        "exact seed distance phase share jump_tenths load_late_ms unused_until_landing_ms",
        clock,
    )
    dump(
        "jump",
        "exact phase n reasons",
        [[*k, len(a), count(a, "result")] for k, a in groups(jumps, "exact phase")],
    )


def stages(cases, fields, name):
    result = []
    for k, a in groups(cases, fields):
        downs = [r for r in a if r["tackle"] == "1"]
        dt = [int(r["down_ms"]) - int(r["touch_ms"]) for r in downs]
        result.append(
            [
                *k,
                len(a),
                present(a, "arrival_ms"),
                present(a, "touch_ms"),
                present(a, "attempt_ms"),
                present(a, "one_ms"),
                present(a, "two_ms"),
                sum(int(r["held_ms"]) > 0 for r in a),
                present(a, "down_ms"),
                len(downs),
                tally(a, "loose"),
                st.median(dt) if dt else "",
                med(downs, "post_touch_m"),
                med(downs, "spot_x"),
                med(downs, "spot_y"),
                count([x for x in a if not int(x["tackle"])], "result"),
            ]
        )
    dump(
        name,
        fields
        + " n controlled touched legal_attempt had_one had_two held grounded tackles loose median_touch_down_ms median_gain_m median_spot_x median_spot_y failures",
        result,
    )


def allowed(r):
    return not int(r["blocker_foul"]) and not int(r["breach"])


def free(r):
    return (
        not (int(r["tackle"]) or int(r["carrier_fell"]) or int(r["loose"]))
        and int(r["passed"])
        and int(r["held_ms"]) == 0
    )


def win(r):
    if r["goal"] != "-":
        return (
            allowed(r)
            if r["actor"] == "0"
            else int(r["breach"]) and not int(r["rusher_foul"])
        )
    return int(r["tackle"]) if r["actor"] == "0" else free(r)


def main():
    cases = archive("given", "contact")
    releases = archive("given", "releases")
    assert sum(int(x["releases"]) for x in cases) == len(releases)
    assert all(x["reason"] for x in releases)
    # Supplemental controls only add positive witnesses. Never call a failed
    # search an exclusion. Keep the unmodified primary certificate in contact.
    if (root / "outer.csv").exists():
        extra = {row["case"]: row for row in read(root / "outer.csv")}
        assert set(extra) == {x["case"] for x in cases if x["oracle"] == "unresolved"}
        for case in cases:
            row = extra.get(case["case"])
            if row and int(row["contact_ms"]) >= 0:
                case["oracle"] = "alternate"
                case["control"] = row["control"]
    tackles = [r for r in cases if r["goal"] == "-"]
    controls = [r for r in tackles if r["axis"] == "control"]
    stages(controls, "exact task", "stages")
    stages(
        [r for r in controls if int(r["case"]) < 72],
        "exact entry_angle initial_mps offset cue_ms",
        "entry",
    )
    stages(
        [r for r in controls if 74 <= int(r["case"]) < 263],
        "exact def_kg runner_kg entry_angle",
        "mass",
    )
    misses = [r for r in tackles if r["tackle"] == "0"]
    fields = "case exact seed task axis actor tenths oracle control result miss closest_m contact_mps step_ms arrival_ms touch_ms attempt_ms one_ms two_ms held_ms down_ms"
    dump("misses", fields, [[x[k] for k in fields.split()] for x in misses])
    dump(
        "reach",
        "exact oracle n touched tackled misses",
        [
            [
                *k,
                len(a),
                present(a, "touch_ms"),
                tally(a, "tackle"),
                count([r for r in a if r["tackle"] == "0"], "miss"),
            ]
            for k, a in groups(tackles, "exact oracle")
        ],
    )
    tests = [r for r in controls if 263 <= int(r["case"]) < 431]
    for _, a in groups(tests, "entry_angle side exact seed cue_ms"):
        base = next(r for r in a if r["task"] == "straight")
        for x in a:
            assert base["stream"] == x["stream"]
            x["lead"] = int(base["touch_ms"]) - int(x["cue_ms"])
            x["diff"] = round(float(x["exit_mps"]) - float(base["exit_mps"]), 4)
            x["live"] = int(x["move_at_touch"]) > 0
    times = []
    for k, a in groups(tests, "exact task cue_ms"):
        times.append(
            [
                *k,
                len(a),
                med(a, "lead"),
                tally(a, "move_started"),
                tally(a, "live"),
                sum(map(free, a)),
                tally(a, "tackle"),
                med([x for x in a if int(x["move_started"])], "speed_at_move"),
                med(a, "exit_mps"),
                med(a, "diff"),
                med(a, "support_m"),
                med([x for x in a if int(x["touch_ms"]) >= 0], "contact_security_N"),
                tally(a, "loose"),
                count(a, "result"),
            ]
        )
    dump(
        "answers",
        "exact task cue_ms n median_lead_to_plain_contact_ms started active_at_touch clear tackles speed_before exit speed_delta support_m security_at_touch_N loose outcomes",
        times,
    )
    blocks = [r for r in cases if r["goal"] != "-" and r["axis"] == "control"]
    for name, keys in [
        ("blocks", "exact goal task entry_angle def_kg runner_kg"),
        ("objectives", "exact goal task"),
    ]:
        rows = []
        for k, a in groups(blocks, keys):
            after = sum(int(x["foul_ms"]) >= int(x["fall_ms"]) >= 0 for x in a)
            rows.append(
                [
                    *k,
                    len(a),
                    sum(map(allowed, a)),
                    tally(a, "breach"),
                    tally(a, "blocker_foul"),
                    present(a, "foul_ms"),
                    after,
                    med(a, "block_longest_ms"),
                    med(a, "engaged_total_ms"),
                    med(a, "displacement_m"),
                    med(a, "final_displacement_m"),
                    med(a, "spot_gap_m"),
                ]
            )
        dump(
            name,
            keys
            + " n denied_no_blocker_foul breached blocker_foul either_foul first_foul_since_fall max_hold_median_ms total_hold_median_ms max_drift_m final_drift_m gap_to_goal_m",
            rows,
        )
    # The blocker can fall as well as the rusher. Keep the first observed
    # illegal action in each trial even if the objective is subsequently met.
    dump(
        "fouls",
        "exact goal offender site violations first_at_or_after_either_fall",
        [
            [*k, len(a), sum(int(x["foul_ms"]) >= int(x["fall_ms"]) >= 0 for x in a)]
            for k, a in groups(
                [x for x in blocks if int(x["foul_ms"]) >= 0],
                "exact goal foul_actor foul_site",
            )
        ],
    )
    dump(
        "force",
        "exact task n launch_before_touch no_longer_active active_at_first clean_passes groundings peak_load_median_N unsecured",
        [
            [
                *k,
                len(a),
                tally(a, "move_started"),
                sum(
                    int(x["move_started"]) and int(x["touch_ms"]) >= 0 and not x["live"]
                    for x in a
                ),
                tally(a, "live"),
                sum(map(free, a)),
                present(a, "down_ms"),
                med(a, "peak_load"),
                tally(a, "loose"),
            ]
            for k, a in groups(tests, "exact task")
        ],
    )
    rates = [r for r in cases if r["axis"] != "control"]
    summary = []
    bad = []
    for k, a in groups(rates, "exact axis actor"):
        changed = 0
        inv = 0
        plus = 0
        for seed, rows in groups(a, "seed goal task cue_ms entry_angle"):
            rows.sort(key=lambda r: int(r["tenths"]))
            assert len(rows) == 6

            def state(x):
                return tuple(x[key] for key in list(x)[19:])

            if len(set(map(state, rows))) > 1:
                changed += 1
            for x, y in zip(rows, rows[1:]):
                if win(y) > win(x):
                    plus += 1
                if win(y) < win(x):
                    inv += 1
                    bad.append(
                        [
                            *k,
                            *seed,
                            x["case"],
                            y["case"],
                            x["tenths"],
                            y["tenths"],
                            x["result"],
                            y["result"],
                            y["miss"],
                        ]
                    )
        summary.append(
            [
                *k,
                len(a) // 6,
                *[
                    sum(win(x) for x in group)
                    for _, group in sorted(
                        groups(a, "tenths"), key=lambda z: int(z[0][0])
                    )
                ],
                changed,
                plus,
                inv,
            ]
        )
    dump(
        "sweeps",
        "exact rating actor per_level win5 win6 win7 win8 win9 win10 changed_traces gains reversals",
        summary,
    )
    dump(
        "reversals",
        "exact rating actor seed goal task cue_ms angle before_case after_case before after result_before result_after stage",
        bad,
    )


def extras():
    pickup = read(build / "abilities/pickup.csv")
    lead = read(root.parent / "h17" / "lead" / "pickup.csv.gz")
    assert len(pickup) == len(lead)
    walk = []
    for tag, rows in [("H17_final", lead), ("H18", pickup)]:
        for limit in (2, 6):
            for k, a in groups(
                [row for row in rows if float(row["speed"]) <= limit],
                "perfect z_or_gait",
            ):
                walk.append(
                    [tag, limit, *k, len(a), sum(x["result"] == "secured" for x in a)]
                )
    dump("pickup", "bank max_roll_mps exact gait n secured", walk)
    advanced = root / "shoulder.csv.gz"
    if not advanced.exists():
        return
    probes = []
    for name, rows in [
        ("base", read(root / "clearance.csv.gz")),
        ("shoulder", read(advanced)),
        ("descent", read(root / "descent.csv.gz")),
    ]:
        for k, a in groups(rows, "exact drill control"):
            probes.append(
                [
                    name,
                    *k,
                    len(a),
                    sum(x["result"] == "secured" for x in a),
                    count(a, "result"),
                ]
            )
    dump("feed", "test exact drill control n secured outcomes", probes)
    dump(
        "release_style",
        "style exact phase n outcomes",
        [
            [label, *k, len(a), count(a, "result")]
            for label, rows in [
                ("overhand", read(build / "abilities/jump.csv")),
                ("touch", read(root / "touch.csv.gz")),
            ]
            for k, a in groups(
                [x for x in rows if x["action"] == "catch_release"], "exact phase"
            )
        ],
    )
    dump(
        "palm",
        "exact drill motion result site within facing n median_early_ms",
        [
            [*k, len(a), med(a, "early_ms")]
            for k, a in groups(
                [x for x in read(root / "palms.csv.gz") if x["control"] == "0"],
                "exact drill motion result site within facing",
            )
        ],
    )


if __name__ == "__main__":
    if len(sys.argv) > 2:
        regress(Path(sys.argv[2]))
    leftovers()
    main()
    extras()
