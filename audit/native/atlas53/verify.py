"""Independent joins between the engine, match evidence and comparison workers."""

import json, subprocess
from audit.native.atlas52.observe import load
from .sample import ROOT, ARMS, name, run
from .references import groups


def check():
    prev = json.loads(
        subprocess.check_output(
            [
                "git",
                "show",
                "0eeb037a0207de4a69d38304564e91da8fd63805:audit/native/soak/identities-k10.json",
            ]
        )
    )
    now = json.loads(run.K10_IDENTITIES.read_text())
    assert set(now) - set(prev) == {name("GZ"), name("GZP")}
    assert all(v == now[k] for k, v in prev.items())
    assert len(groups()) == 42
    for names in groups().values():
        pin = json.loads((ROOT / "pins" / (names[0] + ".json")).read_text())
        for key in names:
            assert pin == run.preflight_reference(key, run.BOOK)
        if names[0] in prev:
            assert pin == json.loads(
                (ROOT.parent / "atlas52" / "pins" / (names[0] + ".json")).read_text()
            )
    assert (ROOT / "lanes1.json").read_bytes() == (ROOT / "lanes4.json").read_bytes()
    checks = ("score", "trace_hash", "state_hash", "config_digest")
    for r in json.loads((ROOT / "lanes1.json").read_text()):
        cfg, seed = r["name"]
        g = load(ROOT / "games" / f"{cfg.split('_')[-1]}-{seed}.gz")
        assert all(g[k] == r[k] for k in checks)
    for a in ARMS:
        for i in range(1, 5):
            g = load(ROOT / "games" / f"{a}-{i}.gz")
            assert g["config"] == name(a) and g["seed"] == i
            assert g["status"] == "final" and g["invariants"] == "passed"
            if i == 1:
                assert all(g[k] == now[name(a)][k] for k in checks)
            if a == "PC7R":
                old = load(ROOT.parent / "atlas51/PC7R" / f"{i}.json.gz")
                assert all(g[k] == old[k] for k in checks + ("box_score", "official"))
            for who, state, m in g["live"]:
                assert 0 <= m["both"] <= min(m["outside"], m["beyond"]) <= m["ms"]
    assert (ROOT / "legacy.txt").read_bytes() == (
        ROOT.parent / "atlas52" / "legacy.txt"
    ).read_bytes()
    print(
        "All historical rows, switch groups, match samples and one/four worker results checked."
    )


if __name__ == "__main__":
    check()
