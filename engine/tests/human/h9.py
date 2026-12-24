"""Read disjoint CX-H9 trial groups. All observer labels are post-play only."""

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, stdev


def rows(d, name):
    if not (d / (name + ".csv")).is_file():
        return
    with (d / (name + ".csv")).open() as f:
        yield from csv.DictReader(f)


def samples(root, tag, task, stem):
    for d in sorted(root.glob("results-*/" + tag + "/" + task + "/" + stem + "[0-9]*")):
        if not d.is_dir():
            continue
        games = {r["seed"]: r for r in rows(d, "plays")}
        for table in ("leads", "thrown", "path", "paired", "live_catch", "sighting"):
            for r in rows(d, table):
                games[r["seed"]][table] = r
        for r in rows(d, "routes"):
            g = games[r["seed"]]
            if r["choice"] == "21" and r["active"] == "1":
                g.setdefault("pursuit", []).append(r)
            if "leads" in g and g["leads"]["receiver"] == r["id"]:
                g.setdefault("motion", []).append(r)
        for g in games.values():
            g["ok"] = int(g["end"] == "target")
            g["untouched"] = (
                g["end"] == "loose" and g.get("path", {}).get("first") == "none"
            )
            if "leads" in g:
                lead = g["leads"]
                track = g.get("motion", [])
                live = [r for r in track if int(r["ms"]) >= int(lead["release"])]
                g["respond"] = any(
                    r["choice"] == "21" and r["active"] == "1" for r in live
                )
                g["avoid"] = bool(
                    live and int(live[-1]["avoid_ms"]) > int(live[0]["avoid_ms"])
                )
                g["knew"] = (
                    int(lead["delivery"]) >= 0 or float(g["paired"]["first_ms"]) >= 0
                )
            yield g


def source(root, task, stem, version):
    # H9 is the ball-only control. Correct only the release-tick artefacts
    # in a separate view so the untouched baseline remains reproducible.
    folder = root / ("new" if version == "final" else "old")
    tag = "H8" if version == "H8" else "H9"
    batch = {g["seed"]: g for g in samples(folder, tag, task, stem)}
    if version == "corrected":
        broken = {
            i for i, g in batch.items() if g.get("path", {}).get("flight_ms") == "0"
        }
        fixed = set()
        for r in samples(root / "repair", tag, task, stem):
            key = r["seed"]
            before = batch[key]
            assert before["path"]["flight_ms"] == "0"
            # Preserve the original forecast. Only follow the launch
            # through the corrected flight, checking the full release state.
            for col in ("ms", "arc", "distance"):
                assert before["thrown"][col] == r["thrown"][col]
            for col in ("x", "y", "z", "vx", "vy", "vz", "spin_x", "spin_y", "spin_z"):
                assert before["paired"][col] == r["paired"][col]
            r["thrown"] = before["thrown"]
            batch[key] = r
            fixed.add(key)
        assert fixed == broken, (task, broken - fixed)
    return batch


def movement(g):
    # A decision label alone does not tell us whether the action executed.
    for t in g.get("motion", []):
        if (
            t["choice"] != "21"
            or t["active"] != "1"
            or int(t["ms"]) < int(g["leads"]["release"])
        ):
            continue
        toward = sum(
            (float(t["aim_" + k]) - float(t[k])) * float(t["v" + k]) for k in "xy"
        )
        if toward > 0 or t["palm"] == "1":
            return True
    return False


def write(name, cols, values):
    with (out / (name + ".csv")).open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols.split())
        for row in values:
            w.writerow(round(v, 6) if type(v) == float else v for v in row)


def fit(root):
    cells = defaultdict(list)
    for mode in (0, 1):
        batch = source(root, "fit*", "training" if mode else "train", "corrected")
        assert len(batch) == (192 if mode else 576)
        for r in batch.values():
            if "leads" not in r:
                continue
            l = r["leads"]
            cells[mode, int(l["route"]), int(l["delivery"]) >= 0].append(movement(r))
    rates = []
    for i in (0, 1):
        group = [
            v
            for (mode, route, heard), values in cells.items()
            if i == route
            for v in values
        ]
        rates.append(mean(group))
    write(
        "fit",
        "other_outlet assigned heard throws moved response",
        [(*k, len(v), sum(v), mean(v)) for k, v in sorted(cells.items())],
    )
    f = Path("engine/rules/expectations-v1.txt")
    lines = [list(map(float, r.split())) for r in f.read_text().splitlines()]
    for i in (0, 1):
        assert lines[i][3] == rates[i]
        assert lines[i + 2] == [mean(cells[i, r, h]) for r in (0, 1) for h in (0, 1)]


def classify(g):
    p, l = g["path"], g["leads"]
    if int(p["flight_ms"]) == 0:
        return "release_tick"
    if not g["knew"]:
        return "unaware"
    if g["avoid"]:
        return "opponent_steer"
    if float(p["actual_ms"]) < 0:
        return "shortfall"
    tr = [
        r
        for r in g.get("motion", [])
        if 0
        <= int(r["ms"]) - int(l["release"])
        <= min(float(p["aim_ms"]), float(p["flight_ms"]))
    ]
    if not tr or tr[-1]["choice"] != "21":
        return "other_job"
    return "failed_meet"


def misses(batch, version, label):
    for g in batch.values():
        if not g["untouched"]:
            continue
        p, l = g["path"], g["leads"]
        yield (
            version,
            label,
            g["seed"],
            l["receiver"],
            l["signal"],
            l["delivery"],
            l["release"],
            g["paired"]["first_ms"],
            round(float(p["aim_ms"])),
            p["flight_ms"],
            round(float(p["actual_ms"]), 1),
            int(g["respond"]),
            int(g["avoid"]),
            classify(g),
        )


def summary(a):
    thrown = [g for g in a if "thrown" in g]
    return (
        len(a),
        len(thrown),
        sum(x["ok"] for x in a),
        sum(x["untouched"] for x in a),
        sum(g["end"] == "drive_clock" for g in a),
        100 * mean(float(g["thrown"]["belief"]) for g in thrown) if thrown else "",
        100 * mean(g["ok"] for g in thrown) if thrown else "",
    )


def short(root, tags):
    trace = []
    for tag in tags:
        for task in ["short", "reproduce"]:
            for g in source(root, task, "dev", tag).values():
                if int(g["seed"]) not in (920003, 920027, 920039, 850003):
                    continue
                l, p, c = g["leads"], g["path"], g["live_catch"]
                trace.append(
                    [
                        tag,
                        g["seed"],
                        l["signal"],
                        l["delivery"],
                        l["release"],
                        g["paired"]["first_ms"],
                        l["fx"],
                        l["tx"],
                        p["man_x"],
                        p["ball_x"],
                        c["left_m"],
                        c["right_m"],
                        c["window_m"],
                        c["first"],
                        c["outcome"],
                    ]
                )
    write(
        "short",
        "build seed signal_ms heard_ms launch_ms sight_after_launch_ms forecast_x aim_x receiver_x ball_x left_m right_m window_m first outcome",
        trace,
    )


def paired(a, b, what):
    assert a.keys() == b.keys() and a

    def count(g):
        return int(g["untouched"] if what == "untouched" else g["end"] == what)

    v = [count(b[i]) - count(a[i]) for i in a]
    d = 100 * mean(v)
    se = 100 * stdev(v) / len(v) ** 0.5
    return [
        what,
        len(a),
        sum(map(count, a.values())),
        sum(map(count, b.values())),
        v.count(1),
        v.count(-1),
        d,
        d - 1.96 * se,
        d + 1.96 * se,
    ]


def pl1(g):
    # Include non-releases in the start denominator.
    index = (int(g["seed"]) - 1) % 10000 % 12
    return index % 3, (1 + index // 3) * 5


def grade(root, final):
    tags = ["H8", "ball"] + (["final"] if final else [])
    short(root, tags)
    results = []
    logs = []
    gates = []
    outcomes = []
    calls = []
    contests = []
    cols = (
        "starts throws caught untouched expired mean_believed_pct caught_per_throw_pct"
    )
    for task, stem, n in [
        ("old*", "open", 240),
        ("live*", "open", 480),
        ("pl*", "pl", 1152),
        ("lob", "power", 288),
        ("reproduce", "dev", 288),
        ("short", "dev", 288),
        ("lead", "pl2", 288),
        ("lead", "TL1", 336),
        ("lead", "solo", 400),
        ("cal", "cal", 960),
        ("tl", "TL1", 336),
        ("tl", "T2", 360),
        ("tl2", "TL2S", 336),
        ("tl", "solo", 400),
    ]:
        label = task.strip("*") + "_" + stem
        control = task in ("lead", "old*", "short", "reproduce")
        builds = (
            (["H8"] if control else [])
            + ["ball"]
            + (["corrected"] if stem == "open" else [])
            + (["final"] if final else [])
        )
        batches = {}
        for tag in builds:
            b = source(root, task, stem, tag)
            assert len(b) == n, (label, tag, len(b))
            batches[tag] = b
            a = list(b.values())
            results.append([label, tag, "all", "all", *summary(a)])
            outcomes.extend(
                [label, tag, key, val]
                for key, val in sorted(Counter(g["end"] for g in a).items())
            )
            if stem == "open":
                logs.extend(misses(b, tag, label))
            if stem == "open":
                counts = Counter(
                    (classify(g), int(g["leads"]["delivery"]) >= 0)
                    for g in a
                    if g["untouched"]
                )
                contests.extend((label, tag, *k, v) for k, v in sorted(counts.items()))
            if task in ("pl*", "reproduce", "short"):
                for zero in (True, False):
                    subset = [
                        g
                        for g in a
                        if pl1(g) == (2, 5)
                        and "leads" in g
                        and (int(g["leads"]["signal"]) == 0) == zero
                    ]
                    calls.append(
                        (label, tag, "zero" if zero else "later", *summary(subset))
                    )
                for route in range(3):
                    for gap in (0, 5, 10, 15, 20):
                        group = [
                            g
                            for g in a
                            if pl1(g)[0] == route and (not gap or pl1(g)[1] == gap)
                        ]
                        results.append(
                            [label, tag, route, gap or "all", *summary(group)]
                        )
            if task == "lob":
                for arc in "012":
                    group = [g for g in a if g.get("thrown", {}).get("arc") == arc]
                    if group:
                        results.append(
                            [label, tag, "arc" + arc, "all", *summary(group)]
                        )
        if not final or control or task == "lob":
            continue
        for tag in builds[:-1]:
            a, b = batches[tag], batches["final"]
            if task == "pl*":
                for keep in (True, False):
                    select = lambda v, keep=keep: {
                        i: g for i, g in v.items() if (pl1(g) == (2, 5)) == keep
                    }
                    gates.append(
                        [
                            "called5" if keep else "rest",
                            tag,
                            *paired(select(a), select(b), "target"),
                        ]
                    )
            else:
                metric = {"open": "untouched", "cal": "target", "solo": "goal"}.get(
                    stem, "tackle"
                )
                gates.append([label, tag, *paired(a, b, metric)])
    write("calls", "bank build signal " + cols, calls)
    write("causes", "bank build class heard count", contests)
    write("sample", "bank build route start_m " + cols, results)
    write("endings", "bank build result n", outcomes)
    write(
        "untouched",
        "build bank seed receiver signal_ms heard_ms release_ms saw_after_ms forecast_ms flight_ms best_spare_ms meet_active opponent_steer class",
        logs,
    )
    if final:
        write(
            "paired",
            "bank control metric n control_count final_count added removed delta_pp low95_pp high95_pp",
            gates,
        )


def displacement(root):
    # Conditional on an actual response. Reconstruct the thrower's
    # projected receiver at release by subtracting his expected coasting
    # during flight. No ball result, impact or catch enters this fit.
    from math import hypot

    for i, stem in enumerate(("train", "training")):
        differences = []
        for g in source(root, "fit*", stem, "corrected").values():
            if "thrown" not in g or not movement(g):
                continue
            l, p = g["leads"], g["paired"]
            dx, dy = [float(l["t" + k]) - float(p[k]) for k in "xy"]

            def perp(z, dx=dx, dy=dy):
                return (dx * z[1] - dy * z[0]) / hypot(dx, dy)

            dp = perp(
                [
                    float(l["initial_" + j])
                    - float(l["f" + j])
                    + float(p["flight_s"]) * float(l["v" + j])
                    for j in "xy"
                ]
            )
            dv = perp([float(l["release_v" + j]) - float(l["v" + j]) for j in "xy"])
            differences.append((dp, dv))
        x, y = zip(*differences)
        from statistics import covariance

        yield i, len(x), mean(x), stdev(x), mean(y), stdev(y), covariance(x, y)


def release_exits(root):
    report = []
    for tag in ("ball", "final"):
        a = source(root, "reproduce", "dev", tag)
        if tag == "ball":
            selected = {i for i, g in a.items() if g["end"] == "drive_clock"}
        for d in (root / ("old" if tag == "ball" else "new")).glob(
            "results-*/H9/reproduce/dev*/search.csv"
        ):
            records = defaultdict(list)
            for row in rows(d.parent, "search"):
                i = row["seed"]
                if i in selected:
                    records[i].append(row)
            for i, z in sorted(records.items()):
                g = a[i]
                report.append(
                    [
                        tag,
                        i,
                        *pl1(g),
                        g["end"],
                        g["ms"],
                        len(z),
                        max(int(t["options"]) for t in z),
                        max(int(t["passes"]) for t in z),
                    ]
                )
    write(
        "expired",
        "build seed route gap_m end end_ms reads max_options max_passes",
        report,
    )


def costs(folder):
    from statistics import median

    data = []
    for fixture in ("base", "front"):
        times = []
        for tag in ("log0", "rerun"):
            files = sorted(folder.glob(f"retest-{tag}-{fixture}-*.csv"))
            assert len(files) == 3
            data0 = [next(rows(d.parent, d.stem)) for d in files]
            times.append([float(t["cpu_s"]) for t in data0])
        data.append(
            [
                fixture,
                data0[0]["seconds"],
                *times[0],
                *times[1],
                median(times[0]),
                median(times[1]),
                median(times[1]) / median(times[0]),
            ]
        )
    write(
        "cpu",
        "fixture simulated_s control1 control2 control3 final1 final2 final3 control_median_s final_median_s ratio",
        data,
    )


def review(root):
    """Compare the executed pursuits, without the observer feeding the model."""
    races, free, prior = [], [], []
    for version in ("ball", "final"):
        dispatch = defaultdict(list)
        for g in source(root, "live*", "open", version).values():
            if "thrown" not in g:
                continue
            l = g["leads"]
            t = int(l["release"])
            own = set()
            other = set()
            for r in g.get("pursuit", ()):
                if int(r["ms"]) >= t:
                    (own if r["id"] == l["receiver"] else other).add(r["ms"])
            group = (
                "both"
                if own & other
                else "sequential"
                if own and other
                else "intended"
                if own
                else "other"
                if other
                else "neither"
            )
            dispatch[group].append(g)
        for group, a in sorted(dispatch.items()):
            races.append(
                [
                    version,
                    group,
                    len(a),
                    sum(g["ok"] for g in a),
                    sum(g["end"] == "other" for g in a),
                    sum(g["untouched"] for g in a),
                    sum(g["end"] == "loose" for g in a),
                    mean(float(g["thrown"]["belief"]) for g in a),
                ]
            )
        for g in source(root, "pl*", "pl", version).values():
            if pl1(g) != (1, 5) or g["ok"] or "thrown" not in g:
                continue
            p, l, c = g["path"], g["leads"], g["live_catch"]
            free.append(
                [
                    version,
                    g["seed"],
                    l["signal"],
                    l["delivery"],
                    l["release"],
                    g["paired"]["first_ms"],
                    p["aim_ms"],
                    p["actual_ms"],
                    p["man_x"],
                    p["ball_x"],
                    c["first"],
                    c["outcome"],
                ]
            )
    write(
        "pursuit", "build active_meet throws target other untouched loose belief", races
    )
    write(
        "free5",
        "build seed signal_ms heard_ms launch_ms first_sight_ms forecast_ms best_spare_ms man_x ball_x first outcome",
        free,
    )
    for d in sorted((root / "prior").glob("*/plays.csv")):
        for key in ("commit", "spells"):
            for r in rows(d.parent, key):
                prior.append((key, r))
    result = []
    for k, label, select, event in [
        ("commit", "finish", lambda r: True, "finish"),
        ("commit", "strip_given_finish", lambda r: r["finish"] == "1", "strip"),
        ("spells", "near_tackle", lambda r: r["deep"] == "0", "tackle"),
        ("spells", "near_strip", lambda r: r["deep"] == "0", "strip"),
        ("spells", "deep_tackle", lambda r: r["deep"] == "1", "tackle"),
        ("spells", "deep_strip", lambda r: r["deep"] == "1", "strip"),
    ]:
        a = [int(r[event]) for key, r in prior if key == k and select(r)]
        result.append((label, sum(a), len(a), mean(a)))
    write("prior_check", "column events observations rate", result)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    out = Path("audit/native/cx/h9")
    if len(sys.argv) > 2:
        out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    fit(root)
    grade(root, (root / "new").exists())
    if (root / "new").exists():
        release_exits(root)
        review(root)
    drift = list(displacement(root))
    write(
        "displacement",
        "other_outlet responses mean_m sd_m mean_mps sd_mps covariance",
        drift,
    )
    table = Path("engine/rules/expectations-v1.txt").read_text().splitlines()
    for i, r in enumerate(drift):
        assert list(map(float, table[i + 4].split())) == [r[3], r[5], r[6]]
    if (root.parent / "retest-rerun-front-3.csv").is_file():
        costs(root.parent)
