# Beastball | Defensive footwork

A C++20 one-on-one coverage prototype for the CX-H12 human profile. The same four offensive drills run against two defenders. **Reader** is the earlier pursuit controller with an 80% chest cue weight while square. **Cover** uses sampled position and velocity, a preferred shoulder, and different commands for giving ground, turning, running and braking. Both defenders have the same body, force limits, support cycle and observation clock within each pair.

**The clearest change is patience at the release.** In the reference run, Cover holds depth before moving backward. By 1.00 s it is moving upfield at 3.04 m/s while still facing the runner. It asks for a lateral shuffle at 1.006 s and turns to run at 1.570 s. Final separation falls from 4.89 m to 1.34 m. Removing the chest cue from Reader alone yields 3.18 m. Several parts of the new controller change together, so that comparison does not isolate a single cause.

## What the recording contributes

The references below are positions in the supplied 1 min 54 s defensive highlight edit. Pauses, replays, camera movement and slow motion make the recording clock unsuitable for measuring game velocities. The observations guide which movements to represent. The model supplies all numbers, including when to turn. The old runner scripts supply repeatable challenges. The video shows simulated paths, with no source footage or audio.

| Recording time | Visible movement | How it is used |
|---|---|---|
| 0:02.7–0:05.3 | White 24 widens against blue 14, moves across and redirects. | Start square, follow movement, then turn when the cushion shrinks. The shoulder fake comes from the earlier offensive drill. |
| 0:19.6–0:23.6 | Two defenders give ground from low stances, then rotate to follow different releases. | Allow backward travel with the chest facing the opponent. Separate the turn from the first acceleration step. |
| 0:35.8–0:37.8 | Blue 27 checks his stride and changes his facing as white 13 changes line. | Test deceleration with a full comeback from the earlier offensive set. The sharper reversal is a stress test. |
| 0:49.6–0:53.7 | White 26 pushes laterally from a wide stance, opens and runs beside blue 16. | Track a shoulder while travelling upfield. The final drill starts in trail and tests whether a head turn alone pulls the defender out of lane. |
| 1:19.8–1:22.2 | White 1 turns from a wide base to pursue black 17 through traffic. | Test angle recovery against two bends in open space. Blockers and the tackle are excluded. |
| 1:30.0–1:33.8 and 1:48.7–1:51.5 | Arm contact along the boundary and several defenders converging on a runner. | These plays require contact or help responsibility. They mark the limits of this isolated model. |

## Results

The first table gives **final centre separation in metres** for the four reference runs at rating 0.85. The last column is the closest approach with Cover at any tick.

| Drill | Length | Reader | Cover | Closest |
|---|---:|---:|---:|---:|
| Fake and release | 2.05 s | 4.89 | 1.34 | 1.34 |
| Comeback | 2.44 s | 9.94 | 8.14 | 1.09 |
| Two bends | 2.63 s | 3.94 | 2.92 | 1.00 |
| Look back | 2.05 s | 2.99 | 2.65 | 1.52 |

On the comeback, the runner reaches 5.405 m and reverses at 1.365 s. The defender reaches 9.704 m and crosses −0.05 m/s downfield velocity at 1.882 s. The two reversal thresholds differ slightly. **The defender overshoots by 4.30 m** and loses about half a second. This is a useful failure to keep in the test suite.

### Variation across starts

Each script has 54 paired starts. Shared rating is 0.65, 0.85 or 1.00. Add −0.45, 0 or +0.45 m to the nominal defensive depth and −0.35, 0 or +0.35 m to lateral position. Start the runner on either support. Each pair uses the same runner commands and trajectory. Compute each run's mean over 1 ms samples after time zero through its finish. Weight each run equally.

| Drill | Mean gap, Reader → Cover | Smaller mean | Smaller final | Time at 0.60–2 m, Reader → Cover |
|---|---:|---:|---:|---:|
| Release | 2.73 → 2.00 m | 48/54 | 53/54 | 31.9% → 48.8% |
| Comeback | 4.25 → 3.22 m | 54/54 | 54/54 | 36.8% → 39.6% |
| Two bends | 2.79 → 2.80 m | 25/54 | 54/54 | 22.8% → 23.0% |
| Look back | 2.27 → 2.39 m | 34/54 | 36/54 | 34.6% → 24.5% |
| Overall | 3.01 → 2.60 m | 161/216 | 197/216 | 31.5% → 34.0% |

**Finishing close can hide an earlier opening.** Cover finishes closer in every two-bend trial, yet its mean gap increases slightly. On straight runs with a look back, Cover spends less time in the chosen distance band. Gaze alone cannot move this defender because the controller does not receive that cue. The test checks that design choice, without demonstrating what a human would read.

The 0.60 m screen and 2 m upper boundary are exploratory. Reader passes under 0.60 m in 41 cases and Cover in 11. Keeping the 169 pairs where both stay at least 0.60 m apart, mean distance falls from 3.12 to 2.69 m and the share of time in the band changes only from 32.17% to 32.29%. There is no collision resolution. No metric here establishes a legal jam, tackle, pass denial or win rate. These are deterministic cases used in development. There is no independent player-tracking validation.

## Controller details

1. **Input.** Work in metres and seconds with +x toward the defended end and +y left as seen facing upfield. A sighting supplies x, y and planar velocity. The controller receives no receiver target, future path, route name, chest, gaze or ball. The harness supplies exact visible samples every 100 ms without occlusion or noise. At 0.85 rating, decisions are 282 ms apart and orders arrive 160 ms later. Relative position is projected over sample age plus response time plus 95 ms for a typical pending step.
2. **Square, pedal, shuffle.** Allow a stationary opponent to sit outside the 2.35 m preferred depth. Preserve the initial lateral offset up to 0.98 m. Choose backward travel if the requested depth component exceeds 1.25 times the lateral component, otherwise shuffle. Below a combined request of 0.34 m/s, hold. The chest tracks the estimated runner bearing.
3. **Open.** When the runner exceeds 2.45 m/s downfield, switch to running if projected depth is less than 0.80 m plus 0.60 seconds of positive closing speed, or if the runner exceeds the backpedal limit inside 3.35 m. Also switch if projected depth drops below 0.35 m or the runner reverses below −0.50 m/s. Keep the nearer side if lateral separation exceeds 0.42 m. A large torso turn at low speed is labelled Open. The switch to running persists for this short assignment.
4. **Match and recover.** Follow observed velocity and correct toward the selected shoulder. Tolerate small differences in depth. Add catch-up effort when trailing by over 0.70 m. Estimate increasing downfield speed from the last two decisions. Allow gaze and torso to separate. The shoulder target uses the local field axis, so sharp crossing routes can defeat it.
5. **Brake and drive.** A drop of over 1.30 m/s between decisions while the defender is moving at least 0.55 m/s faster, or observed reversal, triggers reassessment. Reduce pace for a hard turn, then drive back as the turn permits. All distances, gains and switching thresholds are tuning assumptions. Removing the extra opening lookahead alone leaves the four nominal trials unchanged, so those trials do not validate its value.
6. **Execution.** The support proxy latches heading, pace and mode for 155–230 ms. Chest and gaze can respond earlier. Only cx::move advances the body. The model does not reconstruct knees, feet, hand fighting or exact hip angles. See OFFENSE.md for the underlying support and engine assumptions.

## Running the package

From the extracted folder run `sh run.sh` with a C++20 compiler and Python 3. The two temporary executables regenerate the results. The included motion subset is from drelenj/beastball_simulator at commit 3f448c4a58c6c3c913f50965a1480e5a8d2f322d. The repository is unchanged. To use a compatible alternate checkout, set ENGINE to its engine directory. The harness assumes a 1 ms step and the bundled human standard. High-speed Beastball profiles remain untested.

- `coverage.hpp` contains the new controller. `footwork.hpp` supplies the step logic. `drills.hpp` supplies the common harness and Reader baseline. `defense.cpp` runs comparisons. `aggregate.py` produces the grouped report and verifies sensitivity to ratings.
- `results/defense_traces.csv` records every 10 ms. The r and d prefixes identify runner and defender. Speed and target pace use m/s. Angles are degrees. Phase and label describe the delivered order, which can precede a change of support. The seen and read fields give the sample and decision times in milliseconds. A value of −1 denotes initialization.
- `results/defense_summary.csv` holds reference cases and controls. `defense_pairs.csv` holds all 216 comparisons. `paired_report.txt` includes the filtered analysis. `vertical_probe.csv` checks 20 additional straight approaches from 3–7 m depth, with a −1.10 m lateral offset. `defense_checks.txt` records 27 defensive checks.
- `OFFENSE.md` and `results/checks.txt` describe the prior drills with a corrected rating sweep and 25 checks. The earlier release sweep varied the rating label while running every pair at 0.85. This version applies all three ratings. The corrected screened mean gain from the shoulder fake is 8.6 cm over 149 pairs. The 0.85 replay is unchanged.
- Run `python3 film.py replay.mp4` with Pillow, FFmpeg, libx264 and DejaVu fonts. The supplied 0.6× replay includes holds. Orange is the defender, green the runner. Arrows show travel, dark bars show shoulders, dots mark support changes, gold shows defensive gaze, and white shows the runner looking back in the last drill. Bars compare current separation at matching times within a drill. Marker sizes are symbolic.

For a match trial, connect the steering decision to the existing evidence and command scheduler. Apply reaction latency once. Reset coverage state on reassignment and let the match engine handle contact, possession and recovery. Measure legal reach and throwing windows during the route before considering a production change.
