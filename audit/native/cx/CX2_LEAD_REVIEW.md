# CX-2 (steps 1–2) lead review

Lead: Claude, 17 Dec 2026. Reviewed: `codex/cx-2` @ `e13e01ceac2eae36d7e8b2231cb3fbe660e079fc`, against `IDEAL_SPEC_v1.md` v1.1.

## Independent checks
| Check | Result |
|---|---|
| CI run 50070991651 | Success, head `e13e01ce` |
| Local build and CTest | 2/2 pass |
| Labs re-run locally (`python -m engine.tests.labs`) | Every verdict identical; `gates`, `chase`, `sprint`, `turn` CSVs byte-identical; roster signature `8f9eff33…` reproduced |
| Python untouched | Changes only under `engine/`, `audit/`, `.github/` |
| Inputs | Rulebook, spec and ratings-0.5-k10 from `claude/hp002-audit` @ f674b8bd9 |

## The two misses: protocol rulings (engineering and behavioral, lead)
1. **L3 cut.** The 90° target is defined on the best technique, torso following travel: 1.042 s, PASS. Turning the hips at once costs 1.240 s because the body runs sideways at shuffle share while still carrying the old velocity. That cost is correct and is a technique choice for the decision layer; keep reporting it, not gated.
2. **L4 evasion.** My target lacked a geometry. Ruled: the gap is the clear gap beyond touch; the runner chooses the cut, so at least one of six cuts must escape at every clear gap 0.5–5 m; report all six. Measured: 90° and 135° cuts escape at every centre gap 2–30 m; only the 45° cuts are caught (at 4–7 m, by under 1 cm). PASS, and it is the intended cat-and-mouse: speed beats a shallow cut, agility beats a sharp one. Python manages 0–2 of 6 at the same gaps.
Spec 3.3 is amended with both protocols. Update `gates.csv` to the amended definitions (keep the anticipate-turn row as a report line).

## Accepted engineering choices
Shared traction (diamond-to-ellipse by Balance), hip-mismatch speed shares, Reflex as the latest revision window, clocks rounded to whole ms, 63 ms capture period pending part 3, anatomy fit (eyes 0.943 H; reach within 0.02%). The traction-by-Balance choice is revisited with contact in part 3.

## Notes for later parts
- Equal ratings give the same time to 90% speed at every level (1.161 s). That follows from proportional maps; it matches the human pattern closely enough, and the labs can reshape it if part 4 calibration asks.
- The chase fixture gives the pursuer exact bearing after one reaction delay; part 3 replaces it with perception and beliefs.

## Recommendation
CX-2 steps 1–2 are IMPLEMENTED and TESTED, with both protocol questions settled and passing; recommend the owner ACCEPT. Next: spec part 2 (throw lab, ball, the one airborne contest).

## Owner decision
ACCEPTED by DreLen, 17 Dec 2026.
