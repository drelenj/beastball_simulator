"""CX-6H. Join unchanged observer clocks. Compute thresholds offline only."""

from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
import csv
from math import hypot
import gzip
import io
import sys
from live_report import incidents, rows, save, k1
from prism0 import summarize


def archive(dest, name, records):
    with gzip.GzipFile(
        filename=str(dest / (name + ".csv.gz")), mode="wb", mtime=0
    ) as f:
        with io.TextIOWrapper(f, newline="") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=records[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(records)


def passing(p, name, tables, out):
    g = rows(p, "P1")
    arm = rows(p, "P1_arms")
    assert len(arm) == 4 * len(g) == 4 * 4704
    for a, b, c in zip(g, rows(p, "P1_catch"), arm[::4], strict=True):
        for key in ["seed", "warn"]:
            assert a[key] == b[key] == c[key]
        a.update(b)
        a["first_site"] = c["first"]
        assert int(a["complete"]) == (a["outcome"] == "secure")
        # CX-6G fixed-path two-palm oracle. Actual contacts can include
        # one-hand catches. Never infer reachability from the outcome.
        a["reachable"] = c["reachable"]
        a["oracle_lower_m"] = c["oracle_lower_m"]
        a["sample"] = name
    if name == "fixation":
        archive(out, "fixation_control", g)
    if name == "CX-6H":
        archive(out, "P1_full", g)
        archive(out, "P1_arms", arm)

    def stats(batch):
        n = len(batch)
        ok = [r for r in batch if int(r["reachable"])]
        hits = sum(int(r["complete"]) for r in ok)
        body = sum(r["first"] == "body" for r in batch)
        ready = [r for r in batch if int(r["active"])]
        return dict(
            sample=name,
            n=n,
            reachable=len(ok),
            catchable_share=len(ok) / n,
            secured_reachable=hits,
            rate=hits / len(ok) if ok else "",
            secured_all=sum(int(x["complete"]) for x in batch),
            overall=sum(int(x["complete"]) for x in batch) / n,
            body_first=body,
            body_share=body / n,
            hand_first=sum(r["first"] == "hand" for r in batch),
            heard=sum(int(x["heard"]) for x in batch),
            active=len(ready),
            margin_ms=median(float(x["margin_ms"]) for x in batch),
            active_margin_ms=(
                median(float(x["margin_ms"]) for x in ready) if ready else ""
            ),
            meet=sum(int(x["meet"]) for x in batch),
            no_commit=n - len(ready),
            sighted_set=sum(int(x["set"]) and int(x["sighted"]) for x in batch),
            late_active=sum(float(x["margin_ms"]) < 0 for x in ready),
        )

    for d in range(0, 41, 5):
        tables["distance"].append(
            dict(m=d or "all", **stats([x for x in g if not d or int(x["m"]) == d]))
        )
    for route in range(3):
        for away in (0, 1):
            for warn in (0, 1):
                cells = [
                    x
                    for x in g
                    if (int(x["route"]), int(x["away"]), int(x["warn"]))
                    == (route, away, warn)
                ]
                tables["routes"].append(
                    dict(route=route, away=away, warn=warn, **stats(cells))
                )
    for c in range(4, 11):
        grid = [
            x
            for x in g
            if int(x["m"]) <= 20
            and int(x["warn"])
            and not int(x["away"])
            and float(x["passing"]) == 0.7
            and float(x["catching"]) == c / 10
        ]
        assert len(grid) == 12
        tables["ratings"].append(dict(catching=c / 10, **stats(grid)))
        if c == 7:
            tables["gate_passes"].extend(grid)
            tables["heard_only"].append(stats([x for x in grid if x["heard"] == "1"]))
            if name == "CX-6H":
                z = stats(grid)
                tables["gates"].append(
                    dict(
                        lab="P1",
                        events=z["secured_reachable"],
                        n=z["reachable"],
                        rate=z["rate"],
                        criterion=">=0.90",
                        verdict="PASS" if z["rate"] and z["rate"] >= 0.90 else "MISS",
                    )
                )


def severity(p, label, out, tables):
    raw = rows(p, "strike_context")
    events = list(incidents(p, label))
    groups = defaultdict(list)
    # The D10 athletes are 200 kg, including the taller player. Check
    # the observer against an independent head-mass calculation.
    for x in raw:
        assert float(x["head_delta_v"]) == float(x["impulse_Ns"]) / (0.08 * 200)
        groups[x["seed"], *sorted([x["actor"], x["target"]])].append(x)
    for e in events:
        strikes = [
            r
            for r in groups[e["seed"], *sorted([e["actor"], e["target"]])]
            if int(e["start_ms"]) <= int(r["ms"]) <= int(e["end_ms"])
        ]
        for metric in ("impulse_Ns", "head_delta_v"):
            eligible = [
                float(x[metric])
                for x in strikes
                if int(e["team"]) or int(x["flagrant"])
            ]
            e["peak_" + metric] = max(eligible, default=0)
        assert int(e["flagrant"]) == any(int(x["flagrant"]) for x in strikes)
    for e in events:
        e["evidence"] = (
            "tracked"
            if int(e["seen"])
            else "radar near" if int(e["radar_near"]) else "none"
        )
        if e["striker_state"] in ("prone", "falling") and e["movement"] == "run":
            e["movement"] = e["striker_state"]
    tables["incidents"].extend(events)
    assert len(raw) == sum(int(x["contacts"]) for x in rows(p, "plays"))
    assert {
        int(x["seed"])
        for x in events
        if int(x["start_ms"]) == 0 and {x["target"], x["actor"]} == {"B:01", "B:11"}
    } == set(range(37, 43))
    for x in events:
        if int(x["start_ms"]) == 0:
            tables["initial"].append(x)
    archive(out, label + "_witnesses", raw)
    for key in ("state", "movement"):
        for k in sorted({e[key] for e in events}):
            g = [e for e in events if e[key] == k]
            tables["heads"].append(
                dict(
                    sample=label,
                    by=key,
                    category=k,
                    n=len(g),
                    teammate=sum(int(x["team"]) for x in g),
                    flagrant=sum(int(x["flagrant"]) for x in g),
                    tracked=sum(int(x["seen"]) for x in g),
                    anonymous_only=sum(
                        x["seen"] == "0" and x["radar_near"] == "1" for x in g
                    ),
                )
            )
    # Severity curves use peak per episode, not total impulse accumulated
    # across overlapping segment pairs and repeated 1 ms witnesses.
    drives = rows(p, "drives")
    assert not rows(p, "drive_heads"), "New contacts require grouping drive witnesses"
    for scenario, episodes, n in [("D10", events, 42), ("long", [], len(drives))]:
        for kind, limit in [("flagrant", 0.01), ("team", 0.02)]:
            for metric in ["impulse_Ns", "head_delta_v"]:
                vals = [e["peak_" + metric] for e in episodes if int(e[kind])]
                keys = dict(
                    sample=label, scenario=scenario, plays=n, kind=kind, metric=metric
                )
                if scenario == "D10" and label == "CX-6H" and metric == "impulse_Ns":
                    tables["gates"].append(
                        dict(
                            lab="D10 " + kind,
                            events=len(vals),
                            n=n,
                            rate=len(vals) / n,
                            criterion="<=" + str(limit),
                            verdict="PASS" if len(vals) / n <= limit else "MISS",
                        )
                    )
                minimum = None
                for x in [None, *sorted({0.0, *vals})]:
                    k = len(vals) if x is None else sum(i > x for i in vals)
                    rec = dict(
                        **keys,
                        strictly_above=x if x is not None else "all",
                        incidents=k,
                        rate=k / n,
                    )
                    tables["curves"].append(rec)
                    if minimum is None and k / n <= limit:
                        minimum = rec
                tables["thresholds"].append(
                    dict(
                        **minimum,
                        raw=len(vals),
                        zero=vals.count(0),
                        raw_rate=len(vals) / n,
                        limit=limit,
                    )
                )
    return events


def plays(p, label, tables, out):
    events = severity(p, label, out, tables)
    shots = rows(p, "shots")
    plays = rows(p, "plays")
    assert len(plays) == 42
    for file in ("passes", "leads", "live_arms", "live_catch", "drives"):
        tables[file].extend(dict(sample=label, **row) for row in rows(p, file))
    drives = rows(p, "drives")
    assert len({x["seed"] for x in drives}) == 16
    tables["long"].append(
        dict(
            sample=label,
            possessions=16,
            plays=len(drives),
            **{
                field: sum(int(x[field]) for x in drives)
                for field in ("tackle", "strip", "change", "arrows", "freezes")
            },
            heads=len(rows(p, "drive_heads")),
        )
    )
    traces = rows(p, "tracking")
    feedback = rows(p, "responses")
    for lead in rows(p, "leads"):

        def flight(row):
            return (
                row["seed"] == lead["seed"]
                and row.get("release", row.get("release_ms")) == lead["release"]
            )

        path = [r for r in traces if flight(r) and r["id"] == lead["receiver"]]
        decisions = [r for r in feedback if flight(r) and r["id"] == lead["receiver"]]
        catch = next(r for r in rows(p, "passes") if flight(r))
        replay = next(r for r in rows(p, "live_arms") if flight(r) and r["arm"] == "d")

        def offset(x, y):
            return hypot(float(x) - float(lead["tx"]), float(y) - float(lead["ty"]))

        tables["receivers"].append(
            dict(
                sample=label,
                seed=lead["seed"],
                release=lead["release"],
                target=lead["receiver"],
                route=lead["route"] if float(lead["eta"]) else "",
                delivered_lead_ms=(
                    int(lead["release"]) - int(lead["delivery"])
                    if int(lead["delivery"]) >= 0
                    else ""
                ),
                aim_from_forecast_m=(
                    offset(lead["fx"], lead["fy"]) if float(lead["eta"]) else ""
                ),
                aim_from_start_m=offset(lead["initial_x"], lead["initial_y"]),
                closest_xy_to_aim_m=min(
                    (offset(x["x"], x["y"]) for x in path), default=""
                ),
                meet_frames=sum(x["choice_name"] == "Meet" for x in path),
                tracked_frames=len(path),
                decisions=len(decisions),
                attempt_at_sample=catch["attempt"],
                set_margin_ms=catch["ready_margin_ms"],
                forecast_error_m=replay["belief_m"],
                oracle_lower_m=replay["oracle_lower_m"],
                reachable=replay["reachable"],
                outcome=catch["outcome"],
            )
        )
        tables["receiver_frames"].extend(dict(sample=label, **r) for r in path)
        tables["receiver_choices"].extend(dict(sample=label, **r) for r in decisions)
    for x in plays:
        ident = x["seed"]

        def select(g):
            return [r for r in g if r["seed"] == ident]

        attempts = select(shots)

        def saved(h):
            return sum(
                r["keeper_contact"] == h and r["outcome"] != "goal" for r in attempts
            )

        arcs = Counter(
            r["arc"] for r in select(rows(p, "launches")) if r["kind"] == "shot"
        )
        tables["plays"].append(
            dict(
                sample=label,
                **x,
                complete=sum(
                    r["outcome"].startswith("A:") for r in select(rows(p, "passes"))
                ),
                carries=sum(
                    r["type"] == "tackle" for r in select(rows(p, "predictions"))
                ),
                tackles=int(x["end"] == "tackle"),
                direct=arcs["0"],
                high=arcs["1"],
                bounce=arcs["2"],
                goals=sum(r["outcome"] == "goal" for r in attempts),
                hand=saved("hand"),
                body=saved("body"),
                dives=len(select(rows(p, "dives"))),
                lunges=len(select(rows(p, "lunges"))),
                head_incidents=len(select(events)),
                teammate=sum(int(e["team"]) for e in select(events)),
                flagrant_incidents=sum(int(e["flagrant"]) for e in select(events)),
            )
        )
    series = [r for r in tables["plays"] if r["sample"] == label]
    totals = {
        k: sum(int(x[k]) for x in series)
        for k in "passes complete carries tackles shots goals direct high bounce hand body dives lunges head_incidents teammate flagrant_incidents".split()
    }
    tables["summary"].append(
        dict(
            sample=label,
            n=len(series),
            **totals,
            save_rate=(totals["hand"] + totals["body"]) / totals["shots"],
            dives_per_play=totals["dives"] / len(series),
            lunges_per_play=totals["lunges"] / len(series),
        )
    )


def main(base, ledger, fix, final, out, *intermediate):
    out.mkdir(exist_ok=True, parents=True)
    tables = defaultdict(list)
    for root, name in [(base, "CX-6G"), (fix, "fixation"), (final, "CX-6H")]:
        passing(root, name, tables, out)
    for root, name in [(ledger, "CX-6G"), (final, "CX-6H")]:
        plays(root, name, tables, out)
        if name == "CX-6H":
            assert rows(ledger, "plays") == rows(base, "plays")
        for table in ("shots", "launches", "predictions"):
            tables["paired_" + table].extend(
                dict(sample=name, **x) for x in rows(root, table)
            )
    for path in (ledger, *intermediate, final):
        events = list(incidents(path, path.name))
        played = rows(path, "plays")
        assert len(played) == 42
        shots = [x for x in rows(path, "predictions") if x["type"] == "goal"]
        tables["steps"].append(
            dict(
                stage=path.name,
                plays=len(played),
                shots=len(shots),
                expected=sum(float(x["p"]) for x in shots),
                goals=sum(int(x["actual"]) for x in shots),
                dives=len(rows(path, "dives")),
                lunges=len(rows(path, "lunges")),
                total=len(events),
                team=sum(int(x["team"]) for x in events),
                flagrant=sum(int(x["flagrant"]) for x in events),
                by_dive=sum(x["movement"] == "dive" for x in events),
                by_forearm=sum(x["source"] == "6" for x in events),
            )
        )
    summarize(final)
    for root, name in [(base, "CX-6G"), (final, "CX-6H")]:
        maps = defaultdict(list)
        k1(root, maps)
        for key, g in maps.items():
            tables["K1_" + key].extend(dict(sample=name, **r) for r in g)
    for key in (
        "cost",
        "marginal",
        "M1",
        "precision",
        "forms",
        "motor",
        "fixation",
        "path_errors",
        "comparison",
        "outcomes",
        "values",
        "shots",
    ):
        tables[key] = rows(final, key)
    for name, data in tables.items():
        save(out, name, data)
    for gate in tables["gates"]:
        print(gate)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
