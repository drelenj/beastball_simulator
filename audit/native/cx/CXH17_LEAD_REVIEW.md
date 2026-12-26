# CX-H17 lead review · 26 Dec 2026

Codex build 3bf6886a6. Lead final claude/cxh17-final @ ef1c2bd65.
Status: IMPLEMENTED and TESTED, recommended for acceptance, not yet ACCEPTED.

## Verified
- Builds clean. CTest 17/17 locally (Codex ran 18 with the Python binding). space.txt and digest.txt match Codex's archive exactly.
- Walking pickup deficit reproduced exactly: 932 against 1,112 of 1,152, -15.6 points (-18.9 to -12.3).
- Keeper 14,991 saves of 33,040, same as the archive. One first touch splits 228/209 on this compiler and 227/210 on the hosted one. The hosted pin stays.

## Cause of the walking deficit
CX-H17 turns each palm against the hand's own speed relative to the ball. Every new look moved the aim by a few centimetres, and the hand spent the arm's full 5 m/s on it for a few milliseconds. The palm turned with each of those flinches, so a ball rolling across met the edge. Exact mode has no corrections, so it stayed clean. A slow runner shares the ball's lane for longer, so he suffered most.

| Normal error, slow balls | All 3,552 | Walk | Half speed |
|---|---:|---:|---:|
| CX-H17 as delivered | 3,232 | 81% | 97% |
| New palm rule removed | 3,059 | 68% | 95% |
| Palms turned by the planned move instead | 3,142 | 76% | 96% |
| Eyes on the ball only | 3,260 | 81% | 96% |
| Hands sweep in with the ball, eyes fixed | 3,342 | 89% | 98% |
| Both, final | 3,441 | 95% | 98% |

Row five used a 0.1 s span. The final has no span: the hand arrives when the ball does, so no constant was added. Spans of 0.2, 0.3 and 0.4 s gave the same result within 15 catches.

Final gap: 1,097 against 1,124 of 1,152, -2.3 points (-5.6 to 1.0). The interval includes zero. It does not prove they are equal.

## The lab was also unfair
The player told to pick the ball up stared straight ahead. He now watches where he believes the ball is. That is a lab change. Fast rolls went from 3,103 to 3,315 of 4,032 with it alone, and 3,364 with both changes.

## Tried and refused
The same slow hands on every catch. Exact bent catches fell (standing off a bounce 90 to 72 of 108, standing pass 59 to 36 of 240). Hands in the air must be set early, so the rule covers balls on the turf only.

## Regression, fresh starts 102000000 and 102100000, against CX-H16B final
Standing 923 against 924 of 960. PL1 65, 66 of 72. PL2 237, 244 of 288 (-2.4 ± 3.0, not split between Codex's change and mine). TL1 302, TL2S 445, T2 660, solo 400, all identical. Real cards 48 starts, target catches 24 against 22. No fixed map fell, exact or normal. Reversals in the scheduled sweep: one, Deceleration .9 to 1.0, unchanged.

## Not a movement fault
Low Keeper dive: 68 exact trials put a palm on the 20 m/s shot and could not hold it. That is a parry. The lab scores only a clean hold. It should score saved, parried and held apart.

## Open
Half volley 6 of 90. Ball over the shoulder 29 of 138. Balls rolling away at fixed appointments. Catch and release in one jump 22 of 108. Exact late releases that get worse with a higher jump. One lateral catch that depends on the compiler. I did not rerun hosted CI on this branch, CPU cost, or the independent finer flight sweep.

## Starting point for contact, from this build's drills
TL1, 672 starts: 380 without a clean tackle by the drill's own cause. 231 never reached him, 82 lost the grip, 45 were evaded, 13 never committed, 9 other. T2 fails 71 of 720.
Of 237 lost grips, 178 were one hand, with a limit of 287 N. 59 were two hands, limit 574 or 717 N, and 56 of those let go with no overload recorded.
