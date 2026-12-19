"""Run on both CI platforms. The owner gates are separate from reproducibility."""
import csv
import gzip
from pathlib import Path
import sys

reference = Path("audit/native/cx/decisions/cx6i")
for name in ["body", "floating"]:
    with gzip.open(reference / f"{name}.csv.gz", "rt") as golden, (
        Path(sys.argv[1]) / f"{name}.csv"
    ).open() as actual:
        rows = csv.reader(actual)
        assert next(rows) == next(csv.reader(golden))
        for index, (a, b) in enumerate(zip(rows, csv.reader(golden), strict=True)):
            assert list(map(float, a)) == list(map(float, b)), (name, index, a, b)
        print(name, index + 1, "paired rows reproduced")
