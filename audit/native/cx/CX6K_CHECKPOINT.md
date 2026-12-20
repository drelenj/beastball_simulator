# OWNER BRIEFING

1. **Accomplished.** IMPLEMENTED opening decision and command records, field jobs during flight, hip-limited gaze, movement choices, pre-snap drawing, changes to catching and avoidance, matched grip checks and a fresh fit on `codex/cx-6k` from `1275a61e`.
2. **What the engine can do now.** TESTED on 420 plays. In the first 1.5 seconds, 4,619 of 4,620 defender appearances covered over a metre, up from 1,389. Twelve [replays](decisions/cx6k/replays) show where each athlete looked and what each considered.
3. **Unproven.** The old defence did not estimate an individual carrier release time. The logs distinguish measured values from comparison clocks. No claim of viewer playback or population convergence.
4. **Blocking.** The median body caught 60.37% of reachable passes. Opponent flagrant and teammate head incidents rose to 1.002 and 2.619 per play. Three of seven expanded forecasts missed. No severity cutoff was applied.
5. **Recommended action.** Review movement and collisions together, then the catch losses and pass forecasts. Keep the owner thresholds unchanged for that review.

## Evidence and gates

[Methods and reproduction](decisions/cx6k/METHOD.md) · [D10 outcomes](decisions/cx6k/summary.csv) · [Play ledger](decisions/cx6k/plays.csv) · [Signature changes](decisions/cx6k/signature_changes.csv)

| Gate | Result | Measurement |
|---|---|---|
| Median passer and receiver ≥90% | MISS | 614/1,017 reachable, 1,800 throws |
| Opponent flagrant ≤0.01/play | MISS | 421/420 |
| Teammate head ≤0.02/play | MISS | 1,100/420 |
| D3 expanded, within two standard errors | MISS | 4/7. Catch, drop and boundary missed |
| D2 evidence boundary | PASS | 590,680 paired comparisons including setup in ten batches. 156,410 in the separate proof run |
| M1–M7 | PASS | [Motor checks](decisions/cx6k/motor.csv), [precision](decisions/cx6k/precision.csv), [M1](decisions/cx6k/M1.csv) |
| D10 termination | PASS | All 420 ended. 58 reached the Drive Clock |
| Replay data | PASS | [4,065 decisions](decisions/cx6k/replay_check.csv) in 705 frames matched their compact records |
| Python | PASS | 1,830 tests and 23 subtests. No simulator or Python reference changes |
| Standards | PASS | 301 sourced parameters. 20 adjudicator cases remain pending |
| Linux C++ | PASS | Seven non-decision CTests and the standalone decision proof with report.py --gate |
| Linux and Windows determinism, sanitizers | [Live run status](https://github.com/drelenj/beastball_simulator/actions/workflows/cx.yml?query=branch%3Acodex%2Fcx-6k) | Compare decision signatures on both platforms. Linux ASan, LSan and UBSan cover the workflow fixtures |

## Why the defence stood still

The controlled straight snap leaves a delayed flight observation after A:01 has secured the ball. During a perceived free ball the old policy replaced field jobs with the contest menu. Staying out of the contest could stop an athlete who still had a mark, zone or route. With no delivered ball, a separate fallback put the ball at the observer's own feet. Finally, a zero-effort action could command a turn to heading zero. The two teams start facing opposite ways. The same command could leave A facing ahead while turning B away.

The field menu now compares those jobs against leaving the same contest. Missing ball evidence falls back to the public restart spot. An announced catch retains its own value. Zero effort holds the hips unless the chosen gaze requires a turn. No defender receives a mandatory rush assignment.

[Before](decisions/cx6k/baseline_opening.csv) and [after](decisions/cx6k/current_opening.csv) measure the path through the last decision by 1.5 s from secure control. Counts are athlete appearances, with 11 defenders and ten offensive linemen per play. Each still appearance has one flag. These are symptoms ordered by the [classification procedure](decisions/cx6k/METHOD.md). Missing observations and a lost race can coexist.

| Group | Median m | >1 m | a value/idle | b stale evidence | c drive with little travel | d lost race |
|---|---:|---:|---:|---:|---:|---:|
| Defence J | 0.216 | 1,389 | 1,316 | 1,865 | 48 | 2 |
| Defence K | 10.395 | 4,619 | 1 | 0 | 0 | 0 |
| Line J | 4.021 | 3,743 | 223 | 184 | 41 | 9 |
| Line K | 8.949 | 4,194 | 2 | 4 | 0 | 0 |

The two baseline d defenders were B:06 in seeds 11 and 247. The only K defender at or below one metre was B:03 in seed 152, with 0.867 m and five idle contest decisions. The seven residual appearances are open for review. A lost race to the ball does not prove an athlete could not affect a passing lane.

[Compact records](decisions/cx6k/intent) cover all 589,820 live decisions, including every field player's first five alternatives where available. They preserve the owner rating, raw EP, perceived EP, target, plan serial, follow-up and suspended action. See [baseline commands](decisions/cx6k/baseline_commands.csv.gz) and [current commands](decisions/cx6k/commands.csv.gz) for commanded and realised velocity. Commanded top-speed components represent drive demand before traction, contact and stance.

### Release pressure

At secure control A:01 starts 5 m behind the line on a scrimmage. Each row covers 60 plays. The [sensitivity](decisions/cx6k/pressure_by_line.csv) is the additional chance of losing the ball that would erase the immediate shot's EP lead, conditional on that lead. The two medians in each row are separate. This is a comparison with the highest other raw value. No extra penalty was installed.

| Line x | K shot EP | K other EP | Shot ahead | Median denial needed |
|---|---:|---:|---:|---:|
| 40 | .177 | .098 | 60 | 13.0% |
| 50 | .494 | .128 | 60 | 47.1% |
| 60 | .570 | .410 | 60 | 27.2% |
| 70 | .637 | .691 | 4 | 0.8% |
| 80 | .528 | 1.429 | 0 | — |
| 90 | .648 | 1.043 | 0 | — |
| Snap-40, 10 m depth | — | — | — | No immediate shot comparison |

[CX-6J opening comparisons](decisions/cx6k/baseline_pressure_by_line.csv) used the same observer. At lines 40, 50, 60, 70, 80 and 90 the respective immediate shot medians were 0.177, 0.492, 0.568, 0.633, 0.524 and 0.776 EP. Shots led in 60, 60, 60, 0, 0 and 2 of 60 cases. The positive denial medians were 10.6%, 54.1%, 48.6%, unavailable, unavailable and 6.1%.

The snap-40 starts 70 m from goal. At a 0.7 arm rating the standing ceiling is 46.942 m/s. Even the ideal continuous no-drag range from a 3.125 m release to turf is about 68.4 m. Later shots remain available. The price table concerns immediate releases only. The old and new decision logs report a nominal 220 ms loaded overhand duration when the ball is known, plus the independent median remaining time to first release in the older training data. The pursuit clock uses the athlete's rated motion to the last believed ball location. These diagnostics are unavailable when inputs are absent.

### Facing, intent and gaze

See [each defender](decisions/cx6k/defenders.csv) and [opening samples](decisions/cx6k/orientation.csv). Across the first 600 ms, the leading choices changed from Stay and Meet (8,776 and 8,766 decisions) to Mark and Zone (11,539 and 7,599). In the new run the median time turning was 343 ms. Movement compares time spent turning, speed share and time to retain the chosen gaze. The hips constrain gaze to ±150°. The tests include turning from each shoulder to the other without crossing the rear sector.

The [old motor observations](decisions/cx6k/baseline_orientation.csv) had a median 452 ms of turning. At least one sampled torso angle faced away in 3,129 of 4,620 appearances. The ball stayed in the horizontal cone throughout 4,411 appearances. Defenders had fresh carrier evidence throughout the held portion in 2,927. The torso comparison changed far more than the cone measure.

Of 78,448 defender observations, 66,375 used forward movement, 10,360 held, 1,302 opened the hips, 260 backpedalled and 151 shuffled. These are decision and 50 ms samples, not equal-duration ticks. The torso faced more than 90° from the ball at least once in 304 appearances. The ball lay inside the horizontal cone on 77,910 samples and on every sample in 4,414 appearances. Fresh ball evidence occurred on 13,260 samples. Fresh carrier evidence occurred on 57,730 of 69,763 held-ball samples. No defender had fresh ball evidence throughout. 2,146 had fresh carrier evidence throughout the held portion. Cone coverage alone does not establish sight through an occluder.

### Replay and Archer checks

[Scans before](decisions/cx6k/scan_cx6j.csv) and [after](decisions/cx6k/scan_cx6k.csv) give both sides of every clip. The selected clips differ between builds. Median of clip medians rose from 2.19 to 5.47 m for A and from 0.20 to 7.50 m for B. The share above a metre rose from 75.8% to 99.2% for A and from 24.2% to 100% for B. Peak frame speed reached 97.1% and 101.0% of rated speed. No single-frame facing flips exceeded 90°. There were three reversals and 24 overlapping pair-frames under 0.5 m. Rounding the exported torso headings produces a maximum recorded gaze offset of 150.000029°.

[Seed 365](decisions/cx6k/snapper365.csv) had A:01 and A:00 within 0.426 m at 924 ms in CX-6J. The earlier illegal contact records were at 651 and 825 ms and the head record at 960 ms. In K their closest sampled distance through 1.5 s was 4.078 m. The snapper leaves the lane, the carrier continues forward and releases at 801 ms. No mutual contact was recorded. B:02 contacted the snapper at 611 and 660 ms, and A:00 went down at 894 ms. The cleared path cannot be attributed to carrier steering alone.

The Archer can draw during setup, hold through the snap and release only at a legal live target. [Snap states](decisions/cx6k/bows.csv) show 215/420 B Archers drawing and no A Archer drawing. The 190 ms setup cannot finish a fresh draw. Target, net value and combined arrow and freeze-point shadow are in the compact records. The [cycle breakdown](decisions/cx6k/bow_choices.csv) includes drawing, aiming, hold, abort and stay. [Launches](decisions/cx6k/bow_events.csv) totalled 162 (0.386/play). 17 remained in flight at whistle and were refunded. All 145 resolved arrows were inert, with zero vetoes and zero freezes. The [40 controlled plays](decisions/cx6k/drives.csv) across 16 possessions yielded two releases (0.05/play), no freezes, 32 tackles and eight strips. Their hurry-up is immediate.

## Other live outcomes

All figures below use ten sets of the 42 corrected fixtures. [CX-6J](decisions/cx6j/summary.csv) and [CX-6K](decisions/cx6k/summary.csv) use the same validation seeds. No severity, save-rate or dive target entered the policy.

| Count or rate | CX-6J | CX-6K |
|---|---:|---:|
| Passes completed / released | 6 / 69 | 12 / 87 |
| Intended paths classed reachable | 12 | 18 |
| Carry spells / tackles | 249 / 11 | 244 / 31 |
| Shots / shot goals | 314 / 95 | 289 / 92 |
| Direct / high / bounce shots | 263 / 0 / 51 | 245 / 1 / 43 |
| Hand / body saves | 85 / 99 | 65 / 83 |
| Saves / shots | 58.60% | 51.21% |
| Dives / lunges | 1,139 / 43 | 739 / 50 |
| Dives / lunges per play | 2.712 / 0.102 | 1.760 / 0.119 |
| Total live seconds | 3,462.377 | 3,357.410 |
| Median live seconds | 3.624 | 2.745 |

The [play ledger](decisions/cx6k/plays.csv) has 160 boundary endings, 96 goals, 60 changes, 58 clock expiries, 31 tackles and 15 groundings. Four goals ended plays without a shot. The [shot observer](decisions/cx6k/shots.csv) logged 168 Keeper contacts, of which 148 counted as saves. [K1](decisions/cx6k/by_family.csv) recorded 275/350 hard, 74/147 lob and 251/413 bounce saves. In [live passes](decisions/cx6k/steering.csv) the intended path test flagged 18 as reachable. Eight of those ended in teammate control. Four additional passes reached teammates outside the positive path classification. The path flag cannot serve as a completion denominator for these plays.

### Catching

The hand solver previously budgeted forward motion even while braking. It now projects the braking stop. The palm target also clears the forearm radius as well as the wrist and shoulder offset. Introducing the support menu alongside an announced catch initially reset the catch's price. The reset now applies only to newly added support routes. [Sequential measurements](decisions/cx6k/catch_regression.csv) give 174/713 secured during that regression and 740/1,124 after isolating the scores, before the new fit. The final fit can change the deliveries and denominators.

| Median body, 1,800 throws | CX-6J | CX-6K |
|---|---:|---:|
| Secure / reachable | 578 / 854 | 614 / 1,017 |
| Conditional secure | 67.68% | 60.37% |
| Overall completion | 32.11% | 34.11% |
| Forearm first | 150 (8.33%) | 180 (10.00%) |
| Back or edge | 24 (1.33%) | 44 (2.44%) |

Of the [403 reachable losses](decisions/cx6k/losses.csv), 167 met a forearm, 34 the back or edge, 44 another solid hand surface, 89 another body part, 14 deflected, and 55 missed the window (37 set, 18 late). The palm clearance change did not solve the forearm problem. [Floating hands](decisions/cx6k/FH.csv) at 0.7 secured 1,622/1,800 (90.11%, report only). [P1](decisions/cx6k/P1.csv.gz) completed 635/4,704 across the full grid against 561 previously. The perfect arm in M1 was inside the window on 1,929/1,954 reachable P1 throws and 1/1 in the separate 42-play proof. [Body grid](decisions/cx6k/body.csv.gz) · [Arm decomposition](decisions/cx6k/P1_arms.csv.gz)

### Contact and alternatives

Avoidance now tests closest approach along consecutive motor-step chords, including moving and stationary envelopes for low bodies. It uses perceived tracks and anonymous radar. True joint positions remain outside the view. No severity filter or injury removal was added. [Episodes](decisions/cx6k/episodes.csv) count each pair once per continuous episode. [State split](decisions/cx6k/states.csv) · [Severity curves](decisions/cx6k/curves.csv)

| Group | Plays affected | First 1.5 s | Standing / prone / falling / diving | Zero impulse | Median N·s |
|---|---:|---:|---|---:|---:|
| J opponent flagrant | 35 | 2 | 31 / 22 / 0 / 1 | 15 | 160.65 |
| K opponent flagrant | 162 | 51 | 244 / 168 / 8 / 1 | 141 | 41.06 |
| J teammate | 82 | 8 | 83 / 33 / 84 / 15 | 59 | 204.50 |
| K teammate | 229 | 130 | 343 / 250 / 501 / 6 | 403 | 22.76 |

The K striker was steering to avoid on 221 flagrant and 578 teammate episodes. A cut was recorded on 170 and 451. The struck athlete was tracked on 217 and 605 respectively. These labels identify the active command at contact. They do not establish what would have happened without it. Even dropping all zero-impulse episodes hypothetically would leave 280 and 697.

A retained dive now loses its plan-switching advantage against a cheaper no-later run or lunge at least as likely to succeed with at least equal EP. At actual launch none of [739 dives](decisions/cx6k/dive_check.csv) had a run or lunge at that same meeting. Across alternative times 20 had a run solution, 18 a lunge and 34 at least one. Later arrival can lose first touch.

[Grip timing](decisions/cx6k/grip_summary.csv) replays the same paths with a private hold state. Of 119 live pairs, six acquired a grip and nine hold intervals occurred. With activation one reaction later, three acquired and four intervals occurred. Median held time among acquiring pairs was 91 and 71 ms. On [32 controlled paths](decisions/cx6k/matched.csv), immediate activation held for 288 ms on all 32. Activation 107 ms later held on none. These are comparisons conditional on paths, not independent possession simulations.

## Expectations and expanded D3

Six new 42-play training batches (seeds 421–672) used the corrected motor. CX-6J supplied only the starting expectations. The previous plays did not enter the fit. The stable cell counts in generations 10–15 were 0, 16, 14, 16, 16 and [18 of 18](decisions/cx6k/g15/fit.csv). Rebuilding from [training records](decisions/cx6k/training) reproduced each generation's fit and final league file byte for byte. This stopping test measures movement relative to pooled standard errors.

| [Outcome](decisions/cx6k/D3.csv) | n | Forecast % | Actual % | Two SE (pp) | Result |
|---|---:|---:|---:|---:|---|
| Catch | 87 | 5.16 | 13.79 | 4.68 | MISS |
| Intercept | 87 | 1.30 | 0.00 | 2.34 | PASS |
| Drop | 87 | 93.43 | 85.06 | 5.22 | MISS |
| Boundary | 87 | 0.10 | 1.15 | 0.67 | MISS |
| Shot goal | 289 | 28.49 | 31.83 | 5.02 | PASS |
| Tackle | 244 | 15.45 | 12.70 | 4.57 | PASS |
| Strip | 244 | 10.01 | 9.43 | 3.81 | PASS |

The separate 42-play proof passed all seven marginal comparisons. It overlaps validation. Only the expanded table determines the gate.

## Engineering checks

* The 150° limit comes from the amended part 1 §3.4. The new hip-relative subtraction changes the foundation trajectory digest from `dc3380a1…` to `4e9e684d…`. Running the same fixture with just the old gaze calculation restored reproduced the original digest. Only 183 gaze angles and three gaze rates differed in the binary trace. Maximum absolute differences were 1.11 × 10⁻¹⁶ rad and 1.11 × 10⁻¹³ rad/s. Positions, velocities, time and events were identical. A new test requests the opposite shoulder from each limit.
* 46 of 61 decision-lab signatures changed. The [register](decisions/cx6k/signature_changes.csv) gives both hashes, counts and mechanism groups. Field alternatives, changed trajectories, pose and wrist forecasts, setup, extra observations and the EP fit affect different groups. Attribution is grouped where changes interact. The older perception, contact, moving fixtures and witness comparisons matched.
* One diagnostic replay of a dive in seed 255 encountered a noisy ball centre below turf. The observer now uses the same floor as the contest forecast. The affected validation batch was rerun. This change affects the alternative check only.
* The separate fast vs reference check agreed on 54,985/54,987 D10 proof choices (maximum regret 1.11 × 10⁻¹⁶ EP). D8 agreed on 354/384 with maximum regret 1.46 × 10⁻¹⁶ EP. D1 agreed on 16/17 with maximum regret 0.258 EP. Fast/reference agreement is distinct from the hidden-evidence comparison.
* Local [timings](decisions/cx6k/cost.csv) on the proof sample in µs per decision, median / p90, were carrier 7,253 / 14,221, near 114 / 164, far 120 / 166, Keeper 65 / 105, Archer 29 / 41, defender near 108 / 169 and defender far 91 / 152. No option was removed to reduce cost.

## Proposals for review

1. Replay the same observed tracks from the 221 flagrant incidents during avoidance. Separate first sighting after the last legal avoidance opportunity from cases where steering selected a collision despite a feasible escape.
2. Compare hand, forearm and body ordering on identical throws before another fit. Separate candidate delivery changes from movement changes on the 167 reachable forearm losses.
3. Review the single pass boundary and the 52 ground outcomes alongside the catch probability model. Leave the shot distribution, save rate, dives and head threshold unchanged pending that review.
