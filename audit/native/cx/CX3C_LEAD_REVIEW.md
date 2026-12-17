# CX-3C lead review

Lead: Claude, 17 Dec 2026. Reviewed: `codex/cx-3c` @ `2ec994edec9102bf9414f7a07b06776b5eea4015`.

## Independent checks
| Check | Result |
|---|---|
| CI run 50130776081 | Success at `2ec994ed` |
| Local Release build, CTest | 5/5 pass |
| Full `throw_labs` re-run (7.4 min, 2 cores) | Every signature and every verdict in `gates.csv` identical |
| Python untouched | Changes only under `engine/`, `audit/`, `.github/` |

## Rulings
1. **T9 directional order:** gate at equal actual arm speed (Codex's control: 12 of 12 pass). The full-command misses at 5.6–16.8 m/s are the canon speed-precision trade-off at work: the plant toward the target adds up to 20% arm speed, and faster throws are less precise. Correct behaviour; reported, not gated. Spec part 2 §6 amended.
2. **Spin:** T10 passes (429 independent impulse checks, no energy gain in 9.24 million impacts, spinless 0.44 at 30°). At 30° incidence and full command, sidespin kicks 27.8° off line at 29.9 m/s; backspin checks to 20.0 m/s; topspin skids on at 37.3 m/s. Accepted.
3. **Magnus:** the "slight curve" coefficient (1.3 × 10⁻⁵, at most 0.3 m drift at 25 m, any axis) is recorded for the owner; the active value stays 0.
4. **MSVC:** narrowed to `Handling::arms`; 19.52 serviced builds still fail, the 19.53 preview passes. No ticket needed: remove the workaround when 19.53 is released and the CI probe passes.

## Recommendation
CX-3, CX-3B and CX-3C together are IMPLEMENTED and TESTED; recommend the owner ACCEPT the CX-3 series. Next: spec part 3 (perception, beliefs, contact, decisions).
