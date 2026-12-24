# CX-H3 lead review

Lead: Claude · 21 Dec 2026 · delivery `codex/cxh3` @ fc3b4dbb3.

## Verdict
**Recommend ACCEPT** as IMPLEMENTED and TESTED with open failures. The value layer now works: no stalls, 200 of 200 solo goals, 82 of 84 starts with a commitment.

## Verification
CTest 13/13. TL1 and PL1 `drill.csv` byte-identical. CI green on both systems. Timings, calibration and solo tables read, not rerun.

## Why 82 commitments give 11 tackles
Traced frame by frame and tested one change at a time. A play "with a hold" ends as a tackle or a lost grip.

1. **He runs at the carrier, not with him.** Both at 7 m/s head-on, closing at about 14 m/s; a small sidestep leaves him 1 m wide. The braking rule in the lead's CX-H3 spec was too weak to bind. In a point-mass model with the same limits, full-speed interception stops 4% of runners; matching the runner's velocity and closing at 0.7 to 0.8 per second of the gap stops 99 to 100%, at a closing speed of 1.4 to 3.5 m/s. In the engine the body needs longer to turn round, so he must start earlier. With 0.55 or less he mirrors the runner.
2. **The reach timer restarts.** `engage` is set to now + delay at every decision (0.3 s). In range and finishing, his hands are released only 26% of the time. Keeping the first time for the same target raises that to 80%.
3. **He seldom chooses to wrap.** Then 5 to 20% of the released time in front of the man is a wrap; the rest is hit, punch or strip.
4. **Every hold starts one-handed.** 0 of 27 two-handed, limit 287 N against 574 to 717 N with two. Holds are never upgraded when the second arm arrives.

| Variant | Plays with a hold | Tackles |
|---|---:|---:|
| as delivered | 13 | 11 |
| speed matching alone (six settings) | 2 to 15 | 1 to 11 |
| + closing phase, timer fixed | 12 to 20 | 7 to 17 |
| + wrap only | 26 to 32 | 13 to 14 |
| + second arm may join | 26 to 32 | 11 to 14 |

The prototype is **not** a solution: best 17 of 84. It shows the order of the blockers. After all four, 48 to 57 starts still miss on the approach, and most holds are still one-handed.

## Carriers miss an open goal
29 of 84 plays end over the end line. In replays 5, 8 and 9 the carrier is 3 to 14 m clear and runs past the post, 3 to 7 m from the centre of the goal. Every heading that still reaches the mouth is worth 7, so nothing makes him turn until it is too late. The solo gate could not see it: all solo starts were at y = 35 (lead's gate defect).

## Passing
Direct passes are calibrated. Bounce is still believed 26 points too high. Loft is believed 52% and completed 27% (70 throws), and 1 of 11 in the standard lab. Clean throws add 14 direct catches of 182, so throw noise is a real but not a dominant loss.

## Acceptance
ACCEPTED by DreLen, 23 Dec 2026 (CX-H through CX-H8).
