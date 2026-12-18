"""Join the five instrumented D10 replays and the isolated K1 sweep.

Usage: python engine/tests/decision/live_report.py before keeper receivers preprice decisions out
"""
from collections import Counter, defaultdict
import csv
from pathlib import Path
from math import dist
from statistics import mean
from diagnosis import report
import sys


# Keep the raw integer in every row and resolve the display name using
# the same enum as the replay, including when a new family is added.
header = (Path(__file__).resolve().parents[2] / "include/cx/decision.hpp").read_text()
families = header.split("enum class Family {")[1].split("}")[0].split(",")


def rows(p, name):
    with (p / f"{name}.csv").open(newline="") as f:
        records = list(csv.DictReader(f))
    for row in records:
        for field in ("intent", "choice"):
            if field in row:
                row[field + "_name"] = families[int(row[field])].strip()
    return records


def save(p, name, records):
    with (p / f"{name}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=records[0], lineterminator="\n")
        w.writeheader()
        w.writerows(records)


def xyz(row, prefix=""):
    return [float(row[prefix + i]) for i in "xyz"]


def key(row):
    return row["seed"], row.get("release", row.get("release_ms"))


def incidents(p, sample):
    groups = defaultdict(list)
    for r in rows(p, "strike_context"):
        def index(k):
            return int(k[2:]) + (13 if k.startswith("B") else 0)
        pair = tuple(sorted(map(index, [r["actor"], r["target"]])))
        groups[r["seed"], *pair].append(r)
    for ep in rows(p, "incidents"):
        strikes = [r for r in groups[ep["seed"], int(ep["a"]), int(ep["b"])]
                   if int(ep["start_ms"]) <= int(r["ms"]) <= int(ep["end_ms"])]
        # Each pair episode counted once. Earliest initiation has precedence,
        # then ledger order. Preserve both directions in strike_context.
        first = next((r for r in strikes if int(r["initiated"])), strikes[0])
        assert int(ep["flagrant"]) == max(int(r["flagrant"]) for r in strikes)
        yield dict(sample=sample, **ep, **{k: v for k, v in first.items()
                                         if k not in ep})


def replay(p, sample, tables):
    plays = rows(p, "plays")
    assert len(plays) == 42
    fields = ("sample seed line snap40 call ms end shots shot_goals saves passes carry_spells "
              "tackles arrows raw_head teammate_incidents opponent_incidents flagrant_incidents").split()
    tables["matched"].extend(dict(zip(fields, r, strict=True)) for r in report(p, sample))
    tables["episodes"].extend(incidents(p, sample))
    for kind in ("responses", "strike_context"):
        tables[kind].extend(dict(sample=sample, **r) for r in rows(p, kind))
    for outcome, flag in (("flagrant", "1"), ("no_call", "0")):
        group = [r for r in rows(p, "strike_context") if r["team"]=="0" and r["flagrant"]==flag]
        for label in ("all", "standing","airborne","diving","prone","falling"):
            events = [r for r in group if label == "all" or label == r["state"]]
            sites = Counter(int(q["source"]) for q in events)
            tables["opponent_verdicts"].append(dict(sample=sample,outcome=outcome,state=label,
                n=len(events),forearm=sites[6],thigh=sites[7],shin=sites[8],foot=sites[9],
                leg_or_foot=sites[7]+sites[8]+sites[9]))
    launches = {key(x): x for x in rows(p, "launches")}
    oracle = {(key(r), r["start"]): r for r in rows(p, "oracle")}
    paths, decisions = defaultdict(list), defaultdict(list)
    for r in rows(p, "tracking"):
        paths[key(r)].append(r)
    for r in rows(p, "responses"):
        decisions[key(r)].append(r)
    shots, passes = rows(p, "shots"), rows(p, "passes")
    assert len(launches) == len(shots) + len(passes)
    assert len(oracle) == 2 * len(shots)
    for low in sorted({int(float(x["metres"]) // 10) * 10 for x in shots}):
        batch = [x for x in shots if low <= float(x["metres"]) < low + 10]
        tables["distances"].append(dict(sample=sample, from_m=low, to_exclusive_m=low+10,
            n=len(batch), goals=sum(x["outcome"] == "goal" for x in batch),
            hand=sum(x["keeper_contact"] == "hand" for x in batch),
            body=sum(x["keeper_contact"] == "body" for x in batch),
            saves=sum(x["keeper_contact"] != "none" and x["outcome"] != "goal" for x in batch),
            mean_ms=mean(float(x["flight_ms"]) for x in batch)))
    for x in shots:
        k = key(x)
        a = launches[k]
        r, still = (oracle[k, mode] for mode in ("actual", "stationary"))
        trace = [y for y in paths[k] if int(y["elapsed"]) <= int(x["flight_ms"])]
        calls = [y for y in decisions[k] if int(y["elapsed"]) <= int(x["flight_ms"])]
        active = [q for q in trace if int(q["attempt"])]
        closest = min(active or trace, key=lambda u: float(u["gap"]))
        last = trace[-1]
        # Find the selected aim when closest to the true trajectory at
        # the intended instant. No access to subsequent deflections.
        aims = []
        for q in calls:
            if not int(q["attempt"]):
                continue
            due = int(q["elapsed"]) + float(q["dt"]) * 1000
            if due > int(x["flight_ms"]):
                continue
            y = min(trace, key=lambda u: abs(due - int(u["elapsed"])))
            aims.append((dist(xyz(q, "t"), xyz(y, "b")), dist(xyz(q, "t")[:2], xyz(y)[:2]), q))
        best = min(aims, key=lambda u: u[0], default=None)
        if x["keeper_contact"] == "hand":
            reason = "hand_touch"
        elif int(x["seen_ms"]) < 0:
            reason = "no_sighting_before_contact"
        elif int(x["flight_ms"]) < int(r["ready"]):
            reason = "before_response_window"
        elif float(r["x0"]) >= 100:
            reason = "guard_overshoot"
        elif not active or not int(last["attempt"]):
            reason = "no_active_attempt_at_passage"
        elif not best or best[0] > .20:
            reason = "forecast_or_target"
        elif best[1] > 3.048 / 2:
            reason = "approach"
        else:
            reason = "hand_window"
        witness = r["witness"] != "unresolved"
        tables["shot_audit"].append(dict(
            sample=sample, **x, **{i: a[i] for i in a if i not in ("seed", "kind","release","pass_signal_ms")},
            ready_ms=r["ready"], ready_x=r["x0"], witness=r["witness"],
            search_gap=r["gap"], stationary_contact=still["contact"],
            reach_ms=r["contact"], takeoff_ms=r["jump_or_dive"], stationary=still["witness"],
            reachable=int(witness), stage=reason,
            meet_decisions=sum(q["choice_name"] == "Meet" for q in calls),
            attempts=sum(int(q["attempt"]) != 0 for q in calls),
            closest_active_gap=float(closest["gap"]) if active else "",
            set_margin_ms=closest["set_margin"] if active else "",
            jump_samples=sum(int(q["jump"])!=0 and not int(q["dive"]) for q in trace),
            dive_samples=sum(int(q["dive"]) for q in trace),
            best_aim_error=best[0] if best else "", body_to_aim=best[1] if best else "",
            last_action=last["choice"], last_x=last["x"],last_y=last["y"],last_z=last["z"]))
    for label, sub in (("all",shots), ("goals",[x for x in shots if x["outcome"]=="goal"])):
        group = [y for y in tables["shot_audit"] if y["sample"]==sample and
                 (label=="all" or y["outcome"]=="goal")]
        assert len(sub)==len(group)
        for cut in ("all", "witness"):
            subset = [y for y in group if cut == "all" or y["reachable"]]
            for stage,n in sorted(Counter(y["stage"] for y in subset).items()):
                tables["stages"].append(dict(sample=sample,population=label,reach=cut,
                                             total=len(subset),stage=stage,n=n))
    for x in passes:
        k = key(x)
        a = launches[k]
        trace, calls = paths[k], decisions[k]
        t = float(a["flight_s"]) * 1000
        at = min(trace, key=lambda u: abs(int(u["elapsed"]) - t))
        tables["routes"].extend(dict(sample=sample, **q) for q in trace)
        tables["pass_audit"].append(dict(sample=sample, **x,
             **{i: a[i] for i in ("tx","ty","tz","flight_s","pass_signal_ms")},
             heard=any(int(r["signal"]) for r in calls),sighted_decisions=sum(int(r["age_ms"])>=0 for r in calls),
             meet_decisions=sum(r["choice_name"] == "Meet" for r in calls),
             attempts=sum(int(r["attempt"])!=0 for r in calls),
             families=" ".join(r["choice_name"] for r in calls),sample_ms=at["elapsed"],
             initial_x=trace[0]["x"],initial_y=trace[0]["y"],x=at["x"],y=at["y"],
             gap_to_aim=dist(xyz(at)[:2],xyz(a,"t")[:2]),ball_error=dist(xyz(at,"b"),xyz(a,"t")),
             closest_minus_forecast_ms=int(x["closest_ms"])-t))
    def count(name):
        return sum(int(x[name]) for x in plays)
    hand = sum(x["keeper_contact"]=="hand" for x in shots)
    body = sum(x["keeper_contact"]=="body" for x in shots)
    saved = sum(x["keeper_contact"]!="none" and x["outcome"]!="goal" for x in shots)
    types = Counter(y["arc"] for y in launches.values() if y["kind"]=="shot")
    episodes = [x for x in tables["episodes"] if x["sample"]==sample]
    for state in ("standing","airborne","diving","prone","falling"):
        group = [x for x in episodes if x["state"]==state]
        team = sum(int(x["team"]) for x in group)
        tables["head_states"].append(dict(sample=sample,state=state,teammate=team,opponent=len(group)-team,
                   flagrant=sum(int(x["flagrant"]) for x in group),seen=sum(int(x["seen"]) for x in group)))
    tables["summary"].append(dict(sample=sample,plays=len(plays),shots=len(shots),direct=types["0"],high=types["1"],bounce=types["2"],
        mean_m=mean(float(x["metres"]) for x in shots),goals=sum(x["end"]=="goal" for x in plays),
        oracle=sum(x["reachable"] for x in tables["shot_audit"] if x["sample"]==sample),
        hand=hand,body=body,touch_rate=(hand+body)/len(shots),saves=saved,save_rate=saved/len(shots),
        passes=len(passes),completed=sum(x["outcome"].startswith("A:") for x in passes),
        carries=sum(r["type"]=="tackle" for r in rows(p,"predictions")),
        tackles=sum(x["end"]=="tackle" for x in plays),
        uncredited_ground=sum(x["end"]=="ground" for x in plays),episodes=len(episodes),
        teammate=sum(int(x["team"]) for x in episodes),
        opponent=sum(1-int(x["team"]) for x in episodes),
        flagrant=sum(int(x["flagrant"]) for x in episodes),
        live_ms=sum(int(x["ms"]) for x in plays),
        clock=sum(x["end"]=="drive_clock" for x in plays),arrows=count("arrows")))
    print(tables["summary"][-1])


def k1(p, tables):
    data = rows(p, "K1")
    for keys, name in [(("family",), "by_family"), (("distance","speed","y","z","family"), "save_map"),
                       (("rating","family"), "by_rating")]:
        groups = defaultdict(list)
        for r in data:
            groups[tuple(r[k] for k in keys)].append(r)
        for key_, g in groups.items():
            valid = [r for r in g if r["rating"]!="NA"]
            n = len(valid)
            hands = sum(r["touch"]=="hand" for r in valid)
            bodies = sum(r["touch"]=="body" for r in valid)
            saves = sum(int(r["save"]) for r in valid)
            tables[name].append(dict(zip(keys,key_),n=n,hand=hands,body=bodies,
                touches=hands+bodies,saves=saves,touch_rate=(hands+bodies)/n if n else "",
                save_rate=saves/n if n else ""))


if __name__=="__main__":
    before, keeper, receivers, preprice, final, output = map(Path, sys.argv[1:])
    output.mkdir(parents=True, exist_ok=True)
    tables = defaultdict(list)
    for source,sample in zip((before,keeper,receivers,preprice,final), ("before","interception","receivers","preprice","combined")):
        replay(source,sample,tables)
    k1(final,tables)
    for file,table in tables.items():
        save(output,file,table)
