# OWNER BRIEFING

1. **Accomplished.** The same 30 seconds of perception work took 0.242 seconds locally, down from 3.046. The results matched CX-4.
2. **Available now.** Athletes get new noisy observations whenever they look. The engine reuses the work of determining who can see whom while the view is unchanged.
3. **Unproven.** The benchmark holds all 28 athletes still. A moving match with full decisions, coaching and contact has yet to be timed.
4. **Blocking.** No outstanding gate failure. The full-match figure below is a projection for perception alone.
5. **Recommended action.** Have Claude review the measurements and the cache invalidation test before the decision layer uses this path.

## Evidence

**DESIGN COMPLETE** against the [lead review](cx/CX4_LEAD_REVIEW.md) at `9270f6c78`. **IMPLEMENTED** on [2ad96097](https://github.com/drelenj/beastball_simulator/commit/2ad96097b672e9014774fa4e5ab1f3c5d08609a9) from `codex/cx-4` at `d40f48cf`. **TESTED** on the cases below. The Python engine, all pinned match references, the perception signature file, rules and numerical standards are unchanged.

| Gate | Result and evidence |
|---|---|
| Python | PASS, 1,830 passed, 23 subtests passed in 1289.67s. [Suite output](cx/performance/python-suite.txt) and [FINAL5_K10 seed 1](cx/performance/projection.json) |
| CX-1 | PASS. Seven RNG methods × one million draws. PARITY matched 100 snapshots and hashes, 100 apertures and 4,400 zones. Both SPEC cases passed on Linux |
| CX-2 and CX-3 series | PASS. Linux and Windows reproduced the trajectory and roster, L1–L8 gates, all 19 throw lab signatures and the T1–T10 gate table |
| CX-4 | PASS, Linux GCC and Windows ClangCL bit-identical to the stored reference. [13 signatures](cx/perception/signature.txt) and [29 P10 rows](cx/perception/stress.csv) |
| P10 local, ≤10 µs/tick | PASS, **8.08307 µs** median. 12.56× speedup. Zero calls to ordinary C++ new inside Core::step during the instrumented trial |
| P10 CI Linux, ≤10 µs/tick | PASS, **5.94587 µs** median, zero new calls in Core::step. [Runner log](https://github.com/drelenj/beastball_simulator/actions/runs/50214511465/job/154866829977) |
| Build and CI | Six local Release CTest targets passed. 198 sourced values, 36 rulebook rows and 84 rule keys checked. All five CI jobs passed on the implementation commit. [Run 50214511465](https://github.com/drelenj/beastball_simulator/actions/runs/50214511465) |

## P10 on one core

The test uses one 30,000-tick possession with 28 athletes and 4,452 stub choices. Each row below reports five complete trials in µs per 1 ms tick. The local measurements pin logical CPU 2 on an AMD EPYC 9V74. [Procedure and timing boundaries](cx/performance/README.md).

| Release build | 1 | 2 | 3 | 4 | 5 | Median | s/possession |
|---|---:|---:|---:|---:|---:|---:|---:|
| [CX-4 local](cx/performance/baseline.txt) |106.516|101.536|109.569|99.706|97.437|101.536|3.046|
| [CX-4B local](cx/performance/local.txt) |8.468|8.000|8.147|8.083|7.488|8.083|0.242|
| [CX-4B Linux runner](cx/performance/ci.txt) |5.934|5.928|5.955|5.966|5.946|5.946|0.178|
| [Forced geometry refresh, local diagnostic](cx/performance/refresh.txt) |16.181|16.689|14.958|16.072|17.151|16.181|0.485|

### Stage costs

Separate instrumented runs, µs/tick. Capture includes noise and covariance. Occlusion includes scene validation, projection, cone, blockers and radar geometry. Memory includes drift and ball propagation. Beliefs time covers physical profile updates. MESH includes clock, dispatch, plan sync and scheduling. View includes the decision stub. The remainder includes observer timers, loop overhead and collecting choices. These single-run measurements include instrumentation overhead.

| Build | Capture | Occlusion | Memory | Beliefs | MESH | View | Total wall |
|---|---:|---:|---:|---:|---:|---:|---:|
| Local |5.138|0.618|1.713|0.668|0.179|0.182|8.541|
| Linux runner |4.030|0.416|1.241|0.401|0.131|0.104|6.358|
| Local, forced refresh |5.023|9.545|1.560|0.651|0.182|0.186|17.192|

### Match projection

For D additional seconds while the game clock is stopped, exposure is (2,400 + D) × 1,000 ticks. Multiply by µs/tick and divide by one million for wall seconds. Time when the Game Clock runs during a restart is included only once.

The [Garvian–Ala FINAL5_K10 seed-1 replay](cx/performance/projection.json) ended 68–141 with preflight identity and invariants intact. The Python driver recorded 3,983.999 s elapsed and 2,400.000 s live. Using their difference as a dead-ball example gives D = 1,583.999 s. This is one Python duration scenario. The compiled engine has yet to supply its own distribution of clock stoppages.

| Rate | 2,400 s | Additional dead time | Total at 3,983.999 s exposure |
|---|---:|---:|---:|
| CX-4 local | 243.69 s | 160.83 s | **404.52 s** |
| CX-4B local | 19.40 s | 12.80 s | **32.20 s** |
| CX-4B CI Linux | 14.27 s | 9.42 s | **23.69 s** |
| Forced refresh, local diagnostic | 38.84 s | 25.63 s | **64.47 s** |

These estimates apply the constant 28-athlete P10 cost throughout. The drill uses a live clock and a stub decision. A regulation field has 26 athletes. Actual occlusion, radio activity, physical interactions and decision costs remain unmeasured in a complete C++ match.

### Profile and engineering changes

The [before](cx/performance/before.gprof) and [after](cx/performance/after.gprof) GNU gprof runs are separate from timing. Each uses Release with -pg. Sampling resolution is 10 ms. Inlining changes attribution. Sine led self time before (17.65%). Sensor sampling led after (29.17%).

| Operation | Before | After |
|---|---:|---:|
| Scene constructions including setup |30,001|1|
| Ticks updating geometry |10,003|10,003|
| Visibility tests |360,180|756|
| Line of sight tests |751,785|1,578|
| Camera angle evaluations |1,467,394|189,445|
| Deterministic sine calls |25,130,184|854,085|
| String-based build effect function |1,734,320|0|
| Athlete captures |13,340|13,340|
| Frames delivered |13,312|13,312|
| Sensor samples |186,757|186,757|
| Physical build observations |174,956|174,956|
| Uniform draws |4,656,942|4,656,942|
| Ball flight steps |426,140|426,140|

The gprof constructor aliases count twice. A capture was due on 10,003 ticks in both builds. CX-4 rebuilt the player map every tick. CX-4B retains sorted slots, named stream references and two alternating frame buffers. Registration and changing input order use the stable string IDs. Sight lines use integer slots and dense volumes. A pose or segment change invalidates all blocker-dependent visibility. Eye or gaze changes invalidate that observer. Ball motion separately invalidates the ball ray. Every exposure regenerates noise from the athlete's stream. The [fresh-scene comparison](../../engine/tests/perception/optical.cpp) exercises these changes.

Match setup resolves the recurring optical, memory, timing and build-regression coefficients into typed data. The radio copies plans on revision. Decision results are borrowed until the next step. Persistent ordered rows preserve lexical ties, delivery and drift order. Event paths such as new radio messages, learned constraints and nonempty public history can still allocate. P10 supplies none of these. The camera stores the same observer parameters throughout a match.

The twist still uses the original MT19937 words in order, split into contiguous spans at the wrap. Batches of independent normal draws retain the polar rejection sequence, discarded partners and FP summation order. The log series uses a mantissa in [½, 1), so its expansion parameter has magnitude at most ⅓. Beyond degree 35, increments are smaller than half an ulp of the accumulated sum. The bit comparisons include optical samples and final track hashes.

### CX-4 review dispositions

The P3 correction continues to use the observer's estimated uncertainty. The [P5 blind-cut rows](cx/perception/forecast.csv) remain visible as a limitation. At Anticipation 0.7, stated σ at 0.5 and 1 s was 2.630 and 10.521 m. Forward overruns were 1.300 and 5.287 m. The straight and uncertainty-law gates remain in force. Intent forecasting belongs to part 3c and realised-dispersion calibration to part 4. The previous 125 µs proposal is retired.

## Proposals for review

Repeat the stage split with moving bodies, active speech and real decisions when the part 3c scenarios exist. Record the number of changed blockers and rays with those timings. The forced-refresh test isolates reuse while holding the number of samples fixed.
