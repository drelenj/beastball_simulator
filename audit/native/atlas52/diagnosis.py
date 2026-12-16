"""Reduce observer evidence to one row per release and auditable distributions."""

import csv, json
from math import hypot, sqrt, degrees, atan2, dist, floor
from statistics import mean, median
from collections import Counter, defaultdict
from .observe import ROOT, load, bm
from .lab import plane, hit
from .outcomes import flight


def table(path, rows):
    with (ROOT / path).open("w") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {k: round(v, 6) if isinstance(v, float) else v for k, v in row.items()}
            )


def need(body, spot, *, planar=False):
    """Straight-line time from release, keeping release hand height.
    Lower-dimensional benchmark, not a failed motor reconstruction."""
    dx, dy, dz = (
        q - p - o
        for p, q, o in zip((body["x"], body["y"], body["z"]), spot, body["hands"])
    )
    if planar:
        dz = 0.0
    if abs(dz) > body["reach"]:
        return None
    d = hypot(dx, dy)
    gap = d - sqrt(body["reach"] ** 2 - dz**2)
    if gap <= 0:
        return 0.0
    v = (body["vx"] * dx + body["vy"] * dy) / d
    a = body["accel"]
    cap = max(v, body["speed"] * 0.88)
    t = (sqrt(v * v + 2 * a * gap) - v) / a
    if v + t * a > cap:
        t = (cap - v) / a + (gap - (cap**2 - v * v) / (2 * a)) / cap
    return t * 1000


def margin(row, k):
    return k["reach"] - dist(
        row["ball"], [v + o for v, o in zip(row["xyz"], row["hands"])]
    )


def witness(arm, seed, events, index, keepers, ground, r, own=False):
    t = r["t"]
    kind, j = flight(events, index, keepers, ground)
    if own:
        kind, j = "own", index + 3
    end = events[j]["t_ms"] if j is not None else events[-1]["t_ms"]
    k = r["release"]
    gx = r["gx"]
    P = tuple(r["material"])
    radius = r["radius"]
    contact = [
        e
        for e in events[index + 1 : (j + 1 if j else None)]
        if e["event"] in ("touch", "keeper_contact", "control")
        and e["data"].get("player") == r["keeper"]
    ]
    cross = r["plane"]
    near = r["closest"]
    if cross and cross["t"] > end + 1:
        cross = None
    if near and near["t"] > end + 1:
        near = None
    history = [d for d in r["decisions"] if d["t"] < end]
    first = next(
        (
            d
            for d in history
            if d["kind"] == "save" and d["capture"] is not None and d["capture"] >= t
        ),
        None,
    )
    moving = [
        d
        for d in history
        if d["course"] and d["capture"] >= t and hypot(*d["course"][3:]) > 0
    ]
    motors = [m for m in r["motors"] if m[0] < end]
    initial = r["initial"] or {}
    last = history[-1] if history else initial
    v = r["v"]
    origin = r["origin"]
    aim = r["aim"] or (None,) * 3
    free = plane((*origin, *v), P, radius, gx, whole=False)
    target = hit((*origin, *v), P, radius, gx)
    near_margin = margin(near, k) if near else None
    if contact:
        reason = "touched"
    elif kind == "blocked":
        reason = "field_stop"
    elif kind != "goal":
        reason = "off_or_dead"
    elif not near:
        reason = "no_sample"
    elif not near["eligible"]:
        reason = "ineligible"
    elif near_margin >= 0:
        reason = "inside_unsecured"
    elif near["ball"][2] < near["xyz"][2] + near["hands"][2] - k["reach"]:
        reason = "below_hands"
    elif near["ball"][2] > near["xyz"][2] + near["hands"][2] + k["reach"]:
        reason = "above_hands"
    else:
        reason = "outside_3d"
    if not moving:
        choice = "no_moving_course"
    elif not first:
        choice = "no_save"
    elif near and near["t"] < first["t"]:
        choice = "after_passage"
    elif any(m[1] == "launch" for m in motors):
        choice = "launch"
    elif any(m[1] in ("step", "approach") for m in motors):
        choice = "step"
    else:
        choice = "no_step"

    # Directly compare delivered velocity with release-only material replay
    # before the first disruption of the shot.
    def compare():
        for d in moving:
            age = (d["capture"] - t) * 0.001
            if age <= 0:
                continue
            if any(
                e["event"] == "touch" and e["t_ms"] <= d["capture"]
                for e in events[index + 1 : j + 1]
            ):
                break
            a, _, grounded = bm.fly((*origin, *v), age, P, radius, True)
            if grounded:
                break
            yield d["course"][5] - a[5]

    errors = list(compare()) if j is not None else []
    distance = hypot(origin[0] - gx, origin[1] - 50)
    row = dict(
        config=arm,
        seed=seed,
        id=r["id"],
        t=t,
        actor=r["actor"],
        keeper=r["keeper"],
        gx=gx,
        distance=distance,
        perpendicular=abs(origin[0] - gx),
        speed=hypot(*v),
        elevation=degrees(atan2(v[2], hypot(*v[:2]))),
        aim_y=aim[1],
        aim_z=aim[2],
        unopposed_y=free and free[0],
        unopposed_z=free and free[1],
        dy=free[0] - aim[1] if free and aim[1] is not None else None,
        dz=free[1] - aim[2] if free and aim[2] is not None else None,
        on_target=int(target),
        outcome=kind or "censored",
        goal=int(kind in ("goal", "own")),
        end_ms=end - t,
        depth=abs(k["x"] - gx),
        lateral=k["y"] - 50,
        initial=initial.get("kind"),
        age_ms=t - initial["capture"] if initial.get("capture") is not None else None,
        last=last.get("kind"),
        final_age_ms=end - last["capture"] if last.get("capture") is not None else None,
        save_ms=first and first["t"] - t,
        first_course_ms=moving[0]["t"] - t if moving else None,
        avg_vz_bias=mean(errors) if errors else None,
        contact=int(bool(contact)),
        reason=reason,
        choice=choice,
    )
    for key, data in [("closest", near), ("plane", cross)]:
        # Distinguish the last instruction still available at passage from
        # a response that was only delivered while the ball was behind him.
        if data:
            decision = next(
                (d for d in reversed(history) if d["t"] <= data["t"]), initial
            )
        else:
            decision = {}
        row[key + "_intent"] = decision.get("kind")
        row[key + "_reason"] = decision.get("reason")
        row[key + "_age_ms"] = (
            data["t"] - decision["capture"]
            if decision.get("capture") is not None
            else None
        )
        row.update(
            {
                key + "_" + n: data and value(data)
                for n, value in dict(
                    ms=lambda s: s["t"] - t,
                    depth=lambda s: abs(s["xyz"][0] - gx),
                    lateral=lambda s: s["xyz"][1] - 50,
                    z=lambda s: s["xyz"][2],
                    ball_y=lambda s: s["ball"][1],
                    ball_z=lambda s: s["ball"][2],
                    margin=lambda s: margin(s, k),
                    need_ms=lambda s: need(k, s["ball"]),
                    planar_need_ms=lambda s: need(k, s["ball"], planar=True),
                    available_minus_planar_ms=lambda s: s["t"]
                    - t
                    - need(k, s["ball"], planar=True),
                    after_save_ms=lambda s: (s["t"] - first["t"]) if first else None,
                ).items()
            }
        )
    for i, axis in enumerate("yz", 1):
        row["actual_d" + axis] = (
            cross["ball"][i] - aim[i] if cross and aim[i] is not None else None
        )
    row["intents"] = json.dumps(
        [
            [
                d["t"] - t,
                d["kind"],
                d["t"] - d["capture"] if d["capture"] is not None else None,
            ]
            for d in history
        ],
        separators=(",", ":"),
    )
    row["motors"] = json.dumps([[at - t, m] for at, m in motors], separators=(",", ":"))
    return row


def rows(arm, seed):
    file = load(ROOT / "witness" / f"{arm}-{seed}.gz")
    g = load(ROOT.parent / "atlas51" / arm / f"{seed}.json.gz")
    assert file["trace"] == g["trace_hash"]
    ev = g["official"]
    ids = {e["id"]: i for i, e in enumerate(ev)}
    k = {
        p["player"] for p in g["box_score"]["players"] if p["legacy_position"] == "KPR"
    }
    eyes = load(ROOT / "sight" / f"{arm}-{seed}.gz")
    for r, eye in zip(file["shots"], eyes, strict=True):
        assert eye["id"] == r["id"]
        row = witness(arm, seed, ev, ids[r["id"]], k, file["ground"], r)
        scans = [f for f in eye["frames"] if r["t"] <= f[0] < r["t"] + row["end_ms"]]
        row.update(
            facing_x=eye["initial"][0],
            facing_y=eye["initial"][1],
            facing_net=int(eye["initial"][0] * (1 if r["gx"] == 0 else -1) < 0),
            frames=len(scans),
            mask_blocked=sum(not f[1] for f in scans),
            outside_cone=sum(f[1] and not f[2] for f in scans),
            visible=sum(f[1] and f[2] for f in scans),
            field_facing_visible=sum(f[1] and f[3] for f in scans),
            actual_first_visible_ms=next(
                (f[0] - r["t"] for f in scans if f[1] and f[2]), None
            ),
            field_first_visible_ms=next(
                (f[0] - r["t"] for f in scans if f[1] and f[3]), None
            ),
        )
        yield row


def summary(data):
    def med(k):
        return median(x) if (x := [r[k] for r in data if r[k] is not None]) else None

    def counts(k):
        return json.dumps(
            Counter(r[k] or "unknown" for r in data),
            sort_keys=True,
            separators=(",", ":"),
        )

    return dict(
        n=len(data),
        unopposed_rate=mean(r["on_target"] for r in data),
        goals=sum(r["goal"] for r in data),
        contacts=sum(r["contact"] for r in data),
        saves=sum(r["save_ms"] is not None for r in data),
        planes=sum(r["plane_ms"] is not None for r in data),
        **{
            k: med(k)
            for k in (
                "distance",
                "speed",
                "elevation",
                "aim_y",
                "aim_z",
                "dy",
                "dz",
                "actual_dy",
                "actual_dz",
                "depth",
                "lateral",
                "age_ms",
                "first_course_ms",
                "save_ms",
                "avg_vz_bias",
                "closest_ms",
                "closest_margin",
                "closest_need_ms",
                "plane_ms",
                "plane_age_ms",
                "closest_age_ms",
                "plane_depth",
                "plane_lateral",
                "plane_margin",
                "plane_need_ms",
                "plane_planar_need_ms",
                "plane_available_minus_planar_ms",
            )
        },
        **{
            k: counts(k)
            for k in (
                "initial",
                "last",
                "reason",
                "choice",
                "outcome",
                "closest_reason",
                "plane_reason",
            )
        },
    )


def groups(data):
    groups = defaultdict(list)
    for r in data:
        bins = [
            10 * floor(r["distance"] / 10),
            10 * floor(r["speed"] / 10),
            5 * floor(r["elevation"] / 5),
        ]
        for b in (
            bins,
            [bins[0], "*", "*"],
            ["*", bins[1], "*"],
            ["*", "*", bins[2]],
            ["*"] * 3,
        ):
            groups[r["config"], *b].append(r)
    return [
        dict(arm=k[0], d=k[1], v=k[2], angle=k[3], **summary(group))
        for k, group in sorted(groups.items(), key=lambda x: str(x[0]))
    ]


def report():
    data = [
        r
        for a, n in [("PC9", 4), ("EB8", 2)]
        for i in range(1, n + 1)
        for r in rows(a, i)
    ]
    assert all(r["outcome"] != "censored" for r in data)
    table("shots.csv", data)
    table("bands.csv", groups(data))
    table(
        "perpendicular.csv",
        groups([dict(r, distance=r["perpendicular"]) for r in data]),
    )
    breakdown = []
    for name in ("PC9", "EB8"):
        long = [r for r in data if r["config"] == name and r["distance"] >= 60]
        for label, test in [
            ("all", lambda r: True),
            ("touched", lambda r: r["contact"]),
            ("untouched_goal", lambda r: r["goal"] and not r["contact"]),
            (
                "untouched_no_course",
                lambda r: r["goal"]
                and not r["contact"]
                and r["choice"] == "no_moving_course",
            ),
        ]:
            sub = [r for r in long if test(r)]
            breakdown.append(
                dict(
                    arm=name,
                    subset=label,
                    n=len(sub),
                    **{
                        k: sum(r[k] for r in sub)
                        for k in (
                            "facing_net",
                            "frames",
                            "mask_blocked",
                            "outside_cone",
                            "visible",
                            "field_facing_visible",
                        )
                    },
                    no_ball_at_closest=sum(
                        r["closest_reason"] == "no_delivered_ball_belief" for r in sub
                    ),
                    no_threat_at_closest=sum(
                        r["closest_reason"] == "no_believed_threat" for r in sub
                    ),
                    goal_threat_at_closest=sum(
                        r["closest_reason"] == "believed_goal_crossing" for r in sub
                    ),
                    **{
                        k + "_past_closest_at_200ms": sum(
                            r["closest_ms"] is not None
                            and (
                                r[k + "_first_visible_ms"] is None
                                or r[k + "_first_visible_ms"] + 200 > r["closest_ms"]
                            )
                            for r in sub
                        )
                        for k in ("actual", "field")
                    },
                    no_visible=sum(r["visible"] == 0 for r in sub),
                    no_visible_but_fieldward=sum(
                        r["visible"] == 0 and r["field_facing_visible"] > 0 for r in sub
                    ),
                )
            )
    table("visibility.csv", breakdown)
    goals = [r for r in data if r["goal"] and r["distance"] >= 30]
    own = load(ROOT / "own.gz")
    ev = load(ROOT.parent / "atlas51/EB8/1.json.gz")["official"]
    goals.append(
        witness(
            "EB8",
            1,
            ev,
            next(i for i, e in enumerate(ev) if e["id"] == 1062),
            {own["keeper"]},
            [],
            own,
            True,
        )
    )
    table("goals30.csv", goals)
    table("goal_bands.csv", groups(goals))
    for arm in ("PC9", "EB8"):
        part = [r for r in data if r["config"] == arm and r["distance"] >= 60]
        for sample in (part, [r for r in part if r["goal"] and not r["contact"]]):
            print(arm, summary(sample))


if __name__ == "__main__":
    report()
