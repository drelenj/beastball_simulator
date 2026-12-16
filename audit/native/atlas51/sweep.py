"""Numerical last-menu checks on delivered fixtures, with no match state."""

from dataclasses import replace
from unittest.mock import patch
from native.rulebook.test_ep_currency import scene, carrier_menu
from native import ep_currency as ep
from .tables import table


def sweep():
    print(
        "# Continuity at old tactical boundaries\n\nThe pass columns use the actual scoring table. The shot columns show both the actual award and a fixed four-point award to separate the rule steps from the old tactical cuts. Means here are pre-noise menu values, in points.\n"
    )
    rows = []
    for sign in (-1, 1):
        for edge in (3, 4, 20, 22, 30, 32, 34):
            for d in (edge - 0.01, edge, edge + 0.01):
                v, b = scene(sign, d)
                dest = 100 - v.own_goal_x - sign * d
                w = replace(v, x=dest, body=replace(v.body, x=dest))
                fixed = replace(w, ladder_data=(0, 7, ((None, 4),), 0, *w.ladder_data[4:]))
                rows.append(
                    [
                        sign,
                        d,
                        *[
                            round(carrier_menu(x, b)[0][key], 6)
                            for x, key in [(v, "pass:A1"), (w, "shoot:"), (fixed, "shoot:")]
                        ],
                    ]
                )
    table("Direction/Metres/Pass/Shot/Fixed award shot", rows)
    rows = []
    for sign in (-1, 1):
        v, b = scene(sign)
        for t in (599, 600):
            rows.append([sign, "Control ms", t, carrier_menu(replace(v, own_control_ms=t), b)[0]["pass:A1"]])
        for time in (0.99, 1.0):
            with patch.object(ep.rb, "pass_exit_s", return_value=time):
                rows.append(
                    [sign, "Old exit seconds", time, carrier_menu(replace(v, rb319="A4"), b)[0]["pass:A1"]]
                )
        v, b = scene(sign, 1.0)
        for share in (0.24, 0.25):
            t = replace(b.tracks[0], vx=sign * 30 * share)
            rows.append(
                [sign, "Exchange stride", share, carrier_menu(v, replace(b, tracks=(t,)))[0]["read_give:A1"]]
            )
    table("Direction/Variable/Input/Points", rows)
    print("## Forced outcomes and two receivers\n")
    rows = []
    for sign in (-1, 1):
        v, b = scene(sign)
        t = b.tracks[0]
        # Remove only the catch opportunity to test a guaranteed miss reaching the line.
        with (
            patch.object(ep.search, "coverage", return_value=0.0),
            patch.object(ep, "chance", return_value=1.0),
        ):
            forced, r = carrier_menu(v, b)
            branches = next(br for k, _, br in r["ep_options"] if k == "pass:A1")
            assert branches["out"][0] == 1.0 and forced["pass:A1"] < forced["retain:"]
        deep = replace(t, x=v.x + 25 * sign, entity="A2")
        rival = replace(deep, x=v.x + 15 * sign, team="B", entity="B1")
        values, r = carrier_menu(v, replace(b, tracks=(t, deep, rival)))
        p = next(br["interception"][0] for k, _, br in r["ep_options"] if k == "pass:A2")
        assert p > 0.9 and values["pass:A1"] > values["pass:A2"]
        rows.append([sign, forced["pass:A1"], forced["retain:"], values["pass:A1"], values["pass:A2"], p])
    table("Direction/Certain out/Hold/Open 10/Contested 25/Deep INT probability", rows)


if __name__ == "__main__":
    sweep()
