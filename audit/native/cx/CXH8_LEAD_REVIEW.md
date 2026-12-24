# CX-H8 lead review

Lead: Claude · 24 Dec 2026 (UTC) · Codex `codex/cxh-8` @ f7a1f0918 (CI green on Linux and Windows). No lead changes.

## Reproduced
| Check | Codex | Lead |
|---|---:|---:|
| PL1, 820001 to 850072, of 288 | 246 | 246 |
| PL1, unused 920001 to 950072: H7 final / H8 | | 208 / **249** |
| Open 3v2, paired, 520000 to 610000, of 240: H7 / H8 target catches | 17 / 13 of 48 | 76 / **81** (+2.1 ±6.5 points) |
| TL1 at 920000, of 336; solo | | 177; 400/400 |
| CTest, local, no roster binding | 12/12 | 12/12 |

The open 3v2 fall was sampling noise. On 240 pairs loose balls go 128 to 96, goals 17 to 23, throws 211 to 189, tackles 12 to 26. Not rerun by the lead: 960 standing passes, T2, TL2S, CPU, arm-strength table.

## Why the forecast is wrong (pooled 576 H8 starts)
1. Stale response factor. `expectations-v1.txt` multiplies every reception by `respond`, 0.744 unassigned and 0.833 assigned. Last written 22 Dec (605f6a7c1), before the H5 to H8 catching repairs. Trial value 0.93 for both on 920000 to 950000: believed/caught standing 83/90, free 82/77, called 86/75, catches 242 against 249. It repairs two routes and exposes the third.
2. The called-route PASS hides two opposite errors.

| Called start | Believed | Caught |
|---|---:|---:|
| 5 m | 81% | 52% |
| 10 m | 75% | 75% |
| 15 m | 81% | 85% |
| 20 m | 74% | 94% |

3. Of 5 m called passes, those called at 0 ms are caught 3 of 15, later ones 22 of 33. Hands finish 0.2 to 0.4 m short and the runner is often past the aim point.

## The next weakness
Open 3v2: believed 61%, caught 43% of 189 throws. 60 of the 96 loose balls were touched by nobody. Direct throws 40%, throws of 20 m or more 42%.

## Watch
- A retained meeting overrides the scored choice outright, even if a defender has since become likely to arrive first.
- `contact_price` credits the open run only when a teammate is active, so one carry has two prices.

## Acceptance
ACCEPTED by DreLen, 23 Dec 2026 (CX-H through CX-H8).
