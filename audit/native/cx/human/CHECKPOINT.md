# OWNER BRIEFING

1. **IMPLEMENTED** H1–H7 on codex/cxh from CX-6R at dc6beebc. CX-6S had no work in progress. The C++ engine uses the men's workbook, Earth physics and the 100 × 70 m field. The Python simulator and its references are unchanged.
2. **TESTED** the 647-player import, 70 and 100 m widths, reference flights, action labs, Keeper map and one-core workload. The local Release suite passed 13/13 engineering tests. Sprint, leap, launch speeds, accuracy, scripted tackles and even block met their targets.
3. Receivers secured 81.16% of catchable passes against 90%. The 94 current action rows have 16 failed checks and 127 without a testable condition or independent optimum. Expected points and action priors are provisional.
4. The catching threshold blocks full rung N certification. The one-core workload took 159.15 s for 60 simulated seconds. The goal stays at 3 m.
5. I recommend investigating the 5,865 forearm-first losses and profiling the flight search before match calibration.

## Evidence by step

| Step | Result | Evidence |
|---|---|---|
| H1 | PASS | [18/18 similarity comparisons](similarity/comparison.csv) inside two-sided 99% limits. See [hidden dimensions and procedure](H1.md). |
| H2 | IMPLEMENTED | Removed the specialist, launch and status paths from active C++ state, schemas, menus, events and tests. Keeper immunity remains. Historical snapshots require the original build. |
| H3 | TESTED | [Regressions and refit](../../../../engine/tests/human/refit.py), [response splits](responses.csv), [two-hand catch expectations](catch_expectation.csv) and [fixation](fixation.csv). |
| H4 | TESTED | 647 athletes across 26 teams, including 58 Keepers. The importer checks every supplied rating. Width tests exercise the same geometry at 70 and 100 m. |
| H5 | PASS | Both [reference flights](flights.csv) within 1% and compensated aim error below 2 cm. |
| H6 | PARTIAL | [All five conditions per action](certification.csv), [paired verdicts](changes.csv), [raw sweeps](runs.csv), [rating order](ordering.csv) and [103 JSON replays](replays/). |
| H7 | TESTED | 4,248 shots and two timed one-minute runs. No performance or save gate. |

The governing inputs are the [rulebook](../../../../BEASTBALL_RULEBOOK.md), [real-world standard](../REAL_WORLD_STANDARD.md) and [men's roster](../../../rosters/human-men-0.1.xlsx) from e33eabefd. Prior-world tests requiring retired state remain reproducible on the parent branch. This conversion uses human roster, contact, decision, perception and motion fixtures. The Python simulator suite was not rerun.

### H1 hidden dimensions

* Field-derived loose-state cell length, test height and prototype foot conversion.
* Floating hands origin, target, release and warning times, palm displacement and eye offsets.
* Tackle origin, initial separation, cut location, path curvature, rail duration, timeout and continuation.
* Repeated block command interval and elapsed hold window. Throw station and target disk.
* The 1 ms integration grid and 2 ms head history grid remain discrete. [H1](H1.md) identifies the generator commit, labels and paired check.

### H3–H5 measurements

The [field-player grid](grid.csv) excludes Keepers. Its median height is 1.870 m, span 1.926 m, fitted reach 2.365 m and mass 100.39 kg. League mean and build regressions use all 647 players. The catch table averages the individual set-hand law by relative speed. The split tackle Brier score is 0.03601 on 1,296 test rows. With the final ball, k_fix = 0.248031616210938 gives 0.069999 m three-dimensional standard deviation at Clarity 0.7 over 6,400 samples. Expected points and action priors retain their previous values with lateral centres at 5.25, 15.75 and 28 m.

| Launch m/s | Flight s | Arrival m/s | Offset at 30 rad/s, m | Spin-compensated miss, m |
|---|---|---|---|---|
| 23.5 | 0.951439 | 19.8102 | 0.973801 | 3.15e−8 |
| 30 | 0.736379 | 25.1189 | 0.749866 | 4.22e−8 |

The 20 m tests use release and arrival heights of 1.9 and 1.4 m. Spin breaks the planar symmetry used for zero-spin lookup. Spinning flights use the full stepping law. Observers project with the state available in their view.

### H6 gates

[Anchor observations](anchors.csv) use physical ratings 0.65, 0.80 and 1.00 and skill ratings 0.4, 0.7 and 1.0. Additional 0.7 observations retain the specified even tests.

| Test | Measurement | Result |
|---|---|---|
| Sprint 36.576 m | 4.816 s at 0.8, 4.346 s at 1.0 | PASS |
| Standing leap | 0.833 m at 0.8, 1.170 m at 1.0 | PASS |
| Overhand release | 23.5 m/s at 0.8, planted ceiling 1.075 × standing | PASS |
| Accuracy, 18 m, 0.51 m disk | 21.01%, 44.86%, 97.72% in ascending rating order, 10,000 throws each, full power and Touch | PASS |
| [Scripted intercepts](tackles.csv) | 144/144 at median body and 0.7 across straight, curve and cut. The three paths produced 0, 24 and 48 grips respectively. Grounding credit includes collisions. | PASS |
| [Even block](blocks.csv) | 511/1,024 (49.90%) engaged at 2.5 s. No change to k_shed (12.98). | PASS |
| [In-air bank](air.csv) | 31,099/38,318 catchable, or 81.16% | FAIL |

| Range m | Thrown | Uncatchable | Uncatchable % | Secure / catchable | Secure % | Result |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | 10800 | 270 | 2.50% | 9416/10530 | 89.42% | FAIL |
| 10 | 11475 | 1748 | 15.23% | 7981/9727 | 82.05% | FAIL |
| 15 | 15142 | 6081 | 40.16% | 6970/9061 | 76.92% | FAIL |
| 20 | 22258 | 13258 | 59.57% | 6732/9000 | 74.80% | FAIL |
| all | 59675 | 21357 | 35.79% | 31099/38318 | 81.16% | FAIL |

The 72 route, facing, distance and trajectory cells each have at least 500 reachable deliveries. Sampling ends by cell, so the pooled rate weights the observed counts. Losses comprised 5,865 forearm contacts, 888 solid hand contacts, 102 other body contacts, 138 misses and 226 failures after window entry. These are first-touch observations.

Additional failures are visible in [motion](motion.csv), [order](ordering.csv) and [individual runs](runs.csv). The acceleration crossover occurred at 9.17 m but the peak lead was 0.287 m against 0.365 m. Curve and cut approach times reverse by fractions of a millisecond in the Tackling sweep. Rip and swim cleared only 186 and 188 of 336 resisting sets. Juke escape counts fell from 28 to 24 to 22 of 36. Hurdle, stiff arm and truck had no escapes in those cells. No thresholds were changed.

### H7 Keeper save percentage

The solo Keeper faced 118 on-target direct shots per cell at 23.5 m/s, with placement stratified across the goal. The three columns set the Keeper ratings together. Both hand and body saves count. See [Keeper counts](keeper.csv).

| Radius m | Distance m | 0.4 | 0.7 | 1.0 |
| --- | --- | --- | --- | --- |
| 3 | 5 | 10.2% | 10.2% | 8.5% |
| 3 | 10 | 9.3% | 16.9% | 16.9% |
| 3 | 15 | 28.0% | 49.2% | 55.1% |
| 3 | 20 | 52.5% | 71.2% | 75.4% |
| 2.5 | 5 | 15.3% | 15.3% | 12.7% |
| 2.5 | 10 | 17.8% | 18.6% | 18.6% |
| 2.5 | 15 | 52.5% | 62.7% | 65.3% |
| 2.5 | 20 | 72.0% | 80.5% | 89.0% |
| 2 | 5 | 26.3% | 26.3% | 24.6% |
| 2 | 10 | 28.8% | 31.4% | 27.1% |
| 2 | 15 | 54.2% | 61.9% | 64.4% |
| 2 | 20 | 68.6% | 82.2% | 89.0% |

### H7 single-thread workload

| Version | Simulated s | Wall s | Decisions | Decisions per player-second |
|---|---|---|---|---|
| [CX-6R](before.csv) | 60 | 3.061 | 7,260 | 5.5 |
| [CX-H](after.csv) | 60 | 159.151 | 4,620 | 3.5 |

This is a 52.0× wall-time increase. The [fixture](../../../../engine/tests/human/minute.cpp) runs thirty two-second intervals of 11 field players per team, with real sensing, decisions and contact on scripted movement paths. It keeps a carrier live and excludes stoppages. Both timings are single runs on a shared Linux host. The baseline overlapped the end of H1. No attribution to individual functions is implied.

## Reproduction

From the repository root with Python, CMake, pybind11, NumPy and openpyxl installed, use a fresh build directory. CI also checks the regenerated certification table.

~~~
cmake -S engine -B build -DCMAKE_BUILD_TYPE=Release -DCX_PYTHON=ON -Dpybind11_DIR="$(python -m pybind11 --cmakedir)"
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
cp build/anchors.csv build/nulla/
python engine/tests/nulla/certify.py build/nulla
python engine/tests/human/verify.py build
build/cx_minute engine/rules/section13.txt engine/rules/epv-v1.txt build/minute.csv
~~~

To rebuild the fits in a scratch checkout run python engine/tests/human/refit.py build and rerun CTest. The original unit comparison and baseline timer are at 4a384155.

## Rung N certification alongside CX-6R

| Build | Actions | PASS | FAIL | NOT POSSIBLE |
| --- | --- | --- | --- | --- |
| CX-6R | 100 | 348 | 15 | 137 |
| CX-H | 94 | 327 | 16 | 127 |

Each cell reads CX-6R → CX-H. NOT POSSIBLE records a missing independent oracle, an inapplicable law or an absent target. The previous mixed-floor bank and five actions of the removed role are historical only. Their original checks remain in the [100-row baseline](../nulla-r/certification.csv). [Replay clips](replays/) preserve the earlier JSON frame, gaze, facing, intent, ball and event layout with retired state removed. The air rows share 12 clips across both arcs.

| Group | Action | 1 Outcome | 2 Optimum | 3 Error | 4 Monotone | 5 Anchor | Evidence and failing stage |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ball | air direct | FAIL → FAIL | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → FAIL | 16313/19563 secured. 16499 in window. See air.csv |
| ball | air loft | FAIL → FAIL | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → FAIL | 14786/18755 secured. 14826 in window. See air.csv |
| ball | air both | FAIL → FAIL | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → FAIL | 31099/38318 secured. 31325 in window. See air.csv |
| tackling | straight | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | PASS → PASS | p50 48 attempts, 48/48 tackles |
| tackling | curve | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | FAIL → FAIL | PASS → PASS | p50 48 attempts, 48/48 tackles |
| tackling | cut | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | FAIL → FAIL | PASS → PASS | p50 48 attempts, 48/48 tackles |
| tackling | diving_ankle | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 33/33 commands |
| locomotion | sprint | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | 57/57 commands |
| locomotion | accelerate | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → FAIL | 57/57 commands |
| locomotion | brake | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | 57/57 commands |
| locomotion | cut | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | 57/57 commands |
| locomotion | turn | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | 57/57 commands |
| locomotion | backpedal | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 57/57 commands |
| locomotion | shuffle | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 57/57 commands |
| locomotion | open_hip | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 57/57 commands |
| locomotion | torso | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 57/57 commands |
| locomotion | gaze | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 57/57 commands |
| keeper | step | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 57/57 commands |
| keeper | set | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 57/57 commands |
| airborne | standing_jump | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | 33/33 commands |
| airborne | running_jump | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | 33/33 commands |
| airborne | lunge | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 33/33 commands |
| airborne | dive | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 33/33 commands |
| airborne | landing | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 33/33 commands |
| airborne | get_up | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | 33/33 commands |
| keeper | keeper_jump | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | 33/33 commands |
| keeper | keeper_dive | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 33/33 commands |
| ball | two_set | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | p50 1018/1024 at contact |
| ball | one_set | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | p50 925/1024 at contact |
| ball | two_unset | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | p50 925/1024 at contact |
| ball | one_unset | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | p50 29/1024 at contact |
| ball | moving | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | p50 1018/1024 at contact |
| ball | trap | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | p50 663/1024 at contact |
| ball | swat | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | p50 1024/1024 at contact |
| ball | tip | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | p50 1024/1024 at contact |
| ball | pickup | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | p50 1024/1024 at contact from prone |
| keeper | keeper_catch | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | p50 1018/1024 at contact |
| keeper | reach | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | p50 1018/1024 at contact |
| keeper | parry | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | p50 1024/1024 at contact |
| carrying | load_exposed | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 21/21 commands |
| carrying | load_tucked | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 21/21 commands |
| carrying | load_braced | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 21/21 commands |
| carrying | security | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 21/21 commands |
| carrying | planned | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | PASS → PASS | 2048/2048 reachable and 2048 compatible |
| carrying | signalled | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | PASS → PASS | 2048/2048 reachable and 2048 compatible |
| carrying | opportunity | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | PASS → PASS | 2048/2048 reachable and 2048 compatible. Willing transfers include separating velocity |
| throwing | over_standing | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | Motor command and clipped delivery tested separately. 18 m full-power T2. Additional .7 power and Touch trials follow. Target hits 422 / 892 of 1024 |
| throwing | over_planted | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | over_running | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | side_standing | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | side_planted | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | side_running | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | touch_standing | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | touch_planted | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | touch_running | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | pitch_standing | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | pitch_planted | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | pitch_running | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | spin | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | bounce_pass | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | Motor command and clipped delivery tested separately. Second flight measured, no destination oracle |
| throwing | bounce_shot | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | Motor command and clipped delivery tested separately. Second flight measured, no destination oracle |
| throwing | lob | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | Motor command and clipped delivery tested separately |
| keeper | distribute | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | Motor command and clipped delivery tested separately |
| tackling | upper | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 39/39 commands |
| tackling | lower | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 39/39 commands |
| tackling | hip | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 39/39 commands at requested site, lowered |
| tackling | arm | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 39/39 commands at requested site, upright |
| tackling | wrist | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 39/39 commands at requested site, upright |
| tackling | thigh | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 39/39 commands at requested site, lowered |
| tackling | ankle | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 39/39 commands at requested site, lowered |
| tackling | jersey | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 39/39 commands |
| tackling | hit | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 39/39 commands |
| tackling | drag | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 39/39 commands |
| tackling | contain | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 39/39 commands |
| tackling | drive | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 39/39 commands |
| tackling | retention | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 39/39 commands matched tear verdict |
| strips | punch | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 39/39 commands obeyed security threshold, p50 loose 1/1 |
| strips | rip_strip | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 39/39 commands obeyed security threshold, p50 loose 1/1 |
| evasion | escape | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 39/39 commands matched overload verdict |
| evasion | descent | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 39/39 commands |
| blocking | engage | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 336/336 commands |
| blocking | sustain | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | PASS → PASS | 511/1024 retained past 2500 ms |
| blocking | steer | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 336/336 commands |
| blocking | rip | FAIL → FAIL | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 186/336 commands cleared against a resisting set |
| blocking | swim | FAIL → FAIL | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 188/336 commands cleared against a resisting set |
| blocking | refit | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 336/336 commands |
| evasion | juke | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | FAIL → FAIL | FAIL → FAIL | Escapes of 36 by technique 28 24 22 |
| evasion | spin | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | PASS → PASS | Escapes of 36 by technique 18 24 24 |
| evasion | hurdle | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | FAIL → PASS | FAIL → FAIL | Escapes of 36 by technique 0 0 0 |
| evasion | stiff_arm | PASS → PASS | PASS → PASS | PASS → PASS | PASS → PASS | FAIL → FAIL | Escapes of 36 by technique 0 0 0 |
| evasion | truck | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | FAIL → FAIL | Escapes of 36 by technique 0 0 0 |
| physics | collision | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 45/45 commands |
| physics | fall | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 45/45 commands |
| physics | avoidance | PASS → PASS | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | PASS → PASS | NOT POSSIBLE → NOT POSSIBLE | 45/45 commands cleared stationary obstacle |

## Final physical-v2.txt

~~~text
# Human men 0.1. Real-world standard 1.0 (RW). SI unless suffix specifies ms, us or degrees.
top_a top_b drive_a drive_b = 4.3 6 5.4 7.5 # RW3
brake_a brake_b lateral_a lateral_b = 2.5 6.5 3.3 6.5 # RW3
leap_min leap_a leap_b = 0.30 -0.515 1.685 # RW3
throw_a throw_b = -2.5 32.5 # RW3
min_height max_height = 1.60 2.15 # RW4
gravity = 9.81 # RW3,6-8
tick_us = 1000 # RW2, CX-6R
gaze_range_deg = 150 # RW2, CX-6R
torso_deg gaze_deg = 360 600 # RW3,6-8
back shuffle = 0.6 0.5 # RW2, CX-6R
sense_ms cadence_ms response_ms reflex_ms = 100 300 170 200 # RW3,6-8
centre spread = 0.7 0.4 # RW2, CX-6R
shoulder hip shoulder_width hip_width = 0.865 0.53 0.23 0.18 # RW2, CX-6R
eye_in_head hand_fraction = 0.58 0.25 # RW2, CX-6R
foot_length limb_radius = 0.15 0.045 # RW2, CX-6R
head trunk arm hand leg foot = 0.08 0.5 0.044 0.006 0.145 0.015 # RW2, CX-6R
air_density cd_low cd_high cd_begin cd_end = 1.204 .45 .25 12 18 # RW5
over_share over_s over_error = 1 0.348652931854 1 # RW2, CX-6R
side_share side_s side_error = 0.85 0.253565768621 1.15 # RW2, CX-6R
extend_share extend_s extend_error = 0.6 0.126782884311 0.3 # RW2, CX-6R
pitch_share pitch_s pitch_error = 0.4 0.142630744849 1 # RW2, CX-6R
exposed_s tucked_s braced_s = 0.095087163233 0.253565768621 0.348652931854 # RW2, CX-6R
down_deg up_deg = 10 75 # RW2, CX-6R
aim_deg accuracy_deg precision speed_cost run_cost = 0.6 3 0.6 0.4 0.5 # RW2, CX-6R
speed_sd touch_sd = 0.01 0.08 # RW2, CX-6R
catch_base catch_slope catch_width = 10 20 0.1 # RW3,6-8
hand_speed set_run = 5.07 0.9 # RW3,6-8
set_s unset_share one_share trap_share = 0.3 0.6 0.6 0.5 # RW3,6-8
two_window one_window = 0.146 0.088 # RW3,6-8
air_base air_balance = 0.85 0.15 # RW2, CX-6R
deflect cone_deg = 0.3 30 # RW2, CX-6R
simultaneous_ms swat_window hand_mass swat = 15.8478605388 0.146 1.2 0.5 # RW3,6-8
dive_share rise_s = 0.8 1 # RW3,6-8
plant_s plant_keep plant_divisor plant_limit = 0.1 0.5 8 6.18 # RW3,6-8
run_loss away_loss = 0.2 0.2 # RW2, CX-6R
cross_cost away_cost plant_cost = 0.6 0.3 0.5 # RW2, CX-6R
spin_max spin_cost = 119.89 0.15 # RW2, CX-6R
spin_sd spin_touch = 0.05 0.25 # RW2, CX-6R
axis_deg axis_touch_deg = 5 25 # RW2, CX-6R
inertia_ratio = 0.666666666667 # RW2, CX-6R
floor_mu = .6 # RW5
tangent_restitution = 0 # RW5
lift_limit = .25 # RW5
cone_base cone_vision edge_loss = 50 40 2 # RW2, CX-6R
radar_base radar_awareness radar_noise ball_divisor = 3 6 3 3 # RW2, CX-6R
bearing_min bearing_loss range_min range_loss = 0.5 2 0.02 0.08 # RW2, CX-6R
motion_min motion_loss motion_fraction = 0.3 1 0.05 # RW2, CX-6R
height_error reach_error mass_error = 0.03 0.03 0.08 # RW2, CX-6R
track_base track_focus focus_mid retain_base retain_focus = 20 8 0.7 2 2 # RW2, CX-6R
drift_min drift_loss = 0.3 1.2 # RW2, CX-6R
predict_min predict_loss = 0.25 0.75 # RW2, CX-6R
practice evidence_base evidence_skill = 0.25 0.5 0.5 # RW2, CX-6R
play_ms adjustment_ms preload_ms preloads = 3000 1500 2000 4 # RW2, CX-6R
say_ms hearing_m hear_full hear_edge = 300 18 0.5 0.5 # RW3,6-8
protected_s = 120 # RW2, CX-6R
signal_prior = 1 # RW2, CX-6R
belief_span belief_bins = 6 121 # RW2, CX-6R
avg_height avg_reach avg_mass = 1.877171561051 2.37463214837713 100.376970633694 # RW8, men 0.1
mean_top sd_top coef_h_top coef_r_top coef_m_top = 9.1196599690881 0.434491877890018 1.29570524031852 2.89630618645576 -0.0348718570303063 # RW8, men 0.1
mean_drive sd_drive coef_h_drive coef_r_drive coef_m_drive = 11.3568778979907 0.54638320898166 5.35165824768728 -2.27513518590827 -0.0267686219065818 # RW8, men 0.1
mean_brake sd_brake coef_h_brake coef_r_brake coef_m_brake = 7.70904173106646 0.350189407511599 3.04432810111949 -1.71813441708286 -0.0145586076308274 # RW8, men 0.1
mean_lateral sd_lateral coef_h_lateral coef_r_lateral coef_m_lateral = 8.52180061823802 0.45545343555903 1.3622440429528 -1.35808453035758 -0.0061681443114052 # RW8, men 0.1
mean_leap sd_leap coef_h_leap coef_r_leap coef_m_leap = 0.870892967542504 0.113880164587176 0.0659924058575815 -0.0213727104876276 -0.00243191244355231 # RW8, men 0.1
mean_catch_slope sd_catch_slope coef_h_catch_slope coef_r_catch_slope coef_m_catch_slope = 24.1415765069552 1.57793498374479 6.70264015769507 -0.00382428701658185 -0.0299610049150226 # RW8, men 0.1
mean_throw_max sd_throw_max coef_h_throw_max coef_r_throw_max coef_m_throw_max = 23.8003863987635 2.34372288143827 -23.7259700767193 19.3714047810564 0.0561215973813844 # RW8, men 0.1
mean_grip sd_grip coef_h_grip coef_r_grip coef_m_grip = 0.816027820710974 0.0800453069080371 -0.768011023483942 0.14997923475672 0.00670889863688839 # RW8, men 0.1
mu_run mu_set = 1 1.3 # RW2, CX-6R
body_restitution = 0.2 # RW2, CX-6R
step_base step_balance step_s = 0.6 0.4 0.25 # RW3,6-8
hold_nkg drive_nkg tear_s = 11.6 14.5 0.095 # RW3,6-8
one_grip wrap_q torso_q leg_q arm_q fabric_q = 0.5 1 0.8 0.8 0.6 0.4 # RW2, CX-6R
tech_base tech_rating stride_pin = 0.6 0.4 0.3 # RW2, CX-6R
k_push k_shed = 14.5 12.98 # RW3,6-8
shed_interval_ms = 207.606973059 # RW2, CX-6R
engagement_s = 2.5 # RW3,6-8
secure_nkg secure_base secure_skill = 5.82 0.5 0.5 # RW3,6-8
secure_braced secure_tucked secure_exposed secure_loaded secure_extended = 1.5 1 0.5 0.4 0.25 # RW2, CX-6R
jar_share low_shoulder low_stride = 0.022 0.45 0.8 # RW2, CX-6R
punch_s rip_share = 0.032 0.15 # RW3,6-8
juke_base juke_skill spin_base spin_skill = 0.6 0.3 0.5 0.4 # RW2, CX-6R
spin_human_s spin_time spin_gain slip_q truck_gain = 0.25 1.4 0.6 0.6 0.3 # RW2, CX-6R
credit_s = 0.5 # RW3,6-8
rewind_s head_sample_ms = 0.2 2 # RW3,6-8
neck_share hip_share knee_share elbow_share = 0.25 0.125 0.5 0.5 # RW2, CX-6R
hand_noise_base hand_noise_loss = 0.05 0.2 # RW2, CX-6R
hand_jitter_s hand_jitter_loss_s = 0.02 0.06 # RW2, CX-6R
ep_bin ep_short ep_mid ep_wide ep_early ep_late = 5 5.25 15.75 28 5 20 # RW8 PROVISIONAL
quality_ep persistence_s switch_ep switch_sigma = 0.5 1 0.03 0.5 # RW2, CX-6R
disk_nodes = 8 # RW2, CX-6R
fan_count aperture_cols aperture_rows = 12 5 3 # RW2, CX-6R
refine_steps correction_steps = 2 3 # RW2, CX-6R
horizon_steps = 3 # RW2, CX-6R
ep_near = 10.9489051095 # RW2, CX-6R
ep_carrier_us ep_near_us ep_far_us ep_keeper_us = 150 30 10 30 # RW2, CX-6R
arc_samples = 2 # RW2, CX-6R
flight_grid_mps flight_grid_ms flight_grid_s = 1.15207373272 79.2393026941 11.0935023772 # RW2, CX-6R
ball_body_e ball_body_mu = 0.35 0.5 # RW2, CX-6R
avoid_s = 0.475 # RW3,6-8
palm_floor palm_loss = 0.01 0.06 # RW2, CX-6R
flight_innovation = 22.4577444848 # RW2, CX-6R
strike_floor strike_loss = 0.02 0.1 # RW2, CX-6R
step_exit = 0.5 # RW2, CX-6R
fix_deg k_fix = 5 0.248031616210938 # RW8 fixation lab
palm_cos = 0.5 # RW2, CX-6R
orca_edges orca_steps = 16 16 # RW2, CX-6R
d_fall d_fall_width = 0.999977967101594 6.29590143033654e-05 # RW8, men 0.1
d_escape d_escape_width = 0.999998652659412 1.99636100645106e-06 # RW8, men 0.1
d_strip d_strip_width = 0.999749109468332 0.00038130953856752 # RW8, men 0.1
mass05 mass25 mass50 mass75 mass95 = 81.56 91 99.7 108.5 121.96 # RW8, men 0.1
roll = 0.9 # RW5
restitution = 0.60 # RW5
~~~
