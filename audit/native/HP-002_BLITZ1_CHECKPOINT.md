# OWNER BRIEFING

1. The branch contains 20 complete match records with named boxes. The Archer rebuild and five opt-in candidates are implemented. 0 of the 12 E1/C4 DEV pairs finished.
2. The new Archer hierarchy and budget ran through regulation. A fixed-state recovery replay resolved a real clock stall in 526 ms. The stretch replay identified repeated extensions after the ball had already crossed wide.
3. The current selection is Archer changes only. The protected DEV and HOLDOUT results, including empty cells, appear below. No league-wide improvement is established.
4. Work stopped at the owner’s revised ten-minute deadline. REMAINING.md lists the outstanding trials and historical full-game gates.
5. Keep the defaults off. Use the recorded decision rule and fixed remaining games before adopting a match-level change.

# BLITZ-1 checkpoint

Branch `codex/blitz-1`. Base `939606cc4ad44326e3be5a5cf0e5c6d48ed5143c`. Engine `fe7ea0e3d79ed4f53e5426522ce106a0fe6790f6`. CPython 3.13.5.

| Phase or candidate | Status | Match evidence and disposition |
|---|---|---|
| Phase 0 D1–D3 | TESTED in part | B4/R3 diagnostic games completed: 8/8. The archival A6 and E1 analyses use 78 and 77 games respectively. |
| Phase 0 D4 | IMPLEMENTED, TESTED in part | All 24 roster transformations verified. Match cells with no completed run are marked NOT RUN. |
| Phase 1 Archery | IMPLEMENTED, TESTED | Menu labs, 22 targeted cases including the candidate scenarios, and one complete Archer integration match. The raw budget ledger is independently checked. |
| C1 turn side | IMPLEMENTED, TESTED in scenario | 0/12 full pairs against E1. Decision NOT RUN. Isolated mechanics are tested separately. |
| C2 boundary paths | IMPLEMENTED, TESTED in scenario | 0/12 full pairs against E1. Decision NOT RUN. Isolated mechanics are tested separately. |
| C3 stale course | IMPLEMENTED, TESTED in scenario | 0/12 full pairs against E1. Decision NOT RUN. Isolated mechanics are tested separately. |
| C4 stretch | IMPLEMENTED, TESTED in replay | 0/12 full pairs against E1. Decision NOT RUN. Isolated mechanics are tested separately. |
| C5 loose-ball clamp | IMPLEMENTED, TESTED in replay | 0/12 full pairs against E1. Decision NOT RUN. Isolated mechanics are tested separately. |
| C6 parity | NOT RUN | The partial parity intervention matrix cannot identify the dominant amplifier. |
| Phase 3 | NOT RUN on fixed sets | 0 explicitly labeled FINAL records. First-DEV determinism NOT RUN. See the separate Garvian–Ala gate. |

## Diagnoses and owner questions

- Across the same 8 games, box saves per release were A6 31.29% → B4 27.26% → R3 25.47% → E1 21.11%. Event saves per release were 19.39% → 16.07% → 17.02% → 14.07%. The paired contrasts and shot-distance decomposition below distinguish changes by build from the overall archive difference.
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
| A6 | 8 | 255/815 | 31.29 | 158/815 | 19.39 | 61 / 439 / 315 | 128/585 | 340/815 | 1.44 |
| B4 | 8 | 190/697 | 27.26 | 112/697 | 16.07 | 47 / 314 / 336 | 103/475 | 259/697 | 1.25 |
| R3 | 8 | 190/746 | 25.47 | 127/746 | 17.02 | 32 / 366 / 348 | 122/535 | 57/746 | 3.44 |
| E1 | 8 | 171/810 | 21.11 | 114/810 | 14.07 | 39 / 405 / 366 | 130/579 | 66/810 | 5.69 |

Included game IDs: r000-s1, r000-s2, r001-s1, r001-s2, r002-s1, r002-s2, r003-s1, r003-s2.
Box saves use ledger credits; event saves use the shot-flight witness. The envelope denominator includes on-target flights with sufficient trajectory data. Set thresholds follow each build.

## Clock and stretch

| Build | Games with event observers | Expiries by tackle count | Last snap to expiry, median s | Mean witnessed carrier speed in last 5 s, m/s | Edge intervention in last 5 s | Stretch starts | Outcomes | Median start distance / speed / defender distance |
|---|---:|---|---:|---:|---:|---:|---|---|
| B4 | 8 | {0: 7, 1: 13} | 23.27 | 1.85 | 0/20 | 5 | {'goal': 5} | 0.82 / 3.83 / 2.39 |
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
| B4 − A6 | 8 | -4.09 ± 1.89 | -3.09 ± 2.57 | 0.04 ± 2.27 | -0.19 ± 0.41 |
| R3 − B4 | 8 | -2.05 ± 2.14 | 0.64 ± 1.78 | 1.22 ± 2.93 | 2.19 ± 0.73 |
| E1 − R3 | 8 | -4.11 ± 1.60 | -2.74 ± 0.92 | -0.31 ± 2.53 | 2.25 ± 0.52 |
| E1 − A6 | 8 | -10.25 ± 0.76 | -5.19 ± 1.87 | 0.94 ± 2.12 | 4.25 ± 0.47 |

## Matched event saves by shot distance

| Build | <10 m, saved / faced | 10–20 m | 20 m+ | Saved on projected target / on target |
|---|---|---|---|---|
| A6 | 20 / 61 | 80 / 439 | 58 / 315 | 158 / 591 |
| B4 | 17 / 47 | 40 / 314 | 55 / 336 | 112 / 481 |
| R3 | 7 / 32 | 46 / 366 | 74 / 348 | 127 / 538 |
| E1 | 8 / 39 | 45 / 405 | 61 / 366 | 114 / 585 |

The following split attributes each change in overall event saves per faced shot to distance mix and to conversion within distance bands. It uses the average of the two arms’ band weights and rates.

| Build difference | Distance mix, pp | Within-band rates, pp | Total, pp |
|---|---:|---:|---:|
| B4 − A6 | 0.04 | -3.36 | -3.32 |
| R3 − B4 | -0.50 | 1.45 | 0.96 |
| E1 − R3 | -0.06 | -2.89 | -2.95 |
| E1 − A6 | -0.13 | -5.18 | -5.31 |

## Keeper release state on matched games

| Build | Moving-speed P10 / P50 / P90 m/s | Median start depth m | Median lateral offset m | Median required reach m | Median reaction s | Reachable shots by observed outcome |
|---|---|---:|---:|---:|---:|---|
| A6 | — / — / — | 3.85 | 1.57 | 5.07 | 0.19 | {'late_commit': 2, 'no_commit': 40, 'no_contact_after_commit': 3, 'save': 70, 'touch_without_save': 9, 'wrong_side': 4} |
| B4 | 0.00 / 0.38 / 4.85 | 3.92 | 1.66 | 5.10 | 0.19 | {'late_commit': 3, 'no_commit': 28, 'no_contact_after_commit': 7, 'save': 58, 'touch_without_save': 7} |
| R3 | 0.00 / 0.64 / 4.80 | 3.88 | 1.45 | 5.12 | 0.19 | {'late_commit': 7, 'no_commit': 33, 'no_contact_after_commit': 5, 'save': 70, 'touch_without_save': 7} |
| E1 | 0.00 / 0.56 / 5.10 | 3.87 | 1.53 | 5.13 | 0.19 | {'late_commit': 4, 'no_commit': 37, 'no_contact_after_commit': 11, 'save': 65, 'touch_without_save': 10, 'wrong_side': 3} |

Depth, offset and reaction are measured on on-target shots with reconstructed release geometry. A6 saved its above-threshold count but omitted individual release speeds.

## Clock and extension witnesses

Exact state at expiry is in the individual game JSON. The motion column below averages over the carrier-present samples of each expiry. An empty hand sample never counts as stationary.

| Arm | Expiries | Ball x<50 / x>50 / centre | Brake in last 5 s | Turn-away in last 5 s | Last 5 s mean carrier speed <1 m/s | Goals / stretch starts | Motor clamp at start / during |
|---|---:|---|---|---|---|---|---|
| B4 | 20 | 12 / 8 / 0 | 0/19 | 0/19 | 12/20 | 5/5 | 0/5 / 0/0 |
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

## Replay gates

| Gate | Status | Result |
|---|---|---|
| compatibility | PASS | 57–76, trace `44399b0853ac8a4a87ac7e7c336bd4932219b7969630838c616d6cc458fbc072`, state `046ea55bb1756364ecfdf0f91576ed16cb4052259b7284883e519c61c5f6865d`, config `3d66214c927b42abf493bfe93c9d7ef85675364f54b5e6a9f245daadc4799550` |
| core | PASS | 61–80, trace `c1a578db3f2754d3f69b47ba81a1f9d5b9336e1d87f496de2fa8dc3daee7a256`, state `c517e00f864f1438705cdd1d9768d61523ee1aaac69746f57a2e9f1f4adf2745`, config `e3eb027d0506db1297def02bb74924cb9c3878fa17226ffb6a47e56722976835` |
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

The E1 identity was replayed in this build before the C4 and C5 opt-in changes. The Archer-only Garvian–Ala game ran before C5. Both later candidates are off in that config. The full suite, its compatibility game and the six bounded legacy guards ran on the final engine source. A fresh post-C5 E1 full-game replay remains outstanding.

# Remaining work at the owner’s stop

All game IDs below use seed 1 unless their ID includes another seed. Team names, orientation, strength and split are frozen in schedule.json. Reuse completed controls.

- D1 B4 — complete on all eight games.
- D1 R3 — complete on all eight games.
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

Repeat the E1 and Archer-only Garvian–Ala checks on the final engine source. Their earlier BLITZ-1 runs are preserved with their actual hashes.

Historical full-match identity gates still to rerun on this branch: R1, PLANNED, RB332, A6, B4, T3, R3.

The prior checks and full branch-specific results are listed in gates/summary.json. No trial is queued beyond this checkpoint.

## Completed runs

| Arm | Games | IDs | CPU seconds, total |
|---|---:|---|---:|
| ARCHERY | 1 | ga-s01 | 282.5 |
| B4 | 8 | r000-s1, r000-s2, r001-s1, r001-s2, r002-s1, r002-s2, r003-s1, r003-s2 | 2247.3 |
| E1 | 2 | dev-wide-1, ga-s01 | 573.6 |
| G2 | 1 | dev-wide-1 | 285.9 |
| R3 | 8 | r000-s1, r000-s2, r001-s1, r001-s2, r002-s1, r002-s2, r003-s1, r003-s2 | 2393.3 |

Each completed game includes named player and team ledgers as JSON and CSV. The pinned historical inputs, fixed team draw, raw events, paired estimators and reproduction commands are under `audit/native/blitz1/`. Run `offline.sh` with the ratings 0.4 workbook to check the frozen outputs.

Evidence commit `21e5e3be99897d93e61382a3b68b54dfabcf268b`.
FINAL config digest for Garvian–Ala `c6e44d3398409d3522d6aa90841bd5d7c93e41b76a74567010723c796cf43188`.
FINAL uses E1 with these additional switches: `blitz_freeze_budget`, `blitz_release_budget`, `blitz_impact_cost`, `blitz_team_immunity`, `blitz_draw_limit`, `blitz_arrow_lead`, `blitz_shadow_price`, `blitz_archery_agents`, `blitz_period_refund`.
Full rb333 switch order: frame_freshness, arrival_lane, movement_clock, mouth_boundary, braking, keeper_interrupt, keeper_deadline, keeper_menu, keeper_settle, cadence, field_interrupt, abort_wrap, pass_signal, pass_speed, carry_value, stretch_range, planning_speed, projected_beliefs, sideline_held_ball, carrier_boundary, takedown_gate, boundary_cross_y, endline_held_ball, active_reflex_observers, universal_set_speed, universal_unset, edge_control, blitz_freeze_budget, blitz_release_budget, blitz_impact_cost, blitz_team_immunity, blitz_draw_limit, blitz_arrow_lead, blitz_shadow_price, blitz_archery_agents, blitz_period_refund, edge_brake, edge_turn, edge_aim.
