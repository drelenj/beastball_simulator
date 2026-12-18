# OWNER BRIEFING

1. **Accomplished.** CX-6E changes the passer's meeting forecast and warning, the receiver's preparation, the reading of successive ball sightings and the recovery of players who go to ground. No rule, rating or outcome target changed.
2. **What the engine can do now.** Receivers can start preparing from a call. All five live passes had an early warning. The median distance between the receiver and the aim point fell from 5.15 m to 0.92 m. Keepers stopped nine of 37 shots, one with the hands.
3. **Unproven.** No live pass was secured. Four touched the intended receiver's body. Repeated dives after recovery increased exposure to head contact. The sample does not establish match rates.
4. **Blocking.** No owner ruling is needed for the measured fixes. The default local build and Windows CI exceeded the near and Keeper time limits. Isolated host-optimized timings are below.
5. **Recommended action.** Review the paired evidence, especially hand placement and the frequency of repeated low dives, before any calibration.

## CX-6E checkpoint

Base `codex/cx-6d` @ `d42efe32`. [Lead review](cx/CX6D_LEAD_REVIEW.md) from `cbf578256`. IMPLEMENTED in C++ and the scenario harness. TESTED to the extent recorded here. Owner acceptance remains with DreLen.

| Gate | Evidence |
|---|---|
| Python | 1,830 tests and 23 subtests passed in 1,589.84 s. No diff to `b1/`, `native/`, Python engine references or roster. Python changes are offline C++ evidence tools only. |
| C++ and standards | All eight Release CTests passed. 289 sourced parameters, literal scan clean, 36 rulebook rows, 86 numbers, EPV seed check unchanged. |
| D2 | Identical hidden-truth twins over 164,316 paired evaluations, 6,520,686 actions, 192,915 signals. [Menu digest](cx/decisions/values.csv). Includes P1 wakeups and palm targets. |
| D3 live | All seven within two SE. Five passes, 37 shots and three carry spells. [Marginals](cx/decisions/marginal.csv) and controlled precision check below. |
| P1 / K1 | 4,704 unique passing cells and 910 bracketed Keeper trials. Results below. |
| D10 / possessions | 42/42 plays and 16/16 longer fixtures ended. [Play ledger](cx/decisions/plays.csv) and [calls](cx/decisions/outcomes.csv). |
| Search | 92,589/92,608 identical fast and reference choices, all 96 carriers identical, no missing candidates in the comparison. Eight differences on D8, eleven on D10. Median and p99 regret zero, max 3.39 × 10⁻¹¹ EP. [Pairs](cx/decisions/comparison.csv). |
| D13 | The three-run median of the isolated host build meets the local hard limits. Keeper exceeded 60 µs in one of three runs. Generic local and Windows misses are recorded below. Far groups are reported and carrier search remains deferred. |
| Linux, Windows, sanitizers | [Run 50400256833](https://github.com/drelenj/beastball_simulator/actions/runs/50400256833) for engine commit `3601b72f`. Linux and Windows 8 of 8, cross-host signatures identical, earlier proof and witness checks passed. The [sanitizer job](https://github.com/drelenj/beastball_simulator/actions/runs/50400256833/job/155500583885) runs ASan, leak detection and UBSan. See the [branch checks](https://github.com/drelenj/beastball_simulator/actions/workflows/cx.yml?query=branch%3Acodex%2Fcx-6e) for the checkpoint run. |

## Evidence and scope

D3 live predictions versus observations were 6.47% vs 0% target control, 0.28% vs 0% interception, 93.25% vs 100% drop, 0 vs 0 boundary and 63.21% vs 54.05% goal. Tackle and strip forecasts were below 0.000001% with no observed events. The small denominators matter.

The separate controlled forecast had a **miss on the original precision**. The first 512 draws per imposed cell predicted 22,015 receiver arrivals against 22,012 observed, a 3.00 SE gap using the existing observation-only SE. [Original prefix](cx/decisions/prefix.csv). I increased only the forecast sample to 8,192 per cell across the grid, reducing Monte Carlo SE fourfold. The first 512 forecast draws and all observations reproduced every original count. With the same 43 × 512 observations, 22,012.25 were predicted, a 0.13 SE gap. [All controlled comparisons](cx/decisions/controlled.csv) and [both estimates by cell](cx/decisions/conditional.csv). No change to the two-SE criterion, conditional physics, decision estimates or live sample.

## What changed and what the replay measured

### The meeting point

The [six original releases](cx/decisions/cx6e/leads.csv) included two timed vertical routes. The other four were block or free calls. On seeds 1 and 4 the passer saw downfield velocity of −2.07 and −0.53 m/s just after the snap. The receiver was travelling at +8.33 and +8.72 m/s by release. A single negative dot product in the route forecast cancelled the route. The timing used to generate the original point also differed from the actual technique and flight time.

For a contrary observation, the route and free projections now mix using the squared contrary component divided by its sum with the delivered directional velocity variance. Disagreement contributes uncertainty. Each delivery iteration includes its own speech wait, load, action, plant, braking and flight. A led point follows the projection at that instant. A vacated point behind the projected path is advanced to it. The option price and [launch observer](cx/decisions/cx6e/leads.csv) use the same forecast. A known cut can still come back toward the passer.

On an uncalled run the general movement prior included mark, zone, chase and contest as well as continuation. At first observation with equally weighted hypotheses and no other players, a receiver running away from the passer got approximately one fifth of his velocity. The pass-specific forecast gives continuation weight horizontal speed squared divided by its sum with horizontal velocity variance. It keeps dispersion and adds the variance of disagreement with the general forecast. Exact motion without a route therefore gets the full lead. Other tasks retain the general prior.

### Warning and readiness

Three original passes had a warning for that decision, two had none and one had a stale call. A selected pass now includes its own timed message. A busy speaker queues it subject to the same channel and control checks. The wait allows for existing speech, perception, a typical reaction and any hand preparation time left after flight. A running Drive Clock can preclude the wait. The passer cannot know his teammate's actual reaction, whether he hears the word, or whether the pass will be seen. The receiver includes the likely source in attention and can offer a timed Meet before he sees the ball. An alternative run or block without a hand attempt gets the loose continuation on the announced pass and retains any foul cost. A word can start setting hands but cannot substitute for sight. Subsequent contest decisions include elapsed commitment. No catch, trajectory, hearing, rating or clock constant changed.

[Pass audit](cx/decisions/cx6e/pass_audit.csv) has milliseconds relative to release, receiver decisions with a delivered ball track, Meet selections, the closest palm sample, readiness margin and outcome. A delivered track can be old. [Decision frames](cx/decisions/cx6e/responses.csv) give ages and [paths](cx/decisions/cx6e/routes.csv) give the actual route. In-flight decisions exclude preparation before release. Announcement and receipt are the latest at release, so a repeated announcement can overlap receipt of an earlier one. Raw absent times are −1.

### Controlled passing grid

[P1 trials](cx/decisions/P1.csv) pair the same launch and motor streams with the warning attempted or withheld. One paired draw per cell, 5–40 m by 5, stationary, straight at half own top speed, or timed downfield route, initially facing toward or away, and independent Passing and Catching ratings from 0.4 through 1.0. The exercise imposes the best perceived pass in the ordinary menu, supplies an exact initial teammate track and holds the route until a pass run or contest motor command. All other ratings are 0.7. Passing governs choice quality. Throw Accuracy and Touch still govern execution. There are no defenders. A warning can fail beyond hearing range. Facing is an initial condition. The receiver can turn. Completion is control on the first actual hand encounter, ending at the first unplanned floor or one cadence beyond the forecast. The gap is horizontal body distance to aim at contact or closest ball passage to aim. A margin of −190 ms denotes no sighted attempt or no elapsed preparation. Median margin includes those rows.

[Route and range](cx/decisions/cx6e/P1_route_m_away_warn.csv) · [Rating pairs](cx/decisions/cx6e/P1_passing_catching_warn.csv) · [Route totals](cx/decisions/cx6e/P1_route_warn.csv). The continuation control removes just the pass-specific velocity adjustment. Both arms already include the warning and timed route changes.

### Keeper controls

The [26 original reachable forecast or target misses](cx/decisions/cx6e/controls.csv) are identified by the CX-6D combined oracle. Keep the actual trunk path and pre-contact window fixed and vary palm targeting after the first delivered sighting plus reaction. The last row also permits a different hand action. These are observer counterfactuals. A stop resolves the first hand event in a private stream and projects that ball alone to the plane, without a rebound contest. They do not establish how many goals would have been saved with different running or takeoff decisions.

| Intervention on the original 26 | Hand touches | Projected stops |
|---|---:|---:|
| Issued hands | 0 | 0 |
| Full stepping from the same observation | 0 | 0 |
| True flight at the chosen meeting time | 5 | 4 |
| Current true point with the issued technique | 5 | 5 |
| Current point with catch or either swat | 6 | 5 |

Across 154 contest decisions in these misses, median delivered position error advanced to now was 0.913 m, velocity error 4.21 m/s and error at the chosen time 1.83 m. Median table versus full stepping difference was about 0.00000002 m. The intervention targets successive independent single-frame estimates. The athlete now propagates the previous sight to the next sample's timestamp and combines the direct observations by variance, increasing process variance by excess squared innovation on discontinuities. Gaps return to normal memory. No velocity comes from differencing positions. Both the initial meeting decision and permitted motor revisions can use this private estimate. Floor residuals shorter than one tick use the existing rest test. [Raw and filtered errors](cx/decisions/cx6e/errors.csv) · [Residual medians](cx/decisions/cx6e/residuals.csv) · [Replay totals](cx/decisions/cx6e/replay_totals.csv) · [Live shot rows](cx/decisions/cx6e/shot_audit.csv).

### Ground contact

The original fixture skipped grounded athletes permanently. Noncarriers now finish the existing 380 ms rise, suspended during freeze. Falls use the same recovery as dives. A carrier grounding still ends the play. Optical low-body steering now includes the first commanded acceleration and steering during braking. A seen low silhouette takes priority over anonymous standing avoidance. Requests go through the existing motor limits. The earlier collision, fall and opponent-only foul prices remain in effect. Sight is not guaranteed and a steering request is not a clearance guarantee.

Restoring recovery exposed another defect. In a diagnostic replay of seed 4 the first repeated thigh grounding was A:09 at 13,728 ms with feet at −0.550316 m and vertical velocity −1.98109 m/s. A further 380 ms later the feet were at exactly the same negative height. All 116 non-fall, non-dive groundings in that replay had negative foot height. Ground gait had integrated residual vertical contact velocity through the supporting surface. It now applies the normal support constraint before the horizontal correction. Jump and dive motion keep their own integration. The regression checks the planted impulse and full rise duration. The intermediate rise and warning arms retain this defect for diagnosis. [Per-play entries](cx/decisions/cx6e/matched.csv) · [Individual events](cx/decisions/cx6e/grounds.csv) · [Head episodes](cx/decisions/cx6e/episodes.csv) · [Head states](cx/decisions/cx6e/head_states.csv). Credited tackles are a subset of groundings. Each head episode counts once by earliest initiation then ledger order.

## Live and controlled results

All arms used the same D10 seeds, starts and play calls. Subsequent choices can change the receivers, number of passes, shot paths and duration. These are scenario counts. The [matched play table](cx/decisions/cx6e/matched.csv) has the individual outcomes. [Summary](cx/decisions/cx6e/summary.csv) includes timing and deflections. A save requires a Keeper touch and no goal.

| D10 arm | Passes secured | Carries / tackles | Shots direct / high / bounce | Goals | Hand touches / saves | Body touches / saves | Saves / shots |
|---|---:|---:|---:|---:|---:|---:|---:|
| CX-6D with observers | 0/6 | 5 / 0 | 20 / 1 / 15 | 23 | 1 / 0 | 10 / 8 | 8/36 (22.2%) |
| Rise and low steering | 0/6 | 5 / 0 | 21 / 0 / 15 | 21 | 1 / 0 | 13 / 11 | 11/36 |
| Plus timed route and warning | 0/4 | 6 / 0 | 21 / 0 / 16 | 22 | 0 / 0 | 9 / 6 | 6/37 |
| Final code with single sightings | 0/5 | 3 / 0 | 24 / 0 / 13 | 25 | 0 / 0 | 10 / 5 | 5/37 |
| Combined | 0/5 | 3 / 0 | 24 / 0 / 13 | 20 | 1 / 1 | 9 / 8 | 9/37 (24.3%) |

Combined endpoints were 20 goals, 11 boundaries, three changes of possession and eight clock expiries. All 42 plays ended. Mean release distance was 40.33 m, previously 39.59 m. On 185 Keeper contest decisions in the final arm, the median error at the chosen horizon was 2.067 m from the raw observation and 1.828 m after combining sightings. The corresponding current-position medians were 0.956 and 0.876 m, and velocity medians 4.609 and 3.820 m/s.

The separate [16 controlled possessions](cx/decisions/drives.csv) reproduced the CX-6D rows. In 40 scrimmages there were 32 tackles, eight strips, eight possession changes, two arrows and no freezes. Eight drives ended loose and eight on turnover. These are imposed carry and hold scenarios with no released passes or shots and no [head incidents](cx/decisions/drive_heads.csv).

### Each final snap-40 pass

Times are ms relative to release. The gap to aim is the receiver's horizontal gap at the sample. The hand gap is the closest sampled palm distance against the two-hand 0.20 m window. The median receiver gap moved from 5.15 m to 0.92 m. None of these five attempts reached that hand window. All four body contacts were with the intended receiver.

| Seed | Decision | Last signal | Received | Decisions with ball track | Meet decisions | Ready margin | Gap to aim m | Palm gap m | First contact |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | −383 | −383 | −193 | 2 | 0 | −36 | 0.82 | 1.08 | Body |
| 2 | −442 | −360 | −170 | 2 | 2 | +785 | 0.10 | 0.25 | Body |
| 3 | −383 | −383 | −193 | 1 | 1 | −74 | 0.92 | 0.88 | Body |
| 4 | −380 | −190 | −190 | 9 | 9 | +754 | 7.56 | 7.03 | Ground |
| 5 | −552 | −361 | −171 | 1 | 2 | +296 | 1.14 | 1.24 | Body |

### P1

Each row has 784 trials. With the warning enabled 1,030 of 2,352 signals arrived. The median gap on led attempts in the continuation control was 12.055 m, falling to 0.351 m with the velocity change. The ball itself missed aim by a median 1.808 m on those final led attempts.

| Route | Warning attempted | Heard | Meet | Hands ready | Secured | Median gap m | Median readiness ms |
|---|---|---:|---:|---:|---:|---:|---:|
| Stationary | No | 0 | 561 | 179 | 8 | 0.010 | −190 |
| Stationary | Yes | 349 | 635 | 280 | 12 | 0.010 | −190 |
| Led | No | 0 | 472 | 199 | 0 | 0.351 | −190 |
| Led | Yes | 344 | 595 | 269 | 1 | 0.351 | −190 |
| Timed | No | 0 | 489 | 194 | 0 | 0.326 | −190 |
| Timed | Yes | 337 | 596 | 271 | 2 | 0.332 | −190 |

### K1

[Save map](cx/decisions/cx6e/save_map.csv) · [Trial ledger](cx/decisions/K1.csv) · [Prior family totals](cx/decisions/cx6d/by_family.csv). Counts are CX-6D → CX-6E for the 910 trajectories bracketed by the fixture. The additional 230 unbracketed rows have no save result.

| Family | Trials | Hand touches | Body touches | Saves | Final saves by hand / body |
|---|---:|---:|---:|---:|---:|
| Hard | 350 | 12 → 16 | 90 → 98 | 86 → 97 | 9 / 88 |
| Lob | 147 | 2 → 4 | 7 → 12 | 8 → 13 | 3 / 10 |
| Bounce | 413 | 7 → 10 | 92 → 118 | 81 → 99 | 10 / 89 |
| All | 910 | 21 → 30 | 189 → 228 | 175 → 209 | 22 / 187 |

### Groundings and head contact

The old 192 groundings comprised 106 dives, 75 falls and 11 other groundings. The final 982 comprised 890 dives and 92 falls. Distinct player-play pairs with a grounding went from 192 to 186. Seeds 37 and 34 alone had 211 and 194 groundings. At landing, 369 of 890 dive entries carried Loose, 313 Stay and 126 Meet. An athlete can have changed decision in flight. No tackle ended a D10 play. The per-play ledger separates credited tackles and counts every new entry after a rise.

| Struck state | Teammate episodes | Opponent episodes | Opponent flagrant |
|---|---:|---:|---:|
| Standing | 33 → 174 | 11 → 125 | 8 → 90 |
| Airborne | 6 → 0 | 2 → 0 | 2 → 0 |
| Diving | 15 → 335 | 9 → 67 | 2 → 27 |
| Prone | 51 → 332 | 20 → 54 | 20 → 52 |
| Falling | 6 → 17 | 4 → 5 | 1 → 0 |
| All | 111 → 858 | 46 → 251 | 33 → 169 |

The striker had an identified track in 8/20 prior and 21/54 final prone opponent incidents. Identification alone does not imply a delivered low-posture cue or enough time to steer. The [verdict rows](cx/decisions/cx6e/strike_context.csv) use impulse in N·s. The field-law verdict and lack of injury removal are unchanged.

## Decision time

[Timings](cx/decisions/cx6e/timing.csv) are microseconds per decision for the fast D10 replay with 58,434 decisions, no counted tick allocations. The first column is the initial generic Release measurement before the equivalent hearing predicate hoist. Repeating with that hoist gave 68.451 µs near, 56.083 defender near, 71.656 Keeper and 29.208 Archer. The host build enables GCC interprocedural optimization and local instruction selection. Both measurements shared the machine. The three isolated runs of that same host build pinned execution to CPU 2 after pytest exited. The summary [cost file](cx/decisions/cost.csv) gives the median of those runs. The target column in that CSV is the longer-term aim. The last column here uses the CX-6D gate.

| Group | Decisions | Generic | Host LTO | Solo 1 | Solo 2 | Solo 3 | Median solo | Limit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| carrier | 158 | 37.034 | 33.345 | 36.449 | 36.094 | 38.371 | 36.449 | report |
| near | 15113 | 68.211 | 60.009 | 57.665 | 56.483 | 58.887 | 57.665 | 60 |
| far | 9752 | 76.097 | 66.303 | 63.029 | 60.955 | 65.272 | 63.029 | report |
| keeper | 4222 | 69.674 | 62.448 | 59.599 | 58.707 | 61.727 | 59.599 | 60 |
| archer | 4086 | 28.052 | 26.414 | 26.334 | 25.383 | 26.294 | 26.294 | 50 |
| carrier_search | 72 | 14903.567 | 12527.999 | 11978.914 | 12012.485 | 12414.199 | 12012.485 | report |
| defender_near | 18271 | 56.744 | 50.134 | 48.412 | 47.630 | 49.753 | 48.412 | 60 |
| defender_far | 6832 | 57.195 | 50.395 | 48.702 | 46.954 | 49.699 | 48.702 | report |

All builds use strict FP and the same decision options. The D10-only menu digest across 2,058,661 actions and 90,735 signals was `e3c1caa24432d04113f558e6fd7a9f00fe22d0f785e3c23b5d782a1c9514f0c1`. To reproduce the host timing, configure Release with `-DCMAKE_CXX_FLAGS=-march=native -DCMAKE_INTERPROCEDURAL_OPTIMIZATION=ON` and run `CX_FAST_ONLY=1 taskset -c 2 build/cx_decide engine/rules/section13.txt engine/rules/epv-v1.txt build/fast plays`. Use an available CPU on the test machine. The default build flags have not changed.

For comparison, [CI run 50400256833](https://github.com/drelenj/beastball_simulator/actions/runs/50400256833) timed the generic Release builds inside the full proof run. These measurements include the other scenes and share the runner. They are separate from the isolated D10 samples.

| Host | Near | Defender near | Keeper | Archer | Far | Defender far |
|---|---:|---:|---:|---:|---:|---:|
| Linux | 35.63 | 31.44 | 37.84 | 14.63 | 41.26 | 32.48 |
| Windows | 61.40 | 51.60 | 67.75 | 30.00 | 68.80 | 51.90 |

Windows exceeded 60 µs for near and Keeper. In a separate instrumented local seed-1 run, the median menu-construction and path-pricing components were approximately 21 and 20 µs for attacking field players and 26 and 13 µs for Keepers. The groups include both hidden-state twins. No search families were dropped to reduce timing.

## Reproduction and signature accounting

From a full checkout with the checkpoint's intermediate commits, run the following in the repository root.

```sh
cmake -S engine -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
python3 engine/tests/decision/report.py build/decisions --gate
diff audit/native/cx/decisions/signature.txt build/decisions/signature.txt
bash engine/tests/decision/exchange_replay.sh /tmp/cx6e
```

The final command builds isolated archives for the original observer, rise, warning, continuation control, single-sighting control and combined run. The last three use the same gameplay source at `5961b66d`, with just the named condition removed for each control. The later predicate hoist kept the D10 menu digest identical. The original observer reproduces CX-6D outcomes before fixes. True paths, alternate hand contacts and physical errors stay in the observer.

Changes against [the parent signatures](https://github.com/drelenj/beastball_simulator/blob/d42efe32/audit/native/cx/decisions/signature.txt) are grouped below. [Current signatures](cx/decisions/signature.txt).

* Timing the lead and warning changes the pass sweeps (`boundary`), sampled lane trajectories (`replay`) and a distribution option value in `specialists`. The extra precision and prefix column also change `conditional`.
* Flight reading, meeting choice and supported feet change `K1` and the D10 sample. The new decision paths change `pairs`, `plays`, `predictions`, `roles`, `shots`, `passes`, `responses`, `tracking`, `launches` and `oracle`. The digest also covers new P1 decisions.
* The changed paths and continued movement after recovery change `heads`, `incidents`, `strike_context`, `impulses`, `head_impulses` and both impulse distributions. The head verdict, contact constants and impulse formula are unchanged.
* New rows are `controls`, `errors`, `leads`, `grounds` and `P1`. All other existing decision signatures, including A1, B1, imposed contests and the controlled drives, remain unchanged.

## Proposals for review

* Replay the four receiver body impacts with the actual trunk path and vary only hand targeting. The closest hand gap ranged from 0.252 to 1.236 m against a 0.20 m two-hand window.
* Separate the choice to dive again from the ability to reach a low ball. Compare measured upright reach, dive reach and re-acquisition after rising on the two plays with 405 combined groundings. No extra cooldown or foul rule was added.
