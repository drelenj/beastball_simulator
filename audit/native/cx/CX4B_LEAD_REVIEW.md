# CX-4B lead review

Lead: Claude, 18 Dec 2026. Reviewed: `codex/cx-4b` @ `e5feab500818a6a0e15e8cdfc970231d270254cb`.

| Check | Result |
|---|---|
| CI run 50216521859 | Success at `e5feab50` |
| Local Release build, CTest | 6/6 pass |
| CX-4 lab signatures re-run | 13/13 identical to codex/cx-4 |
| P10 cost, local (3 runs) | 5.06–7.24 µs per tick (CX-4: 68 µs on the same machine), about 13× faster |
| Python untouched | Changes only under `engine/`, `audit/`, `.github/` |

**Limitation (Codex's own finding):** P10's athletes stand still, so geometry is reused; forcing a geometry refresh at every capture costs 16.2 µs per tick on Codex's machine. Accepted as reported. The perception budget is re-measured with moving athletes and real decisions in part 3c (Codex's proposal accepted).

## Performance plan (lead, engineering)
- Required: a full match (2,400 s game time plus dead-ball time) in at most 25 s on one core (at least 10× faster than Python's 245 s). Aim: about 4 s (60×).
- Every subsystem carries a cost budget, measured in CI on every build with moving athletes; perception's interim budget is 10 µs per tick in the moving case.
- After decisions exist (CX-6), a block for adaptive time stepping: 1 ms steps where ball flight, catches, contact or tackles need them; coarser steps elsewhere (dead-ball formation, distant jogging), with lab signatures unchanged where precision matters.

## Recommendation
CX-4B is IMPLEMENTED and TESTED; recommend the owner ACCEPT CX-4 and CX-4B.

## Owner decision
**ACCEPTED** by DreLen, 18 Dec 2026 ("I accept up to cx-5").
