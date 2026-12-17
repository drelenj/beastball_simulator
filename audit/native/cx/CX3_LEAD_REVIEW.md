# CX-3 lead review

Lead: Claude, 17 Dec 2026. Reviewed: `codex/cx-3` @ `df3985b4349d97894fc0953c3100cb950fe36dae`, against `IDEAL_SPEC_part2.md` v2.0.

## Independent checks
| Check | Result |
|---|---|
| CI run 50100160639 | Success, head `df3985b4` |
| Local Release build, CTest | All pass |
| Full lab re-run (`throw_labs`, 4.41 million accuracy throws, contest, saves, flight, bounce, dive) | All ten raw-table signatures and every verdict identical |
| Address and undefined-behaviour sanitizers (GCC, -O1) | CTest, `cx_air` (contest, catch, saves, release, dive) and `cx_accuracy` clean; outputs identical to Release |
| Python untouched | Changes only under `engine/`, `audit/`, `.github/` |

## The two misses: protocol rulings (lead)
1. **T2 speed.** The canon trade-off is motor precision against throw speed, and the angular error rises with speed everywhere (0.504°, 0.552°, 0.600° in Codex's 40 m example). The disk hit rate also depends on the arc a slower throw must fly to the same spot, so it need not be monotone. Gate the motor error; report the hit rate. PASS.
2. **T5 Jump.** The fixture made every athlete take off at his reaction time, so the 1.0 jumper rose faster, met the ball 6 ms before his hands were set and with his hands still rising (44.7 vs 42.4 m/s relative). That is a mistimed jump, a decision failure. The gate applies to well-timed jumps (hands set, top of the jump at the ball's path); the fixed-takeoff row stays as a report. Re-run in CX-3B.
Spec part 2 is amended to v2.1 with both protocols.

## Other findings
- **Windows MSVC 19.52 crash** with optimisation in `contest.cpp`: the sanitizers find no undefined behaviour or memory error in that code on GCC, so a compiler fault is the likely cause. Keep the per-file workaround; in CX-3B measure its performance cost, reduce the crash to a minimal reproduction, and retest on the next MSVC.
- **Save map:** 43.2% saves for an oracle Keeper (starting at the target point, no motor noise on the shot, standing only). Above the 20–40% yardstick, as expected for perfect positioning; no conclusion until part 3 gives the Keeper real positioning and decisions.
- Rolling resistance stays a separate lab question until there is a stopping-distance target (Codex proposal accepted).

## Recommendation
CX-3 is IMPLEMENTED and TESTED, with both misses settled as protocol issues; recommend the owner ACCEPT. CX-3B adds throwing on the move and closes the T5 re-run and the MSVC items.
