# Beastball | Footwork from film

An isolated C++20 experiment using the CX-H12 human movement model. The question is whether a receiver can make a defender move one way and then accelerate the other way under the same physical limits. The simulation gives neither player a separation bonus.

## What mattered in the release

At 0.40 seconds of simulated time the runner's torso points 53° left while travel points just 9° left. When the runner asks to cut back, the legs must finish the current step. The defender sees earlier movement through a delayed sample and has to spend part of the next step undoing that commitment.

In the 3.1 m alignment, the fake **buys 27 cm at one second and costs 18 cm at closest approach**. A receiver choosing a route on separation alone could run directly into contact before the throwing window opens.

| Release experiment | Closest centres | Gap at 1.00 s |
|---|---:|---:|
| Shoulder fake, defender weights chest at 80% | 0.703 m | 1.461 m |
| Same leg requests, no extra shoulder turn | 0.879 m | 1.188 m |
| Same fake, defender reads measured velocity only | 0.922 m | 1.201 m |
| Same fake, runner starts on the other support | 0.600 m | 1.386 m |

The gap is Euclidean distance between player centres. The 0.60 m screen below is a provisional diagnostic. A defender can reach well beyond it. No outcome here establishes a clean release, tackle, completed catch or scoring advantage.

## What the recording supplies

Times refer to the supplied 2 min 26.8 s screen recording. These are qualitative annotations of visible events. The edit contains slow motion, holds, changes of angle, camera tracking and zoom. For example, the frames at 2:00.40 and 2:00.73 show essentially the same pose. Recorded seconds cannot be treated as a uniform game clock. No calibrated camera, player tracks or measured ground forces were available. Direction is normalized so upfield is up in the replay. Angles, cue weights, speeds, step timing and distances are experimental inputs or outputs.

| Recording | Visible sequence | Representation |
|---|---|---|
| 0:07.70–0:09.70 | White 9 shortens the approach and dips. At 0:08.70 the runner is screen-right of black 11. By 0:09.20 the ordering has reversed. The defender widens to recover. | A short stem, a shoulder cue, a counterstep and acceleration. The defender gets observations only. |
| 0:36.40–0:38.40 | White 5 leans back across red 22. The defender spreads his feet and reaches as the runner exits. | Second example of a change of leverage. A reach or stumble would require the contact layer. |
| 0:54.45–0:56.45 | White 18 and blue 13 run together. The receiver gathers as the defender continues through the break and goes down. | Early braking into a tight return. The drill examines overshoot and omits the fall and catch. |
| 1:01.30–1:04.63 | Blue 10 gets past white 21, runs on and leans again near the boundary. | Two connected changes of heading with continuous forward progress. |
| 1:39.30–1:41.70 and 2:01.40–2:03.40 | Defenders make upper-body contact before the receiver clears. | Important counterexamples to declaring an automatic win. A future contact-enabled run should test these separately. |
| 2:22.45–2:24.45 | Purple 18 runs past white 33 while turning his head back up the route. | Independent gaze command. Actual eye direction cannot be recovered from the broadcast. |

The film informs the order of actions. There is no frame-for-frame fit or held-out tracking validation. The four scripts prescribe short movement intentions. Positions, velocity, timing of the turn and separation come from the simulation.

## Other drill results

- **Comeback.** Both runs begin at 7.6 m/s and aim for a break near 5 m. Planning the brake one step ahead gives 5.405 m maximum downfield travel versus 9.123 m when waiting for the break. Forward velocity changes sign at 1.365 s versus 1.735 s. Lateral room, contact and a live sideline are outside the drill.
- **Linked bends.** Starting at 7.8 m/s, the runner reaches a minimum of 6.595 m/s and finishes the second bend moving across the original lane direction. That is 84.5% speed retention at the low point.
- **Glance.** A 130° gaze request leaves the runner on the same line for 15.14 m. The independent gaze capability already exists in CX.

## Sensitivity to the defender

Correction in this package — the first edition labelled rows with three ratings but simulated the release sweep at 0.85 throughout. This edition passes each rating to both actors and the reader. The reference trials and video at 0.85 are unchanged.

216 matched pairs vary shared rating (0.65, 0.85, 1), starting depth (2.2, 2.65, 3.1, 3.55 m), lateral offset (−0.45, 0, 0.45 m), first runner support and defender weighting of the chest cue (0, 0.4, 0.8). The paired control follows the same requested leg plan with chest and gaze aligned to the initial stem. Torso orientation affects available running speed in CX, so even an observer ignoring the chest can see a small path difference.

Across all 216 pairs the mean extra gap at one second is 8.2 cm. Excluding 67 pairs where either trial passes within 0.60 m leaves 149 pairs. The mean gain is 8.6 cm. In 59 pairs the gain exceeds 5 cm, 87 are within ±5 cm, and three lose more than 5 cm at that instant. **15 of the 149 also lose more than 5 cm of minimum clearance.** The screening rule changes the sample and does not resolve contact.

| Chest weight | Pairs retained | Mean extra gap at 1 s |
|---|---:|---:|
| 0% | 50 | 0.8 cm |
| 40% | 51 | 10.3 cm |
| 80% | 48 | 14.9 cm |

These are deterministic sensitivity cases with one pursuit policy. The stronger response at higher chest weights reflects an assumption in that policy. It cannot establish how often actual defenders read the shoulders or how often fakes succeed.

## Controller and integration

The included engine subset comes from drelenj/beastball_simulator, branch codex/cxh-12, snapshot 3f448c4a58c6c3c913f50965a1480e5a8d2f322d. It contains the existing motion source, its four headers and physical-v2.txt. The experiment is separate from the repository and leaves CX movement unchanged.

1. **Intent.** Supply desired travel heading, pace, chest, eyes and mode in SI units and radians. Use one Steps instance per athlete. Call Steps::command once per 1 ms ground tick, then pass the returned command to cx::move exactly once. Ground intent is the only layer added by footwork.hpp.
2. **Support.** Latch heading and pace for 155–230 ms, interpolated by current speed as a fraction of top speed. Alternate support at each renewal. A turn toward the support side beyond 8° gets 58% of available steering for that step. A 180° tie turns away from the support. These three technique settings are provisional. The support clock discretizes intent, while CX applies continuous force limits. It does not resolve ankle geometry or identify actual footfalls.
3. **Body.** Chest and gaze can update between steps. CX owns angular rates, the shared braking and turning budget, speed response and position integration. The controller never assigns velocity. The reference card sets all ratings to 0.85, using the human standard's mean height, mass and reach with arm span assumed equal to height. Dimensions are initialized for compatibility. Ground motion here depends on the rating maps.
4. **Brake.** The approach pace ceiling is the lesser of cruise pace and √(entry² + 2 × braking × max(0, distance − speed × step duration)). This approximation applies on the straight approach. The force envelope can extend the actual stopping distance during a turn.
5. **Read.** The lab observer samples every 100 ms. At 0.85 rating it decides every 282 ms and acts 160 ms later. It estimates lateral displacement over 0.38 s using a blend of sampled lateral velocity and chest direction while square. It switches to velocity pursuit after the runner passes. This is an experimental defender with perfect visibility at capture. In the match engine, use existing sight, beliefs and scheduling. Do not apply this delay a second time.

For a match trial, let the route motor supply the desired pace and exit heading, retain existing head control and yield to the existing contact, juke, landing and dive logic. Avoid charging two turn penalties for the same plant. Compare to the current routes-only control, then score first legal touch, minimum clearance before release, open passing time and arrival error. These drills cannot establish a match advantage.

### Historical high-speed check

The older Beastball Locomotion v3.5 Fluid Cuts report describes 90° turns at 33, 55 and 89 mph. Those entries are about 14.75, 24.59 and 39.79 m/s. The CX human profile used here reaches a nominal top of 10.3 m/s even at rating 1.0. All three entry speeds exceed that profile. The older turn targets and 100 mph benchmark remain untested. A high-speed trial would need the appropriate physical standards and separate calibration of the support clock.

## Reproduce

From the extracted directory on Linux or macOS with a C++20 compiler, run `sh offense.sh`. The executable is temporary. The script regenerates the CSVs and exits with failure on any failed check. To test against another compatible engine tree, use `ENGINE=/absolute/path/to/engine sh offense.sh`. A changed engine or physical profile may change results. The harness requires a 1 ms tick.

- **footwork.hpp** contains the reusable controller. **drills.hpp** contains the reader and drills. **lab.cpp** runs the sweep and tests.
- **results/checks.txt** records 25 checks. They cover deterministic repeats, mirrored runs, proximity diagnostics, response time, control isolation and physical behavior. These checks apply to the harness only.
- **results/traces.csv** records every 10 ms. Runner columns begin with r and defender columns with d. Positions are metres, speed and target are m/s, angles are degrees. The positive x axis is downfield. Positive y points left. Support +1 means left and −1 means right. At t = 0 the initial support has yet to be latched.
- **results/summary.csv** records extrema at 1 ms resolution. A reversal time of −1 means downfield velocity never became negative. **results/paired.csv** contains all paired trials. **results/sweep.txt** gives the aggregate.
- **offense_film.py** optionally renders the silent replay via Python 3, Pillow, FFmpeg with libx264 and DejaVu fonts. Run `python3 offense_film.py replay.mp4`. The supplied video uses Inter and Barlow Condensed where available. Playback uses 0.6× simulation speed with holds. Coloured arrows show travel, the dark bar shows shoulders, gold shows the runner's gaze, trail dots mark support changes and the lower plot shows speed. Marker size is symbolic.
