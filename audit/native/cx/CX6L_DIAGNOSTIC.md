# OWNER BRIEFING

1. The first CX-6L diagnostic run covered 420 plays. I replayed CX-6K with observation only and verified all 420 play rows against the original results.
2. In the diagnostic build 0.408 non-event intent changes occurred per player-second and every mark switch had a send. Two arrows registered freezes.
3. Median-body catching and both head gates missed. Four of seven live outcome forecasts missed calibration.
4. These measurements precede the correction to the receiver movement prior. They are preserved separately because the final run must be checked independently.
5. Use this as the diagnostic comparison only. The lead reviews and DreLen decides acceptance.

## First diagnostic run

The first implementation was evaluated on batches 0–9 after fitting on disjoint batches 10–15. Counts cover 26 participants and 11 field defenders. Family or named-target changes count at consecutive live choices. An event counts only when it advanced the decision deadline. A signal counts on send and does not imply successful receipt.

| Metric | CX-6K | Diagnostic build |
|---|---:|---:|
| Player-seconds | 87,292.660 | 68,399.422 |
| Consecutive decisions | 552,613 | 446,907 |
| Changes | 280,495 | 114,335 |
| Event-triggered changes per player-second | 2.62455 | 1.26405 |
| Other changes per player-second | 0.58872 | 0.40753 |
| Mark switches | 44,915 | 21,540 |
| With simultaneous signal | 38,897 | 21,540 |
| Without signal per defender-play | 1.30260 | 0 |
| Run and block flips | 36,166 | 11,331 |
| Arrows released / resolved | 162 / 145 | 70 / 65 |
| Intended target contacts / freezes | 0 / 0 | 3 / 2 |
| Mean believed hit probability on resolved arrows | 5.146% | 5.510% |
| Median horizontal aim error at resolution | 2.492 m | 3.106 m |
| Passes / completed | 87 / 12 | 47 / 5 |
| Carries / tackles | 244 / 31 | 302 / 49 |
| Shots / goals | 289 / 92 | 278 / 70 |
| Hand / body saves | 65 / 83 | 84 / 82 |
| Save share | 51.21% | 59.71% |
| Direct / high / bounce | 245 / 1 / 43 | 216 / 0 / 62 |
| Dives / lunges per play | 1.760 / 0.119 | 1.362 / 0.076 |
| Opponent flagrant / teammate incidents | 421 / 1,100 | 280 / 804 |

Nine resolved arrows contacted another body first. The diagnostic build clipped each flight step against moving cylinders instead of testing only the nominal arrival point. The collision model used shoulder half-width and body height. A different body stopped the arrow without transferring the freeze. Only strikes on the intended player within the permitted height band could register. This assumption needs review.

## Receiver and live calibration

| Outcome | n | Forecast % | Observed % | SE in percentage points | Within two SE |
|---|---:|---:|---:|---:|---|
| Catch | 47 | 1.970 | 10.638 | 2.004 | No |
| Interception | 47 | 0.378 | 0 | 0.880 | Yes |
| Drop | 47 | 97.641 | 89.362 | 2.182 | No |
| Boundary | 47 | 0.011 | 0 | 0.153 | Yes |
| Goal | 278 | 33.287 | 25.180 | 2.672 | No |
| Tackle | 302 | 12.058 | 16.225 | 1.858 | No |
| Strip | 302 | 3.945 | 4.305 | 1.119 | Yes |

On identical throws, the wrist correction recovered 45 of 167 earlier reachable forearm-first losses. Of the 167, 108 still hit a forearm first. For the two median bodies, the original 614/1,017 became 628/1,013 with only the wrist change. The first full build chose different throws and secured 300/683 (43.92%). Floating hands at Catching 0.7 secured 1,418/1,800 (78.78%), a reported measure only. The severity threshold stayed off.

| Route | Trials per arm | Wrist-only median flight ms | First full build ms | Wrist-only reachable | First full build reachable | First full build secure among reachable |
|---|---:|---:|---:|---:|---:|---:|
| Stationary | 600 | 1,300 | 1,377.5 | 510 | 506 | 225 |
| Led | 600 | 1,962 | 2,572.5 | 266 | 89 | 35 |
| Timed | 600 | 2,019.5 | 2,566.5 | 237 | 88 | 40 |

The receiver selected Meet on 1,197 of 1,200 moving trials. The first pass model carried free movement uncertainty over the whole flight while separately pricing response. The revised calculation stops that prior at the estimated sight or warning reaction and uses the remaining time for correction. All 18 estimates met the refit stopping rule after 294 training plays in the revised build. The 420 evaluation seeds were excluded from numerical fitting and had been inspected for diagnosis.

This record captures the first build's measurements. Only a separate final checkpoint can establish the final engine, evidence, signatures and CI status.
