# OWNER BRIEFING

1. **Accomplished.** Implemented two independent switches, gaze and pitch_error. Replayed the historical presets, sampled 12 matches and repeated the RB-3.52 shot grid. FINAL5_K10 remains the default.
2. **What Native can do now.** Ground athletes can turn their attention independently of travel. A stopped athlete can reorient his body. Throws can carry independent accuracy error in both angular dimensions.
3. **Unproven.** The four paired games do not measure league effects. The isolated lob is outside the live throw search. Observation errors below are conditional on untouched goals.
4. **Blocking.** No execution blocker. Long-shot targets and the voluntary head-turn rate have no owner calibration. Learned probabilities, defensive answers and Over Match remain deferred.
5. **Recommended action.** Review the measured visibility, timing and shot distributions before defining the next course-estimation test. Keep the RB-3.52 held-out pairings reserved.

## Evidence and gates

Base `0eeb037a0207de4a69d38304564e91da8fd63805`. **IMPLEMENTED** on the two named switches. **TESTED** on the checks below. The perception proposal has no runtime implementation.

|Gate|Evidence|
|---|---|
|a. Full suite|PASS · [1,844 tests and 23 subtests](atlas53/suite/suite.txt) in 914.70 s with CPython 3.13. [Actions run 49720807292](https://github.com/drelenj/beastball_simulator/actions/runs/49720807292).|
|b. History|PASS · All 50 previous K10 rows preserved. [Replayed](atlas53/pins/) all 40 historical active switch groups and two new ones. The [seven legacy checks](atlas53/legacy.txt) match RB-3.52 byte for byte. Archival exceptions remain as [documented](atlas52/REFERENCES.md).|
|c. Attention and execution|PASS · [14 focused tests](../../native/rulebook/test_rb353.py), including mirrored rest and route cases, reaction timing, turn limits, retained occlusion, identical evidence and the RB-3.52 error draws.|
|d. Tables|PASS · [Visibility, sightings, match and flight tables](atlas53/MATCHES.md) and [all lab arms](atlas53/LAB.md). Both reports and seven CSV files reproduced identically on two offline builds.|
|e. Determinism|PASS · [One worker](atlas53/lanes1.json) and [four workers](atlas53/lanes4.json) produced identical files for both new presets, seeds 1–2, and four grid cases with five replicates per arm.|
|f. Termination|PASS · 12/12 match samples final with invariants passed. All reference replays finished. All 1,728,000 trials accounted for including the prescribed 30 s lab limit.|
|g. Timing|Wall seconds per game including observers, mean ± SE. PC7R 314.60 ± 51.96, GZ 358.95 ± 33.69, GZP 302.49 ± 20.10. Runner allocation varied.|

### Comparison

Garvian Guardians vs Ala Apex, paired seeds 1–4. PC7R is FINAL5_K10_PC7R, GZ adds gaze and GZP adds gaze plus pitch error. All four PC7R games reproduce their earlier scores, traces, states, official records and named boxes. The [sample](atlas53/games.csv) uses mean ± SE across games. Counts below are per team per game.

|Measure|PC7R|GZ|GZP|
|---|---:|---:|---:|
|Points|97.38 ± 12.32|76.88 ± 4.66|78.62 ± 4.31|
|Possessions|111.75 ± 2.78|104.62 ± 1.56|107.25 ± 4.96|
|Interceptions, box|25.00 ± 1.37|23.75 ± 1.09|22.25 ± 1.98|
|Loose won by releasing team|34.75 ± 0.97|35.62 ± 1.55|38.25 ± 2.22|
|Loose won by opponent|18.75 ± 1.49|20.12 ± 1.16|20.25 ± 1.16|
|Loose without control before stop|7.12 ± 1.55|13.00 ± 1.77|9.62 ± 0.24|

Paired points differences were −20.50 ± 10.02 for GZ minus PC7R and +1.75 ± 6.41 for GZP minus GZ. Live shot goals pooled over the panel were 188/438, 159/466 and 167/469. No shot reached the 60 m distance band. [Turnovers by type, pass completions by 5 m, shot conversion by 10 m and paired differences](atlas53/MATCHES.md) distinguish direct catches from next control by a teammate after a loose ball. The official box includes restarts.

|Ball outside both cone and radar, % of live time|PC7R|GZ|GZP|
|---|---:|---:|---:|
|All ground athletes|23.40 ± 0.16|7.79 ± 0.24|7.63 ± 0.20|
|Carrier|0|0|0|
|Route|33.56 ± 1.50|3.26 ± 0.40|2.74 ± 0.30|
|Man defender|17.93 ± 0.53|24.95 ± 0.82|24.22 ± 0.96|
|Zone defender|44.59 ± 1.88|7.44 ± 0.91|6.04 ± 0.54|
|Keeper|43.35 ± 1.56|0.46 ± 0.08|0.42 ± 0.08|
|Loose chase|2.63 ± 0.36|4.56 ± 0.21|4.62 ± 0.10|

The geometric measure allows overlapping states. [First sightings](atlas53/sightings.csv) require an unobstructed capture. Conditional delays in milliseconds from release to that capture exclude unsighted flights. The [full table](atlas53/MATCHES.md) gives those denominators.

|First sighting, ms|PC7R|GZ|GZP|
|---|---:|---:|---:|
|Pass, eventual same-team receiver|154.95 ± 6.81|110.67 ± 4.21|110.96 ± 1.84|
|Pass, defender making contact|228.00 ± 11.40|154.92 ± 9.63|148.30 ± 10.70|
|Shot, Keeper|132.14 ± 3.60|102.10 ± 0.27|99.24 ± 0.68|
|Shot, defender making contact|131.93 ± 9.17|107.64 ± 4.51|115.64 ± 6.83|

The match and historical jobs were 49720554275 and 49720554357. Run 49720807542 supplied the final GZP games and reference after including restart pitch. The grid ran in 49720347085. Collector 49727298111 gathered these records. [Verification](atlas53/verify.py) independently joins each arm to the pinned seed and the new arms to the local CPython 3.13.5 lane comparison.

### Controlled shots

[All 2,160 cells](atlas53/lab_cells.csv) use 200 matched trials each in four conditions. Each row below covers 60–100 m. The two lower arcs have 144,000 trials per row, the upper branch 72,000. Conversion includes goals redirected in by the Keeper. The four reasons partition [67,516 untouched goals](atlas53/untouched.csv) across all three arcs.

|Initial heading and switches|Lower arcs goal % ± SE|Lob goal % ± SE|No moving belief|No believed crossing|Late intent|Reach|
|---|---:|---:|---:|---:|---:|---:|
|Field, gaze|17.23 ± 0.09|8.35 ± 0.08|0|511|88|16,693|
|Field, gaze + pitch|14.30 ± 0.09|5.48 ± 0.07|0|302|52|13,838|
|Own net, gaze|20.05 ± 0.10|8.30 ± 0.08|2,387|1,204|372|16,758|
|Own net, gaze + pitch|15.29 ± 0.09|5.52 ± 0.07|839|556|344|13,572|

“No believed crossing” uses moving course without a save choice as a proxy. “Reach” means a save instruction existed by closest passage and includes execution timing. No lower trajectory reached the time limit. In row order, 5,087 / 9,510 / 5,082 / 9,506 long lob trials reached 30 s. The pitch arms each include 1,369 zone whistles. [RB-3.52](HP-002_RB352_CHECKPOINT.md) lower-arc results at these distances were 17.52% field-facing, 21.46% returning, and 14.51% field-facing with the pitch prototype.

[Velocity estimates](atlas53/velocity.csv) compare delivered velocity against truth at the same capture time. The 740,869 distinct estimates include those first used after closest approach. The following subset uses estimates available by passage, pooled over both headings and both error settings. Each entry gives the number of estimates and the mean vertical error in m/s. The [full distribution](atlas53/LAB.md) includes all axes, absolute errors, single observations, intervals and goal-level percentiles.

|Sightings|Gap ms|Lower arcs n / bias|Upper n / bias|
|---|---|---:|---:|
|3–5|1–100|33,471 / +0.370|14,263 / +0.531|
|3–5|101–200|32,803 / +0.964|13,854 / +0.985|
|3–5|>400|11,422 / +2.710|4,676 / +3.061|
|6+|1–100|197,145 / +0.462|405,675 / +0.485|

The first ever sighting carries zero estimated velocity. At lower-arc untouched goals starting toward the field with gaze, the last moving estimate's vertical error P10/P50/P90 was −0.17 / +0.53 / +1.19 m/s. Starting toward the net it was −0.14 / +0.63 / +2.84 m/s. These are selected lab outcomes. PC9 used different attempts and environments.

### Anatomy and motor assumptions

|Quantity|Value and source|
|---|---|
|Moving body|Unchanged travel heading above 0.3 m/s, from the Native C3 kernel.|
|Head plus torso range|±110° at individual maximum speed, widening to ±180° at 0.3 m/s and below, per the lead brief. Linear transition in speed fraction is a builder assumption.|
|Voluntary head turn|360°/s, a universal engineering assumption of one half-turn in 0.5 s. No empirical human limit was supplied. Changing body heading can mechanically carry the head back into its admissible arc.|
|Slow body turn|Below 0.3 m/s, 360°/s × effective Agility, reusing the voluntary ceiling. At .70 this is 252°/s.|
|Start delay|Existing PRISM Reaction interval, 300 ms × (1 + .4 × (.70 − Reaction)), rounded to milliseconds. A later decision does not postpone an earlier request.|

The chosen option supplies a point from the athlete's own view. A mark can take priority. Otherwise a player off the ball normally attends to the ball or its holder. A public field-centre fallback provides a stationary reference when no cue or job is available. Vision and Awareness ratings keep their original effects. Archer platforms retain their existing sensing. Pitch error preserves speed and uses an independent uniform draw of half-width √3 × fatigue-adjusted accuracy base × release speed / 67 degrees, after the existing Touch and yaw draws. Procedural restart passes also get this draw once per command. [Methods, definitions and reproduction commands](atlas53/README.md).

## Seed 1 references

Pinned in [identities-k10.json](soak/identities-k10.json) on the 10 ft workbook.

### FINAL5_K10_PC7R_GZ

Garvian 69–61 Ala.

- Trace `0803c1275117d2066370334599018fdc4b3de7a3cf54a22b7e932825c1790108`
- State `6f6bc493a9d9ed3ca56a33559759aa91064e41eb7813258346091fe15bdf4506`
- Config `a2fcfe49b75928b49fcd6cd08f52a4964f9396253ae2fd578ab9bc6a02610a12`

### FINAL5_K10_PC7R_GZP

Garvian 69–102 Ala.

- Trace `fb821be4607b4e34267107e1fd535db94ee69fab84760ced728ef1dcbecf6fcb`
- State `d5d76cb8428f03aa87cfef7cf7a351e9219f575689a595f4f621f33d0c0b1344`
- Config `6e5186f33fb41658321bea0d73263eccac9787169187e1e0c34d0af18ea0e121`

## Proposal and open questions

**Perception experiment, proposed only.** Native estimates velocity from two noisy positions in [port.py](../../native/port.py). During free flight the difference quotient averages over the gap. With gravity alone it exceeds the final vertical velocity by 9.81 × gap in seconds / 2, or about 0.49 m/s at 100 ms. Drag, bounces, missed observations and selection of goals also matter. Test a fit of the public ball trajectory to consecutive delivered observations, weighted by the observer's measurement uncertainty and real capture intervals. Infer velocity at the latest observation, then propagate to decision time. Treat one sighting as unknown velocity and restart the fit on observed discontinuities such as a release or bounce. Use the same estimator for all athletes. Measure error over **all** shots, split by sighting gap and contact, before measuring conversion. The earlier single gravity correction recorded 21.01% against 17.52% on the field-facing lower arcs.

* **Owner.** Which long-range target should govern the controlled grid, and should it distinguish initial heading? Lower-arc GZP conversion at 60 m and beyond was 14.30% facing the field and 15.29% facing the net.
* **Designer.** Should mark tracking retain priority when a ball cue is present? Man coverage time outside both channels changed by +7.02 ± 0.74 percentage points with gaze, alongside −37.16 ± 2.70 in zone coverage.
* **Designer.** What motion data should calibrate the voluntary turn ceiling? On the lower arcs with gaze the initial net-facing condition had 2,387 untouched goals without a moving estimate by passage and the field-facing condition had zero.
