# OWNER BRIEFING · CX-H7

1. **Accomplished.** IMPLEMENTED and TESTED a passer who prices a meeting on a flight, plus receiver, warning, scheduling and fixture repairs. The original 288 plays reproduced 133 intended catches. The new paired set went from 140 to 149.
2. **What works now.** A pass can be met away from the aim or by another teammate. Standing catches increased from 59 to 62 of 96. At 5 m, catches rose from 28 to 45 of 72.
3. **Unproven.** Running completion rose from 81 to 87 of 192. The confidence interval includes a loss. Called routes were 40.6% caught against a forecast of 66.7%.
4. **Blocking.** The running and calibration gates failed. With only the drill's initial gait corrected, the previous policy caught **103** running passes. The combined decision changes lost 16 relative to this control.
5. **Recommendation.** Review the running results against that control before promotion. Isolate which available meetings the passer ranks too highly.

## Results and gates

The base is CX-H6 final `1ea107537`. The release policy is `7e2d70b6`, with test coverage in `e8e99b06` and the late-pin observer repair in `b360a4ca`. [Base CI](https://github.com/drelenj/beastball_simulator/actions/runs/51223108575) and [policy and probe CI](https://github.com/drelenj/beastball_simulator/actions/runs/51228576445) passed on Linux and Windows. All figures below describe local Release runs.

| Test | CX-H6 final | CX-H7 | Verdict |
|---|---:|---:|---|
| Standing, 96 starts | 59 (61.5%) | 62 (64.6%) | PASS |
| Moving, 192 starts | 81 (42.2%) | 87 (45.3%) | FAIL ≥60% |
| Moving paired gain, 95% | reference | +3.13 pp [−6.25, +12.50] | FAIL lower limit >0 |
| 5 m, 72 starts | 28 (38.9%) | 45 (62.5%) | PASS |
| Absolute forecast gaps, standing / free / called, pp | 4.1 / 0.9 / 13.4 | 8.4 / 8.8 / 26.1 | FAIL called, limit 10 |
| Calibration, 960 starts | 724 (75.4%) | 726 (75.6%) | PASS floor −3 pp |
| TL1 / T2 / solo | 168 / 333 / 400 | 168 / 333 / 400 | PASS identical plays.csv for each |
| Rung N | CX-H6 verdicts | unchanged | PASS |
| First CPU fixture | 1.264 s | 1.313 s | PASS 1.039× |
| Stalls or expiries | 0 | 0 | PASS |

## Step 1 – What failed

The original engine offered four nominal aims per tracked teammate. Three started at the current position, window projection and nearby space, and one led through preparation and flight. The launch solver could move even those aims up a route and offset by half the estimated palm depth. All used shoulder height. The original passer projected along a ray around the endpoint, plus a descending crossing before a planned bounce. It combined those two opportunities. Opponent risk sampled each leg. The receiver already sampled a longer horizon including the landing, the closest horizontal pass and a refined moving palm point.

The four lead blocks began at 200001, 210001, 240001 and 250001. All 288 starts released a pass. The target secured 133, 152 went loose and another player secured three. “Caught” below requires the intended man. The 5 m row overlaps all routes.

| CX-H6 final, original seeds | Caught / starts | Believed | Misses | Untouched | Body first | Hand first | Meeting available on actual path | Lost to error | Better throw found | None found |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Standing | 61/96 | 65.9% | 35 | 8 | 15 | 12 | 35 | 0 | 0 | 0 |
| Running freely | 41/96 | 50.3% | 55 | 32 | 22 | 1 | 55 | 0 | 0 | 0 |
| Called route | 31/96 | 49.1% | 65 | 53 | 11 | 1 | 57 | 4 | 4 | 0 |
| 5 m starts | 18/72 | 60.4% | 54 | 23 | 25 | 6 | 48 | 3 | 3 | 0 |

| Misses, CX-H6 final | Heard / misses | Median launch m/s | Receiver m/s at release | Forecast to man m | Launch deviation m | Intended spare ms | Actual spare ms | Best sampled alternative spare ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Standing | 30/35 | 16.23 | 0 | 0.77 | 0.40 | 1,235 | 1,190 | 3,149 |
| Running freely | 39/55 | 19.63 | 1.66 | 3.27 | 0.87 | 716 | 781 | 5,077 |
| Called route | 54/65 | 19.97 | 5.39 | 10.86 | 1.02 | 1,050 | 1,050 | 4,995 |
| 5 m | 54/54 | 17.86 | 3.06 | 1.15 | 0.41 | 518 | 500 | 3,805 |

Of 120 running misses, 51 slowed below 0.01 m/s during flight. All had a delivered sighting after release. The median first sight was 198.5 ms after release. On the 54 short misses it was 172.5 ms and closest palm passage was at 1,392 ms. Median usable time on the last leg was 828 ms among the 52 with a usable frame. A 5 m **start** can become a much longer pass before release.

The initial forward-hips control kept initial gaze, speed, and subsequent route commands. It gave 61, 36 and 31 catches against 61, 41 and 31. Turning the hips at setup did not remove the 76 unopposed falls at exactly 445 ms. Only 10 of those 76 receivers caught the pass. The contact arena started its velocity reference at zero until a decision. An athlete entering the drill already running could therefore be treated as knocked off his feet before his first command. The repair sets his initial gait once via the existing motor. No changes to balance thresholds or later collisions.

### Reading the release audit

[All 155 misses](misses.csv) include every running miss and every miss from 5 m. [All 288 lead starts](diagnosis.csv.gz) include the launch, signal and observation records. Positions are metres in the pitch frame. The observer has no path back into the view.

* The lab extends the free trajectory through the intended leg, including one rebound for a bounce. It uses the flight table, samples at 5 ms and includes the last tick before impact. It searches reachable run, lunge, jump and dive workspaces from the actual release state using the engine's part-1 approach law. It bisects earliest arrival to one motor tick. The score is ball time less earliest body arrival. Positive is spare and negative is short. It grants perfect foresight of the free trajectory and ignores subsequent interference, reaction, hand alignment and grip. It is an optimistic workspace test. The best point may occur after the actual play ended.
* The classes are exclusive, ordered by actual reachable, intended reachable only, reachable alternative only, then no alternative found. “Available” includes a failed secure after hand contact. The test cannot attribute every available miss to poor steering. Launch deviations are three-dimensional actual versus clean at the intended clock. Forecast-to-man is horizontal at closest actual passage. These are separate diagnostics on different clocks and cannot be added.
* For the alternative, keep the release tick, point, technique and plant. Sample the motor at ten effort levels, elevation −10° through 75° by 5°, no spin, and bearings to the runner at zero, one and two nominal flight times on his release velocity. Include the original intended throw. Rank at 50 ms then re-evaluate the winner at 5 ms. This is a bounded search, with no proof of a global maximum. All 155 sampled winners used the rebound. Maximizing spare time alone rewards very long flights. The athlete never consults this oracle.
* In the CSV, `gap` denotes starting separation. Route 0 stands, 1 runs freely and 2 follows the call. Arc 0 is direct, 1 lofted and 2 bounced. `rx,ry,speed,trunk_rad` are at release. `signal,delivery,release_ms` use the play clock from zero. Delivery records the latest received warning, which may refer to an earlier revision. `notice_ms` is delivery lead before release. `turn_ms` records the first tick with a changed travel heading and a velocity component toward the best workspace point, or movement from rest. A runner already angled that way can register at 1 ms. It cannot establish intention. `paired_first_ms` is first delivery after release, `usable_ms` is the remaining time from the first delivered sighting after the last impact to closest palm passage. Missing timings use −1. `flight_ms` ends at resolution, `arrival_ms` at closest passage.
* `fx,fy` are the receiver projection, `aim_*` the launch aim, `floor_*` the first free landing, `ball_*,man_*` closest recorded passage, `first` hand, none or contact site ID. `clean_ms,actual_ms` are spare times. `mx,my,mz,meet_ms` describe the best actual-path meeting. `alt_*` describes the sampled alternative meeting, release speed and clock. The numerical distance for an off-aim meeting is 0.162 m, the existing two-hand window (ball radius plus clearance).

## Implementation and parameters

| Commit | Mechanism |
|---|---|
| f0359a12 | Release-state observer and hips control. No change to original commands. |
| a9f180d9 | Steer to arrive with the ball. Use the miss from coasting to request longitudinal acceleration and lateral steering. Preserve certified coasting, edge braking and the ordinary traction law. Track the incoming ball with gaze and hips. |
| b8b1b818 | Separate the launch aim from the meeting sent to the expected receiver. Add two field flank probes one cadence ahead with lateral displacement from the believed lateral acceleration. Consider the side away from the nearest opponent first. |
| a7550b48 | Account for an existing warning while revising a pass to the same player. The passer knows when he spoke and still prices the probability of hearing. |
| a3a20720 | Initialize pass-drill gait before the first perception cycle. |
| 99dbad5e | Keep the next-cadence release slot relative to the original plan. In the old schedule a fresh decision could defer the slot indefinitely. |
| 4b83e6b9 | Bound projected lead by travel at the estimated acceleration and turn limits. Project both the flight uncertainty and the runner's available correction into the transverse plane. |
| 7e2d70b6 | Price the best first-leg meeting and rebound separately through the complete lane and capture model. Keep only the higher secure probability, including immediate tackles. |
| e8e99b06 | Mirrored human CTest checks the appointment on the launched flight, warning, single probability distribution and hidden-state twins. |

A throw keeps its own aim, arc, motor request and release timing. Each leg compares the endpoint, moving closest approach and descending shoulder crossing, refined with up to two relative-motion corrections. The inexpensive search uses alignment, workspace, relative speed and rival arrivals. A second teammate can win the race to the same flight. Only one claimant contributes to that launch. The lane and capture price then runs to the selected meeting. The receiver updates from his own delivered flight on his own schedule. The two searches share the physical model but use different sampling resolutions. Neither proves an exhaustive optimum. The pre-impact candidate and rebound share one launch and one menu entry.

No fitted coefficient, physical standard, decision noise, throw error, grip, catch odds or rating map changed. No 5 m speed rule was added. The original exercise fixes initial distance and leaves the release time, speed and arc to the passer. No Python simulator or reference files changed.

## Paired PL1 by step

Each of 320001, 330001, 340001 and 350001 starts a 72-play block. Each route × distance cell has 24 starts. Each play released once. The 95% interval uses the mean paired indicator difference ± 1.96 sample standard errors. Of the running starts, 45 became catches and 39 became misses. The independent gait-only control gained 29 and lost 7 relative to CX-H6 final, +11.46 pp [5.54, 17.38].

| Cumulative build | Standing /96 | Free /96 | Called /96 | 5 m /72 | 10 m /72 | 15 m /72 | 20 m /72 | Target /288 | Other own | Loose |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CX-H6 final | 59 | 47 | 34 | 28 | 43 | 32 | 37 | 140 | 2 | 146 |
| Timed receiver | 57 | 54 | 26 | 32 | 36 | 36 | 33 | 137 | 3 | 148 |
| Flight and field candidates | 54 | 49 | 24 | 26 | 36 | 35 | 30 | 127 | 1 | 160 |
| Ongoing warning | 59 | 29 | 24 | 23 | 28 | 31 | 30 | 112 | 1 | 175 |
| Initial gait | 59 | 49 | 47 | 35 | 39 | 40 | 41 | 155 | 1 | 132 |
| Release slot | 62 | 53 | 41 | 45 | 38 | 34 | 39 | 156 | 1 | 131 |
| Lead limit and uncertainty | 61 | 53 | 41 | 45 | 35 | 33 | 42 | 155 | 1 | 132 |
| CX-H7 two-leg pricing | 62 | 48 | 39 | 45 | 35 | 29 | 40 | 149 | 2 | 137 |
| Control only · CX-H6 plus gait | 59 | 54 | 49 | 32 | 46 | 36 | 48 | 162 | 2 | 124 |

[All step, route and distance combinations](sequence.csv) and [seed pairs](pairing.csv) use the same order, with `final` for the penultimate pricing and `release` for CX-H7. In each cell below, the first figure is intended catches out of 24, the second the average forecast in percent.

| Release build and route | 5 m | 10 m | 15 m | 20 m | Forecast over 96 |
|---|---:|---:|---:|---:|---:|
| CX-H6 final standing | 9 / 77.8% | 18 / 74.5% | 15 / 64.2% | 17 / 45.7% | 65.6% |
| CX-H6 final free | 13 / 59.2% | 12 / 47.6% | 9 / 44.4% | 13 / 48.2% | 49.8% |
| CX-H6 final called | 6 / 49.3% | 13 / 41.4% | 8 / 46.3% | 7 / 58.2% | 48.8% |
| CX-H7 standing | 18 / 81.6% | 16 / 80.3% | 12 / 74.3% | 16 / 55.8% | 73.0% |
| CX-H7 free | 15 / 72.4% | 9 / 67.6% | 7 / 59.4% | 17 / 36.0% | 58.8% |
| CX-H7 called | 12 / 81.3% | 10 / 79.6% | 10 / 69.7% | 7 / 36.3% | 66.7% |

### What the throws changed

| New paired PL1, median unless count | CX-H6 final | CX-H7 |
|---|---:|---:|
| Moving receiver slowed below 0.01 m/s in flight | 66/192 | 0/192 |
| Moving release time, ms | 1,834 | 1,003 |
| Moving launch, m/s | 19.81 | 19.86 |
| Moving aim time after release, ms | 2,477 | 3,009 |
| Moving forecast-to-man gap, m | 2.64 | 1.25 |
| Moving misses untouched / body / hand | 83 / 20 / 8 | 54 / 32 / 19 |
| 5 m release time, ms | 2,674 | 1,003 |
| 5 m launch, all routes, m/s | 17.94 | 18.79 |
| 5 m launch, standing, m/s | 9.17 | 8.80 |
| Spare at best actual meeting, caught / missed, ms | 1,250 / 725 | 1,288 / 1,251 |
| Distance from aim to best actual meeting, caught / missed, m | 1.62 / 2.57 | 1.08 / 1.45 |
| Best actual meeting outside the aim window | 288/288 | 288/288 |

The receiver kept moving on the new running starts. Short standing passes got softer, but the pooled 5 m launch speed rose. The best spare-time point is an observer measurement of the entire free trajectory, including the descending end of the flight. It differs from the most likely secure point, especially with a bounce. In [the new release audit](paired_final.csv.gz) all 139 misses had a geometric opportunity under this optimistic definition. The observer cannot separate late sensing from motor or grip errors by spare time alone.

| Arc | CX-H6 final PL1 target / throws | CX-H6 forecast | CX-H7 PL1 target / throws | CX-H7 forecast | CX-H6 960 target / throws | CX-H7 960 target / throws |
|---|---:|---:|---:|---:|---:|---:|
| Direct | 45/83 | 53.4% | 46/87 | 66.6% | 370/453 | 378/466 |
| Loft | 8/24 | 43.2% | 80/157 | 74.3% | 48/93 | 348/493 |
| Bounce | 87/181 | 56.9% | 23/44 | 36.5% | 306/414 | 0/1 |

The calibration set uses 390001–390960. Its aggregate concealed a change in mix. Only one bounce was selected, insufficient for a calibration conclusion on that arc. The forecast across the set was 70.9% on CX-H6 final and 77.0% on CX-H7. The endings were 724 target, 17 other own, 219 loose versus 726, 7, 227. No other endings occurred.

### PL2 · report only

Two blocks of 144 starts at 320001 and 330001 alternate defender counts. These include the 4 tackles before a pass was released. No play ended at a boundary or with a goal.

| CX-H7 exercise | Starts | Throws | Intended catch | Other own catch | Tackled | Intercepted | Loose | Held too long |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2v1 | 144 | 141 | 89 | 0 | 3 | 0 | 52 | 0 |
| 3v2 | 144 | 143 | 84 | 3 | 1 | 0 | 56 | 0 |

Seed 330099 first stopped the new observer. A pin arrived after the throw had entered release. The motor finished it legally. Reconstructing the nominal launch from the later pin state threw an exception. The observer now mirrors the motor's free release arm on a local copy. The isolated play ended loose, and the entire block completed on rerun.

### Regression evidence

| Both builds, identical play records | Starts | Goal | Tackle | Ground | Side | End | Loose | Expiry |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| TL1 | 336 | 153 | 168 | 12 | 0 | 3 | 0 | 0 |
| T2 | 360 | 16 | 333 | 0 | 11 | 0 | 0 | 0 |
| Solo | 400 | 400 | 0 | 0 | 0 | 0 | 0 | 0 |

TL1 and T2 use offset 410000. Solo uses the standard 400 starts. The release run logged 68,278 D2 mirrored evaluations across the drills, including PL2 and calibration. The human verification checks covered 94 actions. No verdict changed.

| CPU seconds per 4 simulated s, 308 decisions | CX-H6 final trials | CX-H7 trials | CX-H6 median | CX-H7 median | Ratio |
|---|---|---|---:|---:|---:|
| base | 1.264, 1.196, 1.383 | 1.313, 1.349, 1.238 | 1.264 | 1.313 | 1.039× |
| front | 3.103, 3.353, 3.271 | 6.264, 6.697, 5.836 | 3.271 | 6.264 | 1.915× |

The first fixture passes the CPU limit. The front fixture is a material cost increase. Measurements alternate builds on one machine, exclude startup, and use the median of three process CPU measurements. The new policy examines extra launches and compares legs. No per-function attribution was run.

The launch recall probe runs 2,000 scenes per arc. For direct, loft and bounce, CX-H6 final found 2,000/2,000, 1,910/1,931 and 891/891 of independently demonstrated opportunities. CX-H7 found 2,000/2,000, 1,918/1,931 and 891/891. The probe also found bounces outside its independent comparison set. Across the union the bounce results were 1,954/1,954 and 1,955/1,955 respectively. Availability and selection are separate measurements.

## Replays and reproduction

[12 PL1 replays](PL1.zip) and [8 PL2 replays](PL2.zip) contain the existing JSON viewer format. Each route or defender-count group has two intended catches and two loose endings. The exporter checks gaze on every frame and decision entries for every participant.

From the repository root, set W to an absolute scratch directory and use the same release flags for each build. Keep the current scripts available across worktrees. For the control, use the observer build with only the initial gait hunk from a3a20720. Use separate output directories for the hips control and gait control.

```bash
export W=/path/to/scratch
cmake -S engine -B "$W/b" -DCMAKE_BUILD_TYPE=Release -DCX_PYTHON=OFF
cmake --build "$W/b" --target cx_decide cx_minute -j2
CLIPS=1 bash engine/tests/human/h7_run.sh b release pl pl2 cal TL1 T2 solo
"$W/b/cx_decide" engine/rules/section13.txt engine/rules/epv-v2.txt "$W/release/arc" arcs
"$W/b/cx_minute" engine/rules/section13.txt engine/rules/epv-v2.txt "$W/timing.csv" base 2

# On the f0359a12 observer build, with its executable in W/basebin
CX_COUNTERFACTUAL=1 bash engine/tests/human/h7_run.sh basebin base prior
CX_FACE_FORWARD=1 bash engine/tests/human/h7_run.sh basebin face prior
bash engine/tests/human/h7_run.sh basebin base pl cal TL1 T2 solo
# Repeat the pl group in commit order with output names
# servo path warning gait slot final, then the separate control.
python engine/tests/human/h7.py "$W" audit
python engine/tests/human/h7_evidence.py "$W" grid misses pl pl2
```

## Proposals for lead review

Use the corrected-gait fixture as the next baseline. Replay the 54 untouched running misses with the same motor releases and separately vary sighting delay, approach and hand placement. Compare first-leg and rebound selection with the same throw held fixed before changing any forecast weights. Profile the front fixture separately before deciding on further search changes.
