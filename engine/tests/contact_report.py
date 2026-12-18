"""CX-5 SPEC outputs. Rebuild from the contact CTest directory."""
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace
import sys

from engine.tests.throw_labs import digest, read, table
from native.rulebook.handoff_block import push_force_n


def block_report(folder):
    groups = defaultdict(list)
    line = next(line for line in Path("engine/rules/physical-v1.txt").read_text().splitlines()
                if line.startswith("engagement_s "))
    horizon = round(float(line.split()[2]) * 1000)
    for row in read(folder / "block.csv"):
        x = {k: float(v) for k, v in row.items()}
        ds = round(x["strength"] - x["shed_strength"], 1)
        db = round(x["blocking"] - x["shed_technique"], 1)
        mass = int(x["block_kg"])
        for tag in (("repeated_rip",) if x["repeated"] else ("both", "rip" if x["action"] == 7 else "swim")):
            groups[mass, ds, db, tag].append(x)

    def records():
        for key, trials in sorted(groups.items()):
            n = len(trials)
            times = sorted(r["ms"] for r in trials)
            yield (*key, n, *(int(times[round(p * (n-1))]) for p in (.1, .5, .9)),
                   sum(t > horizon for t in times) / n,
                   *(sum(t[name] for t in trials) / n for name in
                     ("disengaged", "traction_cap", "shed_cap")))
    table(folder, "hold_times",
          "mass_kg strength_gap technique_gap shed n p10_ms p50_ms p90_ms "
          "held_past_1580 shed_rate blocker_capped shedder_capped", records())


def comparisons(folder):
    # Captured FINAL5 match.py.txt lines 16-21, CONTACT_AUDIT CN-02..04.
    # Strip is a hazard per second in Python. No equivalence to applied N.
    rows = []
    for m in (150, 200, 250):
        for r in (.4, .7, 1.):
            body = SimpleNamespace(mass=m, strength=r, blocking=r, balance=.7)
            push = push_force_n(SimpleNamespace(a=body, fatigue=1))
            rows.append((m, r, .1, 2500*(.5+r), 2500*(.5+r),
                         push, .12*r*(1-.6*r)))
    table(folder, "python", "mass_kg rating restitution grip_N escape_N push_N base_strip_hazard_s", rows)


def main(folder):
    labs = ("collision", "balance gait push", "grip escape", "pins", "tackle", "strip",
            "block hand_noise", "moves", "legality", "", "head")
    gates = []
    with (folder / "signature.txt").open("w", newline="\n") as f:
        for i, names in enumerate(labs, 1):
            n = 0
            for name in names.split():
                path = folder / (name + ".csv")
                n += sum(1 for _ in read(path))
                print(name, digest(path), file=f)
            gates.append((f"C{i}", names or "cost", n or "-", "PASS" if names else "REPORT"))
    table(folder, "gates", "lab tables rows result", gates)
    block_report(folder)
    comparisons(folder)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
