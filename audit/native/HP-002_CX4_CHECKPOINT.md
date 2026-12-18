# OWNER BRIEFING

1. **Accomplished.** CX-4 gives each athlete a separate, delayed picture of the field. The coach can send timed plays, changes and alternatives to the team.
2. **Available now.** The engine models what athletes see, forget, predict and learn. It enforces the radio window, hurry-up, and the Game, Drive and Snap Clocks.
3. **Unproven.** A sudden unseen cut leaves a forward prediction error. The engine has a decision stub. Contact outcomes, actual choices and coaching policy remain later work.
4. **Blocking.** P5 needs lead review of the difference between uncertainty and observed cut errors. No other design blocker surfaced.
5. **Recommended action.** Review the cut evidence and the landing estimator below before using forecasts to choose actions.

## Evidence

**DESIGN COMPLETE** under [part 3a](cx/IDEAL_SPEC_part3a.md) and the [amended rulebook](../../BEASTBALL_RULEBOOK.md) from `claude/hp002-audit` at `09580f029`. **IMPLEMENTED** and **TESTED** from `codex/cx-3d` at `44d1525516efd73092e8f6a3b63ca9f677e635eb`. The tests cover this layer through the decision input. No match calibration was performed.

| Gate | Evidence |
|---|---|
| Python | PASS. [1,830 tests and 23 subtests](cx/perception/python-suite.txt). No changes under `native`, `b1` or the reference directories. Matched 100 snapshot hashes, 100 apertures and 4,400 zone cases. |
| C++ | Six Release CTest targets passed. |
| P1–P4 | PASS. [Sight](cx/perception/sight.csv), [sensing](cx/perception/sensing.csv), [build](cx/perception/build.csv), [landing](cx/perception/landing.csv), [memory](cx/perception/memory.csv). |
| P5 | PASS for the law and straight runs. MISS for realised errors after blind cuts. [All 70 comparisons](cx/perception/forecast.csv). |
| P6 | PASS for [practice and league priors](cx/perception/priors.csv), [event updates](cx/perception/posterior.csv) and the view scan. |
| P7–P9 | PASS. [Rule witnesses](cx/perception/witness.csv), [audibles](cx/perception/hearing.csv), [signal learning](cx/perception/signals.csv), [hidden-state test](cx/perception/boundary.csv). |
| P10 | [Five trials](cx/perception/cost.csv), [per-athlete hashes](cx/perception/stress.csv). |
| Standards | PASS. 198 sourced values, 36 section 13 rows, 84 rule keys. The protected two minutes are in §10.1 only. Their value is sourced there in the standards file. |
| Linux, Windows and CI | Linux GCC and Windows ClangCL reproduced the [CX-4 signatures](cx/perception/signature.txt) in [run 50199980031](https://github.com/drelenj/beastball_simulator/actions/runs/50199980031). [Branch runs](https://github.com/drelenj/beastball_simulator/actions/workflows/cx.yml?query=branch%3Acodex%2Fcx-4) include the follow-up route and boundary checks. |

[Lab verdicts](cx/perception/gates.csv) · [Reproduction](../../engine/README.md#cx-4-perception-and-mesh) · [Lab sources](../../engine/tests/perception) · [13 signatures](cx/perception/signature.txt) · [Python comparison](cx/perception/python.csv). The signatures use IEEE doubles and hash the raw optical draws before the lab-only inverse bearing calculation. Timing is excluded. Python has no equivalent to the new play channel or ability posterior.

## P1–P4 · Sight, sensing and memory

| Rating | Half-cone | Radar m | Tracks beside ball | Retention s | Drift at 1 s, expected / observed SD m |
|---:|---:|---:|---:|---:|---:|
| 0.4 | 66° | 7.398 | 18 | 1.7668 | 1.397 / 1.392 |
| 0.7 | 78° | 9.864 | 20 | 2.1454 | 0.904 / 0.902 |
| 1.0 | 90° | 12.330 | 22 | 2.5240 | 0.411 / 0.413 |

The [sensor](../../engine/src/sight.cpp) uses the anatomical eye in world coordinates, including platform elevation and dive tilt. It checks each of three rays against segment capsules. The tall player behind the shorter player returned only head and upper torso. The shorter hidden body and blocked ball were unseen. An Archer sighted a player at 85 m and lost him on turning away. Build estimates require a complete three-point sighting. Radar contacts have colour and motion, no identity, and are replaced each frame.

The test swept seven Clarity values, six distances from 5 to 80 m and three gaze offsets with 16,000 independent readings per cell. Largest SD discrepancies were 1.56% bearing, 1.25% range, 1.69% falling velocity and 1.84% build. The largest absolute standardised mean was 3.06 across the 378 position and motion checks. The per-cell screen was five SEs, with a separate three-SE check on the pooled landing estimates. The velocity comes directly from one noisy frame, including after a 500 ms gap. Delivered variances use measured positions and velocities to avoid encoding true distance or speed.

Each player has a seeded phase and receives each frame 63 ms later. The [memory model](../../engine/src/beliefs.cpp) uses diagonal position and velocity covariances. Memory advances lazily to decision time with independent drift increments and age-dependent prediction variance. Capacity rounds to the nearest track. Eviction uses sighting time with stable ID ties. The live ball survives ordinary expiry. The maximum drift SD discrepancy was 1.42%.

### P3 · First landing, 48,000 throws

| Axis | Direct propagation, mean ± SE m | Corrected estimate, mean ± SE m |
|---|---:|---:|
| Along flight | +0.138 ± 0.033 | +0.002 ± 0.033 |
| Across | −0.010 ± 0.015 | −0.010 ± 0.015 |

The four techniques were observed from two angles at 5, 20 and 40 m. [Pooled errors](cx/perception/landing_pool.csv) are estimate minus truth. Direct propagation showed a 4.24 SE forward residual. The separate landing query estimates the curvature correction by perturbing each position and velocity component by ±1 estimated SD, applying the existing flight law and subtracting the estimated second-order bias. The largest landing SD deviation was 2.62%. This calculation uses the observed state alone and leaves the ball trajectory unchanged. The on-demand landing query is outside the P10 timing.

## P5 · Forecast uncertainty and blind cuts

Each run starts at 8 m/s. The same evidence precedes continuing straight or cutting immediately 90° to either side using the CX-2 motor. The athlete has no cue of the future cut. The controller supplies identical turns for every observer. Positive forward overrun below means the forecast travelled farther than the runner.

| Horizon | SD at Anticipation 0.4 / 0.7 / 1.0, m | Observed lateral SD m | Forward overrun m |
|---:|---:|---:|---:|
| 0.1 s | 0.155 / 0.105 / 0.055 | 0.117 | 0.012 |
| 0.5 s | 3.876 / 2.630 / 1.384 | 2.452 | 1.300 |
| 1.0 s | 15.505 / 10.521 / 5.538 | 6.451 | 5.287 |

The reported uncertainty matched §3 in 70/70 cells. Straight-run and mean lateral errors were below 10⁻¹⁰ m. The realised lateral SD of this pair of cuts fell within 10% of the uncertainty in 11/70 cells. A constant-velocity mean produces the same prediction from identical evidence, while the rating changes uncertainty. The paired cuts therefore have a common forward residual. The CTest pass covers the formula and symmetry. It does not certify calibration against cuts.

The teammate prior follows successive timed route segments, bounded by believed speed. Opposing motion cancels the route prediction. No future action or opponent plan enters it.

## P6 · Learning

[League fit](../../engine/tests/build_priors.py) uses all 712 workbook rows, population SD and a centred least-squares regression on height, anatomical standing reach and mass. [Standards](../../engine/rules/physical-v1.txt) include the eight fitted relations. Rebuilding them reproduced the file. Grip uses CX-3 one-hand grounded grip units pending the contact model. Fixed teammate practice errors had SD within 0.95% of the requested quarter spread over 20,000 draws per trait.

| Observed trait, m/s | Prior | Fixture truth | Estimate at 100 events, Instinct 0.4 / 1.0 |
|---|---:|---:|---:|
| Sprint | 17.97 | 19.58 | 18.80 / 19.06 |
| Arm | 54.34 | 59.18 | 58.20 / 59.09 |
| Catch v50 | 51.70 | 55.74 | 55.40 / 55.51 |

Each update integrates a tempered likelihood over the current Gaussian and retains two moments. Treating overlapping sprint limits independently drove the first low-Instinct fixture to 21.40 m/s. Sprint and release records now replace the preceding nested lower bound and repeated identical evidence leaves the posterior unchanged. A catch or drop applies the catch law integrated over perceived relative speed. The fixture supplies observable event types. Grip has an evidence hook pending part 3b.

## P7–P9 · MESH and public rules

* [Clock and radio witnesses](cx/perception/witness.csv) show each instant and remaining time. The play, adjustment and four preloads finished at 3, 4.5, 6.5, 8.5, 10.5 and 12.5 s. A fifth preload was refused. A message finishing exactly at 15 s was lost. A simultaneous hurry-up invalidated both teams’ completions. Only the designated receiver could declare it. Both teams saw the closure.
* The tests cover an early ordinary snap, legality and ball-set checks, the protected 120 s boundary, timeout reset, live-only drive time, continuation through a tackle, drive expiry, delay warning then minor, and a toss without a radio window. The fixture supplies formation legality. Designation uses availability and a straight sprint ETA from rest, with a stable ID tie-break.
* In 40,000 audible trials per distance, reception at 15, 20 and 24.7 m was 89.28%, 68.61% and 50.09%. All calls through 12.35 m arrived and none beyond 24.7 m arrived. Speech took 190 ms. Hand signals used a clear upper torso in the cone and the 63 ms visual delay. Hearing a word does not disclose the opponent’s assignment.
* Each opponent starts with equal categorical counts. The scenario provides a subsequent observable meaning for learning. After 40 consistent examples the probability assigned to it was 78.38% at Instinct 0.4 and 83.67% at 1.0. Interpreting arbitrary game footage remains outside the fixture.
* The [boundary scan](../../engine/tests/prism_report.py) follows view types and permits exact attributes only for self. The integrated paired test changes hidden opponent abilities, position, mass, cue and route, changes a teammate’s hidden Catching after practice, and reverses input order. It checks 5,001 ticks and all 27 scheduled stub choices.

## P10 · Cost

Five seeded Release runs pinned to one AMD EPYC 9V74 core averaged **2.891 ± 0.076 s** per 30 s possession, **96.36 µs per 1 ms tick**. Median 2.927 s. Every run reproduced all hashes. The requested stress fixture has 28 stationary athletes, 30,000 ticks and 4,452 choices. A legal game fields 26 athletes including the two Archers. The timing includes sight, memory, clock processing and the stub. It excludes match physics, full decisions and coaching. Rejecting rays outside a sphere enclosing all segment capsules reduced an earlier single run from 16.83 s to 2.76 s with identical outputs on that build.

## Proposals for review

1. Budget 125 µs per tick, or 3.75 s per possession, for this fixture on comparable hardware. Re-measure with moving occluders and actual decision workloads before setting a match budget.
2. Keep the cut residual visible. Specify the information available before a cut and its frequency in a representative sample before judging calibration against that sample. The straight and immediate-cut cases start from identical observations.
