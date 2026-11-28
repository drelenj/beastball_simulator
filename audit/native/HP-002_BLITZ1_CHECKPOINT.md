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

## Replay gates

| Gate | Status | Result |
|---|---|---|
| compatibility | NOT RUN | — |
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
| suite | NOT RUN | — |

## Completed runs

| Arm | Games | IDs | CPU seconds, total |
|---|---:|---|---:|
| ARCHERY | 1 | ga-s01 | 282.5 |
| B4 | 5 | r000-s1, r000-s2, r001-s1, r001-s2, r002-s1 | 1395.9 |
| E1 | 2 | dev-wide-1, ga-s01 | 573.6 |
| G2 | 1 | dev-wide-1 | 285.9 |
| R3 | 4 | r000-s1, r000-s2, r001-s1, r001-s2 | 1175.4 |

Each completed game includes named player and team ledgers as JSON and CSV. The pinned historical inputs, fixed team draw, raw events, paired estimators and reproduction commands are under `audit/native/blitz1/`. Run `offline.sh` with the ratings 0.4 workbook to check the frozen outputs.

Evidence commit `3010bf6`.
FINAL config digest for Garvian–Ala `c6e44d3398409d3522d6aa90841bd5d7c93e41b76a74567010723c796cf43188`.
FINAL uses E1 with these additional switches: `blitz_freeze_budget`, `blitz_release_budget`, `blitz_impact_cost`, `blitz_team_immunity`, `blitz_draw_limit`, `blitz_arrow_lead`, `blitz_shadow_price`, `blitz_archery_agents`, `blitz_period_refund`.
Full rb333 switch order: frame_freshness, arrival_lane, movement_clock, mouth_boundary, braking, keeper_interrupt, keeper_deadline, keeper_menu, keeper_settle, cadence, field_interrupt, abort_wrap, pass_signal, pass_speed, carry_value, stretch_range, planning_speed, projected_beliefs, sideline_held_ball, carrier_boundary, takedown_gate, boundary_cross_y, endline_held_ball, active_reflex_observers, universal_set_speed, universal_unset, edge_control, blitz_freeze_budget, blitz_release_budget, blitz_impact_cost, blitz_team_immunity, blitz_draw_limit, blitz_arrow_lead, blitz_shadow_price, blitz_archery_agents, blitz_period_refund, edge_brake, edge_turn, edge_aim.
