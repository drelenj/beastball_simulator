"""Compare CX-3D raw tables with the reviewed CX-3C git object.

Run at repo root after throw_labs. No engine imports from the prior commit.
"""

import argparse
import csv
from collections import Counter
import io
import math
from pathlib import Path
import subprocess

from .throw_labs import OUT, digest, read, table

BASE = "2ec994edec9102bf9414f7a07b06776b5eea4015"


def baseline(name):
    return subprocess.check_output(
        ["git", "show", f"{BASE}:{OUT.as_posix()}/{name}"], text=True
    )


def audit_rows(name, out):
    """Any motion-induced change must agree with the analytic σ ratio."""
    old = csv.DictReader(io.StringIO(baseline(name + ".csv")))
    permitted = {"angle_sd_deg"}
    if name == "moving":
        permitted.update(("hits", "rate", "se"))
    fields = Counter()
    different = 0
    for i, (a, b) in enumerate(zip(old, read(out / f"{name}.csv"), strict=True), 2):
        assert a.keys() == b.keys()
        delta = {k for k in a if a[k] != b[k] and float(a[k]) != float(b[k])}
        u, phi = float(a["u"]), math.radians(float(a["phi"]))
        if a["mode"] == "run":
            factor = 1 - u / 22.352 * (0.2 + 0.1 * (1 - math.cos(phi)))
        else:
            factor = 1 + max(0, min(u * math.cos(phi), 13.41)) / (3 * 22.352)
        effort = float(a["share"]) if name == "precision" else 1.0
        old_fraction = factor * effort
        expected_ratio = (0.6 + 0.4 * effort) / (0.6 + 0.4 * old_fraction)
        sigma_ratio = float(b["angle_sd_deg"]) / float(a["angle_sd_deg"])
        if (
            delta - permitted
            or bool(delta) != (old_fraction != effort)
            or not math.isclose(sigma_ratio, expected_ratio, rel_tol=1e-12)
        ):
            raise AssertionError((name, i, sorted(delta), a, b))
        fields.update(delta)
        different += bool(delta)
    return different, " ".join(f"{k}={v}" for k, v in sorted(fields.items()))


def compare(out):
    prior = dict(line.split() for line in baseline("signature.txt").splitlines())
    current = dict(
        line.split() for line in (out / "signature.txt").read_text().splitlines()
    )
    assert set(prior) <= set(current)
    assert current.keys() - prior.keys() == {"matched", "spin_precision"}
    rows = []
    for name, signature in current.items():
        path = out / (name + ".csv")
        assert digest(path) == signature
        n = sum(1 for _ in read(path))
        if name not in prior:
            changed, detail = "", "new"
        elif name in ("precision", "moving"):
            changed, detail = audit_rows(name, out)
        else:
            assert signature == prior[name], name
            changed, detail = 0, "same"
        rows.append([name, n, changed, detail, prior.get(name, ""), signature])
    table(out, "signature-change-3d", "table rows changed_rows fields CX3C CX3D", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT)
    compare(parser.parse_args().out)
