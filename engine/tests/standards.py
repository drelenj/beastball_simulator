"""Numeric literal audit and pending rulebook SPEC inventory."""

import csv
import re
from pathlib import Path

root = Path("engine")
keys = set()
for line in (root / "rules/physical-v2.txt").read_text().splitlines():
    if not line or line.startswith("#"):
        continue
    data, source = line.split("#")
    names, values = data.split("=")
    assert source.strip() and names.split()
    for k, v in zip(names.split(), values.split(), strict=True):
        assert k not in keys and (
            float(v) > 0 or k.startswith("coef_") or (k == "tangent_restitution" and float(v) == 0) or k in ("throw_a", "leap_a")
        )
        keys.add(k)
# Whitelist algebraic 0,1,2, SI time conversion, angular conversion, array
# extents and fixed polynomial order. Keep CX1 hashes/RNG and wire code separate.
for module in [
    "include/cx/flight_table.hpp", "src/flight_table.cpp",
    "include/cx/decision.hpp", "src/decision.cpp", "src/menu.cpp", "src/delivery.cpp", "src/menu.hpp", "src/lanes.hpp",
    "include/cx/air.hpp",
    "include/cx/perception.hpp",
    "include/cx/geometry.hpp",
    "src/geometry.cpp",
    "include/cx/contact.hpp",
    "src/contact.cpp","src/solid.cpp","include/cx/solid.hpp","src/navigation.cpp",
    "src/head.cpp",
    "src/engagement.cpp",
    "src/sight.cpp",
    "src/beliefs.cpp",
    "src/mesh.cpp",
    "src/perception.cpp",
    "src/flight.cpp",
    "src/air_math.hpp", "src/defence.cpp", "src/specialists.cpp", "src/prism0.cpp", "src/plans.cpp",
    "src/throw.cpp",
    "src/throw_motor.hpp",
    "src/contest.cpp",
    "src/core.cpp",
    "src/main.cpp",
    "include/cx/core.hpp",
    "include/cx/state.hpp",
    "python/bind.cpp",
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
            # CX1 serialization widths, MT state, public rating units,
            # geometry tolerance, duration conversion and proof iteration guard.
            if module == "src/specialists.cpp" and "cut search subdivisions" in line and v in ("12", "3", "4"):
                continue
            if module == "src/specialists.cpp" and ("k.dt=frame/4" in line or "binary refinement" in line):
                continue
            if module == "src/menu.cpp" and "H3 race samples" in line and v == "8":
                continue
            if module == "src/core.cpp" and (
                (
                    v in ("4", "8")
                    and any(token in line for token in ("bytes.", "k <", "8 *", "k *"))
                )
                or (v == "1e-7" and "legal_goal" in line)
                or (v == "1000000" and "llround" in line)
                or (v == "10000000" and "step <" in line)
            ):
                continue
            if module == "include/cx/state.hpp" and (
                (v == "8" and "sizeof" in line) or (v == "100" and "offence" in line)
            ):
                continue
            if module == "python/bind.cpp" and (
                (v == "32" and "rshift" in line)
                or (
                    v in ("624", "625")
                    and any(t in line for t in ("tuple w", "i <", "w[", "w.size"))
                )
            ):
                continue
            # RK4 weights and ground root residual.
            if module == "src/flight_table.cpp" and ((v == "6" and "/ 6;" in line) or (v=="1e-9" and "e.p" in line)):
                continue
            # Two-sigma residuals in the rolling model, squared for comparison with variance.
            if module == "src/specialists.cpp" and v == "4" and any(
                token in line for token in ("<= 4 * m.variance[2]", "<= 4 * m.velocity_variance[2]")
            ):
                continue
            # Iteration budget for the high-ball fixed point, not a physical limit.
            if module == "src/specialists.cpp" and v == "10" and "place[2]>a.body.standing_reach" in line:
                continue
            # Inverse trajectory convergence checks, independent of sport constants.
            if module == "src/flight.cpp" and ((v=="48" and "iteration" in line) or (v=="1e-7" and "miss" in line)):
                continue
            if module == "src/contest.cpp" and v == "1952" and "_MSC_VER ==" in line:
                continue
            if "array<Tick, 4>" in line and v == "4":
                continue
            if float(v) in {0, 1, 2, 3}:
                continue
            if (
                ("deg" in line and v == "180")
                or ("sine_terms" in line and v == "22")
                or ("Tick ms" in line and v in ("1000", "1000000"))
            ):
                continue
            raise AssertionError((module, n, line, v))
    for k in re.findall(r'\bp\["(\w+)"\]', code):
        assert k in keys or k in {"two_window","one_window","swat_window"}, k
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
                (
                    "band tested"
                    if section == 5 and i <= 4
                    else "clock tested" if section == 12 and i <= 2
                    else "contact tested" if section == 12 and i in (3,14)
                    else "verdict tested" if section == 12 and i in (17,18)
                    else "pending"
                ),
            ]
        )
with (root / "tests/pending.csv").open(encoding="utf8") as f:
    assert list(csv.reader(f))[1:] == cases
print(
    sum(row[-1] == "pending" for row in cases),
    "SPEC cases pending production adjudicators",
)
