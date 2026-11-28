# OWNER BRIEFING

1. The fixed development and holdout draws are recorded. The Archer rebuild and five independently selectable candidates are implemented.
2. The Archer can value a carrier and an off-ball opponent in separate menus, draw within a five-arrow possession allowance and pay for freezes from its period budget.
3. The stretch and play-clock replays expose two distinct mechanics. The fixed DEV and HOLDOUT schedules are required to judge a match-level improvement.
4. This is an interim measurement checkpoint. The simulator has two available processing lanes.
5. Keep the existing baseline while the paired comparisons run. Review the decision log and the raw game records before changing a default.

# BLITZ-1 checkpoint

Branch `codex/blitz-1`. Base `939606cc4ad44326e3be5a5cf0e5c6d48ed5143c`. Engine `fe7ea0e3d79ed4f53e5426522ce106a0fe6790f6`. CPython 3.13.5.

| Phase or candidate | Status | Match evidence and disposition |
|---|---|---|
| Phase 0 D1–D3 | TESTED in part | See the matched ladder and the two forced replays. Some historical observation fields were absent. |
| Phase 0 D4 | IMPLEMENTED, TESTED in part | All 24 roster transformations verified. Match cells with no completed run are marked NOT RUN. |
| Phase 1 Archery | IMPLEMENTED, TESTED | Menu labs, 22 targeted cases including the candidate scenarios, and one complete Archer integration match. The raw budget ledger is independently checked. |
| C1 turn side | IMPLEMENTED, TESTED in scenario | Paired adoption NOT RUN. |
| C2 boundary paths | IMPLEMENTED, TESTED in scenario | Paired adoption NOT RUN. |
| C3 stale course | IMPLEMENTED, TESTED in scenario | Paired adoption NOT RUN. |
| C4 stretch | IMPLEMENTED, TESTED in replay | DEV selection requires twelve complete pairs. |
| C5 loose-ball clamp | IMPLEMENTED, TESTED in replay | At the fixed 305.975 s fork the ball was recovered 526 ms later. Paired adoption NOT RUN. |
| C6 parity | NOT RUN | The partial parity intervention matrix cannot identify the dominant amplifier. |
| Phase 3 | NOT RUN | The completed raw records determine the available DEV and HOLDOUT contrasts. |

## Diagnoses and owner questions

- Both the ledger and event measures show a lower Keeper save rate in the E1 archive. The matched-build table isolates differences by rung. The shot count and the admissible reach envelope have different denominators.
- The E1 count-zero expiry at 310.947 live seconds occurred with a stationary ground ball. A requested x = 1 m recovery was admitted at x = 2 m. A separate group of expiries followed second groundings. The experiment keeps the three tackles and the 30-second clock. At 306.501 s the Keeper secured it in the C5 fork, 526 ms after the switch. The earlier count-two expiry still occurred.
- In the 40-second stretch replay, the held ball originally crossed outside the legal goal chord and then moved sideways behind the plane. The extension option kept reappearing there. The baseline produced 19 starts and zero goals in this window, and C4 produced one start and one goal.
- The roster catch-security curve at 55 m/s ranges from 3.61% in the lowest authored Catching band to nearly 100% in the highest. The strong-side technical intervention reduced one wide-pair margin by 16; this is insufficient to assign that difference to Catching.

- The owner may review whether a possession expiring after two genuine groundings should continue to turn over under the existing 30-second rule. BLITZ-1 changes neither rule.

## Archer labs

| Decision owner | Rating | Symmetric carrier share of strikes | Symmetric strike share | Best-pick rate, separate unequal-value menu |
|---|---:|---:|---:|---:|
| archery | 0.55 | 49.33% | 51.97% | 64.61% |
| archery | 0.70 | 49.33% | 51.97% | 71.42% |
| archery | 0.90 | 49.33% | 51.97% | 97.89% |
| disruption | 0.55 | 49.33% | 51.97% | 69.72% |
| disruption | 0.70 | 49.33% | 51.97% | 72.89% |
| disruption | 0.90 | 49.33% | 51.97% | 84.56% |
| suppression | 0.55 | 49.33% | 51.97% | 67.33% |
| suppression | 0.70 | 49.33% | 51.97% | 74.42% |
| suppression | 0.90 | 49.33% | 51.97% | 98.17% |

400 synthetic regulation periods, 25 opportunities each. The first two minutes used 0.00% of available points. By period end the lab used 99.70%.

# E1 archival diagnostics

Conditional catch security at normalized miss 0.4, a 0.4 kg ball and the stated relative approach speed. Each of the 712 workbook rows has equal weight. These probabilities apply after a reachable hands encounter.

| Catching | Players | 40 m/s | 55 m/s | 70 m/s |
|---|---:|---:|---:|---:|
| <.60 | 92 | 78.51% | 3.61% | 0.08% |
| .60–.69 | 278 | 99.10% | 60.22% | 8.31% |
| .70–.79 | 252 | 99.99% | 99.20% | 79.39% |
| .80+ | 90 | 100.00% | 100.00% | 99.90% |

Team-game strength split at median minutes-weighted field-plus-Keeper OVR 80.161.

| Team-game group | Linked open-play passes | Mean release m/s |
|---|---:|---:|
| lower | 8576 | 51.79 |
| upper | 8698 | 53.26 |

22760 release records have no corresponding arrival witness (including restarts); no side was assigned to these.

895 possessions ended with possession_expiry. Groundings witnessed inside those ledger intervals: {0: 170, 1: 402, 2: 302, 3: 21}. Fouls can change the count, so this is a separate measure from the referee's count at expiry.

1451 stretch starts and 95 stretch goals occurred. Each historical game has event totals; it omits the positions, velocities and clamp decisions at most of those starts.

Two-second body-out histories preserve 108 unique held-ball stretch decisions. Those rows are in archived_stretch_exit_decisions.csv. They describe the selection preceding a body-out; they do not establish a distinct admitted stretch start or its direct outcome.

The archived event clocks locate the last grounding and next acquisition for 725 expiry intervals. Their median separation was 8.80 live seconds. The snap was not timestamped in those records.

| Archive | Games | Box saves / faced | Event saves / faced |
|---|---:|---|---|
| A6 | 78 | 2521/7560 (33.35%) | 1575/7560 (20.83%) |
| E1 | 77 | 1617/7221 (22.39%) | 1151/7221 (15.94%) |

# BLITZ-1 measured tables

Historical evidence uses the pinned Git objects in `archive.py`. Rates pool counts. Paired uncertainties use independent games.

## D1 matched Keeper ladder

| Build | Games | Box saves/faced | Box % | Event saves/faced | Event % | Shots faced <10 / 10–20 / 20+ | Reachable / projected on target | Above set threshold / observed releases | Clock turnovers/team |
|---|---:|---|---:|---|---:|---|---|---|---:|
| A6 | 6 | 196/628 | 31.21 | 125/628 | 19.90 | 47 / 335 / 246 | 101/452 | 262/628 | 1.42 |
| B4 | 6 | 146/533 | 27.39 | 85/533 | 15.95 | 33 / 241 / 259 | 78/361 | 193/533 | 1.33 |
| R3 | 6 | 139/548 | 25.36 | 93/548 | 16.97 | 22 / 265 / 261 | 91/391 | 34/548 | 3.50 |
| E1 | 6 | 135/617 | 21.88 | 90/617 | 14.59 | 29 / 307 / 281 | 105/435 | 48/617 | 5.75 |

Included game IDs: r000-s1, r000-s2, r001-s1, r001-s2, r002-s1, r002-s2.
Box saves use ledger credits; event saves use the shot-flight witness. The envelope denominator includes on-target flights with sufficient trajectory data. Set thresholds follow each build.

## Clock and stretch

| Build | Games with event observers | Expiries by tackle count | Last snap to expiry, median s | Mean witnessed carrier speed in last 5 s, m/s | Edge intervention in last 5 s | Stretch starts | Outcomes | Median start distance / speed / defender distance |
|---|---:|---|---:|---:|---:|---:|---|---|
| B4 | 6 | {0: 6, 1: 10} | 23.87 | 1.98 | 0/16 | 5 | {'goal': 5} | 0.82 / 3.83 / 2.39 |
| R3 | 7 | {0: 11, 1: 7, 2: 31} | 9.87 | 4.58 | 0/49 | 17 | {'goal': 15, 'lost_control_or_expired': 2} | 0.88 / 4.25 / 1.98 |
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
| B4 − A6 | 6 | -3.76 ± 2.14 | -3.74 ± 3.46 | -0.66 ± 2.93 | -0.08 ± 0.40 |
| R3 − B4 | 6 | -2.29 ± 2.20 | 0.69 ± 2.37 | 1.86 ± 3.61 | 2.17 ± 0.95 |
| E1 − R3 | 6 | -3.31 ± 2.04 | -2.15 ± 1.00 | 1.00 ± 3.17 | 2.25 ± 0.70 |
| E1 − A6 | 6 | -9.35 ± 0.63 | -5.19 ± 2.55 | 2.19 ± 2.68 | 4.33 ± 0.63 |

## Matched event saves by shot distance

| Build | <10 m, saved / faced | 10–20 m | 20 m+ | Saved on projected target / on target |
|---|---|---|---|---|
| A6 | 13 / 47 | 63 / 335 | 49 / 246 | 125 / 456 |
| B4 | 14 / 33 | 30 / 241 | 41 / 259 | 85 / 366 |
| R3 | 5 / 22 | 31 / 265 | 57 / 261 | 93 / 392 |
| E1 | 6 / 29 | 35 / 307 | 49 / 281 | 90 / 439 |

The following split attributes each change in overall event saves per faced shot to distance mix and to conversion within distance bands. It uses the average of the two arms’ band weights and rates.

| Build difference | Distance mix, pp | Within-band rates, pp | Total, pp |
|---|---:|---:|---:|
| B4 − A6 | -0.04 | -3.92 | -3.96 |
| R3 − B4 | -0.51 | 1.53 | 1.02 |
| E1 − R3 | -0.10 | -2.29 | -2.38 |
| E1 − A6 | -0.02 | -5.29 | -5.32 |

## Keeper release state on matched games

| Build | Moving-speed P10 / P50 / P90 m/s | Median start depth m | Median lateral offset m | Median required reach m | Median reaction s | Reachable shots by observed outcome |
|---|---|---:|---:|---:|---:|---|
| A6 | — / — / — | 3.85 | 1.54 | 5.08 | 0.19 | {'late_commit': 2, 'no_commit': 28, 'no_contact_after_commit': 3, 'save': 59, 'touch_without_save': 6, 'wrong_side': 3} |
| B4 | 0.00 / 0.36 / 4.88 | 3.90 | 1.59 | 5.03 | 0.18 | {'late_commit': 3, 'no_commit': 19, 'no_contact_after_commit': 7, 'save': 43, 'touch_without_save': 6} |
| R3 | 0.00 / 0.53 / 4.77 | 3.90 | 1.42 | 5.10 | 0.18 | {'late_commit': 7, 'no_commit': 22, 'no_contact_after_commit': 4, 'save': 52, 'touch_without_save': 6} |
| E1 | 0.00 / 0.57 / 5.19 | 3.88 | 1.51 | 5.10 | 0.18 | {'late_commit': 2, 'no_commit': 30, 'no_contact_after_commit': 9, 'save': 54, 'touch_without_save': 8, 'wrong_side': 2} |

Depth, offset and reaction are measured on on-target shots with reconstructed release geometry. A6 saved its above-threshold count but omitted individual release speeds.

## Clock and extension witnesses

Exact state at expiry is in the individual game JSON. The motion column below averages over the carrier-present samples of each expiry. An empty hand sample never counts as stationary.

| Arm | Expiries | Ball x<50 / x>50 / centre | Brake in last 5 s | Turn-away in last 5 s | Last 5 s mean carrier speed <1 m/s | Goals / stretch starts | Motor clamp at start / during |
|---|---:|---|---|---|---|---|---|
| B4 | 16 | 8 / 8 / 0 | 0/15 | 0/15 | 10/16 | 5/5 | 0/5 / 0/0 |
| R3 | 49 | 21 / 28 / 0 | 0/40 | 0/40 | 10/49 | 15/17 | 0/17 / 0/7 |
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

## Replay gates

| Gate | Status | Result |
|---|---|---|
| compatibility | PASS | 57–76, trace `44399b0853ac8a4a87ac7e7c336bd4932219b7969630838c616d6cc458fbc072`, state `046ea55bb1756364ecfdf0f91576ed16cb4052259b7284883e519c61c5f6865d`, config `3d66214c927b42abf493bfe93c9d7ef85675364f54b5e6a9f245daadc4799550` |
| core | NOT RUN | — |
| R1 | NOT RUN | — |
| PLANNED | NOT RUN | — |
| RB332 | NOT RUN | — |
| A6 | NOT RUN | — |
| B4 | NOT RUN | — |
| T3 | NOT RUN | — |
| R3 | NOT RUN | — |
| E1 | PASS | 89–96, trace `8145286b995dde65d454364b307051c94f65fba461a984e6818681837932e0c5`, state `175ef33be73eb45fa3d77129b95f957946b837ba5e19ba1f5ef8f7e7284fc05c`, config `f207194a947cecf2f0fe66c72d837f54bf490742faa46f73de85b1fb90c3b3a9` |
| determinism | NOT RUN | — |
| FINAL_ga | TESTED | 57–127, trace `4a0225789eeb6d37b71f898ce52eb37e820b0bb396ea94bf41695c2f8746507e`, state `d15c334b99b16d03b611e73c054cb932fb6be173096113fe212890081a49cd14`, config `c6e44d3398409d3522d6aa90841bd5d7c93e41b76a74567010723c796cf43188` |
| legacy | PASS | 6 rows identical |
| suite | PASS | 879 passed, 23 subtests passed in 654.59s (0:10:54) |

# Remaining work at the owner’s stop

All game IDs below use seed 1 unless their ID includes another seed. Team names, orientation, strength and split are frozen in schedule.json. Reuse completed controls.

- D1 B4 — r003-s1, r003-s2.
- D1 R3 — r003-s2.
- D2 and D3 — archived E1 games omit five-second motion or start geometry for most episodes. Complete event-level historical attribution requires instrumented replays of the affected games. Existing exact witnesses and archive coverage are recorded separately.

## D4 parity

| Stronger-team arm | Wide DEV games still needed |
|---|---|
| E1 | dev-wide-2, dev-wide-3, dev-wide-4 |
| G1 | dev-wide-1, dev-wide-2, dev-wide-3, dev-wide-4 |
| G2 | dev-wide-2, dev-wide-3, dev-wide-4 |
| G3 | dev-wide-1, dev-wide-2, dev-wide-3, dev-wide-4 |
| G4 | dev-wide-1, dev-wide-2, dev-wide-3, dev-wide-4 |
| G5 | dev-wide-1, dev-wide-2, dev-wide-3, dev-wide-4 |
| GA | dev-wide-1, dev-wide-2, dev-wide-3, dev-wide-4 |

## Candidate decisions

Complete the current candidate against the then-current best; recompute the decision before starting the next. C6 remains conditional on identifying the amplifier in D4.

- C4 against E1. Complete pairs 0/12. Missing candidate games: dev-tight-1, dev-tight-2, dev-tight-3, dev-tight-4, dev-medium-1, dev-medium-2, dev-medium-3, dev-medium-4, dev-wide-1, dev-wide-2, dev-wide-3, dev-wide-4.

- C1 against E1. Complete pairs 0/12. Missing candidate games: dev-tight-1, dev-tight-2, dev-tight-3, dev-tight-4, dev-medium-1, dev-medium-2, dev-medium-3, dev-medium-4, dev-wide-1, dev-wide-2, dev-wide-3, dev-wide-4.

- C2 against E1. Complete pairs 0/12. Missing candidate games: dev-tight-1, dev-tight-2, dev-tight-3, dev-tight-4, dev-medium-1, dev-medium-2, dev-medium-3, dev-medium-4, dev-wide-1, dev-wide-2, dev-wide-3, dev-wide-4.

- C3 against E1. Complete pairs 0/12. Missing candidate games: dev-tight-1, dev-tight-2, dev-tight-3, dev-tight-4, dev-medium-1, dev-medium-2, dev-medium-3, dev-medium-4, dev-wide-1, dev-wide-2, dev-wide-3, dev-wide-4.

- C5 against E1. Complete pairs 0/12. Missing candidate games: dev-tight-1, dev-tight-2, dev-tight-3, dev-tight-4, dev-medium-1, dev-medium-2, dev-medium-3, dev-medium-4, dev-wide-1, dev-wide-2, dev-wide-3, dev-wide-4.

Missing E1 control games: dev-tight-1, dev-tight-2, dev-tight-3, dev-tight-4, dev-medium-1, dev-medium-2, dev-medium-3, dev-medium-4, dev-wide-2, dev-wide-3, dev-wide-4.

## Verification

Recompute FINAL after any subsequent KEEP. Run the locked 12 DEV and six HOLDOUT games once on FINAL with paired E1 controls, repeat the first DEV seed in a fresh process, and record the Garvian–Ala identity for any new FINAL config.

Historical full-match identity gates still to rerun on this branch: core, R1, PLANNED, RB332, A6, B4, T3, R3.

The prior checks and full branch-specific results are listed in gates/summary.json. No trial is queued beyond this checkpoint.

## Completed runs

| Arm | Games | IDs | CPU seconds, total |
|---|---:|---|---:|
| ARCHERY | 1 | ga-s01 | 282.5 |
| B4 | 6 | r000-s1, r000-s2, r001-s1, r001-s2, r002-s1, r002-s2 | 1685.9 |
| E1 | 2 | dev-wide-1, ga-s01 | 573.6 |
| G2 | 1 | dev-wide-1 | 285.9 |
| R3 | 7 | r000-s1, r000-s2, r001-s1, r001-s2, r002-s1, r002-s2, r003-s1 | 2091.2 |

Each completed game includes named player and team ledgers as JSON and CSV. The pinned historical inputs, fixed team draw, raw events, paired estimators and reproduction commands are under `audit/native/blitz1/`. Run `offline.sh` with the ratings 0.4 workbook to check the frozen outputs.

Evidence commit `3010bf6`.
FINAL config digest for Garvian–Ala `c6e44d3398409d3522d6aa90841bd5d7c93e41b76a74567010723c796cf43188`.
FINAL uses E1 with these additional switches: `blitz_freeze_budget`, `blitz_release_budget`, `blitz_impact_cost`, `blitz_team_immunity`, `blitz_draw_limit`, `blitz_arrow_lead`, `blitz_shadow_price`, `blitz_archery_agents`, `blitz_period_refund`.
Full rb333 switch order: frame_freshness, arrival_lane, movement_clock, mouth_boundary, braking, keeper_interrupt, keeper_deadline, keeper_menu, keeper_settle, cadence, field_interrupt, abort_wrap, pass_signal, pass_speed, carry_value, stretch_range, planning_speed, projected_beliefs, sideline_held_ball, carrier_boundary, takedown_gate, boundary_cross_y, endline_held_ball, active_reflex_observers, universal_set_speed, universal_unset, edge_control, blitz_freeze_budget, blitz_release_budget, blitz_impact_cost, blitz_team_immunity, blitz_draw_limit, blitz_arrow_lead, blitz_shadow_price, blitz_archery_agents, blitz_period_refund, edge_brake, edge_turn, edge_aim.
