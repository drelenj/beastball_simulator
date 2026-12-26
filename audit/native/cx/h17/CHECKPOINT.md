# OWNER BRIEFING · CX-H17

1. **Accomplished.** I found two drill faults. The dive and lunge trials let a player bend before executing the given action. The half-volley trial could give him the upward velocity after the bounce for a catch on the way down. The corrected tests keep the specified action and leg of the flight.
2. **What works now.** IMPLEMENTED and TESTED in C++ labs — lateral catches, lunges, jumps, three airborne releases, moving throws to fixed and crossing targets, and five Keeper forms. There are separate exact and normal runs. The normal motor also changes the scoop and makes room over a shoulder.
3. **Unproven.** A walk still loses to a half-speed approach. Some stronger athletes do worse on the same appointment. No low dive secured the test shot. The maps measure the reach of the tested executions. They cannot establish the maximum reach of every possible technique.
4. **Blocking.** Walking pickups and monotonicity fail. The live drill results do not clear either failure. The new airborne actions are prescribed trials only.
5. **Recommendation.** Keep the reference data and review the hand-edge failures, low dives and appointment scheduling before using these maps to calibrate abilities. No physical standard changed.

## Evidence and scope

Base `claude/cxh16b-final` at `9d8bd7f1b`. Branch `codex/cxh-17`. The given action, target and time bypass tactical choice. A delayed look may refine a hand target. It cannot replace the action. The catch maps use the athlete's tracker. The spot and airborne launch controls prescribe the target motion. The catch and release feed is known. Normal mode uses the ordinary execution errors, including the catch roll. Clock delays and physical limits remain active in exact mode. The new tests do not change the Python simulator, its references, decisions, prices, beliefs, or the ball, grip, voice and physical files.

| Check | Result | Evidence |
|---|---|---|
| Deterministic execution | Five identical local exact digests per map family | [Catches](exact.txt), [scheduled pickups](pickup.txt), [reach and saves](space.txt), [jump and spot](digest.txt). [Linux and Windows run](https://github.com/drelenj/beastball_simulator/actions/runs/51898202819) compares the same files. |
| Walk versus half speed | FAIL | −15.63 percentage points on rest and 2 m/s, 95% interval −18.92 to −12.33 by seed |
| Interior gaps | Present, located | 20 legacy and 53 new reach brackets. All first contacts on body or hand edge. No bracket in either new throw grid on the axes tested. |
| Better ratings never worse | FAIL | 19 exact adjacent reversals across the logged sweep families |
| Normal drill limits and CPU | PASS in paired runs | [Results](regression.csv), [CPU](cost.csv) |

**Reading the files.** In the compressed CSVs a row is a specific appointment and seed. Exact rows are stored once after the five-seed check. Exact means `perfect=1` or `exact=1`. Tenths 5 through 10 change one named rating. Normal counts include repetitions of physical situations as different ratings are swept. These ratios are properties of the grid, not population forecasts. The normal throw success bin is one ball radius about the prescribed point. It is a diagnostic label only. See also the [failure transitions](transitions.csv).

## 0 · Inherited faults

[Exact changed cells across all three versions](inherited.csv) include the original H16B before the lead's changes. [Matched controls](paired.csv) compare the lead final with this build. Counts below use the Catching sweep except for dives, which also sweep Jump. The half-volley line is the slow 5 m/s subset. The central over-shoulder subset excludes that line.

| Given action | H16B final exact | H17 exact | H16B final normal | H17 normal |
|---|---:|---:|---:|---:|
| Slow half volley | 0/90 | 6/90 | 30/720 | 84/720 |
| In line, running away | 12/138 | 29/138 | 156/1,104 | 137/1,104 |
| First or second bounce, stoop | 270/324 | 290/324 | 1,582/2,592 | 1,518/2,592 |
| First or second bounce, standing reach | 252/324 | 252/324 | 1,427/2,592 | 1,402/2,592 |
| Dive for pickup | 201/372 | 225/372 | 1,488/2,976 | 1,524/2,976 |
| Lunge for pickup | 30/186 | 0/186 | 162/1,488 | 0/1,488 |
| Stoop, fixed appointment | 132/186 | 126/186 | 837/1,488 | 906/1,488 |
| Stoop, motor schedules arrival | 180/186 | 186/186 | 1,186/1,488 | 1,314/1,488 |

* **Dive.** The fixture had applied the launch without telling the receiving motor the dive was coming. A catch dip moved the trunk into the ball. Twelve receding rolls at 4 m/s and twelve crossing at 6 now succeed again. A pure lunge lost all the successes that had depended on dipping. It does not reach the floor here.
* **Bounce.** A partial bend moved the shoulder back from the first rising pick. The old 284 became 270 through 26 losses and 12 gains. Losses were 6 standing at 18 m/s, 6 each crossing and running away at 12 and 4 each crossing and running away at 18. Gains were 6 standing at 6 on each falling leg. Specifying the full stoop on the rising leg restores the 26 but costs 6 standing at 6, body first. The normal result worsened.
* **Half volley.** Schedule the palms one ball radius of vertical travel before impact and use the descending velocity. The old appointment could replace about −4.9 m/s by an upward rebound. Most slow balls still fail.
* **Over the shoulder.** When a ball overtakes in the spine's lane, the motor makes room laterally by the torso radius plus the ball radius, on the gaze side. This improves the exact central sample. It did not improve the normal sample. The other lateral offsets remain in [maps](maps.csv.gz).
* **Scoop.** Allow time for first surface contact before centre coincidence, limited by descent time and ability to keep stride low. The palms oppose the incident motion relative to the hands. Scheduled extra travel uses the hands-set running limit. Two original full-run crossing braking reversals have become one residual in the scheduled sweep. Other profiles still reverse. Fixed appointments and scheduled pickups have separate tables.

### Walking gate

[Paired gait rows](walk.csv) compare the same roll, motion, sweep, rating and replicate. Walk is half the transition speed and half run is half rated top speed. At 0.7 these are about 1.1 and 4.25 m/s. The drill constructs the ball start for that gait, so the two approach distances differ. The old random stream keys also differ by gait. The intervals below cluster by the eight seed indices using Student's t. The file also gives the unclustered paired estimates.

| Scheduled, normal | Walk | Half run | Walk minus half run, points and 95% interval |
|---|---:|---:|---:|
| H16B final, rest and 2 | 786/1,152 | 1,100/1,152 | −27.26 [−34.88, −19.64] |
| H17, rest and 2 | 932/1,152 | 1,112/1,152 | −15.63 [−18.92, −12.33] |
| H17, through 6 | 1,918/2,496 | 2,241/2,496 | −12.94 [−17.21, −8.67] |

On the short bank, walking loses 218 at the edge of the hand and 2 to body contact. At half run the corresponding counts are 27 and 13. The deficit is at the approach to the palm window, before the grip draw. [Scheduled rows](pickup.csv.gz) include the full-run 6 m/s crossing failure at Deceleration 0.9 to 1.0. The 186/186 row above varies Catching only.

## 1 · Feet and jump

![Receiver samples](space.svg)

[All lateral and Keeper trials](space.csv.gz) · [left and right edges](edges.csv) · [distance against time](save_reach.csv)

The appointment starts at zero. Delay plus reaction is 270 ms in these controls. A receiver starts still or moving downfield at half speed. The lateral step takes the remaining displacement over the remaining time through the normal motor. The lunge subtracts the ground the body will already cover. For an above-reach ball the jump uses the required shoulder rise on ascent, up to the apex. The fixture specifies form by height with a separate 1.55 m lunge control. It does not search for a different action after a miss.

Largest absolute lateral offset secured in any tested height, standing entry, exact 0.7, metres. A dash means no secure, zero means centre only. Use the per-height file for discontinuities between the endpoints.

| Action | 250 ms | 450 ms | 750 ms | 1,200 ms |
|---|---:|---:|---:|---:|
| Step | — | 0.5 | 1 | 2 |
| Lunge | — | 1 | 1 | 3 |
| Jump | — | 0 | 0.5 | 2 |

Across the receiver grid, 811 of 3,024 exact appointments were secured. A late-response row predates motor authority. Too late means the appointment precedes completion of the set on a missed trial. Outside reach is measured from the further palm during this execution. A body or edge record is the first solid contact. Too fast means an unsuccessful palm contact below half capacity probability. In normal trials a bad draw can also occur there.

## 2 · Three airborne actions

[Every release and landing](jump.csv.gz) · [phase and speed sensitivity](air.csv)

One second of oblique run-up after response, 30° away from the downfield line, then the real jump and torso turn. The motor is sampled at 25%, 50% and 85% of airtime. A given shot has a fixed point 1.5 m high. A pass crosses at 4 m/s at height 1.4 m. Both are 10 or 20 m downfield. A combined action takes a 10 m/s feed a quarter of the way through the jump. Contact and control must precede the start of the normal exposed-to-release windup. The windup is scheduled backwards from the measured slot. This is a release-state test, without a continuous animation of a loaded arm. The feed is constructed backwards then played forwards. No reliable universal airborne speed fraction was assumed. The test brackets 80%, 90% and 100% of the standing arm limit before applying the existing motion law. No new speed factor is active in play.

| Action | Exact on spot | Arm short | Too late to load |
|---|---:|---:|---:|
| Jump shot | 103/108 | 5 | 0 |
| Jump pass | 106/108 | 2 | 0 |
| Catch and release | 22/108 | 2 | 84 |

Example, 0.7 Jump, 10 m shot, 90% speed ceiling. The landing speed is 6.07 m/s. Recovery is time from release to the first ground tick after landing. A tactical next decision and its delay are outside this test.

| Release | Height m | Exact ground speed m/s | Exact flight s | Mean normal miss m, four trials | Ground available in ms |
|---|---:|---:|---:|---:|---:|
| 25% | 2.647 | 20.69 | 0.510 | 0.269 | 554 |
| 50% | 2.813 | 20.78 | 0.508 | 0.306 | 370 |
| 85% | 2.487 | 20.47 | 0.515 | 0.352 | 112 |

## 3 · Throw to a place

[Old 49, every deficit](old49.csv) · [distance, bearing and rating splits](miss.csv) · [individual launches](spots.csv.gz)

The original solver missed one feasible throw. Standing, 30 m, fixed, Power 0.7 needs 20.18914 m/s against 20.25 available. The exact miss is under a nanometre. The other 48 exceed the arm limit. The closest is 40 m to a crossing point with Power 0.8 while moving forward at 4.25 m/s. It needs 23.57579 m/s against 23.5. A finer time integration for the search reproduces the classification for all 49. This is numerical evidence within the given overhand, no-spin motion, not a proof against different techniques.

The lab solver in `engine/tests/decision/spot.hpp` inverts the flight law over trial times, subtracts body velocity, rejects illegal elevation and accounts for reduced arm capacity at that bearing. It searches for minimum effort then the earlier reachable flight. The final solve and replay use the ordinary stepped flight. Of 4,608 exact commands in the extended bank, 2,300 were reachable with maximum endpoint error 1.25 × 10⁻⁸ m or less. The remaining 2,308 exceeded capacity. The historical `maps` and `throws` outputs retain the original control to make the 49 auditable. This new inverse is a lab tool. There is no change to free decisions.

Gaits 0–3 mean rest, walk, half run and full run. Travel relative to the throw is 0°, ±90°, 135° or 180°. The release control holds the torso downfield. It tests an instantaneous velocity, without proving that a runner can maintain a full sprint backwards. Targets 5 to 40 m away are stationary or crossing at 4 m/s. `error` is metres to the target at plane crossing, or at ground contact for a short ball. `aim_only` and `speed_only` replay one error channel at a time. `extra_motion` measures the incremental angular effect with body velocity unchanged. These magnitudes do not add linearly. Normal rows have eight replicates.

[Seven-metre matched-distance probe](seven.csv), 512 paired draws per cell. The [handball experiment, Table 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC4723160/) reports 28.0 ± 5.4 cm mean radial error with approach and no tape in 32 amateur men. H17 at 0.7 accuracy gives 23.47 cm standing and 22.94 cm moving at 4.25 m/s. The moving shot leaves at 22.56 m/s. Its aim-only and speed-only misses are 23.01 and 1.12 cm. The angular penalty for moving does not guarantee a larger miss because forward velocity contributes to the ball's speed. The study does not assign ratings or reproduce this run-up and ball. No calibration change follows.

## 4 · Keeper

![Goal samples](save.svg)

[Contact types by time, form and rating](keeper_contacts.csv). Every trial prescribes the side and point. There is no shooter cue. The incoming horizontal speed at the target is 20 m/s and the goal radius remains 3 m. The low dive uses the full fall. The high dive launches later to preserve elevation with the same horizontal impulse. It cannot jump upwards. The standing control disallows the automatic bend. Each row has 648 exact appointments and four times as many normal ones.

| Form | Exact palm contacts | Exact secured | Normal palm contacts | Normal secured |
|---|---:|---:|---:|---:|
| Stand | 36 | 20 | 117 | 44 |
| Dip | 60 | 40 | 183 | 101 |
| Step | 204 | 192 | 287 | 152 |
| Low dive | 68 | 0 | 60 | 0 |
| High dive | 198 | 96 | 178 | 50 |

The 648 low dives include 162 before reaction, 128 too late, 272 outside reach, 18 body hits and 68 palm contacts below the secure threshold. This is a control map. A body block or failed grip may prevent a goal. The live Keeper fixture counts stops separately, 14,993 to 14,991 of 33,040. [CI-to-CI changes](keeper_delta.csv) cover eight cells.

## Audit of the edges

* [Inherited holes](holes.csv) and [new reach holes](space_holes.csv) name the bracketing successes for every exact interior failure on the tested axes. The 16 inherited body hits include the spine still occupying the central lane. Four are hand edges. On the new map 48 first hit a body and 5 hit a hand edge. A centreline in a dive can lie behind the extension of both hands even when both sides can be taken. The charts retain these gaps. A first contact identifies where the execution failed. It does not exclude a better path.
* [Old-grid reversals](inversions.csv) include seven exact cases, five edges and two reach misses. Faster entry or stronger braking changes the arrival relative to a fixed bend. [New reach reversals](space_reversals.csv) include three each at body, edge and speed limits. [Air reversals](jump_reversals.csv) include three exact late releases at 20 m and 80% ceiling. A higher leap gives more downward velocity at 85% of airtime, exhausting the available arm speed. No exact reversal in the [spot sweep](spots_reversals.csv).
* Individual normal outcomes also reverse, 283 inherited, 63 reach, 1 airborne and 44 spot. These include errors that compensate one another. They are paired observations and cannot establish a population trend. Tests varying a rating with the physical task unchanged are separate from a sweep where the requested speed scales up with the athlete.

## Normal play

[Base run](https://github.com/drelenj/beastball_simulator/actions/runs/51895987146) and [motor run](https://github.com/drelenj/beastball_simulator/actions/runs/51897136324) used the same starts. The later standing-only flag is confined to the prescribed Keeper control. There was no retuning after the free drills.

| Drill and measure | H16B final | H17 | Starts |
|---|---:|---:|---:|
| Standing catches | 950 | 946 | 960 |
| PL1 target catches | 65 | 66 | 72 |
| PL2 target catches | 123 | 123 | 144 |
| Jogging target catches | 278 | 278 | 288 |
| TL1 tackles | 148 | 148 | 336 |
| TL2S tackles | 219 | 219 | 336 |
| T2 tackles | 330 | 330 | 360 |
| Solo goals | 400 | 400 | 400 |
| Real card target catches | 145 | 146 | 288 |

Median of three CPU samples, base fixture 4.094 to 3.989 s (0.974×), front 9.760 to 10.017 s (1.026×). [Unrecovered balls](loose.csv) on real cards changed from 53/134 to 45/135. Of the latter, 28 ended on the drive clock, 14 at a boundary and 3 on a goal.

### Reproduction and portability

Run the Release build from the repo root using the toolchain in [cxh.yml](../../../../.github/workflows/cxh.yml). CTest runs `abilities`, `pickup`, `space` and `aerial`. Run `python3 engine/tests/human/h17_report.py build/abilities` to regenerate maps. The optional second path holds extracted paired live shards. Then run `python3 engine/tests/human/h17_panels.py`. For the independent resolution check and study probe on Linux use the following.

```sh
d=audit/native/cx/h17
sed 's/double dt = 16 \* f.dt;/double dt = 4 * f.dt;/' engine/tests/decision/spot.hpp >/tmp/spotfine.hpp
for f in fine seven
do
  c++ -O3 -std=c++20 -ffp-contract=off -I/tmp -Iengine/include -Iengine/tests/decision "$d/$f.cpp" build/libcx_core.a -o "/tmp/$f"
  "/tmp/$f" >"$d/$f.csv"
done
```

The first base run hit a lint error on a squared two-sigma residual. The scanner now recognizes that expression. Both hosted platforms reproduced a one-touch split different from the lead reference at radius 2, 20 m, 0.4 and 23.5 m/s, hand/body 227/210 versus 228/209. All have 412 saves. The original H16B files are untouched. [Base verification](https://github.com/drelenj/beastball_simulator/actions/runs/51896888316) used the hosted split.

The evidence here is local GCC 14.2. [GCC 15.2 on Ubuntu](linux.csv) differs in **one exact outcome**. A running step at 1.2 s, 0.55 m height, +1 m side, Agility 0.7, is a hand edge locally and secured on the runner. The further palm gap differs, 0.182 versus 0.160 m. Normal labels also differ in 17 old-grid and 42 pickup trials. The catch and pickup exact labels and the two new throw grids agree. Five-seed repeatability is distinct from compiler portability. Use `python3 engine/tests/human/h17_compare.py path/to/abilities comparison_name` to list every changed outcome against the local archive. The hosted workflows keep strict cross-platform digest and first-touch comparisons.

## Proposals for review

1. Separate the final wrist sweep from the footfall. Check both palms throughout the approach against the rim of the ball, especially in the slow approach where the hand occupies the same lane longest.
2. Make lower-effort executions available to stronger bodies in the execution solver. Preserve the given appointment and arm speed ceiling. Test lower jump impulses for late releases.
3. For low dives, measure deflection and goal-plane passage after failed control. Keep the secure and stop outcomes separate. Resolve the one compiler-sensitive contact before treating sub-centimetre edge changes as ability differences.
