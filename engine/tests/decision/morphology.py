"""Estimate mass and standing reach on the owner's nine field builds."""

from pathlib import Path
import openpyxl
from statistics import mean

book = openpyxl.load_workbook(
    "audit/rosters/ratings-0.6-k10.xlsx", read_only=True, data_only=True
)
data = [
    row
    for row in list(book["All 712 Players"].values)[1:]
    if row[3] not in ("ARC", "KPR")
]
assert len(data) == 589
# The workbook reports metric heights and spans rounded to mm.
# Preserve mean body density (mass / height cubed) and estimate
# reach from the shoulder datum plus half the span.
density = mean(row[17] / row[15] ** 3 for row in data)
base = mean((row[22] - row[19] / 2) / row[15] for row in data)
with Path("audit/native/cx/decisions/cx6i/grid.csv").open("w") as f:
    print("id,height,ratio,span,reach,mass", file=f)
    for i, h in enumerate([1.94, 2.37, 2.95]):
        for j, r in enumerate([0.95, 1.06, 1.14]):
            print(
                3 * i + j,
                h,
                r,
                h * r,
                h * (base + r / 2),
                density * h**3,
                sep=",",
                file=f,
            )
