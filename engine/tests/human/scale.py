"""H1. Derive a test-only copy of the accepted build in SI. No production writes."""

from pathlib import Path
import csv, openpyxl, sys, math

D = Path("audit/native/cx/human/similarity")
V, L, T, A, M = 2.170, 1.370, 0.631, 3.438, 2.571
dims = {}
for factor, keys in [
    (
        V,
        "top throw_max catch_base catch_slope hand_speed plant_limit flight_grid_mps arrow_speed",
    ),
    (
        L,
        "leap foot_m two_window one_window swat_window hearing_m ep_bin ep_short ep_mid ep_wide ep_near length width goal_radius goal_depth zone_radius mark_distance line_min line_depth neutral snap40_spot snap40_neutral receiver snap40_receiver snap_hold penalty_spot_change toss_clearance platform_height platform_setback carry_radius diameter min_diameter max_diameter middle_band deep_band tolerance_cm",
    ),
    (
        T,
        "sense_ms cadence_ms response_ms reflex_ms over_s side_s extend_s pitch_s exposed_s tucked_s braced_s set_s simultaneous_ms rise_s plant_s play_ms adjustment_ms preload_ms say_ms protected_s step_s tear_s engagement_s shed_interval_ms punch_s credit_s rewind_s head_sample_ms ep_early ep_late persistence_s flight_grid_ms flight_grid_s avoid_s period_s first_ot_s drive_s snap_s cutoff_s direct_ms held_s zone_s toss_ready_s toss_deadline_s freeze_s immunity_s buffer_s major_s minor_s timeout_s q1_min half_min q3_min ot_min sudden_min",
    ),
    (A, "gravity drive brake lateral hold_nkg drive_nkg k_push k_shed secure_nkg roll"),
    (1 / T, "spin_max torso_deg gaze_deg"),
    (1 / L, "air_drag drag"),
    (M, "hand_mass mass min_mass max_mass"),
]:
    for key in keys.split():
        dims[key] = factor
for key, scale in zip(
    "top drive brake lateral leap catch_slope throw_max grip".split(),
    (V, A, A, A, L, V, V, 1),
):
    for prefix, d in [
        ("mean_", 1),
        ("sd_", 1),
        ("coef_h_", L),
        ("coef_r_", L),
        ("coef_m_", M),
    ]:
        dims[prefix + key] = scale / d
dims.update(avg_height=L, avg_reach=L, avg_mass=M)


def convert(file):
    out = []
    for line in (Path("engine/rules") / file).read_text().splitlines():
        content, _, source = line.partition("#")
        if "=" not in content:
            continue
        keys, vals = content.split("=")
        result = []
        for k, v in zip(keys.split(), vals.split(), strict=True):
            x = float(v) / dims.get(k, 1)
            if k.startswith("lambda_"):
                x = 1
            if k == "head_sample_ms":
                x = 2
            if k == "rewind_s":
                x = round(x, 3)
            # one millisecond is the integration grid, independent of athlete clocks
            if k in (
                "head_sample_ms",
                "sense_ms",
                "cadence_ms",
                "response_ms",
                "reflex_ms",
                "shed_interval_ms",
            ):
                x = round(x)
            result.append(str(x))
        out.append(keys + "= " + " ".join(result) + " # H1 " + source.strip())
    (D / file).write_text("\n".join(out) + "\n")


def write(path, header, rows):
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def generate():
    for file in ["physical-v1.txt", "section13.txt"]:
        convert(file)
    wb = openpyxl.load_workbook(
        "audit/rosters/ratings-0.6-k10.xlsx", read_only=True, data_only=True
    )
    it = wb["All 712 Players"].values
    h = next(it)
    fields = ["Height (m)", "Arm span (m)", "Standing reach (m)", "Mass (kg)"] + [
        k for k in h if k.endswith("(rating)")
    ]
    players = [
        [i]
        + [x[h.index(k)] / f for k, f in zip(fields, (L, L, L, M))]
        + [x[h.index(k)] for k in fields[4:]]
        for i, x in enumerate(it)
    ]
    assert len(players) == 712
    write(D / "roster.csv", ["index"] + fields, players)
    rows = list(csv.reader(open("audit/native/cx/decisions/cx6j/grid.csv")))
    write(
        D / "grid.csv",
        rows[0],
        (
            [
                r[0],
                float(r[1]) / L,
                r[2],
                float(r[3]) / L,
                float(r[4]) / L,
                float(r[5]) / M,
            ]
            for r in rows[1:]
        ),
    )


def rates(root):
    def read(name):
        return list(csv.DictReader(open(root / (name + ".csv"))))

    z = {}
    for row in read("accuracy"):
        z["standing " + str(round(float(row["ta"]), 1))] = (
            int(row["hits"]),
            int(row["n"]),
        )
    for key, raw in [("tackle", read("approach")), ("FH", read("floating"))]:
        for axis in (
            ["straight", "curve", "cut"]
            if key == "tackle"
            else [i / 10 for i in range(4, 11)]
        ):
            if key == "FH":
                b = [
                    int(r["secure"])
                    for r in raw
                    if float(r["catching"]) == axis and int(r["catchable"])
                ]
            else:
                b = [int(r["tackle"]) for r in raw if r["path"] == axis]
            z[key + " " + str(axis)] = (sum(b), len(b))
    b = read("solve")[0]
    z["block"] = (int(b["retained"]), int(b["n"]))
    return z


def compare(old, scaled):
    data = []
    for label, (x, n) in rates(old).items():
        y, m = rates(scaled)[label]
        p = (x + y) / (n + m)
        w = 2.5758293035489004 * math.sqrt(p * (1 - p) * (1 / n + 1 / m))
        data.append(
            [
                label,
                x,
                n,
                y,
                m,
                y / m - x / n,
                w,
                "PASS" if abs(y / m - x / n) <= w else "FAIL",
            ]
        )
    write(
        D / "comparison.csv",
        "lab old_hits old_n scaled_hits scaled_n delta limit99 result".split(),
        data,
    )
    assert all(row[-1] == "PASS" for row in data)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        generate()
    else:
        compare(*map(Path, sys.argv[1:]))
