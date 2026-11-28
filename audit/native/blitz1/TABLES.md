# BLITZ-1 measured tables

Historical evidence uses the pinned Git objects in `archive.py`. Rates pool counts. Paired uncertainties use independent games.

## D1 matched Keeper ladder

| Build | Games | Box saves/faced | Box % | Event saves/faced | Event % | Shots faced <10 / 10–20 / 20+ | Reachable / projected on target | Above set threshold / observed releases | Clock turnovers/team |
|---|---:|---|---:|---|---:|---|---|---|---:|
| A6 | 7 | 228/734 | 31.06 | 144/734 | 19.62 | 55 / 394 / 285 | 118/529 | 299/734 | 1.50 |
| B4 | 7 | 172/618 | 27.83 | 99/618 | 16.02 | 40 / 279 / 299 | 93/416 | 225/618 | 1.14 |
| R3 | 7 | 158/635 | 24.88 | 106/635 | 16.69 | 27 / 313 / 295 | 104/455 | 42/635 | 3.50 |
| E1 | 7 | 152/720 | 21.11 | 103/720 | 14.31 | 33 / 362 / 325 | 120/514 | 58/720 | 5.71 |

Included game IDs: r000-s1, r000-s2, r001-s1, r001-s2, r002-s1, r002-s2, r003-s1.
Box saves use ledger credits; event saves use the shot-flight witness. The envelope denominator includes on-target flights with sufficient trajectory data. Set thresholds follow each build.

## Clock and stretch

| Build | Games with event observers | Expiries by tackle count | Last snap to expiry, median s | Mean witnessed carrier speed in last 5 s, m/s | Edge intervention in last 5 s | Stretch starts | Outcomes | Median start distance / speed / defender distance |
|---|---:|---|---:|---:|---:|---:|---|---|
| B4 | 7 | {0: 6, 1: 10} | 23.87 | 1.98 | 0/16 | 5 | {'goal': 5} | 0.82 / 3.83 / 2.39 |
| R3 | 8 | {0: 14, 1: 8, 2: 33} | 9.87 | 4.40 | 0/55 | 20 | {'goal': 18, 'lost_control_or_expired': 2} | 0.89 / 4.31 / 1.70 |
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

One-game integration comparison. Percentages are percentage points. There is no between-game SE.

| Measure | E1 | ARCHERY | Change |
|---|---:|---:|---:|
| possessions | 112.50 | 116.50 | +4.00 |
| points | 92.50 | 92.00 | -0.50 |
| attempt_share | 37.33 | 36.48 | -0.85 |
| interceptions | 21.00 | 28.50 | +7.50 |
| boundary | 27.50 | 25.00 | -2.50 |
| clock | 7.00 | 6.00 | -1.00 |
| keeper_box | 24.21 | 24.18 | -0.03 |
| keeper_event | 15.79 | 20.88 | +5.09 |
| cpu_s | 284.41 | 282.53 | -1.89 |
| loss_fumble | 4.00 | 4.50 | +0.50 |
| loss_interception | 21.00 | 28.50 | +7.50 |
| loss_opponent_control | 9.00 | 10.00 | +1.00 |
| loss_out_of_bounds | 27.50 | 25.00 | -2.50 |
| loss_play_clock | 7.00 | 6.00 | -1.00 |
| loss_score_restart | 25.00 | 24.00 | -1.00 |
| loss_strip | 3.50 | 1.50 | -2.00 |
| loss_tackle | 7.50 | 9.00 | +1.50 |
| loss_turnover | 3.50 | 0.50 | -3.00 |
| loss_zone_violation | 2.50 | 5.50 | +3.00 |
| scoring_carry | 14.00 | 10.50 | -3.50 |
| scoring_own | 1.00 | 0.00 | -1.00 |
| scoring_throw_2 | 1.00 | 3.00 | +2.00 |
| scoring_throw_3 | 46.50 | 34.50 | -12.00 |
| scoring_throw_4 | 30.00 | 44.00 | +14.00 |

## Paired Keeper changes

| Build difference | Common games | Box save change, pp ± SE | Event save change, pp ± SE | Reachable change, pp ± SE | Clock turnovers/team Δ ± SE |
|---|---:|---:|---:|---:|---:|
| B4 − A6 | 7 | -3.16 ± 1.91 | -3.41 ± 2.95 | 0.17 ± 2.61 | -0.36 ± 0.43 |
| R3 − B4 | 7 | -3.21 ± 2.08 | 0.38 ± 2.03 | 0.60 ± 3.30 | 2.36 ± 0.82 |
| E1 − R3 | 7 | -3.60 ± 1.75 | -2.17 ± 0.84 | 0.66 ± 2.70 | 2.21 ± 0.60 |
| E1 − A6 | 7 | -9.97 ± 0.81 | -5.21 ± 2.16 | 1.43 ± 2.38 | 4.21 ± 0.54 |

## Matched event saves by shot distance

| Build | <10 m, saved / faced | 10–20 m | 20 m+ | Saved on projected target / on target |
|---|---|---|---|---|
| A6 | 16 / 55 | 75 / 394 | 53 / 285 | 144 / 534 |
| B4 | 16 / 40 | 33 / 279 | 50 / 299 | 99 / 422 |
| R3 | 7 / 27 | 36 / 313 | 63 / 295 | 106 / 457 |
| E1 | 7 / 33 | 42 / 362 | 54 / 325 | 103 / 519 |

The following split attributes each change in overall event saves per faced shot to distance mix and to conversion within distance bands. It uses the average of the two arms’ band weights and rates.

| Build difference | Distance mix, pp | Within-band rates, pp | Total, pp |
|---|---:|---:|---:|
| B4 − A6 | 0.02 | -3.62 | -3.60 |
| R3 − B4 | -0.61 | 1.29 | 0.67 |
| E1 − R3 | -0.06 | -2.33 | -2.39 |
| E1 − A6 | -0.14 | -5.17 | -5.31 |

## Keeper release state on matched games

| Build | Moving-speed P10 / P50 / P90 m/s | Median start depth m | Median lateral offset m | Median required reach m | Median reaction s | Reachable shots by observed outcome |
|---|---|---:|---:|---:|---:|---|
| A6 | — / — / — | 3.87 | 1.58 | 5.08 | 0.19 | {'late_commit': 2, 'no_commit': 38, 'no_contact_after_commit': 3, 'save': 64, 'touch_without_save': 8, 'wrong_side': 3} |
| B4 | 0.00 / 0.38 / 4.87 | 3.92 | 1.62 | 5.07 | 0.18 | {'late_commit': 3, 'no_commit': 25, 'no_contact_after_commit': 7, 'save': 51, 'touch_without_save': 7} |
| R3 | 0.00 / 0.55 / 4.76 | 3.89 | 1.45 | 5.14 | 0.19 | {'late_commit': 7, 'no_commit': 28, 'no_contact_after_commit': 4, 'save': 58, 'touch_without_save': 7} |
| E1 | 0.00 / 0.55 / 5.15 | 3.87 | 1.54 | 5.15 | 0.18 | {'late_commit': 3, 'no_commit': 36, 'no_contact_after_commit': 9, 'save': 60, 'touch_without_save': 10, 'wrong_side': 2} |

Depth, offset and reaction are measured on on-target shots with reconstructed release geometry. A6 saved its above-threshold count but omitted individual release speeds.

## Clock and extension witnesses

Exact state at expiry is in the individual game JSON. The motion column below averages over the carrier-present samples of each expiry. An empty hand sample never counts as stationary.

| Arm | Expiries | Ball x<50 / x>50 / centre | Brake in last 5 s | Turn-away in last 5 s | Last 5 s mean carrier speed <1 m/s | Goals / stretch starts | Motor clamp at start / during |
|---|---:|---|---|---|---|---|---|
| B4 | 16 | 8 / 8 / 0 | 0/15 | 0/15 | 10/16 | 5/5 | 0/5 / 0/0 |
| R3 | 55 | 25 / 30 / 0 | 0/46 | 0/46 | 12/55 | 18/20 | 0/20 / 0/10 |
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
