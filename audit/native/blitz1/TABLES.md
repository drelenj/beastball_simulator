# BLITZ-1 measured tables

Historical evidence uses the pinned Git objects in `archive.py`. Rates pool counts. Paired uncertainties use independent games.

## D1 matched Keeper ladder

| Build | Games | Box saves/faced | Box % | Event saves/faced | Event % | Shots faced <10 / 10–20 / 20+ | Reachable / projected on target | Above set threshold / observed releases | Clock turnovers/team |
|---|---:|---|---:|---|---:|---|---|---|---:|
| A6 | 4 | 128/427 | 29.98 | 78/427 | 18.27 | 34 / 226 / 167 | 64/307 | 186/427 | 1.38 |
| B4 | 4 | 93/354 | 26.27 | 52/354 | 14.69 | 23 / 152 / 179 | 52/245 | 128/354 | 1.12 |
| R3 | 4 | 86/349 | 24.64 | 55/349 | 15.76 | 13 / 157 / 179 | 53/237 | 23/349 | 4.62 |
| E1 | 4 | 84/404 | 20.79 | 55/404 | 13.61 | 19 / 198 / 187 | 68/286 | 30/404 | 6.25 |

Included game IDs: r000-s1, r000-s2, r001-s1, r001-s2.
Box saves use ledger credits; event saves use the shot-flight witness. The envelope denominator includes on-target flights with sufficient trajectory data. Set thresholds follow each build.

## Clock and stretch

| Build | Games with event observers | Expiries by tackle count | Last snap to expiry, median s | Mean witnessed carrier speed in last 5 s, m/s | Edge intervention in last 5 s | Stretch starts | Outcomes | Median start distance / speed / defender distance |
|---|---:|---|---:|---:|---:|---:|---|---|
| B4 | 5 | {0: 5, 1: 7} | 25.00 | 1.57 | 0/12 | 5 | {'goal': 5} | 0.82 / 3.83 / 2.39 |
| R3 | 4 | {0: 6, 1: 5, 2: 26} | 9.40 | 5.00 | 0/37 | 15 | {'goal': 13, 'lost_control_or_expired': 2} | 0.91 / 4.24 / 1.98 |
| E1 | 2 | {0: 7, 1: 3, 2: 12} | 15.23 | 3.52 | 3/22 | 63 | {'goal': 1, 'lost_control_or_expired': 10, 'replaced': 52} | 0.06 / 0.00 / 2.05 |
| FINAL | 0 | {} | — | — | 0/0 | 0 | {} | — / — / — |

The 77 archived E1 games contain 902 ledger play-clock turnovers, 1451 stretch starts and 95 stretch goals. Historical records omit individual expiry motion and stretch start state. Observer samples above are identified separately.

## D4 stronger-team intervention

| Wide DEV game | E1 margin | G1 physical | G2 technique | G3 information | G4 decisions | G5 specialists | GA all |
|---|---:|---:|---:|---:|---:|---:|---:|
| dev-wide-1 | 53 | NOT RUN | 37 (-16) | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| dev-wide-2 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| dev-wide-3 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| dev-wide-4 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN |

## Paired trials and verification

| Arm | Set | Paired games | Δ possessions/team | Δ INT/team | Δ boundary/team | Δ clock/team | Δ attempts, pp | Δ stronger margin (medium/wide) | Δ points/team |
|---|---|---:|---|---|---|---|---|---|
| C4 − E1 | dev | 0 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| C1 − E1 | dev | 0 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| C2 − E1 | dev | 0 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| C3 − E1 | dev | 0 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| C5 − E1 | dev | 0 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| FINAL − E1 | dev | 0 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN |
| FINAL − E1 | holdout | 0 | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN |

## Keep/revert decision

| Candidate | Reference | Complete pairs | Decision |
|---|---|---:|---|
| C4 | E1 | 0/12 | NOT RUN |
| C1 | E1 | 0/12 | NOT RUN |
| C2 | E1 | 0/12 | NOT RUN |
| C3 | E1 | 0/12 | NOT RUN |
| C5 | E1 | 0/12 | NOT RUN |

## Garvian–Ala Archer integration game

| Arm | Period | Team | Legal releases | Illegal | Carrier freezes | Off-ball freezes | Spent |
|---|---:|---|---:|---:|---:|---:|---:|
| E1 | 1 | A | 10 | 0 | 2 | 1 | 3 |
| E1 | 1 | B | 10 | 0 | 3 | 0 | 3 |
| E1 | 2 | A | 10 | 0 | 1 | 0 | 1 |
| E1 | 2 | B | 10 | 0 | 2 | 2 | 4 |
| E1 | 3 | A | 12 | 0 | 3 | 0 | 3 |
| E1 | 3 | B | 10 | 0 | 3 | 0 | 3 |
| E1 | 4 | A | 12 | 0 | 2 | 0 | 2 |
| E1 | 4 | B | 10 | 0 | 1 | 2 | 3 |
| ARCHERY | 1 | A | 5 | 0 | 2 | 0 | 4 |
| ARCHERY | 1 | B | 4 | 0 | 2 | 1 | 5 |
| ARCHERY | 2 | A | 3 | 0 | 2 | 0 | 4 |
| ARCHERY | 2 | B | 6 | 0 | 2 | 1 | 5 |
| ARCHERY | 3 | A | 6 | 0 | 2 | 1 | 5 |
| ARCHERY | 3 | B | 15 | 0 | 0 | 0 | 0 |
| ARCHERY | 4 | A | 4 | 0 | 2 | 0 | 4 |
| ARCHERY | 4 | B | 5 | 0 | 2 | 1 | 5 |

The E1 account spends freeze slots. ARCHERY spends freeze points. Minute totals pool regulation periods.

| Arm | Team | Min 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| E1 | A | 3 | 4 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| E1 | B | 5 | 2 | 4 | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
| ARCHERY | A | 0 | 0 | 2 | 0 | 0 | 0 | 6 | 8 | 0 | 1 |
| ARCHERY | B | 0 | 0 | 0 | 0 | 0 | 8 | 3 | 0 | 0 | 4 |

## Paired Keeper changes

| Build difference | Common games | Box save change, pp ± SE | Event save change, pp ± SE | Reachable change, pp ± SE | Clock turnovers/team Δ ± SE |
|---|---:|---:|---:|---:|---:|
| B4 − A6 | 4 | -3.65 ± 2.55 | -3.36 ± 3.12 | 0.56 ± 4.25 | -0.25 ± 0.52 |
| R3 − B4 | 4 | -1.83 ± 2.82 | 0.88 ± 2.67 | 1.65 ± 5.61 | 3.50 ± 0.68 |
| E1 − R3 | 4 | -3.65 ± 3.21 | -1.86 ± 1.55 | 1.33 ± 5.00 | 1.62 ± 0.83 |
| E1 − A6 | 4 | -9.12 ± 0.95 | -4.35 ± 3.50 | 3.54 ± 3.97 | 4.88 ± 0.83 |

## Keeper release state on matched games

| Build | Moving-speed P10 / P50 / P90 m/s | Median start depth m | Median lateral offset m | Median required reach m | Median reaction s | Reachable shots by observed outcome |
|---|---|---:|---:|---:|---:|---|
| A6 | — / — / — | 3.84 | 1.54 | 5.08 | 0.19 | {'no_commit': 21, 'no_contact_after_commit': 3, 'save': 33, 'touch_without_save': 4, 'wrong_side': 3} |
| B4 | 0.00 / 0.31 / 4.94 | 3.90 | 1.71 | 5.08 | 0.18 | {'late_commit': 2, 'no_commit': 14, 'no_contact_after_commit': 3, 'save': 28, 'touch_without_save': 5} |
| R3 | 0.00 / 0.50 / 4.86 | 3.95 | 1.42 | 5.07 | 0.19 | {'late_commit': 3, 'no_commit': 12, 'no_contact_after_commit': 2, 'save': 32, 'touch_without_save': 4} |
| E1 | 0.00 / 0.54 / 4.97 | 3.87 | 1.53 | 5.12 | 0.19 | {'no_commit': 21, 'no_contact_after_commit': 7, 'save': 34, 'touch_without_save': 4, 'wrong_side': 2} |

Depth, offset and reaction are measured on on-target shots with reconstructed release geometry. A6 saved its above-threshold count but omitted individual release speeds.

## Clock and extension witnesses

Exact state at expiry is in the individual game JSON. The motion column below averages over the carrier-present samples of each expiry. An empty hand sample never counts as stationary.

| Arm | Expiries | Ball x<50 / x>50 / centre | Brake in last 5 s | Turn-away in last 5 s | Last 5 s mean carrier speed <1 m/s | Goals / stretch starts | Motor clamp at start / during |
|---|---:|---|---|---|---|---|---|
| B4 | 12 | 7 / 5 / 0 | 0/11 | 0/11 | 8/12 | 5/5 | 0/5 / 0/0 |
| R3 | 37 | 17 / 20 / 0 | 0/28 | 0/28 | 4/37 | 13/15 | 0/15 / 0/5 |
| E1 | 22 | 13 / 9 / 0 | 2/22 | 2/22 | 5/19 | 1/63 | 3/63 / 0/63 |
| FINAL | 0 | 0 / 0 / 0 | 0/0 | 0/0 | 0/0 | 0/0 | 0/0 / 0/0 |

## FINAL versus E1, DEV

0 completed paired games. Final verification uses the frozen schedule. Changes in score distribution and favourite win shares are descriptive.

| Metric | E1 | FINAL | Change ± paired SE |
|---|---:|---:|---:|
| All measures | — | — | NOT RUN |

## FINAL versus E1, HOLDOUT

0 completed paired games. Final verification uses the frozen schedule. Changes in score distribution and favourite win shares are descriptive.

| Metric | E1 | FINAL | Change ± paired SE |
|---|---:|---:|---:|
| All measures | — | — | NOT RUN |
