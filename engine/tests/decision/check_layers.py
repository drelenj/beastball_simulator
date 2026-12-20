"""Run on both CI platforms. The owner gates are separate from reproducibility."""

import csv
import gzip
from pathlib import Path
import sys

reference = Path("audit/native/cx/decisions/cx6m")
for name in ["body", "floating"]:
    with gzip.open(reference / f"{name}.csv.gz", "rt") as golden, (
        Path(sys.argv[1]) / f"{name}.csv"
    ).open() as actual:
        rows = csv.reader(actual)
        assert next(rows) == next(csv.reader(golden))
        for index, (a, b) in enumerate(zip(rows, csv.reader(golden), strict=True)):
            assert list(map(float, a)) == list(map(float, b)), (name, index, a, b)
        print(name, index + 1, "paired rows reproduced")

if len(sys.argv) == 3:
    # A locked launch bank decouples the motor regression from the menu.
    with gzip.open(reference.parent / "cx6k" / "floating.csv.gz", "rt") as golden, (
        Path(sys.argv[2]) / "floating.csv"
    ).open() as actual:
        pairs = (
            r for r in csv.DictReader(golden) if r["receiver"] == r["passer"] == "4"
        )
        for i, (a, b) in enumerate(zip(pairs, csv.DictReader(actual), strict=True), 1):
            assert a.keys() == b.keys() and all(
                float(a[k]) == float(b[k]) for k in a
            ), (i, a, b)
        assert i == 12600
        print(i, "fixed-release FH trials reproduced across all seven ratings")
