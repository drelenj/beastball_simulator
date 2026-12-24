# CX-H10 lead review

Lead: Claude · 24 Dec 2026 · Codex `codex/cxh-10` @ d3e2a2595 (CI green, Linux and Windows). Status: IMPLEMENTED, TESTED. Pending DreLen. No lead changes to the engine.

## Reproduced on starts neither side had used

| Drill | Base e1dda6a37 | CX-H10 |
|---|---:|---:|
| Open 3v2, 21000000 to 21090000: believed / caught | 83.0 / 47.0% | 48.3 / 46.9% |
| Intended catches, of 240 starts | 93 | 91 |
| Team catches | 105 | 97 |
| PL1, 21200000 to 21230000, of 288 | 267 | 268 |
| PL1 free 5 m, of 24 | 20 | 18 |
| PL2, 21300000 and 21310000, of 288 | 228 | 244 |
| Standing, 21500000, of 960 | 920 | 924 |
| TL1 / TL2S / T2 tackles at 21400000 | 178 / 237 / 329 | identical |
| Solo | 400 | 400 |

CTest 12/12. CPU not rerun. The free 5 m cell is too small here (24) to confirm or refute Codex's gain on 96.

The failed 20 to 30% band is real: 1 of 15 at 21000000, 4 of 28 at 22000000, 6 of 48 for Codex.

H10 makes the passer honest. It does not make open passing better: intended catches are level and team catches slightly lower in both samples.

## Why receivers miss
576 open starts, 22000000 to 22230000, 463 throws: heard 178 of 284 (63%), not heard 44 of 179 (25%). Selection could explain that, so the call was made audible to all by rules only (`hearing_m` 200, `hear_edge` 1):

| | As built | Every call heard |
|---|---:|---:|
| Caught by the intended man | 222 of 463 | 322 of 470 |
| Team catches | 249 | 331 |
| Untouched | 145 | 73 |
| 30 m or more | 44 of 100 | 71 of 90 |

Paired +17.4 points per start (13.1 to 21.6). The passer also knows he is heard in that test, so it includes his better choices. It is a ceiling, not a proposal to change voice range.

## Tried and withdrawn
- Expecting an uncalled runner at full stride: known routes only, 222 to 176 catches (−8.0 ± 2.8 points per start); all runners, −13.4 ± 3.8.
- Pricing hands by the path change seen at decision time: no improvement in fit (log loss 296.9 against 297.2).
