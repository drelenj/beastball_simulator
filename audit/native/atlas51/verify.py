"""Audit all previous pins, source coverage and bitwise fit reproduction."""

import json
import subprocess
from hashlib import sha256
from audit.native.soak.run import CONFIGS, K10_IDENTITIES
from native.ep_currency import TABLE_SHA, knowledge
from .fit import ROOT, fit
from .tables import table

BASE = "22a4a2af5e0f5da7266a1593985a23b00cb54c3d"


def main():
    output = fit()
    assert (
        sha256((json.dumps(output, sort_keys=True, separators=(",", ":")) + "\n").encode()).hexdigest()
        == TABLE_SHA
    )
    assert len(knowledge()) == 1440
    print(
        "# Fit and historical identities\n\nVersion",
        output["schema"],
        "from",
        output["run"],
        "with",
        output["games"],
        "games. Recomputed SHA-256",
        TABLE_SHA,
        "\n",
    )
    stats = []
    for kind in sorted(output["counts"]):
        vs = [v for key, v in output["rows"].items() if key.startswith(kind) and v[0]]
        ns = [x[0] for x in vs]
        se = [x[2] for x in vs if x[2] is not None]
        stats.append(
            [
                kind,
                len(vs),
                sum(ns),
                min(ns),
                max(ns),
                len(se),
                round(min(se), 5),
                round(max(se), 5),
                round(output["priors"][kind]["weight"], 4),
            ]
        )
    table("Kind/Observed of 360/Visits/n min/n max/Defined SE/Min SE/Max SE/Smoothing weight", stats)
    pins = json.loads(K10_IDENTITIES.read_text())
    old = json.loads(
        subprocess.check_output(["git", "show", BASE + ":audit/native/soak/identities-k10.json"])
    )
    assert old == {k: pins[k] for k in old}
    active = {p.stem: json.loads(p.read_text()) for p in (ROOT / "history").glob("*.json")}
    print(
        "## Original pins\n\nAll",
        len(old),
        "archived rows are byte-equivalent after JSON decoding.",
        len(active),
        "distinct active replays. FINAL2_K10_CL shares the FINAL3_K10 switch tuple but has a different, pre-existing historical pin.\n",
    )
    rows = []
    for k, v in old.items():
        if k not in CONFIGS:
            rows.append((k, "Archived", "—", "—"))
            continue
        replay = next(a for a in active if CONFIGS[k] == CONFIGS[a])
        match = active[replay] == v
        if k != "FINAL2_K10_CL":
            assert match, k
        rows.append((k, replay, "Match" if match else "Historical mismatch", v["trace_hash"][:12]))
    table("Pin/Active replay/Result/Original trace prefix", rows)


if __name__ == "__main__":
    main()
