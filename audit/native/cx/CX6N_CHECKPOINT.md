# OWNER BRIEFING

1. **Accomplished.** IMPLEMENTED and TESTED a motor bench covering all twelve groups in the build ladder. It uses the delivered CX-6M branch at `9f92d51b`. The [action table](nulla/CERTIFICATION.md) records the five checks separately.
2. **What the engine can do now.** It can replay identical throws against different hand placements, run the tackler against the same straight, curved and cutting paths, and separate missing the carrier from losing the ball before grounding. The [164 viewer clips](nulla/replays) include at least twelve per group.
3. **Unproven.** Rung N has not cleared certification. The median receiver secured 1,096 of 1,354 reachable throws. The median tackler made contact in 72 of 72 trials and got 52 tackle credits. Each target is 90%.
4. **Blocking.** Placement and ball security still affect these results under perfect information. Several independent anchors also fail. Live tactics, physical standards, rules and Python references remain unchanged.
5. **Recommended action.** Keep the next review on the motor bench. Inspect the first solid contacts and the twenty loose balls before interpreting a new TL1 run. DreLen alone decides acceptance.

## Evidence and gates

The 480 cells comprise 308 PASS, 42 FAIL and 130 NOT POSSIBLE. Thirty-two rows contain a failure. The [CSV](nulla/certification.csv) and [readable version](nulla/CERTIFICATION.md) are two renderings of one table. [Ordered sweeps](nulla/ordering.csv) show each measured quantity and its direction. [Raw files](nulla/raw) include the failed trials. The branch uses the catalog in [BUILD_LADDER](https://github.com/drelenj/beastball_simulator/blob/e11d13b69/audit/native/cx/BUILD_LADDER.md) and the lead's [CX-6M review](https://github.com/drelenj/beastball_simulator/blob/2ff1863e9/audit/native/cx/CX6M_LEAD_REVIEW.md). These are scripted tests with perfect information. The two new path solvers take sampled trajectories. Only the bench supplies truth. Their use with live belief forecasts remains untested.

| Check | Measurement | Result |
|---|---|---|
| Catalog | 95 scripted cases and the median launch bank. Three body profiles, seven rating levels, 1,002 one-axis sweeps plus the paired Catching sweep | TESTED |
| Catchable throws at median size, 0.7 | 80.95% secured, 90% required | FAIL |
| Committed scripted tackle, median size, 0.7 | 72.22% credited, 90% required | FAIL |
| 1 m disk at 20 m | 363/1,024 at diameter 1 m, 839/1,024 even at radius 1 m. Target 90% | FAIL |
| Handoffs on clean overlap | 2,048/2,048 planned and signalled. Opportunity participation confirmed on 1,071/2,048, 95% required | FAIL on opportunity |
| Even block sustained past 1.58 s | 21/128 against repeated rip. Target about half | FAIL |
| Bow Accuracy | In-band hits per 1,536 launches at median size were 58, 82, 104, 138, 221, 336 and 568 | PASS on order |
| Movement | 90% at 1.161 s and 15.81 m. Stop in 0.724 s and 8.084 m. Radius 14.83 m. Following cut 1.042 s. At 0.7, 50 m in 3.70 s. Acceleration advantage 0.727 m, overtake at 10.52 m | PASS |
| Leap and recovery | 3.0 m at 1.0 with and without approach. Get-up 380 ms after diving | PASS |
| Reproduction | Release CTest target `nulla`, deterministic inputs and comparison of measurements and replay times in [CX CI](https://github.com/drelenj/beastball_simulator/actions/workflows/cx.yml?query=branch%3Acodex%2Fcx-6n) | See run on this commit |

### Catch placement first

The [1,800 launches](nulla/launch_bank.csv) are frozen median-body P1 releases, 5–20 m, 600 each stationary, led and timed. Each includes the actual initial velocity and spin, the announced pocket, the warning lead and expected flight time. The stationary body stays put. A moving body translates at constant speed from its initial spot through the announced pocket with the chest one sixth of body height behind it. This removes receiver choice and inference. The resulting 1,354 reachable throws are a different denominator from the 1,311 on the previous moving paths. The previous 62.8% is context only.

The oracle intersects both shoulder radii and both palm travel bounds plus the capture window at each millisecond through the announced arrival plus one cadence. It is an optimistic reach test. It does not exclude a throw after a solid strike, impose a favourable palm angle or require a successful catch. The actual trial uses the launch, stepped flight, palm-side test, two-hand window, capacity roll and swept solid contacts. The hands prepare from the warning. Their post-release travel is limited to 11 m/s relative to the body. A ball must arrive within 60° of the palm normal. Every arm retains the same denominator.

| [Mode](nulla/catch.csv) | Windows | First forearm | Solid hand | Other body | No touch |
|---|---:|---:|---:|---:|---:|
| 0 Announced point and time |239|44|119|500|452|
| 1 Solve the incoming path with axial palms |1,066|50|23|109|106|
| 2 Same with centred placement |1,101|25|16|106|106|
| 3 Solve both wrists with palm inclination, actual errors |1,096|64|89|90|15|
| 4 Same with centred placement |1,143|28|79|89|15|

Mode 3 is the motor under test. It looks for the first fully supported palm centre and retains the closest feasible edge on the incoming path if neither wrist can support an earlier centre together. The tilt search minimises the larger wrist extension inside the facing limit. The near side of the capture window can be entered before the chosen centre. Modes 5 and 6 in the CSV instead aim at the first geometrically possible edge with and without placement noise. The centred controls remove placement noise only. Technique 1.0 still has its prescribed nonzero error.

All 1,096 window entries in mode 3 secured. Of the 258 failures, 82 hit a solid before the first radial opportunity. Of the 64 forearm strikes, 56 occurred after a floor impact. Of the 89 hand strikes, 88 followed floor impact. No incoming solution was found for 15. [Interference](nulla/interference.csv) separates these cases. On identical throws the [seven Catching levels](nulla/skill.csv) secured 929, 998, 1,056, 1,096, 1,120, 1,135 and 1,139. Even the centred run retained 211 failures. Neither the body nor the eligibility denominator was reduced to clear the gate.

### Tackle approach second

[Paired trials](nulla/tackles.csv) start 10, 20, 30 and 40 m apart. Each even-rating gap has six seeds with alternating turn direction. The 24 trials per path include repeated paths. The carrier starts at half rated speed, follows a part-1 rail and never chooses an evasion. The two controls use the same motor, contact law, aim draws and credit rules. The short look targets one frame ahead. The new solver uses the earliest sampled interception under the scalar acceleration bound, recomputes every 63 ms and brakes on an overshoot. The movement integrator still enforces turn and traction limits. After contact the carrier is free to respond physically. Observe up to 750 ms beyond contact or 4 s total.

| Median body | Short-look contacts | Short-look tackles | Intercept contacts | Grip acquired | Intercept tackles | Loose before grounding |
|---|---:|---:|---:|---:|---:|---:|
| Straight |24|24|24|0|24|0|
| Curve |18|6|24|8|16|8|
| Cut |24|2|24|12|12|12|

A collision can earn a tackle without a wrap under §6.2. All twenty uncredited intercepts lost possession on the first contact tick, before grounding. The struck part in each loose-ball witness was the carrying upper arm (site 5). The impulse divided by the punch interval gave 76.0–137.6 kN against 2.73 kN of tucked security. The ball-security test in `Arena::lose` applies before the carrier-at-grounding check. These remain misses against the specified tackle anchor. The [approach log](nulla/raw/approach.csv.gz) includes the loose time, source of the loss, force, last credited contact and grounding. The Tackling sweep also shows reversals of up to half a millisecond in the four-gap mean first-contact time when the perturbed hand hits first. The event clock has 1 ms resolution. No TL1 results are inferred from this exercise.

### How to read the other rows

* **Outcome** records the commanded action in the stated fixture. A catch trial separates creating a valid contact from the subsequent random secure roll. A strip is checked against security, and evasion initiation is separate from beating an opponent. The full end-to-end catching, tackling and evasion results are in the anchor column. A failure is retained when a commanded contact was missed and the posture might have prevented it.
* **Optimum** tests the directly specified quantity at the top of each swept axis against an independent formula. Examples are the discrete speed envelope, anatomical reach, apex, earliest pose completion, throw ceiling, contact probability and grip capacity. Numerical tolerances are 1e-7 in the observed unit, 1e-5 m on sampled jump height. These tests do not establish globally optimal movement against every possible opponent. Where only a collision history or an outcome count is available, the comparison is marked NOT POSSIBLE. The bank fails even the idealised zero-placement-error check.
* **Error** tests the input to a shared actuator where appropriate. The [noise trials](nulla/raw/noise.csv.gz) use 8,192 draws per law per cell. The diagnostic limits are four standard errors on signed bias and 5% on width. Unsigned axis tilt uses the second moment. The smaller handoff and arrow samples use 8% on width and the directional swat uses 10%. These are reporting conventions. No execution parameter was fitted. There is no stochastic-law check for a deterministic action.
* **Monotone** requires no reversal on matched starts within each body and axis. A flat response passes weak ordering. A higher final success rate is also required for the evasion anchor. Timing, reciprocal dispersion, speed, grip or the applicable success frequency are recorded separately. A reversal is shown even if it is smaller than the sampling error.
* **Anchor** uses the lead's named rates. No anchor or no applicable comparison is marked NOT POSSIBLE, never counted as a pass. The 1 m disk is measured both ways because radius versus diameter was unspecified. “About half” is tested against two binomial standard errors around 50% for 128 starts.

The three roster profiles are the diagonal of the [field grid](decisions/cx6j/grid.csv), rows 0, 4 and 8. Those rows pair 1.94, 2.37 and 2.95 m with arm-span ratios 0.95, 1.06 and 1.14. The bench varies one rating at a time by 0.1 with the rest at 0.7. Mass travels with the body profile. Both participants have the same profile in a duel. Do not interpret these rows as independent mass effects. The Keeper takes the same physical tests with a supplied command. Goalkeeping choice and the live save band are outside this rung.

### Failure register

| Rows | Observed stage and evidence |
|---|---|
| Catch | The very first geometric edge alone yielded 680 windows and 507 forearm strikes. The first supported centre with inclination yielded 1,096 and 64. The common wrist target and wrist travel still allow a solid to arrive first. |
| Approach and credit | Interception closes the observed contact gap. The remaining curve and cut misses precede the grounding rule. The first-contact timing reversals occur on the Tackling axis. |
| Hip, thigh, ankle | The low command uses an upright shoulder and a bounded hand path. The smallest body never acquired the hip. No body acquired the thigh or ankle. The [grip log](nulla/raw/engagement.csv.gz) distinguishes a missed grip from an incorrect site. |
| All throw rows, including Keeper distribution | The shared Touch speed draw is clipped at full capacity. At 0.7, intended speed-error SD 1.596 m/s, delivered SD 0.922, mean −0.637. At half effort SD 0.794 against 0.798, mean −0.0066. A bounded speed already at its upper limit cannot have both nonzero variance and zero bias. The [20 m target](nulla/raw/target.csv.gz) uses the low solution, same-height centre and a full-effort overhand command. |
| Opportunity | At the jittered instant, the two arm lengths overlap. The existing live compatibility check also requires an unannounced runner to be approaching. The [exchange file](nulla/raw/exchanges.csv.gz) shows physical availability and participation separately. The stricter check stays in the gate. |
| Block sustain, rip, swim | With one opposing stroke per cadence the [even set](nulla/raw/blocks.csv.gz) lasted on average 570 ms at median size. At the seven Blocking levels the tail counts were 6, 8, 13, 21, 30, 46 and 71 of 128. Against a resisting set both shed commands cleared in 11/16 even trials. They currently share the same force contest. The bench cannot prove that every resisted attempt was winnable. |
| Juke, spin, stiff arm, truck | The move begins and the rated physical response matches its equation. With twelve fixed approach offsets per body, juke escapes reverse as timing changes. The other three yielded zero clean escapes. Hurdle rose from zero to one out of 36. The measured [escape criterion](nulla/raw/escape.csv.gz) requires passing the opponent, retaining the ball, staying up and having no active hold at the endpoint. |
| Avoidance | Against a visible stationary body 6 m ahead, 53/84 cleared without segment overlap. The largest build cleared only two Agility settings. The present local steering choice and traction limits do not establish whether each remaining collision was avoidable. |

The arrow panel spans 20–80% of target height. Each body and rating has 256 shots per distance from 20 through 70 m. The [arrow rows](nulla/raw/arrows.csv.gz) distinguish contact from a panel strike. The launch legality check is tested separately. Out-of-zone bench ranges use flight only. No illegal live release is authorised.

### Reproduction

Run from the root with C++20, CMake and Python 3.12 or later.

```sh
cmake -S engine -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release --target cx_nulla --parallel 2
ctest --test-dir build -C Release -R '^nulla$' --output-on-failure
python engine/tests/nulla/certify.py build/nulla
```

Only use `--record` on the last command to regenerate evidence deliberately. CI compares trial data, table cells and clip times. Numerical file comparisons allow 1e-7 absolute or relative variation in floating-point output. A green reproduction job can reproduce failed sporting gates. The original Python simulation, C++ live choices and earlier reference files have no new policy. The replay clocks are local to a script. A fixed set or a force test can have no visible translation. The intent is imposed, with no ranked alternatives. The release clips begin at launch. The position used as a ball marker in dry exercises is for the viewer only.

## Proposals for lead review

1. Test each wrist against the swept forearm, hand and lower-body volumes while solving the incoming trajectory. Separate static reach from feasible two-hand entry after a bounce. Keep the optimistic denominator alongside the constrained one.
2. Mirror the carrying arm as well as the cut and test the credited grounding and forced loose ball as distinct results. Keep the current tackle numerator until the owner rules otherwise. Add a physically reachable lowering or diving approach before requesting the low wraps.
3. Specify whether the throw precision law applies to the motor command or delivered speed at saturation. Confirm the disk convention and effort for the 20 m target. Keep the hard ceiling.
4. Test explicit receiving assent independently from current radial direction in the opportunity case. For hand fighting, separate re-engagement from repeated independent clearance attempts. For evasion and avoidance, compare onset times and feasible paths under the same movement limits before proposing a change to any rating map.
