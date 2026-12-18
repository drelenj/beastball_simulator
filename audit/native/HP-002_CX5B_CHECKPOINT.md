# OWNER BRIEFING

1. **Accomplished.** CX-5B measures a loss of balance relative to the athlete's intended movement. All 308 unopposed runs, cuts and stops finished without a fall.
2. **Available now.** A scenario can disturb a runner, schedule hand actions and inspect the resulting balance, block duration and contact history. Sight and contact share one body model each tick.
3. **Unproven.** At equal mass and ratings, 59 of 126 single-action blocks and 4 of 63 repeated-rip blocks lasted past 1.58 seconds. The lab supplied the actions. Live choices, match exposure and block calibration remain open.
4. **Blocking.** Neither continuous moving workload fits the interim contact allowance of 1.5 µs per elapsed millisecond. Testing the match average requires the live and dead time mix.
5. **Recommended action.** Have Claude review the recovery and hand-action fixtures before the decision layer uses them. Leave force calibration until decisions supply the hand fight.

## Evidence

**DESIGN COMPLETE** against [part 3b v1.2](cx/IDEAL_SPEC_part3b.md) and [the CX-5 review](cx/CX5_LEAD_REVIEW.md), archived from `aec5b0d78`. **IMPLEMENTED** on `codex/cx-5b` from `215a8a71`, engine revision [dc91aa7e](https://github.com/drelenj/beastball_simulator/commit/dc91aa7e). **TESTED** on the fixtures below.

| Gate | Result |
|---|---|
| Python and references | PASS. [1,830 tests and 23 subtests](cx/contact/python-suite.txt) passed in 1,240.46 s. No changes to b1, native, rosters or reference identities. |
| Local C++ Release | Seven of seven CTest groups passed in 31.77 s. Physical scan passed with 249 sourced parameters. Rules scan matched 36 rows and 86 numeric entries. |
| CX-1 through CX-4B | PASS. Foundation and RNG proofs, movement, T1–T10 and perception signatures agreed in [run 50248030505](https://github.com/drelenj/beastball_simulator/actions/runs/50248030505). The inherited reference files are unchanged. |
| CX-5 | Nine unchanged [signatures](cx/contact/signature.txt) for collision, grip, escape, pins, tackle, strip, moves, legality and head. Only C2 and C7 changed. The checkpoint also corrects an incomplete first copy of the block CSV. The rebuilt signature and aggregate tables did not change. CI now compares all published raw grids and the block distribution directly with the rebuild. [Lab row counts](cx/contact/gates.csv). |
| Moving runs | Both fixtures reproduced the CX-5 decision hashes, final track hashes and contact and head-check counts on every local pair. |
| Linux and Windows | PASS. [Engine run 50248471669](https://github.com/drelenj/beastball_simulator/actions/runs/50248471669) passed all five jobs. GCC and ClangCL matched all 14 contact signatures and both moving signatures. MSVC contract builds passed Debug and Release. |

### C2 · Balance

A re-plan seeds the gait with the supplied velocity and heading. Each motor tick advances that reference with the part 1 movement law. The actual body tries to close the difference with the same acceleration, braking, lateral and combined traction limits. A push uses the same budget. While moving under motor control, the fall test compares the horizontal velocity error divided by √(gravity / COM height) with the reachable step. Foot placement moves with the support frame. A push cannot re-base the reference. Contact-only scenarios that move the COM externally relative to planted feet also retain the displacement from that support. Call `replan` to initialise a scenario that starts in an intentional moving gait.

| Test | Evidence |
|---|---|
| [Unopposed movement](cx/contact/gait.csv) | Ratings 0.4–1.0 by 0.1, 11 starting speeds from zero to each rated top, sprint, left and right 90° cuts, stop. Three seconds per case. Peak error 0 m/s, 0 falls. |
| [Impulse](cx/contact/balance.csv) | 3,780 rows. Entry 0, 5, 10, 15 and 22.352 m/s. 36 impulses from 0 through 2,100 N·s with 100, 200 and 300 kg athletes. The lab also asserts the longitudinal case at each transverse row. No cross-speed change in critical error. |
| [Sustained push](cx/contact/push.csv) | 630 trials, six forces from 0 through 10 kN, up to 500 ms. 231 falls, all at the first error beyond reach. No additional fall from increasing mass or Balance with the other inputs fixed. |
| Recovery | Spending all traction leaves the 2 m/s lateral error intact for that tick. Freeing traction reduces the error next tick, with reference lateral speed still zero. Only an explicit re-plan resets that error. |

| Balance | 0.40 | 0.50 | 0.60 | 0.70 | 0.80 | 0.90 | 1.00 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Critical error, m/s | 4.761 | 5.011 | 5.262 | 5.513 | 5.763 | 6.014 | 6.264 |

At Balance 0.70 the critical impulse was 551.3, 1,102.5 and 1,653.8 N·s at 100, 200 and 300 kg. A sustained push can take different times to produce that error. At 200 kg and 8 kN it took 299, 292, 305, 313 and 319 ms in increasing entry-speed order. C2 replaces the old absolute-velocity table at 0 and 3 m/s with the extended impulse table and adds the gait and sustained push signatures.

### C7 · Hand actions

The per-athlete `contact_motor` stream draws a force multiplier and a signed onset offset once per new set, rip, swim, re-fit or stiff arm. Blocking controls both dispersions. For a planned stroke, supply its nominal `hand_at` in advance. With no lead time, an early sample starts on the command tick. There is no retroactive push. Onset rounds to the nearest ms. Negative force requests clamp to zero. Contact, legal band, balance and traction still constrain application. The [standards](../../engine/rules/physical-v1.txt) retain both starting coefficients at 50 N/kg.

| Blocking | Requested force SD | Measured SD | Requested timing SD, ms | Measured SD, ms |
|---|---:|---:|---:|---:|
| 0.40 | 0.17 | 0.1703 | 35.34 | 35.42 |
| 0.70 | 0.11 | 0.1102 | 23.98 | 24.03 |
| 1.00 | 0.05 | 0.0501 | 12.62 | 12.65 |

[Noise checks](cx/contact/hand_noise.csv) use 10,000 draws at each of seven ratings, with the same random sequence across ratings. The old block signature changes because the [raw sweep](cx/contact/block.csv) now includes the sampled onsets, forces, seed and attempt count, plus 1,701 repeated-rip cases paired to the single rips. The noise check adds a signature. The 3,402 single actions retain the original mass, hand offset, rating and technique grid.

[All 300 groups](cx/contact/hold_times.csv) separate blocker mass and relative Strength and Blocking. The defender is 200 kg. The following rows have zero rating gaps. Both sides are braced. The repeated fixture schedules another rip and blocker re-fit every 189 ms, retaining hand travel and speed across attempts. The first actions are scheduled one cadence before initial contact. The observation ends at 2,000 ms, so a duration of 2,000 is censored if still engaged. Cap columns in the linked table measure the first stroke.

| Blocker kg | Action | n | P10 / median / P90 ms | Held past 1.58 s | Shed by 2 s |
|---:|---|---:|---|---:|---:|
| 150 | Single, pooled | 126 | 42 / 70 / 168 | 6.35% | 93.65% |
| 150 | Repeated rip | 63 | 44 / 75 / 151 | 0% | 100% |
| 200 | Single, pooled | 126 | 50 / 259 / 2,000 | 46.83% | 53.17% |
| 200 | Single rip | 63 | 50 / 305 / 2,000 | 47.62% | 52.38% |
| 200 | Single swim | 63 | 48 / 194 / 2,000 | 46.03% | 53.97% |
| 200 | Repeated rip | 63 | 50 / 263 / 1,154 | 6.35% | 93.65% |
| 250 | Single, pooled | 126 | 69 / 2,000 / 2,000 | 84.13% | 15.87% |
| 250 | Repeated rip | 63 | 157 / 2,000 / 2,000 | 65.08% | 38.10% |

In the 200 kg single-action rows, 23/126 blocker strokes and 29/126 defender strokes reached the traction cap. With a +0.30 edge in both Strength and Blocking, 55/56 held past 1.58 s. With −0.30 in both, 0/56 held. The earlier noise-free equal group was 126/126. These are fixture proportions. No hold-time target was used to adjust either force.

### C10 and P10 · Shared geometry and motion history

`Arena::prepare(t)` transforms the ten segments, derives the bounds, subdivides the contact capsules and appends to one motion store. Translation alone reuses the athlete's rotated local offsets. Changes of joints, joint velocities, torso angle or dive posture invalidate them. `Core::step` and hand signals may borrow that immutable frame, checking time and roster order. The decision view receives only delivered observations. `Arena::step` consumes the prepared frame. Each head witness reads the same history available through `Arena::history()`, with 2 ms head and neck samples and 1 ms swept strike paths. A fall that changes tilt during resolution evaluates only the new vertical supports for grounding. The lab matched the full pose at 1,001 tilts and checked one history append per tick.

[Five paired trials](cx/contact/moving/trials.csv), Linux GCC 14.2 Release on AMD EPYC 9V74, one pinned logical CPU, alternating version order. The Python suite was running on the same host. The [moving fixture](../../engine/tests/contact/moving.cpp) supplies 28 moving bodies for 30,000 consecutive 1 ms ticks in each scene. It imposes the same translations and velocities on both versions so that a previous contact cannot change the next optical input. The spread scene uses the P10 grid and platforms. The crowded scene has opposed sets and swims. Timing excludes fixture motion and output hashing. In CX-5, a timer around perception's scene refresh moves that time from occlusion into the geometry row alongside contact pose preparation. In CX-5B the common frame is charged once. Initialization of contact flags and hand commands now falls under broad phase.

| Local median µs/tick | Spread CX-5 | Spread CX-5B | Crowd CX-5 | Crowd CX-5B |
|---|---:|---:|---:|---:|
| Geometry | 15.408 | 5.158 | 15.903 | 5.326 |
| History | 4.971 | 4.151 | 6.122 | 5.683 |
| Broad phase | 0.702 | 1.239 | 0.967 | 1.116 |
| Resolution excluding head verdict | 1.060 | 1.127 | 10.115 | 9.739 |
| Head verdict | 0 | 0 | 0.930 | 0.968 |
| Balance and cleanup | 1.575 | 1.597 | 1.853 | 1.700 |
| Occlusion | 5.879 | 6.356 | 23.989 | 25.733 |
| Capture | 5.677 | 5.063 | 8.137 | 8.038 |
| Memory | 1.722 | 1.575 | 2.343 | 2.411 |
| Beliefs | 0.962 | 0.830 | 0.476 | 0.601 |
| MESH | 0.277 | 0.245 | 0.274 | 0.278 |
| View and stub | 0.260 | 0.249 | 0.166 | 0.166 |
| **C10 excluding geometry** | **8.27** | **7.92** | **20.27** | **19.09** |
| **P10 excluding geometry** | **15.64** | **14.18** | **35.43** | **36.97** |
| **Whole tick** | **39.128** | **27.493** | **71.577** | **61.540** |

Totals are independently measured medians. The two subtotals take the median after summing each trial's stages. The whole tick includes overhead. The [spread](cx/contact/moving/spread.csv) and [crowd](cx/contact/moving/crowd.csv) comparisons cover final track keys, positions, velocities, variances, all 4,452 stub choices per scene, and counts. The crowd produced 207,845 contacts and 1,076 head checks. These measurements differ from the standalone stationary P10 gate and the historical CX-5 cost files in the parent directory.

[CI measurements by stage](cx/contact/moving/ci.csv) from the engine run, one moving trial per platform. Linux measured 19.19 µs spread and 43.75 µs crowded, Windows 30.05 and 59.16. The stationary Linux P10 median was 4.87 µs. The separate C10 run measured 20.21 µs on Linux and 24.73 on Windows.

The interim allowance of 1.5 µs per elapsed ms corresponds to 5.976 s over 3,984 elapsed seconds. The stretch allowance of 0.25 corresponds to 0.996 s. Even excluding geometry, the two new continuous tests cost 7.92 and 19.09 µs per active tick in contact stages. No integrated duration is inferred.

### Reproduction

Use clean Release builds with the same compiler and an available CPU index. The comparison script adds one timer to a temporary copy of the old perception source. It links against the old library and verifies scene signatures on each pair.

```sh
cmake -S engine -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
python -m engine.tests.contact_report build/contact audit/native/cx/contact
python -m engine.tests.prism_report build/perception
python -m engine.tests.standards
python -m engine.tests.rules
python -m pytest -q b1 native
mkdir -p build/cx5
git archive 215a8a71 engine | tar -x -C build/cx5
cmake -S build/cx5/engine -B build/base -DCMAKE_BUILD_TYPE=Release
cmake --build build/base --target cx_core --parallel 2
python -m engine.tests.shared_report build build/cx5/engine build/base/libcx_core.a build/pairs 2
```

## Proposals

Measure the active fraction of match time and the number of contacting pairs per tick before setting an integrated performance gate. Profile history writes in open play and occlusion in crowds separately. Retain the swept strike paths and the current head verdict fixtures for any optimization. Revisit the engagement distribution after CX-6 supplies decisions.
