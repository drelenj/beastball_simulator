"""Paired launch choices and per-spell tackles. Only D10 is unconstrained."""

import sys
from pathlib import Path
from statistics import median as sample_median
from math import hypot
from layers import rows, save


def median(values):
    data = list(values)
    return sample_median(data) if data else ""


def comparison(folder):
    x = rows(folder, "control_PL1_plays")
    y = rows(folder, "PL1_plays")
    data = []
    for route in ["all", "0", "1", "2"]:
        old, new = [
            [r for r in batch if route == "all" or r["route"] == route]
            for batch in (x, y)
        ]
        assert [z["seed"] for z in old] == [z["seed"] for z in new]
        pairs = [(a, b) for a, b in zip(old, new) if a["release"] and b["release"]]
        different = sum(
            any(
                a[k] != b[k]
                for k in ["release", "forecast_s", "aim_x", "aim_y", "speed"]
            )
            for a, b in pairs
        )
        for name, batch in [("baseline", old), ("fitted", new)]:
            launched = [r for r in batch if r["release"]]
            data.append(
                dict(
                    route=route,
                    model=name,
                    starts=len(batch),
                    paired=len(pairs),
                    different=different,
                    throws=len(launched),
                    decision_to_arrival_s=median(
                        float(r["forecast_s"]) for r in launched
                    ),
                    launch_speed=median(float(r["speed"]) for r in launched),
                    release_ms=median(float(r["release"]) for r in launched),
                    downfield_aim_from_start_m=median(
                        float(r["aim_x"]) - 20 for r in launched
                    ),
                    reachable=sum(int(r["reachable"]) for r in launched),
                    completions=sum(r["end"] in ("target", "other") for r in launched),
                )
            )
    save(folder, "choices_PL1", data)
    data = []
    for path in [folder.parent / "cx6l", folder]:
        spells = rows(path, "spells_by_end")
        leads = rows(path, "leads") if int(rows(path, "summary")[0]["passes"]) else []
        selected = [s for s in spells if int(s["selected"])]
        played = rows(path, "summary")[0]
        data.append(
            dict(
                sample=path.name,
                passes=len(leads),
                median_decision_to_arrival_s=median(float(x["eta"]) for x in leads),
                median_receiver_to_aim_at_release_m=median(
                    hypot(
                        float(x["tx"]) - float(x["initial_x"]),
                        float(x["ty"]) - float(x["initial_y"]),
                    )
                    for x in leads
                ),
                intended_reachable=played["reachable"],
                complete=played["complete"],
                carries=len(spells),
                committed_spells=len(selected),
                tackles=sum(int(s["tackle"]) for s in spells),
                tackles_per_carry=sum(int(s["tackle"]) for s in spells) / len(spells),
                missed_spells=sum(not int(s["tackle"]) for s in selected),
                strips=sum(int(s["strip"]) for s in spells),
            )
        )
    save(folder, "choices_D10", data)


if __name__ == "__main__":
    comparison(Path(sys.argv[1]))
