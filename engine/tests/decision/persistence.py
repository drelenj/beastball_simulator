"""Summarize action changes and swept arrows in full D10 shards."""

from collections import Counter
from pathlib import Path
from statistics import mean, median
import sys
from layers import rows, save, archive


def flights(p, q, out):
    """Median-body attempts by fixture row on matching seeds. Referenced from METHOD.md."""
    table = []
    by_route = []
    for key, root in [("K_with_wrist", p), ("L", q)]:
        if root is None:
            # Reuse the archived launch rows of the identical-throw arm.
            for r in rows(out / "diagnosis", "pass_review"):
                if r["policy"] == key:
                    table.append(dict(r, flight_ms=int(r["flight_ms"])))
        else:
            for body, launch, catch in zip(
                rows(root, "body"), rows(root, "P1"), rows(root, "P1_catch"), strict=True
            ):
                if body["passer"] != "4" or body["receiver"] != "4":
                    continue
                assert body["seed"] == launch["seed"] == catch["seed"]
                table.append(
                    dict(
                        policy=key,
                        **body,
                        flight_ms=int(launch["eta_ms"]) - int(launch["release_ms"]),
                        tx=launch["tx"],
                        ty=launch["ty"],
                        speed=catch["relative_mps"],
                        first=catch["first"],
                        met=launch["meet"],
                    )
                )
        assert sum(x["policy"] == key for x in table) == 1800
        for route in "012":
            for m in ["5", "10", "15", "20", "all"]:
                t = [
                    x
                    for x in table
                    if x["policy"] == key
                    and x["route"] == route
                    and m in ("all", x["m"])
                ]
                r = [x for x in t if int(x["reachable"])]
                by_route.append(
                    dict(
                        build=key,
                        route=route,
                        m=m,
                        n=len(t),
                        median_flight_ms=median(x["flight_ms"] for x in t),
                        median_speed=median(float(x["speed"]) for x in t),
                        met=sum(int(x["met"]) for x in t),
                        reachable=len(r),
                        **{
                            k: sum(int(x[k]) for x in r)
                            for k in (
                                "window",
                                "body",
                                "forearm",
                                "solid_hand",
                                "back_or_edge",
                                "secure",
                            )
                        },
                    )
                )
    archive(out, "pass_review", table)
    save(out, "pass_review_routes", by_route)


def paired(root, out):
    base = rows(out.parent / "cx6k", "body")
    second = rows(root, "body")
    losses, table = [], []
    for before, after in zip(base, second, strict=True):
        assert all(
            before[k] == after[k] for k in ("seed", "m", "route", "passer", "receiver")
        )
        if before["passer"] == before["receiver"] == "4":
            if before["forearm"] == before["reachable"] == "1":
                losses.append(dict(**after, prior_gap=before["gap"]))
    assert len(losses) == 167
    for tag, records in [("K", base), ("wrist only", second), ("lost 167", losses)]:
        subset = [
            a
            for a in records
            if a["passer"] == a["receiver"] == "4"
            and (tag == "lost 167" or a["reachable"] == "1")
        ]
        table.append(
            dict(
                arm=tag,
                n=len(subset),
                **{
                    k: sum(int(x[k]) for x in subset)
                    for k in (
                        "secure",
                        "forearm",
                        "body",
                        "window",
                        "solid_hand",
                        "back_or_edge",
                    )
                },
            )
        )
    save(out, "forearm_pairs", losses)
    save(out, "wrist", table)
    archive(out, "paired_body", second)


def batch(root, out, tag):
    summary, log, arrows = [], [], []
    groups = Counter()
    event_counts = Counter()
    old = rows(out.parent / "cx6k", "plays") if tag == "before" else rows(out, "plays")
    for i in range(10):
        folder = root / f"r{i}"
        plays = rows(folder, "plays")
        assert len(plays) == 42
        for x in plays:
            assert dict(x, sample="expanded") == old[int(x["seed"]) - 1], x
        shots = rows(folder, "arrows")
        assert sum(x["first"] != "dead" for x in shots) == sum(
            int(p["arrows"]) for p in plays
        )
        arrows.extend(shots)
        choices = rows(folder, "persistence")
        for x in choices:
            prev, now = x["prior"], x["choice"]
            if prev == "-1":
                continue
            groups["pairs"] += 1
            if prev == now and x["old"] == x["target"]:
                continue
            groups["changes"] += 1
            groups["pulled" if int(x["trigger"]) else "cadence"] += 1
            event_counts[int(x["trigger"])] += 1
            if prev == now == "12":
                groups["mark"] += 1
                groups["sent" if x["signal"] == "6" else "silent"] += 1
            if {now, prev} == {"8", "9"}:
                groups["flips"] += 1
            log.append(x)
    duration = sum(int(p["ms"]) for p in old) * 26 / 1000
    stats = dict(
        build=tag,
        player_seconds=duration,
        **{
            k: groups[k]
            for k in (
                "pairs",
                "changes",
                "pulled",
                "cadence",
                "mark",
                "sent",
                "silent",
                "flips",
            )
        },
    )
    for k in ("changes", "pulled", "cadence", "mark", "sent", "silent"):
        stats[k + "_rate"] = groups[k] / (
            duration if k in ("changes", "pulled", "cadence") else 420 * 11
        )
    archive(out, tag + "_changes", log)
    save(out, tag + "_arrows", arrows)
    save(
        out,
        tag + "_triggers",
        [dict(mask=k, n=v) for k, v in sorted(event_counts.items())],
    )
    live = [x for x in arrows if x["first"] != "dead"]
    contacts = [x for x in live if x["first"] == x["target"]]
    return stats, dict(
        build=tag,
        released=len(arrows),
        live=len(live),
        target=len(contacts),
        freezes=sum(int(x["freeze"]) for x in live),
        p_mean=mean(float(x["p"]) for x in live),
        median_aim_plane_miss=median(float(x["miss_xy"]) for x in live),
        other_bodies=sum(":" in x["first"] and x["first"] != x["target"] for x in live),
    )


def outcomes(out):
    # The old and new play sets are paired by seed. Keep unequal durations
    # in the rate denominators and count all incidents, regardless of impulse.
    safety = []
    for version, root in (("K", out.parent / "cx6k"), ("L", out)):
        count = Counter()
        for r in rows(root, "states"):
            count[r["kind"], r["movement"], r["state"]] += int(r["n"])
        for (kind, move, state), n in sorted(count.items()):
            safety.append(
                dict(
                    build=version,
                    kind=kind,
                    movement=move,
                    state=state,
                    n=n,
                    per_play=n / 420,
                )
            )
    save(out, "head_comparison", safety)
    sweep = rows(out, "A1_arrow")
    summary = []
    for rating in sorted({x["accuracy"] for x in sweep}, key=float):
        for code, route in enumerate(("stationary", "running", "cutting")):
            group = [
                x
                for x in sweep
                if x["accuracy"] == rating
                and int(x["route"]) == code
                and int(x["legal"])
            ]
            n, hits, panel, freeze = (
                sum(int(x[k]) for x in group) for k in ("n", "hits", "panel", "freeze")
            )
            assert n == 2500 and freeze == panel
            summary.append(
                dict(
                    accuracy=rating,
                    route=route,
                    n=n,
                    hits=hits,
                    strike=panel,
                    freeze=freeze,
                    hit_share=hits / n,
                    freeze_share=freeze / n,
                )
            )
    save(out, "strike_band", summary)


if __name__ == "__main__":
    ref, live, out = map(Path, sys.argv[1:])
    changes, arrows = zip(batch(ref, out, "before"), batch(live, out, "after"))
    save(out, "persistence", changes)
    save(out, "arrow_summary", arrows)
    outcomes(out)
