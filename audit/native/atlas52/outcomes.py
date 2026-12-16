"""Frozen PC9 predictions and RB-3.52 terminal events. No fitting, motor or policy imports."""

from bisect import bisect_right
from collections import defaultdict, Counter
from math import isclose
from statistics import mean
import csv
from .observe import ROOT, load

END = {
    "control",
    "goal",
    "boundary",
    "release",
    "restart_release",
    "restart_awarded",
    "period_end",
}
RETAIN = {"carry", "stiff_arm", "truck", "stretch", "spin", "juke", "evade"}


def forecast(c):
    """First-contact closure. Old clear/escape branches assume no further losses
    before the spell stops. Unsupported events have zero assigned mass.
    """
    p = {k: v[0] for k, v in c["branches"].items()}
    if c["action"] == "pass":
        loose = p["loose"] + p["drop"]
        own = c["recovery"]
        q = dict(
            target=p["target"] + p["immediate_tackle"],
            other_teammate=0.0,
            intercepted=p["interception"],
            out=p["out"],
            loose_own=loose * own,
            loose_opponent=loose * (1 - own),
            dead=0.0,
        )
    elif c["action"] == "shoot":
        q = dict(
            goal=p["goal"],
            saved_secured=p["control"],
            saved_loose=p["rebound"],
            blocked=p["block"],
            wide_high=p["miss"],
            other=0.0,
        )
    else:
        out = p["clear"] if c["branches"]["clear"][1] < 0 else 0.0
        q = dict(
            free=p["clear"] - out + p["escape"],
            tackle=p["tackle"],
            strip=p["strip"],
            out=out,
            other=0.0,
        )
    assert isclose(sum(q.values()), 1, abs_tol=1e-7) and min(q.values()) >= -1e-9
    return q


def flight(events, i, keepers, ground):
    r = events[i]
    team = r["data"]["player"][0]
    shot = r["data"]["kind"] == "shot"
    target = r["data"].get("target")
    j = bisect_right(ground, r["t_ms"])
    bounce = ground[j] if j < len(ground) else float("inf")
    touches = []
    for n in range(i + 1, len(events)):
        e = events[n]
        k, d = e["event"], e["data"]
        if k in ("touch", "keeper_contact"):
            touches.append((d["player"], e["t_ms"]))
        if k not in END:
            continue
        if shot:
            if (
                k == "goal"
                and d["team"] == team
                and (d["method"] == "release" or d.get("release_carry"))
            ):
                return "goal", n
            player = d.get("player") if k == "control" else None
            if player:
                touches.append((player, e["t_ms"]))
            if touches:
                first = touches[0][0]
                if first in keepers and first[0] != team:
                    return (
                        "saved_secured"
                        if player == first and touches[0][1] == e["t_ms"]
                        else "saved_loose"
                    ), n
                return "blocked", n
            if k == "boundary" or d.get("reason") == "boundary":
                return "wide_high", n
            return "other", n
        if k == "boundary" or d.get("reason") == "boundary":
            return "out", n
        if k == "control":
            player = d["player"]
            if bounce <= e["t_ms"] or any(
                t < e["t_ms"] or a != player for a, t in touches
            ):
                return ("loose_own" if player[0] == team else "loose_opponent"), n
            if player[0] != team:
                return "intercepted", n
            return ("target" if player == target else "other_teammate"), n
        return "dead", n
    return None, None


def spell(events, i, actor):
    for j in range(i, len(events)):
        e = events[j]
        d, k = e["data"], e["event"]
        if d.get("target") == actor and k in ("tackle_count", "strip"):
            return ("tackle" if k == "tackle_count" else "strip"), j
        if k == "release" and d.get("kind") == "loose":
            return "strip", j
        if k == "boundary" or d.get("reason") == "boundary":
            return "out", j
        if k == "restart_awarded" and "tackle" in d.get("reason", ""):
            return "tackle", j
        if k == "control":
            if d["player"] == actor:
                continue
            # Control precedes the same-tick handoff_complete in the event log.
            for z in range(j + 1, len(events)):
                following = events[z]
                if following["t_ms"] != e["t_ms"]:
                    break
                if (
                    following["event"] == "handoff_complete"
                    and following["data"]["giver"] == actor
                    and following["data"]["receiver"] == d["player"]
                ):
                    return "free", j
        if k in ("handoff_complete", "goal", "release"):
            return "free", j
        if k in END or k == "handoff_fumble":
            return "other", j
    return None, None


def aligned(g, ground, skipped):
    from audit.native.atlas51.calibration import observed

    # No exchange definition changed. Preserve the historical command-ID join.
    handoffs = dict(g, choices=[c for c in g["choices"] if c["action"] == "handoff"])
    for action, outcome, c in observed(handoffs, skipped):
        for name, (probability, _) in c["branches"].items():
            yield action, name, probability, int(outcome == name)
    events = g["official"]
    times = [e["t_ms"] for e in events]
    keepers = {
        p["player"] for p in g["box_score"]["players"] if p["legacy_position"] == "KPR"
    }
    releases = {
        (e["t_ms"], e["data"]["player"], e["data"]["kind"]): i
        for i, e in enumerate(events)
        if e["event"] == "release"
    }
    motors = {k: (status, t) for k, status, t in g["outcomes"]}
    for c in g["choices"]:
        a = c["action"]
        if a in ("position", "handoff"):
            continue
        if a in ("pass", "shoot"):
            status, t = motors.get(c["command"], ("no motor", None))
            i = releases.get((t, c["actor"], "shot" if a == "shoot" else "pass"))
            if i is None or status != "released":
                skipped[a, status] += 1
                continue
            label, n = flight(events, i, keepers, ground)
        else:
            a = "carry" if a in RETAIN else "protect"
            label, n = spell(events, bisect_right(times, c["t"]), c["actor"])
        if not label:
            skipped[a, "censored"] += 1
            continue
        q = forecast(c)
        assert label in q
        for k, v in q.items():
            yield a, k, v, int(k == label)
        if a == "pass":
            yield (
                a,
                "team_completion",
                q["target"] + q["other_teammate"],
                int(label in ("target", "other_teammate")),
            )
        if a == "shoot":
            on = ("goal", "saved_secured", "saved_loose")
            yield a, "on_target", sum(q[k] for k in on), int(label in on)


def summarize(data):
    by = defaultdict(list)
    for a, k, v, y in data:
        by[a, k].append((v, y))
    for (a, k), items in sorted(by.items()):
        bins = defaultdict(list)
        for v, y in items:
            bins[min(int(10 * v), 9)].append((v, y))
        rows = []
        for b, obs in sorted(bins.items()):
            est, actual = map(mean, zip(*obs))
            rows.append((a, k, b, len(obs), est, actual, abs(est - actual)))
        worst = max((r for r in rows if r[3] >= 50), key=lambda r: r[-1], default=None)
        x, y = map(mean, zip(*items))
        yield (
            a,
            k,
            len(items),
            x,
            y,
            worst,
            mean((v - y) ** 2 for v, y in items),
            abs(x - y) <= 0.03 + 1e-12 and (not worst or worst[-1] <= 0.1 + 1e-12),
            rows,
        )


def report():
    text = [
        "# Outcome reliability",
        "",
        "Percentages, with absolute gaps in percentage points. Bin b covers [b/10,(b+1)/10), including 1 in bin 9. Only bins of at least 50 observations enter the bin gate. All occupied bins are in reliability.csv.",
        "",
    ]
    with (ROOT / "reliability.csv").open("w") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(
            [
                "sample",
                "action",
                "outcome",
                "bin",
                "n",
                "forecast",
                "realized",
                "absolute_gap",
            ]
        )
        for which in ["PC9", "r000", "r001", "held_out"]:
            data = []
            skip = Counter()
            for seed in range(1, 5):
                if which == "PC9":
                    g = load(ROOT.parent / "atlas51/PC9" / f"{seed}.json.gz")
                    data.extend(
                        aligned(
                            g, load(ROOT / "witness" / f"PC9-{seed}.gz")["ground"], skip
                        )
                    )
                else:
                    for j in range(2) if which == "held_out" else [int(which[-1])]:
                        g = load(ROOT / "heldout" / f"{j}-{seed}.gz")
                        data.extend(aligned(g, g["ground"], skip))
            text += [
                "## " + which,
                "",
                "|Action|Outcome|N|Belief %|Actual %|Gap|Brier|Worst bin ≥50 (bin, n, predicted %, observed %, gap)|Gate|",
                "|---|---|---:|---:|---:|---:|---:|---|---|",
            ]
            for a, k, n, p, y, w, brier, ok, rows in summarize(data):
                worst = (
                    f"{w[2]}, {w[3]}, {w[4] * 100:.2f}, {w[5] * 100:.2f}, {w[6] * 100:.2f}"
                    if w
                    else "—"
                )
                text.append(
                    f"|{a}|{k}|{n}|{100 * p:.2f}|{100 * y:.2f}|{100 * abs(p - y):.2f}|{brier:.4f}|{worst}|{'pass' if ok else 'fail'}|"
                )
                for row in rows:
                    out.writerow((which, *row))
            text += [
                "",
                "Unresolved or unlaunched actions — "
                + ", ".join(f"{a} {b} {v}" for (a, b), v in sorted(skip.items()))
                + ".",
                "",
            ]
    (ROOT / "RELIABILITY.md").write_text("\n".join(text))


if __name__ == "__main__":
    report()
