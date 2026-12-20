"""Publish each small-sided exercise from the live loop. Do not condition clip
selection on outcomes. Verify the clip by replaying its recorded seed."""

from collections import defaultdict
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from export_play import encode
from flight_review import scan
from layers import rows, save


def records(root):
    def keyed(name):
        return {x["seed"]: x for x in rows(root, name)}

    scenes, drills, passes = map(keyed, ["plays", "drill", "passes"])
    leads = keyed("leads")
    reach = {x["seed"]: x for x in rows(root, "live_arms") if x["arm"] == "a"}
    assert set(passes) == set(reach)
    results = []
    for x in rows(root, "cases"):
        s = x["seed"]
        p = scenes[s]
        assert int(p["passes"]) == int(s in passes)
        assert not int(p["shots"])
        flight = passes.get(s, {})
        lead = leads.get(s, {})
        results.append(
            dict(
                **x,
                forecast_s=lead.get("eta", ""),
                aim_x=lead.get("tx", ""),
                aim_y=lead.get("ty", ""),
                speed=flight.get("speed", ""),
                margin_ms=flight.get("ready_margin_ms", ""),
                ms=p["ms"],
                end=p["end"],
                release=flight.get("release_ms", ""),
                intended=flight.get("target", ""),
                first=flight.get("first_touch", ""),
                reachable=reach.get(s, {}).get("reachable", ""),
                oracle_gap=reach.get(s, {}).get("oracle_lower_m", ""),
                **{k: v for k, v in drills[s].items() if k != "seed"},
            )
        )
    return results


def summary(batch):
    def count(k):
        return sum(int(x[k] or 0) for x in batch)

    n = len(batch)
    if batch[0]["rung"].startswith("P"):

        def end(k):
            return sum(x["end"] == k for x in batch)

        throws = sum(bool(x["release"]) for x in batch)
        complete = end("target") + end("other")
        return dict(
            n=n,
            throws=throws,
            no_throw=n - throws,
            target=end("target"),
            other=end("other"),
            completed=complete,
            completion=complete / throws if throws else "",
            per_start=complete / n,
            reachable=count("reachable"),
            reachable_share=count("reachable") / throws if throws else "",
            interceptions=end("intercept"),
            loose=end("loose"),
            boundary=end("out"),
        )
    commits = count("committed")
    made = sum(int(r["committed"]) and int(r["tackle"]) for r in batch)
    return dict(
        n=n,
        committed=commits,
        uncommitted=n - commits,
        made=made,
        total_tackles=count("tackle"),
        success=made / commits if commits else "",
        missed=commits - made,
        duplicate=count("duplicate"),
        both=sum(x["defenders"] == "2" for x in batch),
        **{
            k: sum(x["cause"] == k for x in batch)
            for k in ["approach", "evasion", "wrap", "drive", "grip_lost", "collision"]
        },
    )


def report(root, out, rung):
    data = records(root)
    save(out, rung + "_plays", data)
    summary_rows = []
    for fields in (
        [(), ("attack",), ("metres", "route", "attack")]
        if rung.startswith("P")
        else [(), ("tackling", "evasion"), ("metres", "tackling", "evasion"), ("gap",)]
    ):
        by = defaultdict(list)
        for x in data:
            by[
                tuple(
                    f"{float(x[k]):g}"
                    if k in ("tackling", "evasion")
                    else x[k]
                    if k != "gap"
                    else round(float(x["tackling"]) - float(x["evasion"]), 1)
                    for k in fields
                )
            ].append(x)
        for key in sorted(by):
            summary_rows.append(
                dict(
                    group="_".join(fields) or "all",
                    cell="/".join(map(str, key)),
                    **summary(by[key]),
                )
            )
    print(rung, summary_rows[0])
    save(out, rung, summary_rows)


def export(bin, root, out, rung):
    dest = out / rung / "replays"
    dest.mkdir(parents=True, exist_ok=True)
    data = records(root)
    # Distance-stratified, interleaved mirror and route, no outcome filter.
    selected = []
    for i in range(12):
        if rung.startswith("P"):
            subset = [
                x
                for x in data
                if int(x["metres"]) == 5 * (1 + i % 6)
                and int(x["route"]) == (i + i // 6) % 3
                and (rung == "PL1" or int(x["defence"]) == 1 + i // 6)
            ]
        else:
            subset = [
                x
                for x in data
                if float(x["tackling"]) == float(x["evasion"]) == 0.7
                and int(x["metres"]) == 10 + 5 * (i % 7)
            ]
        x = subset[(i // 6) % len(subset)]
        seed = x["seed"]
        if seed in selected:
            seed = next(q["seed"] for q in subset if q["seed"] not in selected)
        selected.append(seed)
        with tempfile.TemporaryDirectory() as work:
            env = dict(os.environ, CX_FAST_ONLY="1", CX_REPLAY=work)
            subprocess.run(
                [
                    bin,
                    "engine/rules/section13.txt",
                    "engine/rules/epv-v1.txt",
                    work,
                    "ladder",
                    rung,
                    seed,
                ],
                env=env,
                check=True,
            )
            path = Path(work)
            result = records(path)[0]
            assert result == next(x for x in data if x["seed"] == seed)
            count = int(result["attack"]) + int(result["defence"])
            clip = encode(path, seed, 7 if result["end"] == "goal" else 0, count, rung)
            (dest / (seed + ".json")).write_text(
                json.dumps(clip, separators=(",", ":"), allow_nan=False) + "\n"
            )
    assert len(set(selected)) == len(list(dest.glob("*.json"))) == 12
    scan(dest, dest.parent)


if __name__ == "__main__":
    folder, path = map(Path, sys.argv[1:3])
    path.mkdir(exist_ok=True, parents=True)
    key = sys.argv[3]
    report(folder, path, key)
    if len(sys.argv) > 4:
        export(sys.argv[4], folder, path, key)
