"""Offline tables from checked 50d records and the 51 runs."""

import gzip
import json
from collections import Counter, defaultdict
from statistics import mean
from pathlib import Path
from math import hypot

from audit.native.atlas50d.report import cohort, report_cards, rate, table, se
from audit.native.atlas50d.revision import report as prev
from .ablate import drop

ROOT = Path(__file__).parent


def games(arm, n):
    for seed in range(1, n + 1):
        if arm in ("PC7", "PC8"):
            old = prev.load(arm, seed)
            timing = ROOT / ("timing" + arm[-1]) / f"{seed}.json.gz"
            g = json.load(gzip.open(timing))
            for k in (*prev.KEYS, "box_score", "play_calls", "invariants", "status"):
                assert g[k] == old[k], (arm, seed, k)
            yield g
        else:
            g = json.load(gzip.open(ROOT / arm / f"{seed}.json.gz"))
            assert (g["status"], g["invariants"]) == ("final", "passed")
            yield g


def lines(data):
    print("## RB-3.50d game ledger\n")
    table(
        "Config/Seed/Score/Actors/Called plays/Decisions/Wall s/Decisions per s/Possessions/PPP/Completed passes/INT/Turnovers/Minor fouls/Snap violations",
        [prev.summarize(g) for gs in data.values() for g in gs if "decisions" in g],
    )
    print("## Pass and possession counts\n")
    result = []
    for name, gs in data.items():
        for g in gs:
            t = g["box_score"]["teams"]

            def total(k):
                return sum(x[k] for x in t)

            n = total("possessions")
            ps = g["observations"]["passes"]
            violations = (
                sum(e["event"] == "snap_violation" for e in g.get("official", ())) if "official" in g else "—"
            )
            result.append(
                [
                    name,
                    g["seed"],
                    f"{g['score']['A']}–{g['score']['B']}",
                    len(g["play_calls"]),
                    n,
                    round(total("points") / n, 3),
                    len(ps),
                    sum(x["complete"] for x in ps),
                    total("passes_attempted"),
                    total("passes_completed"),
                    total("drops"),
                    total("interceptions_thrown"),
                    total("turnovers"),
                    total("minor_fouls"),
                    violations,
                    round(g["wall"], 1),
                ]
            )
    table(
        "Arm/Seed/Score/Calls/Poss/PPP/Live passes/Complete/Box attempts/Box complete/Drops/INT/TO/Minor fouls/Snap violations/Wall s",
        result,
    )
    print(
        "Both teams combined. Box attempts include restarts. Live passes exclude restarts and exchanges. TO includes score restarts. A dash means the observer did not collect the event stream.\n"
    )


def turnovers(data):
    totals = {
        (arm, g["seed"]): sum((Counter(t["turnovers_by_type"]) for t in g["box_score"]["teams"]), Counter())
        for arm, gs in data.items()
        for g in gs
    }
    print("## Box turnover types across both teams\n")
    keys = sorted(set().union(*totals.values()))
    table("Arm/Seed/" + "/".join(keys), [[arm, i, *(c[k] for k in keys)] for (arm, i), c in totals.items()])
    rows = []
    for arm, gs in data.items():
        if arm == "PC7":
            continue
        ref = "PC8" if arm.startswith("minus_") else "PC7"
        for k in keys:
            x = [totals[ref, g["seed"]][k] for g in gs]
            y = [totals[arm, g["seed"]][k] for g in gs]
            rows.append([arm, ref, k, len(x), se(x), se(y), se([b - a for a, b in zip(x, y)])])
    table("Arm/Reference/Type/Games/Reference ± SE/Arm ± SE/Paired change ± SE", rows)


def bands(data):
    print(
        "## Pass distance\n\nFirst control by another teammate before a terminal event. Distance is the thrower’s release to the target at that instant. Each cell gives completions, attempts and rate.\n"
    )
    groups = defaultdict(lambda: defaultdict(list))
    for arm, gs in data.items():
        for g in gs:
            for p in g["observations"]["passes"]:
                k = int(p["length"] // 5) if p["length"] is not None else -1
                groups[k][arm].append(p["complete"])
    table(
        "Metres/" + "/".join(data),
        [
            (f"{k * 5}–{k * 5 + 5}" if k >= 0 else "Unknown", *(rate(sum(row[a]), len(row[a])) for a in data))
            for k, row in sorted(groups.items())
        ],
    )


def exchanges(data):
    print(
        "## Exchanges\n\nCounts show completions over starts joined on command ID. Bands use the relative passing velocity at the start divided by the runner’s own top speed.\n"
    )
    rows = []
    for arm, gs in data.items():
        for kind in ("planned", "coordinated", "opportunity"):
            speed = defaultdict(list)
            for g in gs:
                complete = {e["command_id"] for e in g["read_handoff"] if e["event"] == "handoff_complete"}
                for e in g["read_handoff"]:
                    if e["event"] != "handoff_start" or e.get("kind") != kind:
                        continue
                    rel, top = e.get("relative_past_mps"), e.get("receiver_top_speed")
                    k = (
                        4
                        if rel is None or not top
                        else int(rel >= 0) + int(rel >= 0.25 * top) + int(rel >= 0.5 * top)
                    )
                    speed[k].append(e["command_id"] in complete)
            all_events = sum(speed.values(), [])
            rows.append(
                [
                    arm,
                    kind,
                    rate(sum(all_events), len(all_events)) if all_events else "0 of 0",
                    *(rate(sum(speed[i]), len(speed[i])) for i in range(5)),
                ]
            )
    table("Arm/Kind/All/Negative/0–25%/25–50%/50%+/Unknown", rows)


def spells(g):
    """Consecutive secure-control spells. Stop at the earliest loss, release or stoppage."""
    start = None
    for e in g["official"]:
        event = e["event"]
        if event not in (
            "control",
            "tackle_count",
            "boundary",
            "goal",
            "release",
            "restart_awarded",
            "period_end",
            "foul_award",
        ):
            continue
        if start and event == "control" and e["data"]["player"] == start["data"]["player"]:
            continue
        if start:
            who = start["data"]["player"]
            sign = 1 if (who[0] == "A") == bool(start["period"] % 2) else -1
            if event != "restart_awarded":
                yield sign * (e["ball"][0] - start["ball"][0])
        start = e if event == "control" else None


def metrics(g):
    def total(k):
        return sum(t[k] for t in g["box_score"]["teams"])

    n = total("possessions")
    attempts = g["observations"]["passes"]
    measures = {
        "Points per team": total("points") / 2,
        "Possessions per team": n / 2,
        "PPP": total("points") / n,
        "Scrims per possession": sum(c["kind"] == "scrim" for c in g["play_calls"]) / n,
        "All snaps per possession": len(g["play_calls"]) / n,
        "Live passes per possession": len(attempts) / n,
        "All passes per possession": total("passes_attempted") / n,
        "Handoffs per team": total("handoffs") / 2,
        "Interceptions per team": total("interceptions_thrown") / 2,
        "Turnovers per team": total("turnovers") / 2,
        "Box carry attempts per team": total("carry_attempts") / 2,
    }
    if "official" in g:
        gains = list(spells(g))
        measures.update({"Measured carries per team": len(gains) / 2, "Metres per carry": mean(gains)})
    return measures


def paired(data, base, tests):
    print(
        f"## Within-seed differences against {base}\n\nGame means ± SE. Each comparison uses the same seeds for both arms.\n"
    )
    rows = []
    for name in tests:
        test = [metrics(g) for g in data[name]]
        ref = [metrics(g) for g in data[base][: len(test)]]
        for k in test[0]:
            x, y = [m[k] for m in ref], [m[k] for m in test]
            rows.append([name, k, len(x), se(x), se(y), se([a - b for a, b in zip(y, x)])])
    table("Arm/Measure/Games/Reference/Arm mean/Difference", rows)


def attribution():
    data = {
        name: list(games(name, n))
        for name, n in [("PC7", 4), ("PC7R", 4), ("PC8", 2)] + [("minus_" + s, 2) for s in drop]
    }
    print(
        "# Switch attribution\n\nGarvian–Ala, odd and even seeds in order. Each minus row omits just the named switch from PC8. PC7R adds only READ staging to PC7.\n"
    )
    lines(data)
    turnovers(data)
    paired(data, "PC7", ["PC7R"])
    paired(data, "PC8", list(data)[3:])
    bands(data)
    exchanges(data)


def results():
    data = {arm: list(games(arm, 4)) for arm in ("PC7", "PC8", "PC9")}
    eb = list(games("EB8", 2))
    print("# Four paired games and the adaptive sample\n")
    lines({**data, "EB8": eb})
    print(
        "### Timed repeats\n\nSame observer, four workers per random arm. Hosted virtual machines may differ. EB8 used two workers. All elapsed and process times cover the game loop. Each timing replay of PC7 and PC8 must match the corresponding RB-3.50d hashes and box.\n"
    )
    table(
        "Arm/Wall seconds ± SE/CPU seconds ± SE/Decisions per second ± SE",
        [
            (
                a,
                se([g["wall"] for g in gs]),
                se([g["cpu"] for g in gs]),
                se([g["decisions"] / g["wall"] for g in gs]),
            )
            for a, gs in {**data, "EB8": eb}.items()
        ],
    )
    print(
        "A measured carry is a continuous spell of direct control through release, change of control, tackle or stoppage. Gain uses signed longitudinal ball displacement. Spells ending only in a respotted restart are omitted. The box carry figure counts scoring attempts. The scrim count excludes snap40.\n"
    )
    paired(data, "PC7", ["PC8", "PC9"])
    paired(data, "PC8", ["PC9"])
    turnovers(data)
    exchanges({**data, "EB8": eb})
    bands(data)
    shots(data)
    for arm, gs in data.items():
        print(f"## {arm}\n")
        print("### Handoffs by game\n")
        prev.handoffs(gs)
        calls = list(cohort(arm, gs))
        prev.branches(calls)
        report_cards(arm, calls)
    print("## Pass consideration by athlete\n")
    print(
        "Group athletes who generated an ordinary pass by their roster rating, breaking ties by source ID. Each athlete contributes the farthest candidate across all four games. These are observed distances.\n"
    )
    rows = []
    for arm, gs in data.items():
        spans = defaultdict(list)
        quick = Counter()
        for g in gs:
            for who, z in g["observations"]["ranges"].items():
                spans[who].append(z)
            quick.update(g["observations"]["quick"])
        print(arm, "QUICK distance checks over 22 m", rate(quick["over22"], quick["checks"]), "\n")
        for stat in ("power", "accuracy"):
            ids = sorted(spans, key=lambda k: (spans[k][0][stat], k))
            for i in range(10):
                group = ids[i * len(ids) // 10 : (i + 1) * len(ids) // 10]
                if group:
                    a = [spans[k][0][stat] for k in group]
                    ds = [max(v["maximum"] for v in spans[k]) for k in group]
                    rows.append(
                        (
                            arm,
                            stat,
                            i + 1,
                            len(a),
                            f"{min(a):.3f}–{max(a):.3f}",
                            prev.q(ds),
                            round(max(ds), 2),
                        )
                    )
    table("Arm/Rating/Decile/Players/Range/Player maxima P10 P50 P90/Max", rows)
    print("## EB8\n")
    prev.staging(eb)
    prev.handoffs(eb)


def shots(data):
    print(
        "## Shots by 5 m band\n\nDistance from ball at release to the attacked goal. Conversion counts a release goal before another release, control, boundary or restart.\n"
    )
    rows = defaultdict(lambda: defaultdict(list))
    for arm, gs in data.items():
        for g in gs:
            events = g["official"]
            for j, e in enumerate(events):
                if e["event"] != "release" or e["data"]["kind"] != "shot":
                    continue
                x, y, _ = e["ball"]
                gx = 100 if (e["data"]["player"][0] == "A") == bool(e["period"] % 2) else 0
                d = hypot(gx - x, y - 50)
                goal = False
                for ev in events[j + 1 :]:
                    if ev["event"] == "goal":
                        goal = ev["data"]["team"] == e["owner"] and ev["data"]["method"] == "release"
                        break
                    if ev["event"] in ("boundary", "control", "release", "restart_awarded"):
                        break
                rows[int(d // 5)][arm].append(goal)
    table(
        "Metres/PC7 goals/PC8 goals/PC9 goals",
        [
            (f"{k * 5}–{5 * k + 5}", *(rate(sum(m[a]), len(m[a])) for a in data))
            for k, m in sorted(rows.items())
        ],
    )


if __name__ == "__main__":
    import sys

    prev.emit(attribution if sys.argv[1:] == ["ablate"] else results)
