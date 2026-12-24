# CX-H7 lead review

Lead: Claude · 23 Dec 2026 · Codex `codex/cxh-7` @ 6998d0d6b (CI green), lead final `claude/cxh7-final` @ 5d365ae33 (CI not run).

Codex reported honestly that its passing build did not meet its gates. The two totals that matter reproduce exactly: 149 of 288 for CX-H7, 162 for CX-H6 with only the starting gait repaired. On new starts (520001 to 550072) they are 150 and 156. CX-H7's candidate search, lead limit and two-leg pricing are not taken. Two of its steps are: the memory of a call and the finite release slot.

## The drill was wrong twice
1. Codex: runners began with a velocity the motor did not own and could fall at 445 ms.
2. Lead: the harness ordered route runners to coast forward with hips facing the passer, a backpedal at half speed, since CX-6M (7440addb4). Every earlier PL1 figure for running receivers was measured on it. The lead's earlier reviews missed this.

## Engine faults found by tracing single plays
| Fault | Repair |
|---|---|
| First noisy glance at the ball replaced the passer's call, moving ready hands about 0.6 m off the line | First sighting combined once with the called point and time, each by its variance; rejected if inconsistent |
| Hip choice compared gaits over one 0.3 s decision, so turning to run never paid | Compared over the run ahead |
| A bounce pass meant for the drop was called at the after-bounce point | Call the place and time with the larger chance |
| Receiver ran to arrive exactly with the ball, with nothing in reserve | Plans to need 75% of the time left, at most 0.5 s in hand |
| No value for running after the catch, so letting a ball bounce 5 m on looked better, and 3 s lobs beat 0.4 s passes | Every chance compared at one moment, with the run until the nearest opponent |
| Hand solver dropped an off-centre catch before the bounce for a centred one after it | Off-centre catch before a bounce is taken |

The last fault was the largest: 288 to 407 of 576 on the same throws.

## Results
| Check | Before | Final |
|---|---:|---:|
| PL1, same corrected drill, unused starts 720001 to 750072, of 288 | 148 | **204** |
| standing / free / called, of 96 | 62 / 40 / 46 | 85 / 63 / 56 |
| 5 m starts, of 72 | 35 | 60 |
| 960 standing passes (CX-H6 as Codex reported) | 724 | **899** |
| PL2 2v1 / 3v2, of 144 (against CX-H7) | 89 / 84 | 106 / 98 |
| TL1, 336 / T2, 360 / solo, 400 | 168 / 333 / 400 | 170 / 333 / 400 |
| TL2S tackles, of 336 | 234 | 234 |
| CPU, base / front | 1.00 | 1.00× / 1.00× |

CTest 13/13. Air table unchanged, anchors 11/11, 94 certified actions checked. Keeper saves 12,869 to 13,211 of 33,200, so its reference is republished in `h7/review`.

## Not met or not proven
- Running receivers from 15 and 20 m: 43 of 96. Mostly bounce passes: the receiver switches between the drop and the hop until too late.
- Called routes: believed 73%, caught 58%, over the 10-point limit. Standing passes are now believed too low, 74% against 89%.
- `bounce_share` 0.7 was set by the lead from a measured ratio near 0.66 and has not been fitted. `early_share`, `early_s` and `route_s` are lead estimates.
- Running after the catch is credited in passes and catches but not checked against how a carry is priced. It could tilt the choice between passing and running in full play.
- Some passes leave without a delivered call.

Recommendation: do not accept codex/cxh-7. Accept the lead final after Codex's independent review and a green CI.

## Acceptance
ACCEPTED by DreLen, 23 Dec 2026 (CX-H through CX-H8).
