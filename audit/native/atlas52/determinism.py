"""Compare identical work in independent sequential and four-worker pools."""

from multiprocessing import get_context
from hashlib import sha256
import json
from .lab import ROOT, Lab
from audit.native.soak import run


def task(row):
    name, cell = row
    g = run.play(name)
    assert g["status"] == "final" and g["invariants"] == "passed"
    counts = Lab().cell(cell)
    witness = sha256(json.dumps(counts, sort_keys=True).encode()).hexdigest()
    return dict(
        name=name,
        cell=cell,
        cell_digest=witness,
        **{k: g[k] for k in ("score", "trace_hash", "state_hash", "config_digest")},
    )


def main():
    tasks = list(
        zip(
            ("FINAL5_K10", "FINAL5_K10_PC7R", "FINAL5_K10_PC", "FINAL5_K10_ATLAS"),
            (235, 1130, 1199, 2158),
        )
    )
    for n in (1, 4):
        with get_context("spawn").Pool(n) as pool:
            result = pool.map(task, tasks)
        (ROOT / f"lanes{n}.json").write_text(
            json.dumps(result, indent=2, sort_keys=True) + "\n"
        )
        if n == 1:
            reference = result
        else:
            assert result == reference


if __name__ == "__main__":
    main()
