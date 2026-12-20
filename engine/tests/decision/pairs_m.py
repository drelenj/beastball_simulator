"""Compare wrist changes without allowing the passer to select a new throw."""

from layers import rows, save
from pathlib import Path
import sys


def paired(root, old, current, out):
    def index(p, name):
        return {row["seed"]: row for row in rows(p, name)}

    original = index(root, "forearm_pairs")
    releases = index(root, "cx6k_releases")
    control = index(old, "body")
    changed = index(current, "body")
    assert (
        set(control)
        == set(changed)
        == {k for k in original if int(original[k]["forearm"])}
    )
    assert len(control) == 108
    for path in old, current:
        assert index(path, "launch_bank") == {k: releases[k] for k in control}
    results = []
    for seed, row in control.items():
        data = dict(seed=seed, m=row["m"], route=row["route"])
        for key in ("reachable", "forearm", "window", "secure", "gap", "margin_ms"):
            for label, source in (("wrist", original), ("L", control), ("M", changed)):
                data[label + "_" + key] = source[seed][key]
        results.append(data)
    save(out, "forearms", results)


if __name__ == "__main__":
    paired(*map(Path, sys.argv[1:]))
