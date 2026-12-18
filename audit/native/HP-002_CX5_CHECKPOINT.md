# OWNER BRIEFING

1. **Accomplished.** CX-5 resolves contact from the body parts that meet. All five open-field tackle techniques grounded a carrier in the lab. The head-contact test distinguishes a strike from a player moving into the strike path.
2. **Available now.** A scenario can supply movement, contact intent, grip, carry pose and evasion. The engine reports contact, loss of the ball, grounding, tackle credit and foul verdicts.
3. **Unproven.** The tests supply decisions. Live block duration, evasion success and whole-match cost remain unmeasured. Equal fixed-contact blocks all lasted to the two-second observation limit.
4. **Blocking.** No contact correctness miss in the lab grid. A crowded tick sustained all match would exceed the single-core time budget. Flagrant enforcement belongs to the rules block.
5. **Recommended action.** Have Claude review the motion witnesses and the fixed-contact fixture before using these outcomes in the decision layer. Keep the two force settings at their specified starting values for calibration.

## Scope and evidence

**DESIGN COMPLETE** against [part 3b v1.1](cx/IDEAL_SPEC_part3b.md) at 4b965dd30 with addendum 2 and [rulebook §8.3a](../../BEASTBALL_RULEBOOK.md) at 177052a83 governing the verdict. The earlier penalty paragraph in the archived spec is superseded. **IMPLEMENTED** on codex/cx-5 from CX-4B e5feab50. **TESTED** on the following finite fixtures. The most recent engine change is [0e4b6328](https://github.com/drelenj/beastball_simulator/commit/0e4b6328). The checkpoint expands C3's test grid.

| Gate | Evidence |
|---|---|
| Python suite and references | PASS, [1,830 tests and 23 subtests](cx/contact/python-suite.txt) in 1,194.03 s. No edits to b1, native, the workbooks or existing reference files. |
| Local Release | Seven CTest targets passed. Rule scan matched 36 rows and 86 keys, physical scan passed with 245 sourced values. 20 cases remain on the pending list. |
| Inherited CX-1 through CX-4B | PASS, [initial run 50229774067](https://github.com/drelenj/beastball_simulator/actions/runs/50229774067) and [engine run 50230250128](https://github.com/drelenj/beastball_simulator/actions/runs/50230250128). Foundation proofs, earlier lab results and pinned signatures retained. |
| Contact determinism | Linux GCC and Windows ClangCL both matched the 11 engine-run hashes. The final test-only grid expansion changes the escape hash. The workflow checks [all eleven](cx/contact/signature.txt) including that expansion on the checkpoint push. |
| C1–C9, C11 | PASS. [14,731 records](cx/contact/gates.csv) in eleven deterministic tables. Extra assertions cover integrated actions. |
| C10 | Report only. [Local trials](cx/contact/trials.csv) and CI measurements below. |

### Contact evidence

| Lab | Measured result |
|---|---|
| [C1 collisions](cx/contact/collision.csv) | 972 trials, 100–350 kg. Maximum momentum residual after accounting for ground impulse 6.77 × 10⁻¹³ N·s. Normal restitution 0.2 within 10⁻⁹. Largest normal contact energy change −3.75 J. No airborne ground impulse. |
| [C2 balance](cx/contact/balance.csv) | 1,512 impulse rows at rest and 3 m/s. The first fall coincides with the capture point leaving reach. Additional checks apply continuous push, frozen toppling and shared traction. |
| [C3 grip](cx/contact/grip.csv) and [escape](cx/contact/escape.csv) | 1,176 grip cases plus 4,802 drives against lower-torso holds at 200 kg per player. At 1 m/s, 2,401/2,401 one-hand and 1,362/2,401 two-hand holds tore. Equal load holds. A sub-60 ms overload resets when relieved. |
| [C4 pins](cx/contact/pins.csv) | Throwing-arm and two-arm upper-torso pins stop starts and wind-ups. A release already in progress completes. A leg wrap limits top speed to 30% and prevents takeoff. |
| [C5 tackles](cx/contact/tackle.csv) | One-second trials. Ankle 6/18 at 409–588 ms, drag 11/12 at 307–407 ms, hit 6/6 at 282–287 ms, upper wrap with drive 6/18 at 471–586 ms, contain then drive 6/18 at 533–593 ms. Grounded trials checked the ball spot, credit and third-tackle turnover. |
| [C6 ball security](cx/contact/strip.csv) | 929 loose outcomes in 2,450 pose, force and rating cases. The test uses strict force excess and checks the first free-flight state. Separate arm impacts check carrying side, control at impact and attempt credit even when the ball comes out. |
| [C7 block and shed](cx/contact/block.csv) | 1,694/3,402 hands cleared by two seconds. Each side hit its traction cap on 756 trials. No hold-time gate. |
| [C8 evasion](cx/contact/moves.csv) | 175 combinations. 126 legal, 49 refused. Checks include weak torso grip slip, free-arm push, move timing, leap and posture. |
| [C9 legal band](cx/contact/legality.csv) | 17 capsules × two possession states × three freeze states. Additional witnesses cover off-ball grips and tackles, block holds, thaw, immune Keeper and dead play. High contacts go to C11. |
| [C11 head and neck](cx/contact/head.csv) | 56 swept-path cases plus two directions of a live clash. 34 flagrant and 24 no-call rows. All phase pairs agreed. Both directions in the clash were flagrant at 128 ms. |

C5 varies defender mass (180 and 260 kg) and paired Strength/Tackling (0.5, 0.8, 1.0) against 180 kg. The two drag rows per condition use 8 m/s and the defender's rated top speed away from the carrier. The hit closes at 18 m/s. The other three fixtures start together at 0, 3 and 5 m/s. Unopposed carriers stayed up at those three speeds. Upper wrap and contain then drive grounded only at 5 m/s. A negative time denotes no tackle in the window. These are grid counts, with no sampling interpretation.

### Blocking at the starting values

Both k_push and k_shed are 50 N/kg. For a planted, centred athlete the limit is 43.836 N/kg. The cap begins above Strength 0.87672 at full technique and above 0.99627 at technique 0.7. At technique 0.4 it does not bind. The table pools seven hand offsets and both rip and swim. Gaps are blocker minus shedder. The shedder weighs 200 kg. [All 225 groups](cx/contact/hold_times.csv) include separate rip and swim results. Percentiles are nearest sample ranks with holds still active at two seconds recorded at 2,000 ms.

| Blocker kg | Strength gap | Blocking gap | n | P10 / P50 / P90 ms | Held past 1.58 s | Shed by 2 s |
|---:|---:|---:|---:|---|---:|---:|
|150|0|0|126|54 / 66 / 92|0%|100%|
|200|0|0|126|2000 / 2000 / 2000|100%|0%|
|250|0|0|126|2000 / 2000 / 2000|100%|0%|
|200|−0.3|0|84|55 / 61 / 70|0%|100%|
|200|+0.3|0|84|2000 / 2000 / 2000|100%|0%|
|200|0|−0.3|84|89 / 131 / 2000|16.7%|83.3%|
|200|0|+0.3|84|2000 / 2000 / 2000|100%|0%|

This isolates hand clearance with feet planted and frame held in place. Relative force accelerates the contacting arm and hand, sideways for a rip and upward for a swim. Equal forces from rest yield zero relative displacement. Loss of hand contact also terminates the block. Later targets are about 50% at parity and 80/20 at a 0.3 advantage. Neither knob was adjusted.

### What is physically resolved

- [Body and motion](../../engine/src/contact.cpp) use the existing segment endpoints, radii and mass fractions. Splits for neck, hip, elbow and knee are engineering approximations in the [standards](../../engine/rules/physical-v1.txt). Each contact stores the sites, point and normal. A pair uses the fastest closing normal, then greatest overlap for ties, to avoid applying a full body impulse per overlapping capsule. Effective mass interpolates from the struck link to the body by absolute torso alignment. A set brace couples the full mass. The 0.2 restitution check uses the effective masses, with equal and opposite impulse passed to body translation and the braced ground reaction accounted separately.
- [Engagements](../../engine/src/engagement.cpp) use the remaining traction after locomotion, and linearly reduce available drive and push by the fraction of step reach already occupied. A held link loads the grip from relative slip over a step and the carrier's effort. A closed wrap permits elbow extension to anatomical reach, then shares separating momentum. Containment can support weight up to remaining grip and traction. The fall uses unsupported weight and CX-3's torso tilt. This is a reduced body model. It does not solve full joint dynamics.
- The capture test uses absolute velocity as written. For the 2.5 m lab body at Balance 0.7, a stationary support directly below the centre of mass permits 1.166 m of step reach. A sprint can put the capture point beyond it without any contact. The unopposed controls cover only 0–5 m/s. A running gait at sprint speed remains an integration risk.
- Tackle witnesses use the 320 ms inclusive credit window. The caller supplies posed trajectories, command inputs, protected status and the carried ball position each tick. Choice, fatigue and possession restart orchestration remain later work. No new contact-specific rating or random draw was introduced.
- [Head motion](../../engine/src/head.cpp) uses 64 head/neck samples at 2 ms, interpolating the rewind state at odd ticks. The striker's capsule endpoints and radii are retained at 1 ms for 127 instants. The test projects the struck part at constant velocity from 126 ms earlier, using the available history at startup. It sweeps actual strike segments in that frame, including tangencies between samples. The witness identifies time, actor and team, victim, body sites, spot, force, possession, rule and verdict. No force threshold. No award, possession change, exclusion, evaluation removal or disqualification is applied here.
- [Python comparison](cx/contact/python.csv) uses the existing push function and the captured FINAL5 assumptions and formulas in [the contact audit](cx/CONTACT_AUDIT.md). At 200 kg and ratings 0.7, Python gives grip and escape 3,000 N each, push 4,595.63 N, restitution 0.1 and base strip hazard 0.04872/s. CX-5 gives 4,928 N for a full wrap, 6,744 N centred unbraced drive, 6,160 N push and restitution 0.2. A hazard per second has no direct translation into a punch force. The Python load and declared-region model has no equivalent for the segment, pose, support or rewind fixtures.

### C10 on one core

The [workload](../../engine/tests/contact/head.cpp) prescribes 28 moving athletes in four ranks for 30,000 consecutive 1 ms ticks. The pair spacings and velocities vary continuously. Each trial recorded 207,845 pair-ticks in contact and 1,076 head/neck motion checks. The meter surrounds the contact step, including history and event emission. It excludes fixture motion generation, decisions, perception and other engine work. Measurements include stage timer overhead.

Local Release runs pinned to logical CPU 2 took 29.87, 28.10, 32.46, 32.51 and 30.82 µs/tick. [Stages](cx/contact/cost.csv) come from the trial with median total. CI times are individual runner measurements from the [Linux](https://github.com/drelenj/beastball_simulator/actions/runs/50230250128/job/154918321356) and [Windows](https://github.com/drelenj/beastball_simulator/actions/runs/50230250128/job/154918320943) proofs for 0e4b6328.

| µs per tick | Local | CI Linux | CI Windows |
|---|---:|---:|---:|
|Pose and bounds|12.042|9.905|12.213|
|Head and strike history|5.127|2.071|4.408|
|Broad detection|0.830|0.697|0.757|
|Resolution excluding head test|10.159|16.322|10.551|
|Head verdict|0.878|0.740|0.419|
|Balance and grounding|1.724|1.278|1.750|
|Total including timer overhead|30.818|31.072|30.159|

Head history includes the separate strike paths as well as the victim rings. The resolution row includes narrow contact detection, impulses, holds and ball security. Verdict time is subtracted from that row. At the local median, 30 s of continuous crowding costs 0.925 wall seconds. Extending this stress workload over [3,983.999 s](cx/performance/projection.json) would cost 122.8 s for contact alone. That extrapolation assumes constant crowding, including during stoppages. The current fixture gives no match frequency for that state.

### Reproduction

From the repository root on Linux with the CX test dependencies installed, use the following commands. The workflow uses the Release subdirectory on Windows. The numeric signature reads each round-trip decimal as an IEEE double. Timings, summaries and Python comparison data are excluded.

```sh
cmake -S engine -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
python -m engine.tests.contact_report build/contact
diff audit/native/cx/contact/signature.txt build/contact/signature.txt
build/cx_contact engine/rules/section13.txt build/contact --cost
python -m engine.tests.standards
python -m engine.tests.rules
python -m pytest -q b1 native
```

The [workflow](../../.github/workflows/cx.yml) also builds the Python bindings and runs the earlier CX proofs. The contact translation units and fixtures passed a separate GCC address and undefined-behaviour sanitizer run at -O1 with all signatures unchanged. Process tracing prevented LeakSanitizer from completing, so that run used leak detection off.

## Proposals for review

1. Budget contact at **1.5 µs per elapsed millisecond on average**, about 5.98 s of the 25 s allowance on the prior duration example. A stretch allocation of 0.25 µs is about 1 s of the 4 s aim. At the measured local rate the first budget allows at most 4.87% of elapsed time at full crowd cost even if the other ticks cost nothing. Measure crowd exposure and ordinary moving play in CI before setting a hard gate. Reuse transformed geometry and share motion history with the other consumers before changing contact resolution.
2. Have the lead specify a running support trajectory for the sprint case and test the moving hand and foot controls before interpreting the even-match hold rate. Keep the head-contact penalty tally and all flagrant enforcement in the rules block.
