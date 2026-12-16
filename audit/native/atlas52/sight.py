"""Disaggregate missing ball observations. Counterfactual is for audit only."""

import math, sys
from unittest.mock import patch
from native import port, individuation, prism_registry
from .observe import ROOT, load, save, run


def probe(arm, seed):
    old = load(ROOT.parent / "atlas51" / arm / f"{seed}.json.gz")
    cfg, teams = run.match_inputs(old["config"])
    d = run.Build(seed, cfg, teams).create(record=False)
    d.enable_stats()
    p = d.port
    m = p.m
    s = m.s
    visibility = port.visibility
    release = m.e.release
    rows = []
    active = None

    def emit(pid, v, kind="pass", *args, **kwargs):
        nonlocal active
        ok = release(pid, v, kind, *args, **kwargs)
        if ok:
            active = None
            if kind == "shot":
                k = next(
                    q
                    for q in s.players.values()
                    if q.active and q.role == "keeper" and q.team != s.players[pid].team
                )
                active = dict(t=s.now, keeper=k.id, initial=k.facing, frames=[])
                rows.append(active)
        return ok

    def capture(viewers, endpoints, blockers):
        nonlocal active
        mask = visibility(viewers, endpoints, blockers)
        if active and (s.ball.carrier or s.restart):
            active = None
        if active:
            k = s.players[active["keeper"]]
            j = next((j for j, w in enumerate(viewers) if w[0] == k.id), None)
            if j is not None:
                i = next(i for i, pt in enumerate(endpoints) if pt[0] == port.C.BALL)
                dx, dy = s.ball.x - k.x, s.ball.y - k.y
                half = individuation.visual_half_angle(k.native_individual["vision"])
                radar = prism_registry.radar_radius(k.native_registry["awareness"])

                def cone(facing):
                    return (
                        hypot <= radar
                        or dx * facing[0] + dy * facing[1] >= math.cos(half) * hypot
                    )

                hypot = math.hypot(dx, dy)
                active["frames"].append(
                    (
                        s.now,
                        bool(mask[j, i]),
                        cone(k.facing),
                        cone((s.attack_sign(k.team), 0)),
                        *k.facing,
                        half,
                        hypot,
                    )
                )
        return mask

    m.e.release = emit
    with patch.object(port, "visibility", capture):
        d.play(None)
    result = d.result()
    assert all(
        result[key] == old[key]
        for key in (
            "score",
            "status",
            "invariants",
            "steps",
            "state_hash",
            "trace_hash",
        )
    )
    previous = load(ROOT / "witness" / f"{arm}-{seed}.gz")["shots"]
    for a, b in zip(rows, previous, strict=True):
        assert a["t"] == b["t"] and a["keeper"] == b["keeper"]
        a["id"] = b["id"]
    save(ROOT / "sight" / f"{arm}-{seed}.gz", rows)


if __name__ == "__main__":
    probe(sys.argv[1], int(sys.argv[2]))
