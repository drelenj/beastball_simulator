"""Recompute league knowledge. Slopes are on centred SI predictors."""

from pathlib import Path
import numpy as np
import openpyxl

path = Path("engine/rules/physical-v2.txt")
header = "# CX4 league regression"
base = path.read_text().split(header)[0]
s = {}
for line in base.splitlines():
    if "=" in line.split("#")[0]:
        keys, vals = line.split("#")[0].split("=")
        s.update(zip(keys.split(), map(float, vals.split()), strict=True))
book = openpyxl.load_workbook(
    "audit/rosters/ratings-0.5-k10.xlsx", read_only=True, data_only=True
)
rows = book["All 712 Players"].values
names = next(rows)
data = [dict(zip(names, row)) for row in rows]
assert len(data) == 712
lines = [header + " on 712 ratings-0.5-k10 rows. Spread = population SD."]


def emit(keys, values):
    lines.append(
        " ".join(keys)
        + " = "
        + " ".join(f"{x:.10g}" for x in values)
        + " # CX4 §4 ratings-0.5-k10 OLS"
    )


# Anatomical overhead reach from CX2 build_body
x = np.array([[d["Height (m)"], d["Standing reach (m)"], d["Mass (kg)"]] for d in data])
x[:, 1] = (
    x[:, 1]
    + x[:, 0] * s["shoulder"]
    + ([d["Arm span (m)"] for d in data] - x[:, 0] * s["shoulder_width"]) / 2
) / 2
emit(["avg_height", "avg_reach", "avg_mass"], x.mean(axis=0))
for name, key in zip(
    [
        "Speed",
        "Acceleration",
        "Deceleration",
        "Agility",
        "Jumping",
        "Catching",
        "Throw Power",
        "Strength",
    ],
    ["top", "drive", "brake", "lateral", "leap", "catch_slope", "throw_max", "grip"],
):
    values = np.array([d[name + " (rating)"] for d in data]) / 100 * s.get(key, 1)
    if key == "catch_slope":
        values += s["catch_base"]
    slopes = np.linalg.lstsq(x - x.mean(axis=0), values - values.mean(), rcond=None)[0]
    emit(
        [k + key for k in ("mean_", "sd_", "coef_h_", "coef_r_", "coef_m_")],
        [values.mean(), values.std(), *slopes],
    )
if __name__ == "__main__":
    path.write_text(base + "\n".join(lines) + "\n")
