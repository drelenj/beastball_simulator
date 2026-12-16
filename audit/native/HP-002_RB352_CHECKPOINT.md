# OWNER BRIEFING

1. **Accomplished.** FINAL5 promotes READ staging alone. The audit reconstructs all 4,407 shot releases in four PC9 and two EB8 games, plus the long own goal from a pass. The shot lab varies power, accuracy, launch, location and Keeper start.
2. **What Native can do now.** Every FINAL4 coach and random-call configuration has a FINAL5 counterpart. The offline tools distinguish aiming error, missed observations, motor decisions, contact and deflections into goal.
3. **Unproven.** Neither execution nor Keeper prototypes have been tested as match policies. The historical carry forecast covers one interval. Its terminal mapping assumes no further loss after survival. Learned probabilities, defensive answers and Over Match remain deferred.
4. **Blocking.** Frozen PC9 probabilities fail the new held-out calibration gate. No probabilities were refitted. One inherited FINAL2 contact alias still differs from its historical pin.
5. **Recommended action.** Set the intended long-shot conversion profile and define when a retreating athlete can reorient. Use the published event definitions for the next held-out probability test.

## Evidence

Built on `9e17acc3ff6c63c2ad33439a8ee94bce829c7328`. CPython 3.13.5 locally and CPython 3.13 on Actions. The tools, configuration aliases and offline outcome contract are IMPLEMENTED. TESTED below denotes measured checks only.

|Gate|Evidence|
|---|---|
|a. Full suite|PASS · [1,830 passed, 23 subtests](atlas52/suite/suite.txt), [Actions 49702005825](https://github.com/drelenj/beastball_simulator/actions/runs/49702005825).|
|b. History and defaults|[Six original rows and FINAL3_K10](atlas52/legacy.txt) match. [40 switch groups](atlas52/REFERENCES.md) replayed with invariants in [run 49694130943](https://github.com/drelenj/beastball_simulator/actions/runs/49694130943). All 27 old JSON rows retained. FINAL2_K10_RB345 has no active name. FINAL2_K10_CL retains the pre-existing historical row, while the active switch tuple replays as FINAL3_K10.|
|c. Match and lab tables|[Single command and model specification](atlas52/README.md). [Six exact replays](atlas52/witness/), [match bands](atlas52/MATCHES.md), [lab grid](atlas52/lab_cells.csv). PASS · Eight CSV and three Markdown files byte-identical on two builds. Match [replay](https://github.com/drelenj/beastball_simulator/actions/runs/49694467810), [visibility](https://github.com/drelenj/beastball_simulator/actions/runs/49698056213) and [held-out](https://github.com/drelenj/beastball_simulator/actions/runs/49694829223) records are separate.|
|d. Isolation|Pitch, course estimation and heading contrasts exist only in the isolated driver. No prototype enters the Native match switches.|
|e. Outcome definitions|[PC9 and both held-out pairings](atlas52/RELIABILITY.md), [every occupied bin](atlas52/reliability.csv). Tables produced. The historical model fails the numerical gate.|
|f. Determinism|PASS · Independent [one](atlas52/lanes1.json) and [four](atlas52/lanes4.json) worker runs agree byte for byte on four full seed-1 games (FINAL5_K10, PC7R, PC and ATLAS) and four 200-shot cells including all three forward-facing arms. The cells also agree with the distributed run.|
|g. Termination|PASS · All reference replays, match samples and 40 lab jobs finished. A long rebound in the first lab run produced a zone whistle that left subsequent trials dead. The lab now discards the port after a whistle. The exact-seed regression passes. All lab results below use the complete rerun.|

### Match flight evidence

The primary bands use range from the actual release to the centre of the attacked goal. The lead used perpendicular distance to the end line. The [depth breakdown](atlas52/perpendicular.csv) reconciles PC9 seeds 1 and 2 exactly at 60 m or farther, with 408 and 412 shots and 84 and 101 goals without a Keeper touch. By centre range those counts are 422 and 425 shots, 89 and 108 untouched goals.

|Centre range ≥60 m|PC9|EB8|
|---|---:|---:|
|Shots|1,654|773|
|Unopposed whole ball on target|1,594 (96.37%)|737 (95.34%)|
|Goals|442 (26.72%)|179 (23.16%)|
|Keeper contact, including deflections in|661|267|
|Goals with no Keeper contact|364|151|
|No moving course at decision on those goals|201|70|
|Moving course, no save intent|96|55|
|First save intent after closest passage|39|15|
|Save before or at closest passage|28|11|
|Below upright or extended hand sphere at closest point|35|12|
|Outside 3D reach but within vertical range|317|139|
|Inside sphere without contact|12|0|

The decision and geometry sections each partition the same untouched goals. Median time from release to goal was 1,383 / 1,420 ms. Where a moving course existed, median time to that first course was 1,282 / 1,282 ms. Median closest hand margins were −0.71 / −0.81 m. For shots with contact the corresponding margins were +0.50 / +0.50 m. Median delivered vertical-speed bias per untouched goal with a pre-impact comparison was +4.46 / +4.66 m/s. The same measure on shots touched by the Keeper was +0.46 / +0.44 m/s. On untouched goals the median time to the plane minus the straight-line planar reach time was +577 / +575 ms, excluding the costs of perception, turning and vertical movement. These comparisons use the observed capture time and unopposed material trajectory before any ground or player contact.

The last decision before closest passage gives a more specific account of the 364 / 151 goals without a touch. In PC9 / EB8 the Keeper had **no delivered ball belief** on 308 / 119, had no believed crossing on 29 / 22, and had a believed crossing on 27 / 10. A save recorded after passage does not establish that a timely intervention was available.

At release the Keeper faced toward his own net on 345 / 147 of those goals. On the 201 / 70 with no moving course, he faced his own net on 200 / 70. Movement updates facing at speed above 0.3 m/s in `core_src/match.py`. A stop preserves the previous heading. In `native/port.py`, an unobstructed ball outside the visual cone and beyond awareness radius produces no observation. Velocity needs two sightings. On the 201 / 70, of 2,712 / 972 captures, bodies masked 207 / 64 and the cone excluded another 1,940 / 701. With ordinary 200 ms delivery the first visible frame would arrive after closest passage on 164 / 58. Turning only the observer toward the field on those same frames reduces those counts to 0 / 0. This [visibility comparison](atlas52/visibility.csv) measures geometry. Release interrupts can deliver earlier, and acquiring sight alone does not establish a save.

[Every shot](atlas52/shots.csv) records the full sequence of intent kinds and ages, release and crossing observations, times available, reach margins and straight-run time benchmarks. [Distance × speed × pitch](atlas52/bands.csv) includes each marginal. [Every long goal](atlas52/goals30.csv) and [its bands](atlas52/goal_bands.csv) include EB8 seed 1's 45.925 m pass, parried into the passer's own goal. The Keeper made contact 693 ms after release. The own goal followed 59 ms later. No shot count includes it.

### Execution and vertical errors

The shot already has pitch error. Touch changes pitch by up to 2(1 − effective Touch) degrees with a uniform draw. Throw Accuracy controls yaw with an independent uniform draw whose SD is max(.15, 3(1 − u)) × speed/67 degrees, where u is the fraction of the .40–1.00 rating span. Shots use capped requested speed. Random speed error via Touch applies only to passes. At .70 Accuracy and .70 Touch, 54 m/s, full reserve, yaw SD is 1.209° and Touch pitch spans ±0.600°. The [execution path](atlas52/README.md#vertical-execution-path) covers fatigue, trajectory choice, clearance, jumps, touches, bounces, frame and whole-ball scoring. PC9 unopposed lateral error P10/P50/P90 from ≥60 m was −1.76 / −0.04 / +1.69 m. Vertical error was −0.23 / +0.05 / +0.49 m (exclusive sample quantiles).

### Frozen outcome probabilities

The [outcome contract](atlas52/README.md#outcome-contract-for-rb-353) preserves the old probability mass. Direct team completions include both target and other teammate. Loose wins, dead balls and boundaries are separate. Carry outcomes use the remainder of the spell from each decision. The absorbing one-contact assumption is explicit. Shot on-target for this ledger is goal plus either save class. It differs from the unopposed flight diagnostic.

|Probability|Garvian–Ala forecast → actual|Held-out forecast → actual|
|---|---:|---:|
|Direct team completion|53.23% → 31.54%|49.55% → 25.50%|
|Direct interception|0.65% → 2.69%|0.71% → 2.29%|
|Loose, opponent wins|4.24% → 20.77%|4.71% → 26.94%|
|Out on pass|0.49% → 18.72%|0.34% → 16.66%|
|Carry ends in tackle|39.34% → 21.92%|32.27% → 25.77%|
|Shot goal|47.62% → 30.96%|43.92% → 34.86%|

Pooled held-out games use Nuk’yl–Ndumba and Wibatu–Priya, seeds 1–4 each. There are 1,663 released passes, 4,471 carry decisions and 5,332 shots. Required absolute errors are ≤3 percentage points overall and ≤10 points for every decile with n ≥50. For example, the worst eligible shot-goal bin has 85.59% forecast and 27.76% realized across 407 shots. The two pairings must stay out of the next probability fit. PC9's historical public EPV predates this split.

### Seed 1, Garvian Guardians–Ala Apex

All [pins](soak/identities-k10.json) use workbook SHA-256 `6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5`. FINAL5 and FINAL5_K10 have identical switches. Previously staged configurations keep their switch order and digest. The default changed in the soak runner, both game CLIs, median lab CLI, soak workflow and lab preflight. Prior named configurations remain selectable.

|Config|Score|Trace|State|Config digest|
|---|---|---|---|---|
|FINAL5 and FINAL5_K10|68–141|`52ff11dcb30ae42eef859397cb3e7958b19eb9d909eaa9e5728296154d6b98b2`|`4d47381c1ed98553460f87b62c6a62853053a96217729af9ede900e76866a473`|`19c069e3024005f14adcc85e66f46834c011128c5022440e11131ee3fcf753ea`|
|FINAL5_K10_PC7R|75–107|`0b8f3a1e7e8f3fadd32903d5a03c0f81f8b9f3ebf45b45b4a79f41e2481453d5`|`3f4a809911c2f4ef3e850374749be40f8b0bba4a67aa8d6a57e569957c151c10`|`9b6cfa700b4ce642e028b955df97b7471b12ac5f96d5577f5243b870493f32c4`|

## Proposals and controlled results

The [isolated lab](atlas52/LAB.md) and [full cell output](atlas52/lab_cells.csv) cross nine independent power/accuracy pairs, ten ranges, two bearings, half/full power, three trajectories and two Keeper starts. Each of 2,160 cells has 200 shots per arm. [Flight trials](https://github.com/drelenj/beastball_simulator/actions/runs/49701510249) and [orientation trials](https://github.com/drelenj/beastball_simulator/actions/runs/49701510254) use the same seeds. All had launch solutions.

**Orientation.** Retain the last heading of a retreat, then compare the same starts facing the field. The proposed change is to resume looking upfield when set. This isolates the initial gaze, without adding reach, speed, visual angle or a new decision rule. It does not simulate a turn in a live match.

**Pitch.** Add a second independent draw with the same width as yaw to launch elevation after Touch, preserving speed. The existing fatigue-adjusted Throw Accuracy and release speed would determine the width. The lab holds reserve at full.

**Course.** Use the public drag and gravity to advance a measured interval-average velocity by half its observation interval. This is a separate perception experiment. It changes no body quantity.

Conversion percentage ± conditional simulation SE in percentage points. These are low and mid trajectories, 28,800 trials per arm per range. Returning and field-facing starts differ only in heading. Pitch and course each use the field-facing start. No combined prototype was tested.

|Range m|Returning|Field-facing baseline|Added pitch|Course correction|
|---|---:|---:|---:|---:|
|60|23.24 ± 0.22|16.46 ± 0.21|13.06 ± 0.19|19.22 ± 0.21|
|70|20.35 ± 0.22|16.42 ± 0.21|13.62 ± 0.19|19.72 ± 0.21|
|80|20.61 ± 0.22|16.47 ± 0.21|14.33 ± 0.19|20.15 ± 0.21|
|90|20.59 ± 0.21|18.01 ± 0.21|14.67 ± 0.19|20.59 ± 0.22|
|100|22.51 ± 0.21|20.23 ± 0.22|16.89 ± 0.20|25.39 ± 0.23|
|60+|21.46 ± 0.10|17.52 ± 0.09|14.51 ± 0.09|21.01 ± 0.10|

For these shots at 60 m or farther, Keeper positioning changes the comparison. At the positioning target, returning and field-facing conversion was 26.62% and 14.97%. At the centre of the goal line it was 16.30% and 20.07%. Unopposed on-target rates across both starts were 69.25% before and 59.70% with added pitch. No low or mid trial reached the observation limit.

High-branch conversions at 60 m or farther were 8.45%, 8.46%, 5.63% and 8.08% in the same order. These measure goals by 30 s. Across all ten ranges the 30 s limit applied in 14,930, 14,952, 22,776 and 14,956 of 144,000 lob trials per arm. The added-pitch arm also had 2,154 zone whistles. The cell table identifies these separately from balls at rest. The grid weights are experimental, independent of the shot mix selected by PC9 or EB8.

## Questions for the owner and designer

* What conversion profile should count as an ideal 4-point attempt? PC9 shots at 60–69, 70–79, 80–89 and 90–99 m converted at 24.77%, 29.17%, 34.35% and 30.28% in these four games.
* Should an athlete who stops moving retain his travel heading or turn to survey the field? The orientation contrast above uses stationary starts. It does not establish turning time.
* Should the long-shot target include high-branch lobs? Match execution currently solves the lower branch only.
