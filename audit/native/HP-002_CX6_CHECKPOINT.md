# OWNER BRIEFING

1. **Accomplished.** CX-6 connects the compiled athlete view to offensive choices, movement, contact and throwing. All 42 scrimmages finished.
2. **What the engine can do now.** Each athlete can compare options in points, change plans, look for information and signal teammates. The labs exercise planned, signalled and opportunity exchanges.
3. **Unproven.** The forecasts miss the calibration gate. The search samples continuous choices. The tests do not establish completeness over all trajectories. The defence is a temporary pursuit and marking policy.
4. **Blocking.** 6 measured probability comparisons exceed two standard errors. Decision costs exceed the section 15 budgets. This is a scenario runner, with no league or match verdict.
5. **Recommended action.** Review the forecast and contact discrepancies before using the estimates for match calibration.

# CX-6 checkpoint · decisions I

**DESIGN COMPLETE** refers to the lead's [part 3c](cx/IDEAL_SPEC_part3c.md) at ab97de829, sections 1–10, 12 (offence), 15 and 16. **IMPLEMENTED** covers the first compiled policy and lab judge on the [reviewed CX-5C](cx/CX5C_LEAD_REVIEW.md) base c4493a3e. **TESTED** covers the cases below. D3 remains open. The branch is `codex/cx-6`.

## Gate record

| Gate | Evidence |
|---|---|
| Python and earlier references | 1,830 tests and 23 subtests passed in 1,474.26 s. Python match code and earlier signatures unchanged. |
| Local checks | Release CTest 8/8. Standards scan covers 280 sourced parameters. The seed and fitted coefficients rebuild exactly. |
| Linux and Windows | [Actions runs for the branch](https://github.com/drelenj/beastball_simulator/actions?query=branch%3Acodex%2Fcx-6) run the earlier proofs and compare [decision signatures](cx/decisions/signature.txt) on GCC and ClangCL. Timing is excluded. The delivery report gives the exact run for this commit. |
| D1 | [All 54 findings](cx/decisions/D1.md) classified. [17 distance probes](cx/decisions/boundary.csv) produced passes, shots, carries and delayed alternatives. 836 priced passes replayed within the two-hand window with the intended floor count. Finite search coverage only. |
| D2 | 17,672 paired menu checks. Hidden-world changes did not change tested choices, probabilities, values, search counts, messages or gaze. |
| D3 | **MISS** for lane_catch, lane_intercept, lane_drop, lane_boundary, wrap_strip, wrap_tackle. See below for denominators and unsampled events. |
| D4 | Quality sweep passed. The rating controls the scale of valuation error. |
| D5 | Tests passed for wake time and cadence, the strict switch margin, partner freeze, a pinned throwing arm and specific failure memory. |
| D6 | Four [gaze cases](cx/decisions/gaze.csv) turned toward the uncertain side within the angular step. |
| D7 | [Plan and signal comparisons](cx/decisions/forecast.csv) and [mirrored pursuit and marking](cx/decisions/direction.csv) passed. No general unbiasedness claim. |
| D8 | [24 menu cases](cx/decisions/exchanges.csv), [360 meetings](cx/decisions/meet.csv), and opponent signal reception. Each kind completed at both starts. |
| D9 | [1,280 duel choices](cx/decisions/duels.csv) with pose checks. Outcomes by selected move below. |
| D10 | 42/42 plays ended, 0 clock expirations, no watchdog. Maximum time after secure control 4763 ms. |
| D13 | Report only. The time budget is exceeded. |

## What is measured

The D1 table separates mechanisms exercised here from those assigned to CX-6B and later. It is a disposition register, not 54 independent full-mechanism tests. The delivery search covers stationary teammates, projected runs and space, direct, high and bounce trajectories, four techniques, two movement modes, now or one cadence later, and a five-by-three goal grid. Each target is searched independently. An optimistic terminal-value bound limits local refinement. A finite per-arc sampling quota applies after the first feasible member, with extra bounce samples. The solver corrects against the stepped CX-3 flight including actual impacts. There were 24,438 skipped coarse proposals in the boundary sweep. A failed sample does not prove the path impossible. Near distances need not have a high or bouncing solution. Twelve carry bearings with two speed profiles, pose choices and local angle refinement are sampled. The search is deterministic in work units and has no wall-clock decision cutoff.

The typed boundary supplies exact self, own role, attack direction, hands and commitment facts, delivered tracks, ability distributions, public officiating and own plan. In synthetic picks the second view is rebuilt with different unseen ratings, position and velocity and identical delivered memory. In D10 a parallel policy reads the same deliveries with changed backing roster and ball. The tests change truth after delivery, never the evidence. A new ball sighting, secure cue, contact, signal or referee event can pull a decision forward. There is one named phase and quality stream per athlete. Physical commitments constrain the motor. Player and coach family weights default to zero. Coach decision logic is outside this block.

## Points and uncertainty

[Seed builder](../../engine/tests/decision/seed.py) maps beastball-epv/1 from RB-3.51, 210 games, SHA-256 `8d8acae60eab1946eec538d1a287f1ad7276a11062b225787b59a2a7079e0ee9`. [CX table](../../engine/rules/epv-v1.txt) has 1,440 cells. Coordinates attack toward increasing x after reflection, in 5 m bands. Lateral edges are 15 and 30 m from centre, tackles 0–2, Drive Clock split at 10 s, phases live, scrimmage, snap-40 and toss. The gross seed inherits the triangular neighbourhood with weight 2 to the power minus grid distance and empirical-Bayes shrinkage to the same phase, count and clock. For each possession and visited bucket, subtract the following possession's initial gross estimate, assuming adjacent possession ids alternate teams. There were 187,008 links. This term shrinks toward 0.668062 EP with the source phase prior weight. Interpolate at bucket centres in x, lateral displacement and time. Opponent control reflects the field and negates gross EP, with a fresh count and clock. Loose values mix recoveries. No CX match data trained these values.

Each option sums probabilities times the next value plus conditional points. Passing prices an immediate tackle, catch, interception, drop and boundary. Shot pricing uses the band at release, aperture, save, block and miss. A goal includes the opponent's snap-40. The release covariance projects yaw, pitch and Touch into the catch disk or across the goal plane. A moving opponent races to each leg from his track with uncertainty. The response delay uses the public timing anchor since the observer lacks the rival's Reaction. Vertical coverage includes jump reach and the low hand limit. The derivative at the floor shifts the bounce time. This linearization holds tangential retention fixed and omits changes to drag and spin-axis error in covariance. Actual motor draws still use the full launch and floor law. A projected nearest passage per leg and a reach envelope approximate interception, with no full air-choice simulation.

[Contact fits](cx/decisions/surrogate.csv) use alternating training and evaluation rows in the existing CX-5/5B sweeps. Each monotone sigmoid centres on the training threshold with fewest classification errors. Width is the distance to the nearest training value. The inputs are capture error divided by reachable step, drive divided by grip capacity, applied force divided by security, and initial speed times the holder's mass fraction for high and contain-drive trials. The latter training set contains only 18 rows. The decision projection uses the opponent's estimated grip, build and public centre for unknown tackling technique. The matching speed input matters even when two runners have zero closing speed. Body balance, tear, grip and rip risk are approximations, not a tick-by-tick contact solver. Foul costs include the lost state, the player-time cost of exclusion and the flagrant award.

| Grid | Train | Test | Centre | Width | Predicted | Observed | Brier | MAE |
|---|---|---|---|---|---|---|---|---|
| fall | 1890 | 1890 | 1.0017 | 0.0040 | 0.4792 | 0.4788 | 0.0006 | 0.0027 |
| escape | 2401 | 2401 | 1.0020 | 0.0020 | 0.7820 | 0.7830 | 0.0003 | 0.0011 |
| strip | 1225 | 1225 | 1.0083 | 0.0183 | 0.3451 | 0.3469 | 0.0020 | 0.0101 |
| tackle | 18 | 18 | 2.1364 | 0.3636 | 0.3594 | 0.3333 | 0.0286 | 0.1282 |

## D3 reliability

Percentages and percentage points. SE is sqrt(sum of p times (1 − p)) divided by n under the forecast's independent Bernoulli model. The prescribed gate is the absolute mean gap at most twice this SE. This is a diagnostic model check. Related outcomes on one play and deterministic grids are not independent league samples. The last column is the zero-based worst nonempty probability decile by absolute gap. [Every bin](cx/decisions/bins.csv) and [unrounded means](cx/decisions/reliability.csv) include small cells. Missing live samples retain NO_SAMPLE.

| Population | n | Forecast-% | Observed-% | Gap-pp | SE-pp | Result | Worst-decile |
|---|---|---|---|---|---|---|---|
| catch | 6 | 6.52 | 0.00 | 6.52 | 9.95 | PASS | 1 |
| intercept | 6 | 0.13 | 0.00 | 0.13 | 1.48 | PASS | 0 |
| drop | 6 | 93.35 | 100.00 | 6.65 | 10.05 | PASS | 8 |
| boundary | 6 | 0.00 | 0.00 | 0.00 | 0.00 | PASS | 0 |
| goal | 36 | 82.22 | 86.11 | 3.89 | 5.54 | PASS | 4 |
| tackle | 0 | — | — | — | — | NO_SAMPLE |  |
| strip | 0 | — | — | — | — | NO_SAMPLE |  |
| failure | 0 | — | — | — | — | NO_SAMPLE |  |
| lane_catch | 1376 | 19.44 | 24.06 | 4.62 | 0.90 | MISS | 5 |
| lane_intercept | 1376 | 4.13 | 1.82 | 2.32 | 0.51 | MISS | 1 |
| lane_drop | 1376 | 76.38 | 73.84 | 2.54 | 0.95 | MISS | 3 |
| lane_boundary | 1376 | 0.05 | 0.29 | 0.24 | 0.06 | MISS | 0 |
| wrap_strip | 180 | 45.08 | 28.89 | 16.19 | 1.89 | MISS | 5 |
| wrap_tackle | 180 | 33.20 | 66.67 | 33.46 | 2.33 | MISS | 1 |
| meet_failure | 30 | 0.00 | 0.00 | 0.00 | 0.00 | PASS | 0 |

[Live releases](cx/decisions/predictions.csv) and [play ends](cx/decisions/plays.csv) use separate clocks. The first unclaimed in-bounds landing is loose, even if the subsequent roll crosses a boundary. A designed bounce uses the second landing. A catch in flight counts as own control. D10 does not supply an estimate for every type. In [controlled lanes](cx/decisions/replay.csv) each best sampled arc runs 32 independent launch trials through flight, hand contact, catch and contest resolution. The midpoint opponent and receiver hold prescribed hand targets. The forecast instead has uncertain ability and position, and permits movement and jump response. In [contact replays](cx/decisions/collision.csv) the observer sees an adjacent defender with a league prior, while the arena receives either a rip or drive. These conditional actions differ from the marginal forecast which prices both hazards. The disagreement is retained. No fixture result is fed back to the policy.

| Arc | Outcome | n | Forecast-% | Observed-% |
|---|---|---|---|---|
| direct | catch | 544 | 3.77 | 8.82 |
| direct | intercept | 544 | 5.43 | 4.60 |
| direct | drop | 544 | 90.73 | 86.21 |
| direct | boundary | 544 | 0.06 | 0.37 |
| high | catch | 416 | 12.10 | 17.55 |
| high | intercept | 416 | 0.00 | 0.00 |
| high | drop | 416 | 87.90 | 82.45 |
| high | boundary | 416 | 0.00 | 0.00 |
| bounce | catch | 416 | 47.27 | 50.48 |
| bounce | intercept | 416 | 6.57 | 0.00 |
| bounce | drop | 416 | 46.10 | 49.04 |
| bounce | boundary | 416 | 0.07 | 0.48 |

## Decisions and play results

D4 uses the best and next distinct point values from a physical menu, replayed with common innovations, 40,000 paired draws per rating. The scale is 0.5 × (1 − rating) EP. The AR coefficient across one cadence is exp(−0.5). Passing, Finishing and Evasion differentiate their alternatives before the parent's family comparison. The test isolates a close pair. It does not test global selection accuracy across all menus.

| Rating | n | Mean-EP | SD-EP | Target | Lag-one | Agreement |
|---|---|---|---|---|---|---|
| 0.4 | 40000 | -0.0016 | 0.2999 | 0.3000 | 0.6051 | 0.5071 |
| 0.5 | 40000 | -0.0013 | 0.2499 | 0.2500 | 0.6051 | 0.5072 |
| 0.6 | 40000 | -0.0010 | 0.1999 | 0.2000 | 0.6051 | 0.5073 |
| 0.7 | 40000 | -0.0008 | 0.1500 | 0.1500 | 0.6051 | 0.5077 |
| 0.8 | 40000 | -0.0005 | 0.1000 | 0.1000 | 0.6051 | 0.5081 |
| 0.9 | 40000 | -0.0003 | 0.0500 | 0.0500 | 0.6051 | 0.5094 |
| 1.0 | 40000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 1.0000 |

Switching compares the next value with the current revalued action and charges turning time and the lost coordination of a broken plan in points, plus 0.03 EP. The implementation approximates disruption by a cadence times fractional target displacement across field width. The last rejection for a receiver and arc is stored with time and reason and imposes no veto. Offensive run, release, block and signal values are first-order estimates of changes to the handler's EP. A signal trades narrower teammate forecasts against opponents hearing and the time spent speaking. The forecast mixes continuation, pursuit, mark, zone and loose or airborne interception. On the six-frame straight track, continuation weight rose from 0.443 to 0.649 as Instinct rose from 0.4 to 1. The called half-second route error was zero against 6.345 m for the freelance mixture in the constructed case. Signal and plan SD were 1.402 m versus 3.080 m. Opposite chase and mark errors cancelled to within 1e−9 m over paired directions.

D8 uses supplied compatible runner intent and a live give-versus-keep comparison. Throw Power is zero to isolate that comparison. The starts are a scrimmage plan (1) and open play (0). Each has three field positions and 20 draws per position. This checks reach and timing after the runner has agreed. It does not measure natural occurrence. D9 counts the chosen family across [the contact grid](cx/decisions/duels.csv). The three dodge actions are separated by label where chosen.

| Kind | Start | Meetings | Gives | Completed |
|---|---|---|---|---|
| opportunity | 0 | 60 | 5 | 5 |
| opportunity | 1 | 60 | 5 | 5 |
| coordinated | 0 | 60 | 5 | 5 |
| coordinated | 1 | 60 | 5 | 5 |
| planned | 0 | 60 | 5 | 5 |
| planned | 1 | 60 | 5 | 5 |

| Choice | Decisions |
|---|---|
| brace | 143 |
| controlled | 30 |
| hurdle | 188 |
| other_family | 632 |
| spin | 80 |
| stiff_arm | 5 |
| through | 135 |
| truck | 67 |

### D10 play ends

Each row pools seven starts and both mirrors, one seeded play per combination. The same 5/4 bunch faces a pursuit or mark stub. Fixture inputs are eleven field players, a 10 ft Keeper and one platform Archer per side, with uniform 0.7 ratings. The fixture supplies the straight snap and secure control after sensory warmup. The clock below starts on that control. Movement, noise, flight, contact and hand resolution run through the compiled laws. Grounded athletes remain down for this short-play fixture. The judge stops at a goal, boundary, grounding, turnover or clock expiry. Catch attempts use delivered ball predictions and supplied reach intent. Specialist decisions, defensive tactics and full officiating are outside this proof. Signals are sent messages. Block choices count decisions, not successful blocks. No tactical ranking follows from these outcomes.

| Call | Plays | Goals | Boundary | Tackle | Turnover | Clock | Decisions | Passes | Shots | Gives | Blocks | Signals |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| vertical | 14 | 12 | 2 | 0 | 0 | 0 | 5326 | 2 | 12 | 0 | 231 | 638 |
| block | 14 | 10 | 4 | 0 | 0 | 0 | 5332 | 2 | 12 | 0 | 548 | 690 |
| free | 14 | 9 | 5 | 0 | 0 | 0 | 4967 | 2 | 12 | 0 | 558 | 649 |
| all | 42 | 31 | 11 | 0 | 0 | 0 | 15625 | 6 | 36 | 0 | 1337 | 1977 |

### D13 local cost

One Release process, timed per primary decision including gaze, excluding the twin, physics and logging. The carrier row includes physically committed ticks. The final row is its subset with nonempty menus. The 15 m separation is a reporting category. Full-step integration repeats across targets, flight times, arcs and refinements. Off-ball decisions also rebuild threat estimates, forecast mixtures, rankings and cone scores. The implementation has not demonstrated the 25 s full-match budget.

| Actor | n | Median-µs | P90-µs | Reference-µs |
|---|---|---|---|---|
| carrier | 166 | 98102.86 | 237068.09 | 150 |
| near | 6849 | 166.45 | 356.61 | 30 |
| far | 6399 | 99.85 | 344.61 | 10 |
| keeper | 1138 | 230.09 | 397.82 | 30 |
| archer | 1073 | 101.61 | 187.78 | 25 |
| carrier_search | 86 | 207133.52 | 250546.05 | 150 |

## Reproduction

Run from the repository root. Evidence generation and cross-platform checks report scientific misses independently. The last command is the strict calibration gate and returns nonzero on these data.

```sh
cmake -S engine -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
python3 -m engine.tests.standards
python3 engine/tests/decision/seed.py --check
python3 engine/tests/decision/report.py build/decisions
diff audit/native/cx/decisions/signature.txt build/decisions/signature.txt
python3 engine/tests/decision/report.py build/decisions --gate
```

## Proposals for lead review

1. Replay controlled flight trials with separate first-touch, body arrival and hand-readiness records. Distinguish movement uncertainty from throw dispersion, especially through a bounce.
2. Measure the defender's chosen action and the time of grip acquisition separately from the conditional physical response. Keep the held-out unconditional comparison.
3. Profile the flight solve and reuse fixed-body launch geometry and repeated threat projections. Retain a paired reference search before reducing any work. Keep the geometry and quality targets fixed.
