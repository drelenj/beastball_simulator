# OWNER BRIEFING

1. **Accomplished.** CX-6P keeps the same options, predicts throws from tables and checks each choice against the slower search. The two paths chose the same option on all 17,726 paired evaluations.
2. **What the engine can do now.** It can distinguish uncertainty about what an opponent will do from uncertainty about what happens after that action. The tackle model was tested on 1,296 withheld encounters.
3. **Unproven.** Agreement in these scenes does not establish live-match reliability. The six lane and wrap comparisons with uncertain actions still miss. The play judge and defence remain the CX-6 fixtures.
4. **Blocking.** Carrier decisions took 4.53 ms at the median and 7.05 ms at p90, above the 1 ms and 3 ms limits. No menu or target was reduced to meet a budget.
5. **Recommended action.** Review conditional physics and the decision-time misses separately. Keep the paired oracle for the next optimization.

# CX-6P · decision speed and conditional calibration

Base `codex/cx-6` at `8b8f2c4e`. The [v1.1 specification](cx/IDEAL_SPEC_part3c.md) and [lead review](cx/CX6_LEAD_REVIEW.md) are archived from `355d2964b`. **DESIGN COMPLETE** applies to the lead's specification. **IMPLEMENTED** covers the C++ decision paths and measurement harness. **TESTED** applies to the runs below. No Python simulator, match identity, EPV seed, athlete rating, decision cadence or error scale changed.

## Gates

| Check | Evidence | Result |
|---|---|---|
| Python | 1830 passed, 23 subtests passed in 1640.19s (0:27:20) | PASS |
| Earlier engine signatures and witnesses | [Linux and Windows run 50334797180](https://github.com/drelenj/beastball_simulator/actions/runs/50334797180), including CX-5C moving evidence | PASS on f5f12403 |
| Paired choice ≥95% | All 17,726 match, including 11,097 with actions and 110 trajectory searches | PASS |
| Median ≤0.005 and p99 ≤0.02 EP regret | Both zero, maximum zero, no missing choices | PASS |
| Hidden-state boundary | 17,724 evaluations on paired hidden worlds | PASS |
| D3 conditional means | 15 comparisons, including component diagnostics, at most 2 SE on the expanded run | PASS on expanded sample |
| Tackle fit | 2,592 full-contact trials, held-out Brier 0.010288 and MAE 0.025720 | TESTED |
| D10 termination | 42/42 completed, 31 goals and 11 boundary endings, no watchdog | PASS |
| Cost | Carrier decisions took 4.53 ms at the median and 7.05 ms at p90, above the 1 ms and 3 ms limits | MISS |
| Standards, sanitizers and platforms | 281 sourced parameters. ASan, UBSan, Linux and Windows passed on f5f12403. See branch checks for this follow-up. | PASS on f5f12403 |

The [decision signature change register](cx/decisions/perf/changes.md) identifies the input or calculation responsible for each changed table. [Signatures](cx/decisions/signature.txt) exclude elapsed time. The [pair comparison](cx/decisions/comparison.csv) is grouped by scene. D2 is a cross-cutting check.

## Search and comparison

The match motor retains the stepped flight law. The fast decision estimator builds an immutable table from those steps at league initialization. It indexes launch speed and elevation as in-plane horizontal and vertical velocity components. The grid spans 0 to 117.5 m/s horizontally and ±117.5 m/s vertically in 2.5 m/s increments. The bound adds maximum planted arm, running and vertical takeoff speeds conservatively and rounds up. The 48 × 95 × 141 nodes hold distance, height and both velocity components every 50 ms through 7 s. The release height is added on lookup. A four-by-four cubic stencil interpolates launch components and cubic Hermite interpolation gives position and velocity between knots. Newton iteration finds floor time. The existing friction, restitution and spin impulse feeds a second lookup. Magnus, out-of-grid cases and unsupported states use the stepped path. A residual after multiple impacts can guide correction of an invalid proposal only. It cannot become a priced two-bounce option.

The race solver uses the same lateral turn delay, bounded braking and forward acceleration as the reference. After braking, it solves the dimensionless distance equation `x − q(1 − exp(−x)) = m` for time by Newton iteration. Gaussian tails and negative exponentials use cubic interpolation at intervals of 1/256. [4,096 off-knot probes per quantity](cx/decisions/interpolation.csv) gave these maximum absolute errors.

| Quantity | Maximum |
|---|---:|
| Position | 0.00000736 m |
| Velocity | 0.00001783 m/s |
| First impact time | 0.000000213 s |
| Second leg position | 0.00003509 m |
| Second leg velocity | 0.00003151 m/s |
| Race distance residual | 5.69 × 10⁻¹⁴ m |

Each athlete owns a reusable workspace. Geometry solves depend on launch position, motion, arm, technique, pose, timing, aim, target and physical ratings. A changed deadline invalidates a set if it can change feasibility. The previous preferred receiver is visited early. The original order is restored before ranking and quality draws. A repeated solve can reuse its feasible proposals and rejection counts. Current evidence reprices every proposal, including threats on both legs, and local refinement runs again. Threat hypotheses depend on the observed actor, abilities, anchor, mark, current and forecast ball and horizon. A new observation still updates the mixture weights. The race memo requires exactly the same runner and aim.

D10 measured 366 reused trajectories, six prior-receiver starts and zero exact race-cache hits with moving evidence. The instrumented Release run counted zero ordinary heap allocations inside the 15,674 completed policy ticks. This check covers the fixture identifiers and workspace sizes. The returned menu is borrowed until the next search. The diagnostic by-value API, view preparation, evidence logging and the oracle are outside that measurement.

The oracle shares the new conditional models with fast mode. It retains stepped search, bisection races, original transcendental calculations and fresh candidate construction. Both policies receive the same series of delivered views, including in D10 where the fast choice drives the world. Agreement compares the selected family, actor, motor variant, technique, mode, pose, trajectory class and action identity. Gaze is compared on empty menus. Regret uses the reference score for its selected option minus the reference score for the matching fast option, after matching the policy's actual choices. All menu counts agree. This test does not require floating-point equality of reconstructed aim coordinates or claim that two independently evolving games are identical.

## Conditional physics

The controlled lane test supplies the actual action, hand locations and timing. An independent set of 512 motor draws estimates first contact and integrates the handling law at the imposed hand readiness. The physical observation uses a separate stream and resolves the contest. The 43 cases include direct, high and bouncing throws. Arrival measures entry within arm span. Ready touch means a first touch with hands ready. The component rows overlap. The marginal decision estimate instead projects body reach, hand alignment and set time from the delivered view, combining those with the relative-speed catch law.

The first 32 trials per lane failed the catch comparison at 2.04 SE (22.114% predicted, 24.055% observed). The expanded 512-trial test includes those original observations. It was run after seeing that miss, with no changes to the forecasts or two-SE limit. [Both sizes](cx/decisions/controlled.csv) and [all probability bins](cx/decisions/controlled_bins.csv) are retained. The SE is the square root of the sum of observation variances p(1−p), divided by n. It excludes simulation uncertainty of the forecast. The gate is on each overall mean. The final column reports the worst nonempty bin, regardless of bin size.

| Conditional outcome | Trials | Predicted % | Observed % | SE in pp | Largest absolute bin gap in pp |
|---|---:|---:|---:|---:|---:|
| boundary | 22016 | 0.318 | 0.368 | 0.037 | 0.050 |
| catch | 22016 | 22.114 | 22.129 | 0.238 | 4.546 |
| defender arrival | 22016 | 100.000 | 100.000 | 0.000 | 0.000 |
| defender first | 22016 | 11.492 | 11.455 | 0.026 | 0.273 |
| drop | 22016 | 75.744 | 75.677 | 0.245 | 4.546 |
| first touch | 22016 | 36.183 | 36.165 | 0.254 | 4.883 |
| intercept | 22016 | 1.824 | 1.826 | 0.050 | 0.586 |
| ready touch | 22016 | 26.880 | 26.862 | 0.254 | 4.883 |
| receiver arrival | 22016 | 97.802 | 97.829 | 0.026 | 1.367 |
| escape | 2401 | 78.196 | 78.301 | 0.059 | 25.794 |
| fall | 1890 | 47.919 | 47.884 | 0.106 | 26.894 |
| strip | 1225 | 34.508 | 34.694 | 0.257 | 36.458 |
| tackle | 1296 | 59.877 | 59.259 | 0.345 | 25.000 |
| imposed strip | 180 | 28.889 | 28.889 | 0.000 | 0.000 |
| imposed tackle | 180 | 66.667 | 66.667 | 1.757 | 0.000 |

The [tackle grid](cx/decisions/perf/tackle.csv) covers speeds 0, 2, 4, 6, 8, 10, 12 and 15 m/s, bearings −45°, 0° and +45°, holder masses 160/220/280 kg, carrier masses 180/240 kg, holder Strength and Tackling 0.4/0.7/1.0 and carrier Strength 0.5/0.9. Drive, contain then drive after 100 ms and wrap are imposed. The actors meet in a torso grip at time zero. The contact arena runs up to one second. This measures response after contact, not the probability of getting a grip.

Within each action, speed, absolute angle and holder strength, alternate body pairs sorted by combined mass with deterministic tie-breaking. Both mirrors and carrier strengths stay together. The fitted surface interpolates on speed, absolute angle and holder strength within each action and clamps at measured support. It averages over body pairs and carrier strength. The [held-out responses](cx/decisions/perf/holdout.csv) and [scores](cx/decisions/surrogate.csv) include fall, strip and escape. [Imposed contacts](cx/decisions/imposed.csv) separately test the known force against pose security and the known drive against the response surface.

The marginal contact price combines forecast grip timing with physical response. Before a defender policy exists, four alternatives have equal prior weight on engagement. A rip can strip, the other actions use their distinct tackle surfaces and escape probabilities. Loss of balance is combined with the surviving contact paths. The following comparisons retain the uncertain-action forecast against the fixtures. They are reported separately under §2.

| Marginal prediction | n | Predicted % | Observed % | SE in pp |
|---|---:|---:|---:|---:|
| Lane catch | 1,376 | 19.44 | 24.06 | 0.90 |
| Lane interception | 1,376 | 4.13 | 1.82 | 0.51 |
| Lane drop | 1,376 | 76.38 | 73.84 | 0.95 |
| Lane boundary | 1,376 | 0.046 | 0.291 | 0.058 |
| Wrap strip | 180 | 11.27 | 28.89 | 2.22 |
| Wrap tackle | 180 | 36.95 | 66.67 | 3.10 |
| D10 catch | 6 | 6.52 | 0 | 9.95 |
| D10 interception | 6 | 0.13 | 0 | 1.48 |
| D10 drop | 6 | 93.35 | 100 | 10.05 |
| D10 boundary on pass | 6 | 0 | 0 | 0 |
| D10 shot goal | 36 | 82.22 | 86.11 | 5.54 |

D10 had no handoff, tackle or strip sample. The separate meet fixture completed all 30 gives. See [marginal reliability](cx/decisions/reliability.csv), [bins](cx/decisions/bins.csv), [plays](cx/decisions/plays.csv) and [outcomes](cx/decisions/outcomes.csv).

## D13 · local Release timings

| Group | n | CX-6 median µs | CX-6P median µs | p90 µs | Hard median µs | Aim µs |
|---|---:|---:|---:|---:|---:|---:|
| carrier | 167 | 98102.9 | 4532.02 | 7053.80 | 1,000 | 150 |
| near | 6878 | 166.4 | 21.26 | 79.46 | 60 | 30 |
| far | 6416 | 99.8 | 15.03 | 75.02 | 20 | 10 |
| keeper | 1140 | 230.1 | 55.00 | 102.83 | 60 | 30 |
| archer | 1073 | 101.6 | 19.44 | 30.32 | 50 | 25 |
| carrier_search | 88 | 207133.5 | 5711.41 | 9077.42 | — | 150 |

The primary timing run used the Release fast policy pinned to one logical CPU after the Python suite finished. The reference column is the committed CX-6 baseline. The timed interval spans a policy tick that delivered a decision, excluding the oracle, view creation and hidden-world twin. The 167 carrier ticks include 79 with no action. The last row isolates the 88 active searches, with median menu size 809. The hard carrier p90 limit is 3,000 µs. A separate run paired with the oracle during the Python suite measured 4,748 µs carrier median, 7,076 µs p90 and 60.39 µs Keeper median. The Keeper timing is sensitive to load.

Using the §15 count assumptions (one carrier, six near, eighteen far, two Keepers and two Archers per 189 ms over 2,400 live seconds), the median-based projection is **64.50 s** of decisions compared with **1289.68 s** on CX-6. This is a workload estimate. It omits off-cycle decisions, idle ticks, the rest of the engine, different clocks by athlete, and the cost of live defence beyond the stub.

A timed seed-2 diagnostic before the final code pass measured 64.5 ms inside delivery pricing across 78.7 ms of throw search, including the hidden-world twin. That represents 5,090 priced deliveries over ten searches. Flight advance and floor queries together accounted for at most 9.5 ms, with some nesting. The remaining cost includes defender-by-defender passage geometry, transverse uncertainty, disk integration, catch readiness and continuation values. A precomputed disk approximation did not reliably improve timing and was discarded. The final pass shares the leg's starting acceleration, bounds height work by the maximum possible hazard, and shares timing, legal outcomes and movement limits across the off-ball menu. No receiver, arc, speed, spin, target or movement family was removed.

## Reproduction

From the repository root, with the CX build dependencies installed, run the following. The normal decision executable pairs both searches. Set `CX_REFERENCE=1` for the standalone oracle or `CX_FAST_ONLY=1` for the standalone fast path.

```sh
cmake -S engine -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
build/cx_tackle engine/rules/section13.txt build/tackle.csv
python engine/tests/decision/seed.py --check
python engine/tests/decision/report.py build/decisions --gate
python -m engine.tests.standards
```

## Proposals

Batch the same receiver and defender projections across adjacent launch samples, retaining stable reduction order. Measure passage pricing separately from trajectory construction on both platforms. Keep the marginal forecasts visible for the live defence tests in CX-6B.
