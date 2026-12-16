"""Cross-check evidence provenance and the two independent lane runs."""

from pathlib import Path
import json
import subprocess
from .references import ROOT, GROUPS, OLD, run
from .observe import load


def check():
    archived = json.loads(
        subprocess.check_output(
            [
                "git",
                "show",
                "9e17acc3ff6c63c2ad33439a8ee94bce829c7328:audit/native/soak/identities-k10.json",
            ]
        )
    )
    assert all(OLD[k] == v for k, v in archived.items())
    lines = [
        "# K10 seed 1 references",
        "",
        f"All {len(archived)} historical rows retained. {len(GROUPS)} distinct switch tuples replayed. Workbook SHA-256 `{run.K10_BOOK_SHA}`.",
        "",
        "|Config|Replay group|A–B|Trace|State|Config digest|",
        "|---|---|---|---|---|---|",
    ]
    for flags, names in GROUPS.items():
        saved = json.loads((ROOT / "pins" / (names[0] + ".json")).read_text())
        for name in names:
            row = run.preflight_reference(name, run.BOOK)
            assert row == saved
            lines.append(
                f"|{name}|{names[0]}|{row['score']['A']}–{row['score']['B']}|`{row['trace_hash']}`|`{row['state_hash']}`|`{row['config_digest']}`|"
            )
    lines.extend(
        [
            "",
            "FINAL2_K10_RB345 is archival only. The existing FINAL2_K10_CL pin predates its active alias to FINAL3_K10. Its archived score and hashes remain as supplied. See the active FINAL3_K10 row for the replay.",
            "",
        ]
    )
    (ROOT / "REFERENCES.md").write_text("\n".join(lines))
    assert (ROOT / "lanes1.json").read_bytes() == (ROOT / "lanes4.json").read_bytes()
    for r in json.loads((ROOT / "lanes1.json").read_text()):
        assert all(
            r[k] == OLD[r["name"]][k]
            for k in ("score", "trace_hash", "state_hash", "config_digest")
        )
        from hashlib import sha256

        cell = r["cell"]
        lab = load(ROOT / "lab" / f"{cell % 80}.gz")[str(cell)]
        assert (
            r["cell_digest"]
            == sha256(json.dumps(lab, sort_keys=True).encode()).hexdigest()
        )
    assert (ROOT / "legacy.txt").read_text().splitlines()[:6] == Path(
        "native/evidence/rb3-reach/legacy-hashes.txt"
    ).read_text().splitlines()
    for p in range(2):
        for seed in range(1, 5):
            r = load(ROOT / "heldout" / f"{p}-{seed}.gz")
            assert (
                r["status"] == "final"
                and r["invariants"] == "passed"
                and r["seed"] == seed
                and r["teams"] == run.schedule()[2 * p]["teams"]
            )
    print("Historical, default, replay, lane and held-out evidence checks passed.")


if __name__ == "__main__":
    check()
