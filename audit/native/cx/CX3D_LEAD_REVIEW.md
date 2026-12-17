# CX-3D lead review

Lead: Claude, 17 Dec 2026. Reviewed: `codex/cx-3d` @ `44d1525516efd73092e8f6a3b63ca9f677e635eb`, against `IDEAL_SPEC_part2.md` v2.4.

| Check | Result |
|---|---|
| CI run 50160478632 | Success at `44d1525` |
| Local Release build, CTest | 5/5 pass |
| Full `throw_labs` re-run | Every signature and every verdict identical; 66 PASS, 0 MISS |
| Signature changes against CX-3C | Only `moving` and `precision` changed (effort rows), plus new `matched` and `spin_precision`; `accuracy` (T2 standing) and every other signature unchanged |
| Python untouched | Changes only under `engine/`, `audit/`, `.github/` |

T9 full-effort ratios at top speed match the specification exactly (running 1.5 / 1.8 / 2.25, planted 1.075 / 1.2 / 1.3125).

Recommendation: CX-3, CX-3B, CX-3C and CX-3D are IMPLEMENTED and TESTED; recommend the owner ACCEPT the CX-3 series. Next: spec part 3 (perception, beliefs, contact, decisions).

## Owner decision
ACCEPTED by DreLen, 17 Dec 2026 (the CX-3 series: CX-3, CX-3B, CX-3C, CX-3D).
