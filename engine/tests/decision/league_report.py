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
    for table, records in tables.items():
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


if __name__ == "__main__":
    live(*map(Path, sys.argv[1:]))
