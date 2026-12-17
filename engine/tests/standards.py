"""Numeric literal audit and pending rulebook SPEC inventory."""

import csv
import re
from pathlib import Path

root = Path("engine")
keys = set()
for line in (root / "rules/physical-v1.txt").read_text().splitlines():
    if not line or line.startswith("#"):
        continue
    data, source = line.split("#")
    names, values = data.split("=")
    assert source.strip() and names.split()
    for k, v in zip(names.split(), values.split(), strict=True):
        assert k not in keys and float(v) > 0
        keys.add(k)
# Whitelist algebraic 0,1,2, SI time conversion, angular conversion, array
# extents and fixed polynomial order. Keep CX1 hashes/RNG and wire code separate.
for module in [
    "src/motion.cpp",
    "src/cycle.cpp",
    "include/cx/motion.hpp",
    "python/movement.cpp",
]:
    code = (root / module).read_text()
    for n, line in enumerate(code.splitlines(), 1):
        text = re.sub(r'"[^"]*"|//.*', "", line)
        for v in re.findall(
            r"(?<![\w.])(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?", text
        ):
            if "array<Tick, 4>" in line and v == "4":
                continue
            if float(v) in {0, 1, 2, 3}:
                continue
            if (
                ("degree" in line and v == "180")
                or ("n <= 22" in line and v == "22")
                or ("Tick ms" in line and v in ("1000", "1000000"))
            ):
                continue
            raise AssertionError((module, n, line, v))
    for k in re.findall(r'\bp\["(\w+)"\]', code):
        assert k in keys, k
print(len(keys), "sourced parameters, physical literal scan passed")
book = Path("BEASTBALL_RULEBOOK.md").read_text(encoding="utf8")
cases = []
for section in [5, 12]:
    part = book.split(f"## {section}.")[1].split("## ")[0]
    for i, line in enumerate(
        [s for s in part.splitlines() if s.startswith("|")][2:], 1
    ):
        cases.append(
            [
                f"{section}-{i:02}",
                line.split("|")[1].strip(),
                line.split("|")[-2].strip(),
                "pending",
            ]
        )
with (root / "tests/pending.csv").open(encoding="utf8") as f:
    assert list(csv.reader(f))[1:] == cases
print(len(cases), "SPEC cases pending production adjudicators")
