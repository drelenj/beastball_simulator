# OWNER BRIEFING

1. **Accomplished** — CX-6Q reduced median carrier time from 4.217 ms to 2.592 ms. The fast search chose the same option as the reference in every paired test.
2. **What the engine can do now** — It shares defender calculations across throws and skips work when the result cannot affect a price. The test checks every option's value, including the ones that lost.
3. **Unproven** — The live-match speed is a projection. The 42 lab plays use the CX-6 defence and play judge. The additional 42 plays check agreement on new seeds.
4. **Blocking** — Carrier timing misses the hard budget. Active search took 3.229 ms at the median and 4.080 ms at p90, against limits of 1 and 3 ms.
5. **Recommended action** — Keep the menu digest as a regression check and review the speed gate separately. The profile gives costs for both trajectory construction and defender checks.

# CX-6Q · carrier decision speed

Base `codex/cx-6p` at `f04fa0b5`. The [lead review](cx/CX6P_LEAD_REVIEW.md) is archived from `078ea0015`. **DESIGN COMPLETE** covers the exact exclusion test and batching strategy. **IMPLEMENTED** covers the C++ changes and the additional witness. **TESTED** refers to the evidence below. No change to athlete or coach choices by design, specification, menu sampling, Python simulator, match references, EPV seed, physics, clock, noise or ratings.

## Gates

| Gate | Result | Evidence |
|---|---|---|
| Python | PASS | 1830 passed, 23 subtests passed in 1339.55s (0:22:19). No simulator or reference file changed. |
| CTest and regression evidence | PASS | Local Release 8/8. CX-6P decision signature, CX-5C contact signature, spread and crowd moving hashes and exhaustive witness files matched. EPV seed check passed. |
| Cross-platform determinism and sanitizers | PASS | [Run 50347019778](https://github.com/drelenj/beastball_simulator/actions/runs/50347019778) on implementation `c5d4bfb3`, including Linux and Windows proofs, preceding lab signatures, ASan and UBSan. |
| Standards | PASS | 281 sourced parameters. The scan includes the new lane kernel. |
| D2 and exact values | PASS | 17,724 hidden-world twin checks. The [full menu digest](cx/decisions/values.csv) matches CX-6P for 584,565 actions and 10,977 signals on the packed and portable paths. |
| [Fast vs stepped](cx/decisions/comparison.csv) | PASS | 17,726/17,726 identical choices, including 11,097 nonempty action menus and 110 searches with trajectory trials. Zero missing. Signed regret 0 EP at the median, p99 and maximum. |
| D3, D10 | PASS | Conditional gate unchanged. Six pre-existing marginal misses remain reported. All 42 plays ended. Zero policy allocations in 15,674 timed decision ticks. |
| Carrier ≤1 ms median and ≤3 ms p90 | MISS | 2.592 / 3.815 ms overall, 3.229 / 4.080 ms active. |
| Other hard limits | PASS | See D13. |

The [16 existing signatures](cx/decisions/signature.txt) remain pinned. The new witness serializes the selected index, trial and refinement counts, bounds, unsearched counts, gaze, option identities in order, motor parameters, outcome masses, original and perceived values, and switch costs. It writes raw binary64 bits in little-endian order, length-prefixes strings, and chains SHA-256 after a complete menu takes the buffer above 1 MiB. This runs outside the timer. The baseline used the new observer linked against the unchanged CX-6P engine.

A further local comparison used the same D10 fixture with the seed counter starting at 42, giving seeds 43–84. Play and prediction CSVs and all menu bits matched across both engines. The extra 27,386 menus contained 331,448 actions and 10,170 signals. Digest `1471179f6deea537f99a3a6f2c570cea4186969ed3fc16db632afaadd29b0157`.

## Exactness and implementation

* **Defender pruning.** In the original D10 profile, only 102 of 1,371,864 leg checks failed the horizontal comparison. Uncertainty puts positive mass beyond a deterministic sprint envelope. The [proof and scalar counts](cx/decisions/speed/README.md) cover strict leg dominance, binary64 absorption in every affected accumulator, survival, interception position and independent catch-zone pressure. Tests exercise rounding edges and 32,768 seeded combinations.
* **Projection batches.** Each aim reuses the direction, start speed, turn time and range for its defender approaches. The coarse samples and each local refinement pair have separate columns. On GCC x86-64 with AVX-512F the kernel processes eight independent defenders at once across those columns, preserving the scalar order of summation, the first maximum and the survival product. Other targets, the exact search and nonzero Magnus use scalar projection. `CX_SCALAR=1` forces the portable lanes. The execution motor is untouched.
* **Other reused work.** The flight table groups neighbouring time samples and reuses a four-by-four interpolation stencil while Newton corrections stay in one time interval for one launch. The CDF and exponential reuse the same cubic coefficients. Carrier contact terms are shared per matchup, motion limits per rating set and the parent draw per family and decision. Refinement reuses each receiver's incumbent. Both bounce trial spans are overwritten by the same ground and rising leg times. Both requests are still solved. When both succeed their identical price is computed once, preserving separate variants and draws.

## D13 cost

GCC 14.2, CMake Release, AMD EPYC 9V74, pinned to one logical CPU. The [three paired trials](cx/decisions/speed/trials.csv) alternate which revision runs first. Each table entry is the median of three within-run statistics over all 42 plays. [Baseline](cx/decisions/speed/baseline.csv) and [CX-6Q](cx/decisions/cost.csv) use the same lab. All times below are microseconds per decision. The active row is a subset.

| Group | n | CX-6P median | p90 | CX-6Q median | p90 | Hard median | §15 aim |
|---|---:|---:|---:|---:|---:|---:|---:|
| Carrier | 167 | 4216.62 | 5993.94 | 2591.99 | 3814.82 | 1000 | 150 |
| Carrier with search | 88 | 5136.13 | 6528.75 | 3229.26 | 4079.98 | 1000 | 150 |
| Near | 6878 | 18.25 | 59.12 | 18.76 | 61.19 | 60 | 30 |
| Far | 6416 | 13.24 | 61.36 | 13.31 | 62.26 | 20 | 10 |
| Keeper | 1140 | 50.34 | 78.00 | 50.78 | 79.19 | 60 | 30 |
| Archer | 1073 | 17.70 | 24.62 | 16.89 | 21.99 | 50 | 25 |

Under §15, one carrier, six near, eighteen far, two Keepers and two Archers decide every 189 ms over 2,400 live seconds. Multiplying these counts by their medians gives **39.10 seconds** of decisions per match, down from 59.69 seconds. Substituting the active row on every carrier decision gives 47.20 seconds. These estimates omit event wakes, dead time, nondecision ticks and all other subsystems.

## Function profile

[Full function counts and inclusive times](cx/decisions/speed/profile.csv) and [reproduction](cx/decisions/speed/README.md). One separate instrumented run per build, both D10 worlds, 176 active searches. Times overlap. A dash indicates work included inside another function on CX-6P.

| Function | CX-6P ms | CX-6Q ms |
|---|---:|---:|
| All throw search, Search::passes | 960.60 | 610.21 |
| Search::throws | 955.19 | 604.12 |
| Search::prepare | — | 2.95 |
| Search::batch | — | 246.77 |
| Search::deliver | 695.96 | 127.71 |
| FlightTable::advance | 111.02 | 100.93 |
| FlightTable::ground | 81.81 | 61.38 |
| Search::ground | 26.19 | 17.02 |
| Search::support | 165.96 | 182.72 |
| Search::signals | 9.77 | 8.76 |
| Predictor::observe | 769.93 | 749.40 |
| Predictor::forecast | 164.00 | 166.00 |
| Policy::rank | 392.90 | 407.54 |

Delivery pricing including preparation and batches fell from 695.96 to 377.42 ms. The 4,804 shared bounce prices account for the fall from 113,536 to 108,732 delivery calls. Flight advance calls stayed at 251,506. Subtracting the entire batch from throw search leaves 363.44 ms, **2.07 ms per active search on average** before adding the ground menu, ranking or observation. This attribution uses instrumented means. The gate uses uninstrumented percentiles.

## Proposals

Profile a second batch across the inputs to the launch solver and flight stencils. Preserve the correction order within each trajectory and the independent motor variants. Compare costs against the same witness, including the portable path. No change to the menu or budget is proposed.
