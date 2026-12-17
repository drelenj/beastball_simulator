# OWNER BRIEFING

1. **Accomplished.** I applied the revised CX-2 tests first. CX-3 is IMPLEMENTED and TESTED in isolated C++ scenarios. Two targets were missed. Some faster throws landed closer to the aim, and the higher jumper won fewer balls in a fixed-timing contest.
2. **What the engine can do now.** A moving athlete can throw from four release positions. The ball flies, bounces and rolls. Athletes can jump or dive for it, catch it, deflect it, or contest the same touch. A tip by the attack changes the scoring band. A defensive deflection preserves it.
3. **Unproven.** The lab supplies choices and sight flags. The save map assumes the Keeper starts opposite the aim point. It cannot establish the save rate in a league.
4. **Blocking.** The lead needs to review how the speed test treats an unreachable target and how readiness and relative hand speed interact with jumping. The targets and physical maps remain unchanged.
5. **Recommended action.** Review the two comparisons below before setting the part 3 decision tests.

## Evidence

The source for this block is [ideal specification part 2](cx/IDEAL_SPEC_part2.md), from `claude/hp002-audit` at `809c0874a8df3f2aa7cb639df73a2713b79a2306`. The rule source is [v1.1 §5 and §13](../../BEASTBALL_RULEBOOK.md). The branch starts at CX-2 `e13e01ce`. Commit `2d533cf4` applies the review before the CX-3 code.

### Gates

| Gate | Finding |
|---|---|
| CX-2 amended protocol | PASS. [L3 tangent cut](cx/labs/turn.csv) 1.042 s. Early hip turn 1.240 s remains a technique row. [L4 clear gap](cx/labs/clear.csv) 48/60 escapes, at least one in each of ten groups from 0.5 to 5 m. Both signs of 90° and 135° escape at all gaps. Original [centre grid](cx/labs/chase.csv) retained. [Verdicts](cx/labs/gates.csv) |
| Python and references | PASS. [1,830 tests and 23 subtests](cx/air/python-suite.txt). No change to b1, native, reference inputs or pinned identities. PARITY passed on 100 captured snapshots, 100 apertures and 4,400 zone queries. No new full-game replays |
| Engineering | Local Release build and all three CTests passed. Linux address and undefined-behaviour sanitizer check passed on the airborne contract. 95 sourced parameters passed the literal scan. All 36 numeric rulebook rows checked |
| Linux and Windows | PASS for the full [Linux GCC](https://github.com/drelenj/beastball_simulator/actions/runs/50098998663/job/154465272213) and [Windows ClangCL](https://github.com/drelenj/beastball_simulator/actions/runs/50098998663/job/154465272930) grids, including all ten raw signatures. See the separate MSVC check below. |
| SPEC T1, T3, T4, T7, T8 | PASS. [Verdict rows](cx/air/gates.csv) |
| SPEC T2 | Three target rates pass. Three monotonicity axes pass. Increasing release speed improved hit rate in 55/294 adjacent comparisons |
| SPEC T5 | Symmetry among secured balls passes. Jump direction misses. Catching, Strength, Balance and Reaction pass |
| T6 | Report only. [Save map](cx/air/map.csv) and [raw placements](cx/air/saves.csv) |

### T1 · Release

[712 bodies × four techniques](cx/air/bodies.csv) and [833 windup trials](cx/air/release.csv). Each body uses its workbook height, mass, arm span, reach and Throw Power. The bilateral checks cover 2,848 release pairs. The timing grid crosses seven Throw Power and seven Ball Handling levels with 17 valid combinations. It verifies the ±0.5% speed and ±1 ms timing limits and component-wise body plus launch velocity. The running trial uses 22.352 m/s. A pin at admission rejects the throw and a pin during preparation cancels it.

| Technique | At TP 1.0, m/s | From Loaded, ms | Anatomical construction |
|---|---:|---:|---|
| Overhand | 67.060 | 220 | Full arm on the bisector of forward and up |
| Sidearm | 57.001 | 160 | Full arm laterally at shoulder height |
| Extended touch | 40.236 | 80 | Midpoint of shoulder and hip height, arm forward |
| Underhand pitch | 26.824 | 90 | Hip height, arm forward |

Exposed, Tucked and Braced add 60, 160 and 220 ms at Handling 0.70, scaled by the specified handling factor. Extended has a direct touch release. The spec supplies no retraction duration for another technique, so that transition requires a prior pose change. The command is bounded. Independent Gaussian motor errors apply afterwards, so realised speed can exceed the nominal cap. The arm point and velocity use the release frame. The elevation request covers −10° through 75°.

### T2 · Accuracy

[441 cells](cx/air/accuracy.csv), 10,000 throws per cell, 4.41 million total. Throw Power and Touch are 1.0 to isolate Throw Accuracy. The target is a vertical disk of radius 0.7 m centred at release height. A first ground impact before the plane is a miss. The low direct solution cancels lateral body motion before applying error. When the solver finds no equal-height solution, the athlete still attempts the throw, using the farthest reachable aim on the same horizontal ray. The search brackets in 1° steps, then bisects. The `nominal` column distinguishes the two cases.

| Standing 25 m full power | Angular SD | Hits | Rate ± binomial SE | Target |
|---|---:|---:|---:|---:|
| Accuracy 0.4 | 2.4° | 2,057 | 20.57 ± 0.40% | 15–25% |
| Accuracy 0.7 | 1.5° | 4,407 | 44.07 ± 0.50% | 40–50% |
| Accuracy 1.0 | 0.6° | 9,747 | 97.47 ± 0.16% | ≥95% |

[Adjacent pairs](cx/air/monotonicity.csv) use common draws, seed 1703. No reversals for accuracy (378 pairs), distance (378) or lateral speed (294). Of the [55 release-speed reversals](cx/air/reversals.csv), 49 occur where only the faster command can reach the nominal aim. Six remain among 245 pairs with two nominal solutions. At 40 m standing and Accuracy 1.0 the 60%, 80% and 100% throws launch at 28.58°, 14.10° and 8.80°. Angular SD increases from 0.504° to 0.552° to 0.600°, while disk hits are 73.86%, 78.57% and 74.99%. The angular trade-off and the plane hit rate are different measurements.

### T3 · Flight and T7 · Bounce

[Flight samples](cx/air/flight.csv) use 18 elevations, three speeds and three drag settings. C++ uses midpoint updates on the 1 ms grid with a fractional impact root at one ball radius. The independent [RK4 comparison](cx/air/reference.csv) uses 0.5 ms steps and a descending root. Worst absolute relative errors were 1.341 × 10⁻⁸ in range and 1.350 × 10⁻⁸ in time, below 1%.

| Drag /m | 10° | 30° | 45° |
|---|---:|---:|---:|
| Zero | 58.42 | 120.31 | 136.20 |
| Part 2 default 0.0003 | 57.86 | 117.44 | 132.09 |
| Rulebook sensitivity 0.0005 | 57.50 | 115.62 | 129.51 |
| Targets in metres, ±2% | 58 | 118 | 132 |

Release centre at 3 m, speed 67.06 m/s. Diameter, mass, horizontal retention, restitution and roll are read from [section13.txt](../../engine/rules/section13.txt). [physical-v1.txt](../../engine/rules/physical-v1.txt) sources the remaining inputs, including the part 2 drag override. The archived CX-1 proof uses its original drag and Earth gravity.

[Six bounce throws](cx/air/bounce.csv) mark 5–30 m every 5 m. Launch is horizontal through 25 m and 5° at 30 m because a horizontal launch from 3 m runs out of range. Each constructed goal plane lies at the horizontal coordinate reached one vacuum rebound-apex time after impact. The whole ball fits, and the points follow the release. Worst [impact discrepancy](cx/air/impact.csv) across position, time and incoming and outgoing velocities is below 8 × 10⁻⁹ relative. When an entire next arc fits in one tick the solver enters ground contact. A 5 m/s rolling ball stops in 4.167 m at the supplied 3 m/s². Scaling roll by 3.438 would give 1.212 m by the same stopping equation. The rolling model uses the supplied 3 m/s².

### T4 · Receiving

[1,176 conditions](cx/air/catch.csv) across seven Catching and seven Balance levels, sight, set time, hold and airborne state. Each checked 0 through 100 m/s in steps of 1 and located the 50% crossing by bisection. Set, sighted, grounded two-hand v50 at Catching 0.4, 0.7 and 1.0 was 39.06, 52.08 and 65.10 m/s. Modifiers multiply. Tests compare 189 and 190 ms, either side of each palm window, a pinned arm, relative hand motion and every carry pose. Two hands require both palms. A trap needs the torso inside the arms. The scenario supplies the desired reach, swing relative to the body and sight flag. A bent arm is represented by a shorter shoulder-to-wrist chord. The hand segment keeps its length.

### T5 · One contest

[2,000 seeds per row](cx/air/contest.csv). A 10 ft pair with equal height and span, centred ±0.5 m about the descending ball, ratings 0.70. The ball starts at 15 m moving down at 27 m/s. Each athlete jumps and commits after his own reaction time. The scenario supplies reach toward the ball. Each trial reuses the deterministic movement and first-contact frames, then runs the same resolver as a live touch. Each named variant changes one of A's ratings to 1.0. The prepared variant changes commitment time separately.

| A change | Contact ms A / B | A secure probability before grip | A wins | B wins | Live | A among secured |
|---|---|---:|---:|---:|---:|---:|
| None | 301 / 301 | 81.34% | 948 | 980 | 72 | 49.17% |
| Jump | 291 / 301 | 0.67% | 9 | 1,610 | 381 | 0.56% |
| Catching | 301 / 301 | 96.00% | 1,113 | 867 | 20 | 56.21% |
| Strength | 301 / 301 | 81.34% | 1,041 | 887 | 72 | 53.99% |
| Balance | 301 / 301 | 86.48% | 1,025 | 919 | 56 | 52.73% |
| Reaction | 300 / 301 | 82.64% | 965 | 968 | 67 | 49.92% |
| Jump with earlier hand preparation | 291 / 301 | 73.19% | 854 | 1,050 | 96 | 44.85% |

The symmetry denominator is 1,928 secured outcomes. Including unresolved deflections gives A 47.40%, B 49.00% and neither 3.60%. Counting A wins over all 2,000 as the target instead would miss the 48% lower bound. No coin flip assigns the live balls.

At Jump 1.0 the first contact arrives six milliseconds before hands are set at 297 ms. The two touches are still within the inclusive 10 ms grip window. Earlier preparation removes the readiness penalty, but relative speed at contact is 44.74 m/s against 42.42 m/s in the symmetric case. The scenario holds the jump timing fixed.

The crowd yielded 651, 632 and 704 wins and 13 live deflections. A 20 ms delay to one athlete's launch separated swat and catch contacts by 3 ms. Swat first gave 2,000 live balls with zero catch rolls on the original flight. Catch first gave 1,616 secure and 384 live. Swat tests check pair momentum and normal restitution per sample. Deflections use uniform opening angle up to 30° and uniform bearing. A fresh touch can play a live ball again. Stable ID orders tied first touches, then opposing catches in the window roll independently. Grip draws are proportional across successful hands, with uniform settlement if all grips are zero.

Both ends were checked at 2.99, 3, 9.99, 10, 19.99 and 20 m. Section 5 uses horizontal distance to goal centre. Scoring emits the credited actor and touch coordinates, times, band keys, aperture dimensions and crossing position. Later work supplies eligibility, including the toss and own-goal cases.

### T6 · Shots and saves

![Save percentage by distance and placement](cx/air/keeper.png)

Percent saved by speed share, pooled evenly across Catching levels and reachable placements. The last column counts reachable (speed, placement) pairs out of 140 before ratings.

| m | 60% | 70% | 80% | 90% | 100% | Pairs |
|---:|---:|---:|---:|---:|---:|---:|
| 5 | 100 | 100 | 100 | 100 | 100 | 20 |
| 10 | 61.71 | 56.86 | 63.71 | 63.42 | 62.73 | 84 |
| 15 | 46.38 | 42.89 | 39.20 | 35.98 | 33.51 | 140 |
| 20 | 46.59 | 42.91 | 39.34 | 36.07 | 33.37 | 140 |
| 25 | 47.05 | 43.36 | 39.63 | 36.43 | 33.84 | 140 |
| 30 | 47.46 | 43.72 | 39.94 | 36.60 | 34.03 | 140 |
| 35 | 48.16 | 44.18 | 40.23 | 36.98 | 34.43 | 140 |
| 40 | 49.14 | 44.89 | 40.56 | 37.01 | 34.55 | 140 |
| 45 | 49.66 | 45.62 | 41.42 | 37.64 | 34.81 | 140 |

Across 53,116 reachable rows of 61,740, 21.62% secured and 21.59% loose saves give 43.21% combined, with the 20–40% yardstick shown for context. At 5 m only four high placements at each speed have direct solutions inside the elevation range. No unsolved shot is credited as a save.

The throws are precisely placed overhands at TP 1.0, without motor noise. The idealised Keeper starts on the line at the target lateral coordinate, commits on release, tracks with both hands and stays standing. Inputs are the K10 medians of 3.048 m height, 260.6 kg mass, 3.3015 m span and 3.918 m measured reach before the CX-2 fit. Goalkeeping and Catching each sweep 0.4–1.0 by 0.1. Goalkeeping has no motor effect with the intent supplied. The lab verifies equal results across that axis. Secure probability uses the common catch law at first contact. For each contact, 256 conditional failures sample the live deflection through the common resolver, with a palm normal from hand centres to ball. The share that stays out times the failure probability gives the loose save rate. No second effort, dive, judgement or rebound attack is assumed.

### T8 · Universal dive

[42 trials](cx/air/dive.csv) cover seven Jump levels and six directions. Horizontal takeoff uses the specified 0.8 factor. The centre of mass falls from standing height to torso radius with zero initial vertical velocity. The body tilts to prone with the drop fraction and both arms extend along the body. At Jump 1.0 the 10 ft test athlete launches at 11.379 m/s, travels 3.616 m to land and reaches 5.586 m from the start with the fingertips along the dive direction. All trials land on tick 318 and get up 380 ms later. A request 1% above the envelope is rejected.

### Platform check

With optimized MSVC 19.52 the first contact test crashed in [Windows Release](https://github.com/drelenj/beastball_simulator/actions/runs/50098998663/job/154465273032). Debug passed. The exact cause remains unproven. The full optimized Windows proof uses ClangCL. The [MSVC retest](https://github.com/drelenj/beastball_simulator/actions/runs/50099762546/job/154467945241) disables optimization only in `contest.cpp` on that compiler version. The Release contract passed with that change. Its performance cost has not been measured. The Windows contract job checks the first contact and score witness. Only the GCC and ClangCL jobs check the entire grid.

### Reproduction and comparison

See [commands and interfaces](../../engine/README.md#cx-3-flight-and-hand-contests). [Cross-platform signatures](cx/air/signature.txt) encode the parsed binary64 values and text of all ten raw tables. [Stream trials](cx/air/streams.csv) cover direction, elevation, speed, catch, grip, swat and deflection. CI checks that both the observations and the recorded verdicts reproduce. A recorded MISS remains a missed design target even when CI is green.

[Python comparisons](cx/air/comparison.csv) include release and yaw laws, capacity, jump height, the earlier Keeper dive and RB-3.52 shots. Python has no same universal grip or prone-recovery law. [Flight](cx/air/reference.csv) and [impact](cx/air/impact.csv) compare equal launch states through Native's older material path and gravity. No Python number supplies a CX pass threshold.

## Proposals for the lead

* Separate the angular precision check from the disk-hit comparison. Keep the six paired reversals with two reachable aims visible when reviewing how launch speed changes the trajectory.
* For the next contest test, distinguish a fixed response delay from a choice of jump time and hand preparation. Compare the same lob under each before changing Jump, grip or readiness.
* Keep rolling resistance as a separate lab question until there is an observed stopping-distance target for this surface. Defer league save-rate calibration until athletes choose position and action.
