# OWNER BRIEFING

1. **Accomplished.** CX-3B implements the corrected planted throw and the on-the-run throw. The motor precision and timed jump checks pass. The 25 m directional hit-rate test has misses.
2. **What the engine can do now.** A scenario can choose either technique, supply the approach and throw direction, and obtain the release time, residual body motion, ball velocity and sampled error.
3. **Unproven.** The accuracy ordering is not universal. Player choice of technique and takeoff time belongs to part 3. These measurements use prescribed choices.
4. **Blocking.** The requested 25 m comparison includes throws with insufficient range. The optimized Microsoft compiler still faults in the arm calculation. The native build retains its existing workaround.
5. **Recommended action.** Review the ordering results and the target definition at the end of this report. Leave the measured rows and physical parameters intact.

## Evidence for CX-3B

**DESIGN COMPLETE** refers to the lead's [v2.2 specification](cx/IDEAL_SPEC_part2.md), source `claude/hp002-audit` at `43e110f51`. **IMPLEMENTED** and **TESTED** cover the scenarios below, based on `codex/cx-3` at `df3985b4349d97894fc0953c3100cb950fe36dae`. See the [independent CX-3 review](cx/CX3_LEAD_REVIEW.md).

| Gate | Result | Evidence |
|---|---|---|
| Python and references | PASS, 1,830 tests and 23 subtests | [Suite log](cx/air/python-suite-3b.txt). No Python match or reference files changed. |
| C++ contracts | PASS | Release CTest 4/4. The 100 snapshots and both CX-1 SPEC witnesses passed. The CX-2 trajectory, roster and gate files reproduced. |
| Physical standards | PASS | 104 sourced values and literal scan. [Standards](../../engine/rules/physical-v1.txt) |
| T1–T8 | PASS | [Gate list](cx/air/gates.csv), [signature comparison](cx/air/signature-change.csv). T6 remains descriptive. |
| T9 | MIXED | Velocity, timing, residual and error factors pass. See the hit-rate rows below. |
| Windows compiler | Reproduced | [Standalone x64 case and instructions](../../engine/tests/msvc/README.md), [paired measurements](cx/air/msvc.csv) |
| Cross-platform determinism | PASS, all 13 signatures and verdicts reproduced in [run 50113109502](https://github.com/drelenj/beastball_simulator/actions/runs/50113109502) at `b5f23d24` | [CX workflow](../../.github/workflows/cx.yml) checks every raw signature and every verdict on Linux GCC and Windows ClangCL. Windows also runs native MSVC Debug and Release contracts. |

## T9 • Throws on the move

The command describes the speed available at rest for the chosen style, up to 67.06 × Throw Power × technique share. The lab uses full overhand, Touch 1.0. Travel and throw bearings define φ in the field plane. Elevation is an independent input. The motor accepts both hands and all four techniques. The contract test covers mirrored bearings and partial effort.

- Plant time is 63 ms before loading and arm action. The initial approach is sampled once and body velocity halves once at plant completion. The scenario holds that residual through release. For approach projection uₜ, the commanded ground speed multiplier is 1 + 0.5 × clamp(uₜ, 0, 13.41) / 22.352. It plateaus at 1.299973. Subtract residual velocity from the directed ground velocity to obtain the relative arm vector.
- On the run, body velocity is unchanged. Relative arm speed is multiplied by 1 − (u / 22.352) × (0.20 + 0.20 × (1 − cos φ) / 2). Top-speed multipliers toward, across and away are 0.80, 0.70 and 0.60.
- Both modes perturb the relative arm vector. The speed in the §2.2 precision term and the Touch speed error is its nominal magnitude. Yaw and pitch use independent draws. The final velocity is the componentwise sum of body and executed arm velocities. The test checks equality on nominal and noisy releases. At rest both modes agree even under the same error draws. Explicitly requesting the plant still incurs its 63 ms.
- At full speed the movement factors toward, across and away are 1.5, 2.25, 1.8 running and 1.125, 1.3125, 1.2 planted. The plant uses residual speed and half the motion coefficients.

### Disk results

[Full sweep](cx/air/moving.csv) covers 8,918 cells, 11,564,000 throws. Both modes use seven speeds, 13 bearings in 15° steps, Throw Power and Throw Accuracy each 0.40–1.00 by 0.10. Each cell has 1,000 trials, increased to 10,000 for full power at 0°, 90° and 180°. Seed 1703 uses the same standardized `throw.aim` and `throw.touch` draws in every cell. Each row reports hits, rate and binomial standard error.

The 0.7 m disk is at release height 25 m horizontally from release. Its normal follows the horizontal nominal world velocity, so transverse motion is compensated while the commanded bearing stays fixed. A 1 ms flight search finds the lower arc. If no same-height solution is found, the lab attempts the longest forward equal-height flight, or a flat attempt if even that cannot move forward. The disk stays at 25 m. All attempts count. The table weights all 49 power × accuracy pairs equally at each speed. At rest the required reference is equality. Full-power results and results restricted to triples with three nominal arcs appear in [order.csv](cx/air/order.csv). [order_cells.csv](cx/air/order_cells.csv) gives every individual rating triple.

| Throw | Approach m/s | Toward | Away | Across | Common arcs / 49 | Verdict |
|---|---:|---:|---:|---:|---:|---|
| run | 0 | 45.58% | 45.58% | 45.58% | 42 | PASS |
| run | 5.588 | 56.71% | 28.70% | 36.61% | 35 | MISS |
| run | 11.176 | 58.09% | 16.17% | 32.17% | 28 | MISS |
| run | 13.41 | 58.82% | 10.52% | 31.37% | 21 | MISS |
| run | 16.764 | 60.05% | 5.30% | 31.00% | 14 | MISS |
| run | 22.35 | 62.61% | 0.00% | 37.37% | 0 | MISS |
| run | 22.352 | 62.61% | 0.00% | 37.39% | 0 | MISS |
| plant | 0 | 45.58% | 45.58% | 45.58% | 42 | PASS |
| plant | 5.588 | 54.32% | 40.04% | 42.28% | 42 | MISS |
| plant | 11.176 | 53.64% | 34.84% | 39.23% | 42 | MISS |
| plant | 13.41 | 53.32% | 32.89% | 38.03% | 42 | MISS |
| plant | 16.764 | 55.05% | 30.15% | 36.19% | 42 | MISS |
| plant | 22.35 | 58.30% | 26.11% | 33.16% | 42 | MISS |
| plant | 22.352 | 58.30% | 26.11% | 33.16% | 42 | MISS |

Across exceeded away in every moving group, including all ten groups with comparable arcs when restricted to those arcs. There were 7,448 nominal arcs and 1,470 fallback attempts across all cells. The two top-speed running groups had no power setting reaching all three disks.

For example, at 22.352 m/s, Throw Power 1.0 and Throw Accuracy 0.7, the planted across and away throws both had nominal ground speed 67.06 m/s. Their arm speeds differed by 10.21 m/s. The table gives 10,000 attempts per row, with standard errors in percentage points.

| Mode and bearing | Arm m/s | Ground m/s | Movement factor | Angular σ ° | Speed σ m/s | Hits | Rate ± SE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Run toward | 53.648 | 75.914 | 1.50 | 2.070 | 0.536 | 4,573 | 45.73 ± 0.50% |
| Run away | 40.236 | 23.916 | 1.80 | 2.268 | 0.402 | 0 | 0.00 ± 0.00% |
| Run across | 46.942 | 51.992 | 2.25 | 2.970 | 0.469 | 1,877 | 18.77 ± 0.39% |
| Plant toward | 76.020 | 87.176 | 1.125 | 1.778 | 0.760 | 4,166 | 41.66 ± 0.49% |
| Plant away | 78.193 | 67.060 | 1.20 | 1.920 | 0.782 | 2,316 | 23.16 ± 0.42% |
| Plant across | 67.985 | 67.060 | 1.3125 | 1.980 | 0.680 | 2,832 | 28.32 ± 0.45% |

At 22.352 m/s directly away, full-power overhand gives 40.236 m/s relative to the body. Even in a vacuum, level-to-level range is 2v sin θ × (v cos θ − u) / g. Its maximum is 14.919 m at 30.740° for v = 40.236, u = 22.352 and g = 33.72. The 25 m disk lies beyond that limit. The arm velocity and world velocity are both in [moving.csv](cx/air/moving.csv).

## T2 • Motor error and disk hit rates

At a fixed direction [precision.csv](cx/air/precision.csv) varies effort through 0.6, 0.8 and 1.0 for both modes, four styles, three travel bearings, three speeds, seven accuracy ratings and three Touch ratings. At every one of 3,024 adjacent comparisons sorted by actual relative release speed, angular σ and absolute speed σ both rose. The speed error fraction remains 0.01 + 0.08 × (1 − Touch).

The [disk sweep](cx/air/accuracy.csv) retains the CX-3 prescribed arm speeds, flight solutions and 10,000 draws per cell. It isolates the motor from the moving power adjustment measured in T9. At 25 m, standing full power, the hit rates for accuracy 0.4, 0.7 and 1.0 were 20.57%, 44.07% and 97.47%. The [original 55 reversals](cx/air/reversals-cx3.csv) remain available. The updated [speed comparisons](cx/air/monotonicity.csv) show 50 reversals in 294 adjacent pairs. Of 245 pairs with two nominal arcs only one reversed, the 40 m standing throw at accuracy 1.0. Its hit rate rose from 73.86% to 78.57% as effort went from 0.6 to 0.8 and angular σ rose from 0.504° to 0.552°. [Pair details](cx/air/reversals.csv). Disk-rate monotonicity with speed has no gate under the review ruling.

## T5 • Takeoff timing

The fixture uses the same descending segment starting 500 ms after the cue. It finds the first millisecond the path enters each athlete's hand envelope at maximum jump height, then schedules takeoff that many ticks minus the rounded time to apex. The engine advances the jump and the ball and checks actual first contact against apex within half a tick. Both athletes commit after 107 ms and are ready at 297 ms. Each row uses seeds 1–2,000.

| Fixture | Takeoff A/B ms | Touch A/B ms | A secured | B secured | Live | A share of secured |
|---|---|---|---:|---:|---:|---:|
| Timed, both Jump 0.7 | 436/436 | 789/789 | 966 | 1,020 | 14 | 48.64% |
| Timed, A Jump 1.0 | 343/436 | 765/789 | 1,861 | 0 | 139 | 100.00% |
| Fixed, both Jump 0.7 | 107/107 | 301/301 | 948 | 980 | 72 | 49.17% |
| Fixed, A Jump 1.0 | 107/107 | 291/301 | 9 | 1,610 | 381 | 0.56% |

[Timed data](cx/air/timed.csv) show 0.076 ms and 0.175 ms apex offsets. The higher jumper reached 24 ms earlier, outside the 10 ms joint window. A failed first catch leaves a live deflection. The fixture ends there. [Fixed timing](cx/air/contest.csv) is retained for diagnosis. The higher jumper there arrived 6 ms before hand readiness. The other one-rating tests and crowd and swat checks are unchanged.

## Signature audit and reproducibility

Nine of the ten original [table signatures](cx/air/signature.txt) reproduced exactly. T1 isolates a prescribed arm speed for the original vector composition table and separately checks the full moving command. Only the T2 accuracy signature changed. All 147 standing rows reproduced. Movement changed angular σ for all 294 lateral-motion rows and changed hit counts for 258. No input, nominal aim, reachability or speed σ field changed. Three new signatures cover timed jumps, fixed-direction motor precision and the full T9 grid. [Python comparison](cx/air/comparison.csv) records the absence of an equivalent pair of throw modes in Native.

Run from the repository root after a Release build. The Python tools require NumPy and openpyxl.

```sh
cmake -S engine -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release --parallel
ctest --test-dir build -C Release --output-on-failure
python -m engine.tests.standards
python -m engine.tests.throw_labs --bin build --jobs 4 --out build/air
diff audit/native/cx/air/signature.txt build/air/signature.txt
diff audit/native/cx/air/gates.csv build/air/gates.csv
```

On Windows use the Visual Studio ClangCL toolset and `build/Release` as the binary directory. [Build notes](../../engine/README.md).

## MSVC 19.52.37032

The independent x64 reproducer contains only standard headers and arm arithmetic. With strict floating point, optimization produced exception 0xc0000005. The control returned the expected 0.625 m. In the production probe the first fault maps to the nested reach calculation in contest.cpp at line 57. The original per-file workaround remains. A specific optimizer defect has yet to be confirmed by the compiler vendor.

[Job 154503407553](https://github.com/drelenj/beastball_simulator/actions/runs/50109800698/job/154503407553) alternated binary order over nine pairs of 100,000 two-player contests. Median time was 91.303 ms optimized and 375.157 ms with the workaround, 4.109× or an extra 2.839 µs per resolution. All 18 checksums were 70185110. This measures the working resolution stage with supplied contact proposals. A full optimized path including hand detection cannot be timed because it faults.

[A second run on the CX-3B engine commit](https://github.com/drelenj/beastball_simulator/actions/runs/50113109502/job/154515049351) reproduced the optimized fault in the standalone case and both engine probes. Its [nine paired timings](cx/air/msvc-3b.csv) gave medians of 143.802 and 523.905 ms, a 3.643× cost, with the same checksum in every trial. These timings apply to the measured contest loop only.

## Proposals for lead review

1. Retain the unconditional 25 m results. Consider specifying a separate direction-order check at a common reachable distance or in angular-error space. No target or physical constant was changed in this study.
2. Retest the reduced case and both engine probes on the next serviced 19.52 build and MSVC 19.53 x64 before considering removal of the workaround.
