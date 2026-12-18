"""One logical CPU, five complete CX-4 possessions, with no timing exclusions."""

import csv
import os
from pathlib import Path
import statistics
import subprocess
import sys

exe, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
out.mkdir(exist_ok=True, parents=True)
cpu = min(os.sched_getaffinity(0))
os.sched_setaffinity(0, {cpu})
print(f"P10 CPU {cpu}, {os.uname().machine}", flush=True)
reference = Path("audit/native/cx/perception/stress.csv").read_text()
times = []
for mode in ["--cost"] * 5 + ["--stages"]:
    raw = subprocess.check_output(
        [exe, "engine/rules/section13.txt", out, mode], text=True
    )
    print(raw, end="", flush=True)
    assert (out / "stress.csv").read_text() == reference
    if mode == "--cost":
        times.append(float(raw.split()[3]))
median = statistics.median(times)
print(f"P10 median {median} us/tick", flush=True)
with (out / "timings.csv").open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["trial", "us_per_tick"])
    writer.writerows(enumerate(times, start=1))
    writer.writerow(["median", median])
if median > 10:
    raise SystemExit("P10 exceeds 10 us/tick")
