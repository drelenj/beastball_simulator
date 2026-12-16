"""Resolution-side calibration. No counterfactual labels for unplayed actions."""

from bisect import bisect_right
from collections import Counter, defaultdict
from statistics import mean, stdev
from math import hypot
import argparse
from .tables import games, table, se
from audit.native.atlas50c.diagnose import q

STOPS = {"restart_awarded", "period_end", "goal", "control", "release", "boundary", "restart_release"}


def after(events, start):
    for i in range(start + 1, len(events)):
        yield i, events[i]
        if events[i]["event"] in STOPS:
            return


def tackled(events, start, player, horizon):
    for _, e in after(events, start):
        if e["t_ms"] > events[start]["t_ms"] + horizon:
            break
        if e["event"] == "tackle_count" and e["data"]["target"] == player:
            return True
    return False


def flight(events, start, c, keepers):
    target = c["target"]
    shot = c["action"] == "shoot"
    touched = set()
    keeper = None
    for j, e in after(events, start):
        kind, d = e["event"], e["data"]
        if kind == "touch":
            touched.add(d.get("player"))
        if kind == "keeper_contact":
            keeper = d.get("player")
        if kind not in STOPS:
            continue
        if shot:
            if kind == "goal" and d["team"] == c["actor"][0] and d.get("method") == "release":
                return "goal"
            # The engine can emit control before keeper_contact on the same tick.
            if kind == "control" and d["player"] in keepers and d["player"][0] != c["actor"][0]:
                return "control"
            if keeper or touched.intersection(keepers):
                return "rebound"
            if touched or kind == "control":
                return "block"
            return "miss"
        if kind == "control" and d["player"] == target:
            return "immediate_tackle" if tackled(events, j, target, c["horizon_ms"]) else "target"
        if target in touched:
            return "drop"
        if kind == "control" and d["player"][0] != c["actor"][0]:
            return "interception"
        if kind == "boundary" or (kind == "restart_awarded" and d["reason"] == "boundary"):
            return "out"
        return "loose"
    return None


def observed(g, missing):
    events = g["official"]
    keepers = {p["player"] for p in g["box_score"]["players"] if p["legacy_position"] == "KPR"}
    times = [e["t_ms"] for e in events]
    assert times == sorted(times)
    releases = {
        (e["t_ms"], e["data"]["player"], e["data"]["kind"]): i
        for i, e in enumerate(events)
        if e["event"] == "release" and e["data"]["kind"] in ("pass", "shot")
    }
    transfers = {
        e["data"]["command_id"]: i
        for i, e in enumerate(events)
        if e["event"] in ("handoff_complete", "handoff_fumble")
    }
    motors = {k: (status, t) for k, status, t in g["outcomes"]}
    for c in g["choices"]:
        action = c["action"]
        if action == "position":
            missing["superseded", "position"] += 1
            continue
        status, when = motors.get(c["command"], ("no motor", None))
        if action in ("shoot", "pass"):
            key = when, c["actor"], "shot" if action == "shoot" else "pass"
            if key not in releases or status != "released":
                missing[action, status] += 1
                continue
            label = flight(events, releases[key], c, keepers)
        elif action == "handoff":
            j = transfers.get(c["command"])
            if j is None:
                if status == "rejected_out_of_reach":
                    label = "rejected"
                else:
                    missing[action, status] += 1
                    continue
            elif events[j]["event"] == "handoff_fumble":
                label = "drop"
            else:
                label = "immediate_tackle" if tackled(events, j, c["target"], c["horizon_ms"]) else "complete"
        else:
            action = "carry" if action in ("carry", "stretch", "truck", "stiff_arm") else "hold"
            label = "escape" if c["held"] else "clear"
            for j in range(bisect_right(times, c["t"]), len(events)):
                e = events[j]
                if e["t_ms"] > c["t"] + c["horizon_ms"]:
                    break
                if e["data"].get("target") == c["actor"]:
                    label = {"c3_hold_start": "escape", "tackle_count": "tackle", "strip": "strip"}.get(
                        e["event"], label
                    )
                    if label in ("tackle", "strip"):
                        break
                if e["event"] == "release" and e["data"]["kind"] == "loose":
                    label = "strip"
                if e["event"] in STOPS:
                    break
        if label is None or label not in c["branches"]:
            missing[action, "unmapped", str(label)] += 1
            continue
        if label in ("drop", "loose", "strip", "block", "rebound"):
            # Observer-only first resolution after the originating action.
            i = bisect_right(
                times, when if when is not None and action in ("pass", "shoot", "handoff") else c["t"]
            )
            for j in range(i, len(events)):
                e = events[j]
                if e["event"] == "control":
                    c["recovered"] = e["data"]["player"][0] == c["actor"][0]
                    break
                if e["event"] == "restart_awarded":
                    c["recovered"] = e["data"]["team"] == c["actor"][0]
                    break
                if e["event"] == "period_end":
                    break
        yield action, label, c


def forecasts(action, label, c):
    d = {k: p for k, (p, _) in c["branches"].items()}
    for k, p in d.items():
        yield action + "." + k, p, k == label
    if "recovered" in c:
        yield action + ".recovery_given_loose", c["recovery"], c["recovered"]
    if action == "pass" and label != "interception":
        touched = d["target"] + d["immediate_tackle"] + d["drop"]
        yield (
            "pass.coverage_given_clear",
            touched / max(1e-15, 1 - d["interception"]),
            label in ("target", "immediate_tackle", "drop"),
        )
        if label in ("target", "immediate_tackle", "drop"):
            yield "pass.secure_given_coverage", (touched - d["drop"]) / max(touched, 1e-15), label != "drop"
    if action in ("pass", "handoff"):
        good = ("target", "complete", "immediate_tackle")
        yield action + ".catch", sum(d.get(k, 0) for k in good), label in good
        if label in good:
            yield (
                action + ".tackle_given_catch",
                d["immediate_tackle"] / max(1e-15, sum(d.get(k, 0) for k in good)),
                label == "immediate_tackle",
            )
        if action == "handoff" and label != "rejected":
            yield action + ".drop_given_reach", d["drop"] / max(1e-15, 1 - d["rejected"]), label == "drop"
        if action == "pass" and label in ("loose", "out"):
            yield action + ".out_given_miss", d["out"] / max(1e-15, d["out"] + d["loose"]), label == "out"
    if action == "shoot":
        saves = d["control"] + d["rebound"]
        yield "shoot.save", saves, label in ("control", "rebound")
        if label != "block":
            yield "shoot.on_given_clear", (d["goal"] + saves) / max(1e-15, 1 - d["block"]), label != "miss"
        if label in ("goal", "control", "rebound"):
            yield "shoot.save_given_on", saves / max(1e-15, saves + d["goal"]), label != "goal"
        if label in ("control", "rebound"):
            yield "shoot.control_given_save", d["control"] / max(1e-15, saves), label == "control"
    if action in ("carry", "hold"):
        yield action + ".contact", 1 - d["clear"], label != "clear"
        if label in ("tackle", "escape"):
            yield (
                action + ".survive_given_clean_contact",
                d["escape"] / max(1e-15, d["escape"] + d["tackle"]),
                label == "escape",
            )
        if label != "clear":
            for k in ("tackle", "strip", "escape"):
                yield action + "." + k + "_given_contact", d[k] / max(1e-15, 1 - d["clear"]), label == k


def summarize(rows):
    p = mean(x for x, y, g in rows)
    actual = mean(y for x, y, g in rows)
    return (
        len(rows),
        round(p, 5),
        round(actual, 5),
        round(actual - p, 5),
        round(mean((x - y) ** 2 for x, y, g in rows), 5),
    )


# Keep coverage explicit. Missing families or games cannot pass silently.
REQUIRED = ("pass.catch", "pass.interception", "pass.drop", "pass.out", "shoot.goal", "carry.tackle")


def report():
    print("# Selected-action reliability, PC9\n")
    print(
        "Predictions come from the chosen menu option before motor admission. Match throws by command resolution, millisecond, player and family. Match exchanges by command ID. Do not score cancelled throws as misses. Resolve pass flights at the first control or stoppage. Target touches without control count as drops first, then opponent control as interception, boundary as out and residual outcomes including other teammates as loose. A catch includes an immediate tackle. Opponent Keeper control is a secured save, including same-tick control preceding the contact log. Post-menu position overrides are excluded. Other Keeper contacts without a goal count as rebounds. Use the handler’s reaction interval for contact and immediate tackles. A continuing hold or new wrap without grounding is escape. A forced loose release is grouped with strip.\n"
    )
    print(
        "Ten equal-width bins, left closed, last includes 1. Worst absolute error includes singletons. The check flags mean residuals whose two-sided 95% Student interval across four game means excludes zero (3 df). This diagnostic is reported separately from pooled means. No owner tolerance was specified. Sparse conditional outcomes with fewer than four games are untested.\n"
    )
    groups = defaultdict(list)
    shot_bands = defaultdict(list)
    missing = Counter()
    scale = []
    by_game = []
    for g in games("PC9", 4):
        n = Counter()
        for c in g["choices"]:
            scale.extend(v for _, v, _ in c["menu"])
        for action, label, c in observed(g, missing):
            n[action] += 1
            if action == "shoot":
                x, y = c["xy"]
                distance = hypot(x - (100 if c["sign"] == 1 else 0), y - 50)
                shot_bands[int(distance // 5)].append(
                    (c["branches"]["goal"][0], int(label == "goal"), g["seed"])
                )
            for key, p, y in forecasts(action, label, c):
                groups[key].append((p, int(y), g["seed"]))
        by_game.append(
            [
                g["seed"],
                len(g["choices"]),
                *(n[k] for k in ("pass", "shoot", "carry", "hold", "handoff")),
                q(x["value"] for x in g["choices"]),
            ]
        )
    print("All final option values in points P10/P50/P90", q(scale), "\n")
    table("Seed/Choices/Pass/Shot/Carry/Hold/Exchange/Selected points P10 P50 P90", by_game)
    print("Unscored commands by reason\n")
    table("Resolution/n", [(" ".join(k), v) for k, v in sorted(missing.items())])
    status = {}
    summary = []
    details = []
    for key, rows in sorted(groups.items()):
        bins = defaultdict(list)
        gameset = defaultdict(list)
        for x, y, g in rows:
            bins[min(9, int(10 * x))].append((x, y, g))
            gameset[g].append(y - x)
        means = list(map(mean, gameset.values()))
        flag = "untested"
        if len(means) == 4:
            flag = "outside" if abs(mean(means)) > 3.182446 * stdev(means) / 2 else "inside"
        status[key] = flag
        b = [(key, k, *summarize(sub)) for k, sub in sorted(bins.items())]
        worst = max(b, key=lambda r: abs(r[5]))
        summary.append((key, *summarize(rows), se(means), flag, worst[1], worst[2], worst[5]))
        details.extend(b)
    table("Family/n/Believed/Observed/O−B/Brier/Game residual ± SE/Zero in CI/Worst bin/n/O−B", summary)
    print("## Prediction by shot distance\n")
    print("Use the athlete’s position at decision time here. The game tables use the ball at release.\n")
    table(
        "Metres/n/Believed/Observed/O−B/Brier",
        [(f"{5 * k}–{5 * k + 5}", *summarize(rows)) for k, rows in sorted(shot_bands.items())],
    )
    print("## Reliability bins\n")
    table("Family/Bin × 0.1/n/Believed/Observed/O−B/Brier", details)
    failed = [k for k in REQUIRED if status.get(k) != "inside"]
    print("## Calibration gate\n")
    print(
        "All six requested outcomes require four games with a mean residual interval containing zero. "
        "Other conditional forecasts are reported separately.\n"
    )
    print("FAIL — " + ", ".join(failed) if failed else "PASS")
    return not failed


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Exit nonzero on calibration failure")
    args = parser.parse_args()
    if not report() and args.check:
        raise SystemExit(1)
