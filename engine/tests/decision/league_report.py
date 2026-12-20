"""Summarize D10 with all samples kept separate from training."""

from collections import defaultdict
import sys
from pathlib import Path
from statistics import mean
from layers import archive, compare, rows, save, lab


def live(root, out):
    paths = [root / f"r{i}" for i in range(10)]
    tables = defaultdict(list)
    compare(paths, "expanded", tables)
    # The live policy can elect never to release a particular action.
    # Keep an explicit denominator in D3 even when no such rows exist.
    for kind in ("catch", "intercept", "drop", "boundary", "goal", "tackle", "strip"):
        if not any(x["outcome"] == kind for x in tables["D3"]):
            tables["D3"].append(
                dict(
                    sample="expanded",
                    outcome=kind,
                    n=0,
                    forecast="",
                    actual="",
                    se="",
                    result="NO_SAMPLE",
                )
            )
    for table, records in tables.items():
        if not records:
            continue
        (archive if table in ("contacts", "paths", "dives", "predictions") else save)(
            out, table, records
        )
    for table in ["dive_options", "spells", "commit"]:
        data = [row for path in paths for row in rows(path, table)]
        if data:
            (archive if table == "commit" else save)(out, table, data)
    # Compare trunk paths to the same stepped ball at every live frame.
    by = defaultdict(list)
    for path in paths:
        for row in rows(path, "steering"):
            by[row["seed"], row["release"]].append(row)
    records = []
    for event in tables["receivers"]:
        cell = by[event["seed"], event["release"]]
        records.append(
            dict(
                **event,
                **{
                    key: min((float(row[key]) for row in cell), default="")
                    for key in ("live_gap", "hold_course_gap", "steer_gap")
                },
            )
        )
    if records:
        save(out, "steering", records)
    trace = []
    for path in paths:
        actions = rows(path, "commit")
        for play in rows(path, "plays"):
            choices = [row for row in actions if row["seed"] == play["seed"]]
            picked = [r for r in choices if int(r["finish"])]
            trace.append(
                dict(
                    seed=play["seed"],
                    choices=len(choices),
                    commit=len(picked),
                    strips=sum(int(r["strip"]) for r in picked),
                    end=play["end"],
                    closest=min((float(r["distance"]) for r in choices), default=""),
                    mean_delta=(
                        mean(
                            float(r["finish_EP"]) - float(r["selected_EP"])
                            for r in choices
                        )
                        if choices
                        else ""
                    ),
                )
            )
    save(out, "defence", trace)
    for table in ("summary", "D3"):
        for r in tables[table]:
            print(r)


def breakdown(root, out):
    choices = rows(out, "commit")
    by_spell = []
    last = {}
    for x in rows(out, "spells"):
        s = x["seed"]
        start = last.get(s, -1)
        stop = int(x["ms"])
        decisions = [
            d for d in choices if d["seed"] == s and start < int(d["ms"]) <= stop
        ]
        picked = [d for d in decisions if int(d["finish"])]
        by_spell.append(
            dict(
                **x,
                after_previous_ms=start,
                options=len(decisions),
                selected=len(picked),
                strip_choices=sum(int(d["strip"]) for d in picked),
                closest_selected=min(
                    (float(d["distance"]) for d in picked), default=""
                ),
                mean_finish_delta=(
                    mean(
                        float(d["finish_EP"]) - float(d["selected_EP"])
                        for d in decisions
                    )
                    if decisions
                    else ""
                ),
            )
        )
        last[s] = stop
    save(out, "spells_by_end", by_spell)
    save(
        out,
        "groundings",
        [
            r
            for i in range(10)
            for r in rows(root / f"r{i}", "grounds")
            if int(r["carrier"])
        ],
    )
    key = lambda x: (x["seed"], x["ms"], x["id"])
    choices = {key(x): x for x in rows(out, "dive_options")}
    save(
        out,
        "dive_check",
        [
            dict(
                **x,
                **{
                    k: v
                    for k, v in choices[key(x)].items()
                    if k not in ("seed", "ms", "id", "dt")
                },
            )
            for x in rows(out, "dives")
        ],
    )


if __name__ == "__main__":
    root, out = map(Path, sys.argv[1:])
    live(root, out)
    breakdown(root, out)
