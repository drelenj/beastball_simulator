"""CX-3D SPEC. Run from repo root. Native values are comparison data only."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from collections import defaultdict
import hashlib
import math
from pathlib import Path
import statistics
import struct
import subprocess
import tempfile

import openpyxl
from native import ladder, roster
from native.rulebook import ball_material

BOOK = Path("audit/rosters/ratings-0.5-k10.xlsx")
RULES = Path("engine/rules/section13.txt")
OUT = Path("audit/native/cx/air")
RAW = "bodies release accuracy flight catch contest streams saves bounce dive timed precision moving spin spin_touch spin_kick curve matched spin_precision".split()


def read(path):
    with path.open(encoding="utf8", newline="") as f:
        yield from csv.DictReader(f)


def table(out, name, fields, rows):
    with (out / (name + ".csv")).open("w", encoding="utf8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(fields.split())
        w.writerows(rows)


def simulate(binary, out, jobs):
    book = openpyxl.load_workbook(BOOK, read_only=True, data_only=True)
    rows = book["All 712 Players"].values
    headings = list(next(rows))
    with tempfile.TemporaryDirectory() as temp:
        bodies = Path(temp) / "bodies"
        with bodies.open("w", encoding="utf8") as f:
            for row in rows:
                uid, h, m, span, reach, power = (
                    row[headings.index(k)]
                    for k in (
                        "Player ID",
                        "Height (m)",
                        "Mass (kg)",
                        "Arm span (m)",
                        "Standing reach (m)",
                        "Throw Power (rating)",
                    )
                )
                print(uid, h, m, span, reach, power / 100, file=f)
        book.close()
        subprocess.run([binary / "cx_air", RULES, out, bodies], check=True)

        subprocess.run([binary / "cx_spin", RULES, out], check=True)

        def sweep(task):
            name, index = task
            directory = Path(temp) / f"{name}{index}"
            directory.mkdir()
            subprocess.run(
                [binary / f"cx_{name}", RULES, directory, str(index)], check=True
            )
            if name == "moving" and index == 0:
                (out / "precision.csv").write_bytes(
                    (directory / "precision.csv").read_bytes()
                )
            outputs = ("moving", "matched") if name == "moving" else ("accuracy",)
            return {key: list(read(directory / f"{key}.csv")) for key in outputs}

        tasks = [("moving", i) for i in range(4)] + [
            ("accuracy", d) for d in (60, 50, 40, 30, 25, 20, 10)
        ]
        results = defaultdict(list)
        with ThreadPoolExecutor(max_workers=jobs) as workers:
            for part in workers.map(sweep, tasks):
                for name, chunk in part.items():
                    results[name].extend(chunk)
        for name, rows in results.items():

            def key(r):
                if name in ("moving", "matched"):
                    return (
                        r["mode"] == "plant",
                        *(float(r[k]) for k in ("u", "phi", "tp", "ta")),
                    )
                return tuple(
                    float(r[k]) for k in ("share", "range_m", "lateral_mps", "ta")
                )

            with (out / f"{name}.csv").open("w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
                writer.writeheader()
                writer.writerows(sorted(rows, key=key))


def digest(path):
    # Parse roundtrip decimals into IEEE binary. CSV formatting varies on MSVC.
    h = hashlib.sha256()
    with path.open(encoding="utf8") as f:
        for row in csv.reader(f):
            for field in row:
                try:
                    h.update(b"n" + struct.pack("<d", float(field)))
                except ValueError:
                    h.update(b"s" + field.encode() + b"\0")
    return h.hexdigest()


def rk4(row):
    """Independent x-z integration and descending ground root."""
    k, u, el, z = (float(row[key]) for key in ("k", "speed", "elevation", "release_z"))
    angle = math.radians(el)
    vx, vz = u * math.cos(angle), u * math.sin(angle)
    old = ball_material.fly(
        (0, 0, z, vx, 0, vz), 30, (0.0005, 0.44, 0.6, 3), 0.215 / 2, True
    )[0]

    def field(v, w):
        a = -k * math.hypot(v, w)
        return a * v, a * w - 33.72

    def advance(x, z, v, w, h):
        a, b = field(v, w)
        v2, w2 = v + h * a / 2, w + h * b / 2
        c, d = field(v2, w2)
        v3, w3 = v + h * c / 2, w + h * d / 2
        e, f = field(v3, w3)
        v4, w4 = v + h * e, w + h * f
        i, j = field(v4, w4)
        return (
            x + h * (v + 2 * v2 + 2 * v3 + v4) / 6,
            z + h * (w + 2 * w2 + 2 * w3 + w4) / 6,
            v + h * (a + 2 * c + 2 * e + i) / 6,
            w + h * (b + 2 * d + 2 * f + j) / 6,
        )

    state = (0, z, vx, vz)
    dt = 0.0005
    for tick in range(10000):
        nxt = advance(*state, dt)
        if nxt[1] <= 0.215 / 2:
            lo, hi = 0, dt
            for _ in range(42):
                mid = (lo + hi) / 2
                if advance(*state, mid)[1] > 0.215 / 2:
                    lo = mid
                else:
                    hi = mid
            end = advance(*state, hi)
            return end[0], tick * dt + hi, end[2], end[3], old[0]
        state = nxt
    raise AssertionError(row)


def flights(out, check):
    refs = []
    for r in read(out / "flight.csv"):
        x, t, _, _, py = rk4(r)
        dx, dt = abs(float(r["range_m"]) / x - 1), abs(float(r["time_s"]) / t - 1)
        refs.append([r["k"], r["share"], r["elevation"], x, t, dx, dt, py])
        if (
            float(r["k"]) == 0.0003
            and float(r["share"]) == 1
            and int(r["elevation"]) in (10, 30, 45)
        ):
            a = int(r["elevation"])
            check(
                f"T3 {a} deg range within 2%",
                abs(float(r["range_m"]) / {10: 58, 30: 118, 45: 132}[a] - 1) <= 0.02,
            )
    table(
        out,
        "reference",
        "k share elevation rk4_range rk4_seconds relative_range_error relative_time_error python_range",
        refs,
    )
    check(
        "T3 162 RK4 ranges and times within 1%",
        len(refs) == 162 and max(max(x[5:7]) for x in refs) < 0.01,
    )
    bounces = []
    for r in read(out / "bounce.csv"):
        x, t, v, w, old = rk4(dict(r, k=0.0003, elevation=r["angle"]))
        targets = (x, t, v, w, 0.44 * v, -0.6 * w, float(r["mark"]))
        errors = [
            abs(float(r[key]) / val - 1)
            for key, val in zip(
                "actual_m time_s in_x in_z out_x out_z actual_m".split(), targets
            )
        ]
        bounces.append([r["mark"], x, t, max(errors), old])
    table(
        out,
        "impact",
        "mark rk4_range rk4_seconds worst_relative_error python_range",
        bounces,
    )
    check(
        "T7 six impacts within 1% and bounce credit",
        len(bounces) == 6 and max(r[3] for r in bounces) < 0.01,
    )


def accuracy(out, check):
    rows = list(read(out / "accuracy.csv"))
    axes = "ta share range_m lateral_mps".split()
    assert len(rows) == 441 and all(int(r["n"]) == 10000 for r in rows)
    rates = {tuple(float(r[k]) for k in axes): float(r["hit_rate"]) for r in rows}
    nominal = {tuple(float(r[k]) for k in axes) for r in rows if r["nominal"] == "1"}
    for q, lo, hi in [(1, 0.95, 1), (0.7, 0.4, 0.5), (0.4, 0.15, 0.25)]:
        check(f"T2 TA {q} in [{lo},{hi}]", lo <= rates[q, 1, 25, 0] <= hi)
    failures = []
    summary = []
    for i, axis in enumerate(axes):
        lines = defaultdict(list)
        for point, y in rates.items():
            lines[point[:i] + point[i + 1 :]].append((point[i], y))
        count = misses = feasible = both_miss = 0
        for series, points in lines.items():
            pts = sorted(points)
            for (a, l), (b, h) in zip(pts, pts[1:]):
                count += 1
                left = (*series[:i], a, *series[i:])
                right = (*series[:i], b, *series[i:])
                pair = left in nominal and right in nominal
                feasible += pair
                reversal = l > h if i == 0 else l < h
                if reversal:
                    both_miss += pair
                    misses += 1
                    failures.append([axis, *left, b, l, h, int(pair)])
        if axis != "share":
            check(f"T2 monotone {axis}", misses == 0)
        summary.append([axis, count, misses, feasible, both_miss])
    table(
        out,
        "monotonicity",
        "axis pairs reversals both_nominal reversals_both_nominal",
        summary,
    )
    table(
        out,
        "reversals",
        "axis ta share range_m lateral_mps next low_rate high_rate both_nominal",
        failures,
    )


def contests(out, check):
    trials = list(read(out / "contest.csv"))
    base = trials[0]
    assert all(int(r["seeds"]) == 2000 for r in trials)
    check(
        "T5 symmetry among secured balls within 2 pp",
        abs(float(base["actor_given_secured"]) - 0.5) <= 0.02,
    )
    base_timed, raised = read(out / "timed.csv")
    for r in [base_timed, raised]:
        assert int(r["seeds"]) == 2000
        for side in ("actor", "rival"):
            assert abs(float(r[side + "_error_ms"])) <= 0.5
            assert int(r[side + "_ms"]) >= int(r[side + "_set_ms"])
    fraction = lambda row: float(row["actor_given_secured"])
    check("T5 timed symmetry within 2 pp", abs(fraction(base_timed) - 0.5) <= 0.02)
    check("T5 direction Jump at apex", fraction(raised) > fraction(base_timed))
    for r in trials[2:6]:
        check("T5 direction " + r["change"], int(r["actor"]) > int(base["actor"]))
    check(
        "T5 crowd and swat order",
        int(trials[-3]["third"]) > 0
        and int(trials[-2]["live"]) == 2000
        and int(trials[-1]["rival"]) > 0,
    )


def saves(out):
    groups = defaultdict(list)
    control = {}
    count = 0
    for row in read(out / "saves.csv"):
        count += 1
        if not int(row["reachable"]):
            continue
        d, share, y, z, g, c = (
            float(row[k])
            for k in (
                "distance",
                "share",
                "lateral",
                "height",
                "goalkeeping",
                "catching",
            )
        )
        p, l, q = (float(row[k]) for k in ("p_secure", "p_live_save", "p_goal"))
        assert abs(p + l + q - 1) < 1e-12 and min(p, l, q) >= -1e-14
        assert control.setdefault((d, share, y, z, c), (p, l, q)) == (p, l, q)
        if g == 0.7:
            for key in (
                (d, share, c),
                (d, share, "all"),
                (d, "all", "all"),
                ("all", "all", "all"),
            ):
                groups[key].append((p, l, q))
    assert count == 61740

    def series():
        for key, rows in groups.items():
            a, b, c = map(statistics.mean, zip(*rows))
            yield (*key, len(rows), a, b, a + b, c)

    table(
        out,
        "map",
        "distance share catching reachable secure saved_loose saved goal",
        series(),
    )


def precision(out, check):
    rows = list(read(out / "precision.csv"))
    by_speed = defaultdict(list)
    for r in rows:
        by_speed[
            tuple(r[k] for k in ("mode", "phi", "u", "technique", "ta", "touch"))
        ].append(r)
    assert len(by_speed) == 1512
    # Independent of the command implementation. Verify the effort law
    # through all four techniques, including Extended's accuracy multiplier.
    for r in rows:
        u, phi, effort, accuracy, touch, arm = (
            float(r[k]) for k in ("u", "phi", "share", "ta", "touch", "arm_mps")
        )
        if r["mode"] == "plant":
            u = (min(u, 13.41) if phi == 0 else u) / 4
        movement = 1 + u / 22.352 * {0: 0.5, 90: 1.25, 180: 0.8}[phi]
        mult = [1, 1.15, 1 + 0.3 * (1 - accuracy), 1][int(r["technique"])]
        expected = (0.6 + 3 * (1 - accuracy)) * (0.6 + 0.4 * effort) * movement * mult
        assert abs(float(r["angle_sd_deg"]) - expected) < 1e-11
        assert abs(float(r["speed_sd_mps"]) - arm * (0.01 + 0.08 * (1 - touch))) < 1e-11
    check("T2 effort and Touch laws across techniques", True)
    for key in ["angle_sd_deg", "speed_sd_mps"]:
        failures = 0
        for cells in by_speed.values():
            cells.sort(key=lambda r: float(r["arm_mps"]))
            assert len(cells) == 3
            failures += sum(
                float(a[key]) >= float(b[key]) for a, b in zip(cells, cells[1:])
            )
        check(f"T2 increasing {key} with arm speed at fixed inputs", failures == 0)


def moving(out, check, *, matched=False):
    grid = {}
    prefix = "matched_" if matched else ""
    protocol = "equal arm speed" if matched else "full effort"
    for r in read(out / ("matched.csv" if matched else "moving.csv")):
        key = (r["mode"], *(float(r[k]) for k in ("u", "phi", "tp", "ta")))
        assert key not in grid
        grid[key] = r
    speeds = [0, 5.588, 11.176, 13.41, 16.764, 22.35, 22.352]
    ratings = [n / 10 for n in range(4, 11)]
    assert len(grid) == 2 * len(speeds) * (3 if matched else 13) * len(ratings) ** 2
    for (mode, u, phi, tp, ta), r in grid.items():
        assert int(r["n"]) == (10000 if tp == 1 and phi % 90 == 0 else 1000)
        assert int(r["plant_us"]) == (63000 if mode == "plant" else 0)
        projection = math.cos(math.radians(phi))
        entry = 13.41 / projection if mode == "plant" and u * projection > 13.41 else u
        assert (
            abs(float(r["body_mps"]) - entry * (0.5 if mode == "plant" else 1)) < 1e-10
        )
        assert abs(int(r["brake_us"]) - 1e6 * (u - entry) / (30.9 * 0.7)) <= 1
        assert abs(float(r["standing_mps"]) - tp * 67.06) < 1e-12
        arm, ceiling = float(r["arm_mps"]), float(r["arm_max"])
        expected_arm = (
            (tp * 67.06 * (1 - 0.4 * u / 22.352 if mode == "run" else 1))
            if matched
            else ceiling
        )
        assert abs(arm - expected_arm) < 1e-10 and arm <= ceiling + 1e-10
        effort = arm / ceiling
        expected = (0.6 + 3 * (1 - ta)) * (0.6 + 0.4 * effort) * float(r["M"])
        assert abs(float(r["angle_sd_deg"]) - expected) < 1e-11
        assert abs(float(r["speed_sd_mps"]) - arm * 0.01) < 1e-11
    check(f"T9 {protocol} effort, Touch, brake and vector identities", True)
    if not matched:
        for mode, ratios in [
            ("run", (1.5, 1.8, 2.25)),
            # The forward ratio rounds to 1.075 in the brief. Use the
            # exact residual from the 13.41 m/s entry speed in the test.
            ("plant", (1 + 13.41 / (8 * 22.352), 1.20, 1.3125)),
        ]:
            for tp in ratings:
                for ta in ratings:
                    for phi, target in zip((0, 180, 90), ratios):
                        ratio = float(
                            grid[mode, 22.352, phi, tp, ta]["angle_sd_deg"]
                        ) / float(grid[mode, 0, phi, tp, ta]["angle_sd_deg"])
                        assert abs(ratio - target) < 1e-12
        check("T9 full effort top speed angular ratios", True)
        check(
            "T9 top-speed running ratios within 1%",
            all(
                abs(float(grid["run", 22.352, phi, tp, ta]["ratio"]) / target - 1)
                <= 0.01
                for phi, target in [(0, 0.8), (90, 0.7), (180, 0.6)]
                for tp in ratings
                for ta in ratings
            ),
        )
        check(
            "T9 arm speed at most its current ceiling and at most 120% standing",
            all(
                float(r["arm_mps"]) <= float(r["arm_max"]) + 1e-10
                and float(r["arm_max"]) <= 1.2 * float(r["standing_mps"]) + 1e-10
                for r in grid.values()
            ),
        )
        # Exact horizontal check uses a flat launch in motion_contracts.cpp.
        # These 25 m throws also have a vertical component.
        check(
            "T9 TP1 planted forward ground ratio 1.30 within 1% after braking",
            all(
                abs(float(r["ground_ratio"]) / 1.30 - 1) <= 0.01
                for (mode, u, phi, tp, ta), r in grid.items()
                if mode == "plant" and u >= 13.41 and not phi and tp == 1
            ),
        )
    motor = []
    ordering = []
    individual = []
    for mode in ["run", "plant"]:
        for u in speeds:
            groups = defaultdict(list)
            ordered_motor = 0
            for tp in ratings:
                for ta in ratings:
                    directions = [grid[mode, u, phi, tp, ta] for phi in (0, 180, 90)]
                    sigma = [float(r["angle_sd_deg"]) for r in directions]
                    ordered_motor += (
                        sigma[0] < sigma[1] < sigma[2] if u else len(set(sigma)) == 1
                    )
                    if tp == 1 and ta == 0.7:
                        example = sigma
                    rates = [float(r["rate"]) for r in directions]
                    nominal = all(int(r["reachable"]) for r in directions)
                    ordered = (
                        rates[0] > rates[1] > rates[2] if u else len(set(rates)) == 1
                    )
                    individual.append(
                        [mode, u, tp, ta, int(nominal), *rates, int(ordered)]
                    )
                    groups["all"].append(rates)
                    if nominal:
                        groups["reachable"].append(rates)
                    if tp == 1:
                        groups["TP1"].append(rates)
            motor.append([mode, u, *example, ordered_motor, len(ratings) ** 2])
            check(
                f"T9 {protocol} {mode} {u:g} m/s angular sigma "
                + ("toward < away < across" if u else "equal at rest"),
                ordered_motor == len(ratings) ** 2,
            )
            # Equal weight per TP x TA pair. No conditioning on successful
            # flight. The reachable-only rows isolate direction from range.
            for scope in ["all", "TP1", "reachable"]:
                cells = groups[scope]
                if not cells:
                    ordering.append([mode, u, scope, 0, "", "", "", "no common arc"])
                    continue
                toward, away, across = map(statistics.mean, zip(*cells))
                passed = toward > away > across if u else toward == away == across
                ordering.append(
                    [
                        mode,
                        u,
                        scope,
                        len(cells),
                        toward,
                        away,
                        across,
                        int(passed),
                    ]
                )
    table(
        out,
        prefix + "motor_order",
        "mode u TP1_TA70_toward_deg away_deg across_deg ordered pairs",
        motor,
    )
    table(
        out, prefix + "order", "mode u scope cells toward away across ordered", ordering
    )
    table(
        out,
        prefix + "order_cells",
        "mode u tp ta common_arc toward away across ordered",
        individual,
    )


def spin(out, check):
    """Independent rigid-body solve in impulse units. Use the contact
    Jacobian to solve three coupled velocities, then enforce Coulomb slip.
    """
    import numpy as np

    r, m = 0.215 / 2, 0.40
    inertia = (2 / 3) * m * r**2
    # Generalized velocity [v, omega] maps to velocity of the surface point.
    j = np.array(
        [[1, 0, 0, 0, -r, 0], [0, 1, 0, r, 0, 0], [0, 0, 1, 0, 0, 0]], dtype=float
    )
    mass = np.diag([m] * 3 + [inertia] * 3)
    response = np.linalg.solve(mass, j.T)
    mu = (1 - 0.44) / (1.6 * math.tan(math.radians(13)))
    releases = list(read(out / "spin_precision.csv"))
    assert len(releases) == 39
    for row in releases:
        rate, effort, arm, ceiling, angle, pace = (
            float(row[k])
            for k in (
                "rate",
                "effort",
                "arm_mps",
                "ceiling_mps",
                "angle_sd_deg",
                "speed_sd_mps",
            )
        )
        assert math.isclose(ceiling, 67.06 * (1 - 0.15 * rate / 190))
        assert math.isclose(arm / ceiling, effort)
        assert math.isclose(angle, 1.5 * (0.6 + 0.4 * effort))
        assert math.isclose(pace, arm * (0.01 + 0.08 * (1 - 0.7)))
    check("T10 spin-adjusted effort and Touch speed error", True)
    errors = []
    for row in read(out / "spin.csv"):
        d = {k: float(v) for k, v in row.items() if k != "spin"}
        initial = np.array([d["in_x"], 0, d["in_z"], d["wx"], d["wy"], d["wz"]])
        actual = np.array(
            [d[k] for k in "out_x out_y out_z after_wx after_wy after_wz".split()]
        )
        desired = -np.array([0.4, 0.4, 0.6]) * (j @ initial)
        impulse = np.linalg.solve(j @ response, desired - j @ initial)
        limit = mu * impulse[2]
        sliding = np.linalg.norm(impulse[:2]) > limit
        if sliding:
            impulse[:2] *= limit / np.linalg.norm(impulse[:2])
        expected = initial + response @ impulse

        def relative(a, b):
            return np.linalg.norm(a - b) / max(np.linalg.norm(b), 1e-10)

        delta = (actual @ mass @ actual - initial @ mass @ initial) / 2
        errors.append(
            [
                row["spin"],
                d["rate"],
                d["effort"],
                d["incidence"],
                int(sliding),
                relative(actual[:3], expected[:3]),
                relative(actual[3:], expected[3:]),
                delta,
            ]
        )
        assert math.isclose(
            d["arm"], 67.06 * d["effort"] * (1 - 0.15 * d["rate"] / 190)
        )
        if d["rate"] == 0 and d["incidence"] == 30:
            assert abs(d["horizontal_ratio"] / 0.44 - 1) <= 0.01
    assert len(errors) == 429
    table(
        out,
        "impulse",
        "spin rate effort incidence sliding velocity_error spin_error energy_change_J",
        errors,
    )
    check("T10 spin cost and 30 degree spinless retention", True)
    check(
        "T10 independent impulse within 1%", all(max(e[-3:-1]) <= 0.01 for e in errors)
    )
    check("T10 energy nonincreasing", all(e[-1] <= 0 for e in errors))
    noise = list(read(out / "spin_touch.csv"))
    assert len(noise) == 84
    ok = True
    for row in noise:
        d = {k: float(v) for k, v in row.items() if k != "spin"}
        n = d["n"]
        sd = (0.05 + 0.25 * (1 - d["touch"])) * d["rate"]
        axis = 5 + 25 * (1 - d["touch"])
        assert math.isclose(d["rate_sd"], sd) and math.isclose(d["axis_sd_deg"], axis)
        # A random bearing folds the signed tilt, so test its RMS.
        ok &= abs(d["rate_mean"] - d["rate"]) <= 5 * sd / math.sqrt(n)
        ok &= max(
            abs(d["rate_sample_sd"] / sd - 1), abs(d["axis_rms_deg"] / axis - 1)
        ) <= 5 / math.sqrt(2 * (n - 1))
    check("T10 Touch mean and spread within five sampling errors", ok)
    curve = list(read(out / "curve.csv"))
    assert len(curve) == 16
    check(
        "T10 zero lift and experimental plane offset",
        all(
            float(row["zero_lift_y"]) == 0 and 0.299999 <= float(row["lateral"]) <= 0.3
            for row in curve
        ),
    )


def curve_envelope(out, check):
    """Conservative bound at 25 m for any spin axis, full standing throw.

    Advance a bound for the speed norm, a lower bound on downfield velocity,
    and an absolute cross-field velocity bound alongside the midpoint solver.
    The lateral bound ignores the dissipative sign of drag. Verify even arcs
    that would hit the ground early by continuing their free-flight path.
    """
    g, k, dt, omega, v = 33.72, 0.0003, 0.001, 190, 67.06 * 0.85

    def bound(c):
        w = c * omega
        speed = v
        forward = v * math.cos(math.radians(75))
        lateral = x = y = 0.0
        for step in range(1, 2001):
            ax = (k * speed + w) * speed
            mid_speed = speed + 0.5 * dt * (g + ax)
            mid_forward = forward - 0.5 * dt * ax
            mid_lateral = lateral + 0.5 * dt * speed * (k * lateral + w)
            x += dt * mid_forward
            y += dt * mid_lateral
            # vx_next >= (1-h k |v_mid|) vx - h(k |v_mid| * h ax/2 + w |v_mid|)
            assert mid_forward > 0 and k * dt * mid_speed < 1
            forward -= dt * mid_speed * (k * (forward + 0.5 * dt * ax) + w)
            lateral += dt * mid_speed * (k * mid_lateral + w)
            speed += dt * (g + (k * mid_speed + w) * mid_speed)
            if x >= 25:
                return step, x, y
        raise AssertionError("no downfield bound")

    candidate = 0.0
    # Largest passing coefficient on a 1e-7 grid under this conservative bound.
    for i in range(1, 1001):
        if bound(i * 1e-7)[2] > 0.3:
            break
        candidate = i * 1e-7
    step, x, y = bound(candidate)
    table(
        out,
        "curve_bound",
        "coefficient crossing_by_ms min_forward_m max_offset_m",
        [(candidate, step, x, y)],
    )
    check("T10 any-axis free-flight bound at 25 m", 0 < candidate and y <= 0.3)


def comparisons(out):
    bench = []
    for r in read(out / "accuracy.csv"):
        if (
            float(r["share"]) != 1
            or float(r["range_m"]) != 25
            or float(r["lateral_mps"])
        ):
            continue
        q = float(r["ta"])
        v = roster.max_throw_speed(q)
        bench.append(("T1", q, "overhand max m/s", q * 67.06, v))
        bench.append(
            (
                "T2",
                q,
                "yaw SD deg at 67.06 m/s",
                r["angle_sd_deg"],
                roster.throw_error_base_deg(q) * 67.06 / 67,
            )
        )
        cap = ladder.catch_capacity(q, 0, 0.4)
        bench.append(
            ("T4", q, "two-hand v50 m/s", 21.7 + 43.4 * q, math.sqrt(2 * cap / 0.4))
        )
        bench.append(("T5", q, "standing jump height m", 3 * q, 1.3 * q))
    bench.append(
        (
            "T5",
            "all",
            "grip settlement",
            "one contest",
            "no equivalent simultaneous settlement",
        )
    )
    bench.append(
        ("T8", "all", "landing to upright s", 0.38, "no universal dive recovery")
    )
    bench.append(("T8", 1, "10 ft full dive hand height m", 3.048 * 0.045, 3.048 * 0.3))
    for r in read(out / "moving.csv"):
        if (
            float(r["tp"]) == float(r["ta"]) == 1
            and float(r["u"]) in (0, 13.41, 22.352)
            and float(r["phi"]) in (0, 90, 180)
        ):
            bench.append(
                (
                    "T9",
                    r["mode"] + " " + r["u"] + " m/s " + r["phi"] + " deg",
                    "ground release m/s",
                    r["ground_mps"],
                    "no paired plant/run model",
                )
            )
    bench.append(
        (
            "T10",
            "30 deg spinless",
            "horizontal retention",
            0.44,
            "0.44 fixed, no spin state",
        )
    )
    # RB-3.52 is an independent shot sample including error and policy.
    old = defaultdict(lambda: [0, 0])
    for r in read(Path("audit/native/atlas52/lab_cells.csv")):
        if r["arm"] == "returning" and r["start"] == "position":
            k = int(r["range_m"])
            old[k][0] += int(r["save"])
            old[k][1] += int(r["n"])
    for r in read(out / "map.csv"):
        if (
            r["distance"] != "all"
            and r["share"] == "all"
            and int(float(r["distance"])) in old
        ):
            d = int(float(r["distance"]))
            s, n = old[d]
            bench.append(("T6", d, "save share (different grids)", r["saved"], s / n))
    table(out, "comparison", "lab input quantity CX Python", bench)


def report(out):
    checks = []

    def check(name, result):
        checks.append((name, "PASS" if result else "MISS"))

    count = lambda name: sum(1 for _ in read(out / (name + ".csv")))
    check(
        "T1 release and windup contracts",
        count("bodies") == 712 * 4 and count("release") == 833,
    )
    accuracy(out, check)
    flights(out, check)
    check("T4 capacity and capture contracts", count("catch") == 1176)
    contests(out, check)
    saves(out)
    check("T8 reach and recovery", count("dive") == 42)
    precision(out, check)
    moving(out, check)
    moving(out, check, matched=True)
    spin(out, check)
    curve_envelope(out, check)
    comparisons(out)
    table(out, "gates", "target verdict", sorted(checks))
    with (out / "signature.txt").open("w", newline="\n") as f:
        for name in RAW:
            print(name, digest(out / (name + ".csv")), file=f)
    print((out / "gates.csv").read_text())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bin", type=Path, default=Path("build"))
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--report-only", action="store_true")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if not args.report_only:
        simulate(args.bin, args.out, args.jobs)
    report(args.out)
