# CX-H5 final (lead's follow-up to the independent review)

Base: `codex/cxh-5` 1aef7b1b2. IMPLEMENTED and TESTED on Linux. Windows and CI not run on this commit. Not ACCEPTED.

The review reproduced exactly: TL1 336 plays, pursuit and drill files byte-identical; 13/13 CTests.

| Found while tracing the clock expiries | Change |
|---|---|
| All three were tackled runners who never landed. A hurdle cued during the fall set Takeoff; falling suspended the jump and Takeoff suspended the fall. Up to 28 s | Losing his footing ends any evasive move (`advance_move`). All three become tackles; 12 of 336 plays change |
| 75916b21 left every step taken from a chase with zero placement error, so Tackling barely applied | Such steps draw the Tackling error. The regression test now requires a fresh error instead of none |
| Runners who had broken clear circled in front of the goal. Every path is worth 6.9 to 7.0 points, the judgement error is about 0.1, and errors were shared only at a chance of exactly 1 | From a 0.9 chance, all plain paths to the mouth share one error (`race_certain`, lead estimate) |

## Results
| Measure | Codex repaired | Final |
|---|---:|---:|
| TL1 tackles, Tackling 0.4 / 0.7 / 1.0, seeds 41001-41336 and 51001-51336 pooled, before the goal-run change | - | 292 / 311 / 337 of 672 |
| Goals slower than 16 s, four TL1 runs before / after the goal-run change | 55 of 679 | 0 of 685 |
| T2 straight / curve / cut of 120 | 114 / 108 / 102 | 115 / 109 / 103 |
| Passes of 960, seeds 50001-50960 | 738 | 738 |
| Solo | - | 400/400 on time |
| CPU per 4 s, base / ten visible, median | - | 1.01 / 2.41 (CX-H4 on this machine 1.10 / 2.51) |

Untouched seeds 71001-71336, 336 plays each: tackles 149 / 173 / 190 (44 / 51 / 57%) at Tackling 0.4 / 0.7 / 1.0. No stall, no clock expiry, slowest tenth of goals from 12.2 to 12.8 s. Two-handed holds 47 of 167 at 0.7 (28%, gate 60%).

| Dodging runner, tackles of 200 | w 0.5 | w 1 | w 2 |
|---|---:|---:|---:|
| One defender | 134 | 101 | 56 |
| Two defenders | 170 | 116 | 39 |
