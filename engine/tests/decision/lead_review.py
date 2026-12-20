"""Paired observation only. No data from here enters a policy."""

import csv
import gzip
from itertools import groupby
from math import hypot
from pathlib import Path
from statistics import mean, median
import sys

from layers import archive, rows, save


def stages(inputs, out):
    table = []
    for arm, root in inputs.items():
        data = rows(root, "fh_stage")
        assert len(data) == 1800
        archive(out, "stage_" + arm, data)
        for route in ["all", "0", "1", "2"]:
            s = [x for x in data if route in ("all", x["route"])]
            window = [x for x in s if int(x["window"])]
            table.append(
                dict(
                    build=arm,
                    route=route,
                    n=len(s),
                    sighted=sum(float(x["belief"]) >= 0 for x in s),
                    median_belief_m=median(
                        float(x["belief"]) for x in s if float(x["belief"]) >= 0
                    ),
                    set_late=sum(int(x["margin_ms"]) < 0 for x in s),
                    **{
                        "median_" + f: median(float(x[f]) for x in s)
                        for f in (
                            "flight_us",
                            "margin_ms",
                            "palm_to_command",
                            "ball_to_command",
                            "relative",
                        )
                    },
                    misses=len(s) - len(window),
                    windows=len(window),
                    diagnostic_back_or_edge=sum(
                        x["front_probe"] == "0" for x in window
                    ),
                    diagnostic_unseen=sum(x["front_probe"] == "-1" for x in window),
                    window_relative_mps=median(float(x["relative"]) for x in window),
                    mean_capacity=mean(float(x["capacity"]) for x in window),
                    mean_grip_probability=mean(float(x["p"]) for x in window),
                    grip_losses=sum(x["secure"] == "0" for x in window),
                    secure=sum(int(x["secure"]) for x in s),
                )
            )
    save(out, "fh_stages", table)
    assert rows(inputs["locked"], "fh_stage") == rows(inputs["K"], "fh_stage")
    assert (
        rows(inputs["locked"], "floating")
        == rows(out.parent / "cx6k", "floating")[:12600]
    )


def menus(path):
    with gzip.open(path / "offers.csv.gz", "rt") as f:
        for seed, group in groupby(csv.DictReader(f), lambda x: x["seed"]):
            options = list(group)
            (best,) = [x for x in options if int(x["won"])]
            yield seed, best, options


def identity(o):
    return tuple(
        o[k]
        for k in "arc style mode speed elevation azimuth spin sx sy sz delay flight x y z".split()
    )


def prices(root, out):
    pairs = []
    summary = []
    for build in ("diag", "final"):
        alt = root / (build + "-prices")
        for (i, old, _), (j, new, options), r in zip(
            menus(root / "k-prices"), menus(alt), rows(alt, "quote"), strict=True
        ):
            assert i == j == r["seed"]
            common = next((x for x in options if identity(x) == identity(old)), None)
            chosen = float(new["ep"])
            # Different refinements may not have sampled the same request.
            # Quote all 1,800 old requests without adding them to the menu.
            old_price = float(r["k_value"])
            error = abs(float(r["replayed"]) - chosen)
            if common:
                error = max(error, abs(old_price - float(common["ep"])))
            assert error < 1e-9, (i, error)
            pairs.append(
                dict(
                    build=build,
                    seed=i,
                    route=(int(i) - 100000) // 4 % 3,
                    m=5 * (1 + int(i) % 4),
                    changed=int(identity(new) != identity(old)),
                    shared=int(bool(common)),
                    k_ep=old["ep"],
                    k_quoted=old_price,
                    chosen=chosen,
                    delta_ep=chosen - old_price,
                    delta_loose=float(r["chosen_loose_ep"]) - float(r["k_loose_ep"]),
                    delta_other=chosen
                    - old_price
                    - (float(r["chosen_loose_ep"]) - float(r["k_loose_ep"])),
                    k_loose=float(r["k_loose_ep"]),
                    chosen_loose=float(r["chosen_loose_ep"]),
                    reconstruction_error=error,
                    k_catch=r["k_catch"],
                    chosen_catch=new["p_catch"],
                    k_drop=r["k_drop"],
                    chosen_drop=new["p_drop"],
                    **{
                        side + "_" + k: x[k]
                        for side, x in [("k", old), ("chosen", new)]
                        for k in (
                            "flight",
                            "arc",
                            "speed",
                            "elevation",
                            "delay",
                            "x",
                            "y",
                            "z",
                            "rank",
                        )
                    },
                )
            )
        for route in range(3):
            s = [x for x in pairs if x["build"] == build and x["route"] == route]
            assert len(s) == 600
            summary.append(
                dict(
                    build=build,
                    route=route,
                    n=len(s),
                    **{k: sum(x[k] for x in s) for k in ("changed", "shared")},
                    max_reconstruction_error=max(x["reconstruction_error"] for x in s),
                    higher_ep=sum(x["delta_ep"] > 1e-9 for x in s),
                    lower_ep=sum(x["delta_ep"] < -1e-9 for x in s),
                    longer=sum(
                        float(x["chosen_flight"]) > float(x["k_flight"]) + 1e-9
                        for x in s
                    ),
                    **{
                        "median_" + k: median(float(x[k]) for x in s)
                        for k in (
                            "k_flight",
                            "chosen_flight",
                            "k_ep",
                            "k_quoted",
                            "chosen",
                            "delta_ep",
                            "delta_loose",
                            "delta_other",
                            "k_catch",
                            "chosen_catch",
                            "k_drop",
                            "chosen_drop",
                        )
                    },
                )
            )
    archive(out, "quotes", pairs)
    save(out, "quote_summary", summary)


def arrows(data, out):
    keys = ["seed", "ms", "archer", "target"]

    def key(r):
        return tuple(r[x] for x in keys)

    def ledger(name):
        return {key(x): x for i in range(10) for x in rows(data / f"r{i}", name)}

    before = ledger("arrow_price")
    truth = ledger("arrow_truth")
    result = []
    for a in rows(out, "after_arrows"):
        b, t = before[key(a)], truth[key(a)]
        xy = lambda r, prefix: complex(float(r[prefix + "x"]), float(r[prefix + "y"]))
        origin = xy(t, "origin_")
        track = xy(b, "")
        initial_v = xy(t, "v")
        velocity = xy(b, "v")
        arrival = xy(t, "")
        aim = xy(a, "aim_")
        noisy = xy(a, "")
        h = float(t["flight_ms"]) / 1000
        censored = int(t["censored"])
        cost = float(b["arrow_price"]) + float(b["points_price"])
        assert abs(float(b["benefit"]) - cost - float(b["net"])) < 1e-10
        result.append(
            dict(
                **a,
                **{"decision_" + k: v for k, v in b.items() if k not in keys},
                **{"plane_" + k: v for k, v in t.items() if k not in keys},
                prices_covered=int(float(b["net"]) >= 0),
                best_raw=int(float(b["net"]) >= float(b["alternative_ep"])),
                track_error=abs(origin - track),
                velocity_error=abs(initial_v - velocity),
                forecast_lead=abs(aim - track),
                execution_error=abs(noisy - aim),
                **{
                    k: "" if censored else x
                    for k, x in dict(
                        aim_error=abs(aim - arrival),
                        miss=abs(noisy - arrival),
                        no_lead=abs(track - arrival),
                        true_cv_error=abs(origin + initial_v * h - arrival),
                        cv_error=abs(track + velocity * h - arrival),
                    ).items()
                },
            )
        )
    assert len(result) == len(truth)
    save(out, "arrow_review", result)
    table = []
    for kind, s in [
        ("all", result),
        ("at_most_5pct", [x for x in result if float(x["p"]) <= 0.05]),
        ("above_5pct", [x for x in result if float(x["p"]) > 0.05]),
    ]:
        if not s:
            continue
        plane = [x for x in s if not int(x["plane_censored"])]
        table.append(
            dict(
                group=kind,
                released=len(s),
                at_plane=len(plane),
                mean_p=mean(float(x["p"]) for x in s),
                **{
                    k: sum(int(x[k]) for x in s)
                    for k in ("prices_covered", "best_raw", "freeze")
                },
                **{
                    "mean_" + k: mean(float(x["decision_" + k]) for x in s)
                    for k in (
                        "benefit",
                        "arrow_price",
                        "points_price",
                        "net",
                        "alternative_ep",
                    )
                },
                **{
                    "median_" + k: median(float(x[k]) for x in plane) if plane else ""
                    for k in (
                        "decision_age_ms",
                        "plane_flight_ms",
                        "track_error",
                        "velocity_error",
                        "forecast_lead",
                        "execution_error",
                        "aim_error",
                        "miss",
                        "no_lead",
                        "true_cv_error",
                        "cv_error",
                    )
                },
            )
        )
    save(out, "arrow_costs", table)


if __name__ == "__main__":
    mode, *folders = sys.argv[1:]
    if mode == "prices":
        prices(*map(Path, folders))
    elif mode == "arrows":
        arrows(*map(Path, folders))
    elif mode == "stages":
        k, f, d, l, out = map(Path, folders)
        stages(dict(K=k, locked=f, diag=d, final=l), out)
    else:
        raise ValueError(mode)
