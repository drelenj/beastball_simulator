# OWNER BRIEFING

1. **Accomplished.** The C++ engine brakes before a fast plant, adds arm and body motion once each, and carries spin from the hand through a bounce to a stop.
2. **Available now.** The labs measure release, flight, touch, spin, and contests. At full power a straight 13.41 m/s approach produces an 87.176 m/s launch. The ball still has zero curve in ordinary flight.
3. **Unproven.** The full-command directional error target misses in four planted speed rows. Holding actual arm speed equal gives the requested order. The thrower’s choice of movement mode and spin awaits the decision layer.
4. **Blocking.** Microsoft filing needs an authenticated Visual Studio Developer Community session. The [report and standalone source](../../engine/tests/msvc/) are prepared. No ticket was issued. MSVC 19.52 still needs a one-function workaround.
5. **Recommended action.** Ask the lead to specify which speed to hold equal in the T9 directional comparison. Keep the two measurements visible. The curve option is for owner review.

## Evidence

**DESIGN COMPLETE** for [part 2 v2.3](cx/IDEAL_SPEC_part2.md), from `claude/hp002-audit` at `98f0280cc`. **IMPLEMENTED** and **TESTED** against that version and the [CX-3B review](cx/CX3B_LEAD_REVIEW.md). Base `68941d890a80abbd815df0998e20aa81ad5f3d40`. No simulation Python, rosters or Python reference rows changed. The Python lab harness evaluates the C++ measurements.

| Gate | Evidence |
|---|---|
| Python | [Full suite](cx/air/python-suite-3c.txt) passed 1,830 tests and 23 subtests. No Python simulator or reference changes. |
| C++ | Five Release CTests passed. The three airborne, motion and spin contracts also passed under GCC 14 ASan and UBSan at -O1. Leak detection was unavailable under ptrace. |
| Determinism | Linux GCC and Windows ClangCL reproduced all 17 raw signatures and all verdicts, including the four T9 misses. MSVC Debug and Release passed the contracts. [CI for the measured build](https://github.com/drelenj/beastball_simulator/actions/runs/50129511083). |
| Standards | 114 sourced parameters. Production physical-literal scan passed. The scan explicitly permits the version guard and zero for the disabled Magnus term. |
| Foundation | 36 rulebook rows, 83 keys. Seven RNG methods × one million draws, 100 snapshot/hash comparisons, 100 apertures, 4,400 zone checks, both SPEC proofs, movement signatures and L1–L8 verdicts reproduced. |
| T1–T8 | Gated rows passed. T6 remains descriptive. |
| T9 | Mechanical checks passed. Four full-command angular-order misses. Hit rates have no gate. |
| T10 | Spin, bounce, cost, energy, Touch and curve checks passed. |
| MSVC | Guarded 19.52 and unguarded 19.53 preview pass. External ticket remains open work. |

[Verdicts](cx/air/gates.csv) · [All 17 signatures and changes from CX-3B](cx/air/signature-change-3c.csv) · [Python comparisons](cx/air/comparison.csv) · [Build instructions](../../engine/README.md)

## T9 · Approach and release

The input bearing is the throw’s horizontal azimuth. An oblique runner brakes along the travel bearing until the component toward the target reaches the plant limit. Across and away contribute zero positive approach. With speed `u`, positive projected speed `p` and `b = min(p, 13.41)`, the entry speed is `u × b / p` when braking is required and `u` otherwise. The brake interval is the speed reduction divided by `30.9 × Deceleration`, rounded to the nearest microsecond. A brake with zero capacity is rejected. The body velocity interpolates through braking. One 63 ms plant halves the entry vector once, before load and throw. The fixture holds that residual through release. The plant leaves the angular movement factor computed on this residual with half coefficients.

The arm multiplies the standing command by `1 + b / (3 × 22.352)` before spin cost. Positive Touch speed error is clipped at the current technique, motion and spin ceiling. Negative speed is clipped at zero. The predicted σ is for the normal draw before clipping. [Contracts](../../engine/tests/air/motion_contracts.cpp) check mirrored bearings, four styles, two efforts, brake timing and the flat full-power result. [T9](cx/air/moving.csv) also checks exact vector addition and the arm ceiling in every noisy trial.

| Straight full-power plant | Value |
|---|---:|
| Standing maximum | 67.060 m/s |
| Arm at 13.41 m/s | 80.4708 m/s |
| Retained body velocity | 6.705 m/s |
| Ball speed toward target | 87.1758 m/s |
| Ratio to standing | 1.29997 |
| Across or away, maximum arm speed | 67.060 m/s |
| On-run top-speed arm ratios toward / across / away | 0.80 / 0.70 / 0.60 |

| Deceleration | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Brake time in ms from 22.352 m/s straight in | 723.463 | 578.770 | 482.309 | 413.407 | 361.731 | 321.539 | 289.385 |

### Angular error

The grid holds the standing command at full power. It covers both modes, 7 speeds, 13 bearings and 49 Throw Power × Throw Accuracy pairs, 8,918 cells and 11,564,000 sampled launches in all. The order test uses the three cardinal bearings for each pair, with equality at rest. The table gives angular σ in degrees at TP 1, TA 0.7 and counts ordered across all pairs. [Full order table](cx/air/motor_order.csv) · [25 m disk rates by group](cx/air/order.csv) · [Disk rates by cell](cx/air/order_cells.csv)

| Mode | Speed m/s | Toward ° | Away ° | Across ° | Ordered / 49 |
|---|---:|---:|---:|---:|---:|
| run | 0 | 1.5000 | 1.5000 | 1.5000 | 49 |
| run | 5.588 | 1.6538 | 1.7280 | 1.9097 | 49 |
| run | 11.176 | 1.8000 | 1.9320 | 2.2913 | 49 |
| run | 13.41 | 1.8564 | 2.0068 | 2.4359 | 49 |
| run | 16.764 | 1.9388 | 2.1120 | 2.6447 | 49 |
| run | 22.35 | 2.0700 | 2.2679 | 2.9699 | 49 |
| run | 22.352 | 2.0700 | 2.2680 | 2.9700 | 49 |
| plant | 0 | 1.5000 | 1.5000 | 1.5000 | 49 |
| plant | 5.588 | 1.5984 | 1.5750 | 1.6172 | 0 |
| plant | 11.176 | 1.7000 | 1.6500 | 1.7344 | 0 |
| plant | 13.41 | 1.7415 | 1.6800 | 1.7812 | 0 |
| plant | 16.764 | 1.7415 | 1.7250 | 1.8516 | 0 |
| plant | 22.35 | 1.7415 | 1.8000 | 1.9687 | 49 |
| plant | 22.352 | 1.7415 | 1.8000 | 1.9688 | 49 |

The reason follows directly from §§2.2–2.3. At 13.41 m/s planted toward, the movement multiplier is 1.075 and the speed factor is 1.080. Their product is 1.161. Away gives 1.120 × 1.000. The denominator for the accuracy law remains the standing technique maximum used in CX-3B. In a separate TP 1, TA 1 control, giving each direction the same actual arm speed at the lowest of the three directional ceilings passes all 12 nonzero speed/mode checks. That control does not replace the full-command verdicts.

![Motion and bounce laboratory results](cx/air/moving-spin.png)

## T10 · Floor impulse and spin

The [standards](../../engine/rules/physical-v1.txt) carry the parameters. A nonzero rate requires a finite nonzero axis. The chosen rate goes from 0 to 190 rad/s. It reduces the release command by up to 15%, leaving 57.001 m/s from 67.06 at full spin. Touch affects the realized spin through independent athlete streams `throw.spin.rate` and `throw.spin.axis`. Zero spin consumes neither. The command limit applies before sampling. The signed rate draw can exceed the requested maximum or reverse spin. A normal tilt with uniform bearing gives the axis error about the requested pole. Free flight preserves spin. A live hand deflection retains spin, and a secure catch clears it.

For radius r, the contact slip on a horizontal floor is `(vx − rωy, vy + rωx)`. With `κ = I/(mr²) = 2/3`, a tangential restitution of 0.4 gives an impulse per unit mass of −0.56 times slip before the Coulomb limit. The same impulse changes angular momentum through the contact radius. The normal restitution remains 0.6. The 30° test alone leaves friction underdetermined. I used the dry-grip lower bound for 13°, the shallowest historical T7 incidence rounded down. This gives `μ = 0.56 / (1.6 tan 13°) = 1.51601656`. Spinless retention is `1 − min(0.56, 1.6 μ tan θ)`. It is 57.23% at 10° and 44% at every sampled angle from 15° to 60°. After the final sub-tick hop, sliding friction brings slip to zero, and rolling resistance brings the matched velocity and spin to rest. Pure axial twist makes no sideways impulse and is cleared at rolling entry.

[Controlled impacts](cx/air/spin.csv) fix incidence independently of the throw’s legal release angles. The inputs are the nominal post-cost speeds, 3 command shares, 11 angles and 13 spin settings. A separate launch test covers the flight into contact. For travel along +x, sidespin is about +x, backspin about −y and topspin about +y. The signed horizontal kick is measured from +x. At 30° incidence and full command the ideal post-bounce results are

| Spin | rad/s | Kick ° | Speed m/s |
|---|---:|---:|---:|
| None | 0 | 0 | 32.522 |
| Side | 190 | −27.771 | 29.917 |
| Back | 190 | 0 | 19.954 |
| Top | 190 | 0 | 37.308 |

The [independent solve](cx/air/impulse.csv) uses a 6-component generalized velocity, mass matrix and 3-row surface velocity Jacobian to solve the contact impulse and enforce the friction limit. Of 429 cases, 45 were friction-limited. Maximum relative errors were 9.72 × 10⁻¹⁶ in velocity and 2.21 × 10⁻¹⁴ in spin or less. Every case lost energy, at least 2.28 J. No energy gain occurred in the 9,240,000 sampled impacts either.

[Touch statistics](cx/air/spin_touch.csv) cover 84 settings with 10,000 standardized draws per setting, shared for comparison. The rate SD and angular RMS stayed within 1.65% and 0.044% of specification respectively. The test allows five sampling errors on the mean and spread, using RMS for the folded tilt. [Mean kick, speed and SE](cx/air/spin_kick.csv) isolate spin noise at 11 angles. With full sidespin and 30° incidence the mean kick was −26.454° ± 0.057° SE at Touch 0.4 and −27.693° ± 0.014° at Touch 1.

### Curve sensitivity

Magnus remains zero. Only a copy of the flight model in the lab varies the dimensionless coefficient C in `a = C (ω × v)`. A full standing command at maximum spin gives an initial speed of 57.001 m/s. With vertical spin, a level throw has 0.300 m lateral displacement at 25 m for C = 0.0002872416. At 75° the corresponding value is 0.00007398238. [All 16 elevations](cx/air/curve.csv).

A [conservative coefficient](cx/air/curve_bound.csv) for **any axis** at that power and spin is **0.000013**. The independent midpoint bound advances an upper bound on speed, a lower bound on downfield velocity using the 75° initial projection and an upper bound on absolute lateral speed. The 25 m crossing is reached by 1.750 s with displacement bounded by 0.29830 m for direct flights reaching that plane. This calculation excludes execution error, body momentum and subsequent bounces. It is a sufficient bound. It does not estimate the largest possible coefficient.

## T1–T8 and signature accounting

| Lab | Measured result |
|---|---|
| T1 | [2,848 anatomy releases](cx/air/bodies.csv) and [833 launch rows](cx/air/release.csv). The T1 vector fixture still supplies prescribed arm speeds. |
| T2 | [25 m standing accuracy](cx/air/accuracy.csv) at 0.4, 0.7, 1.0 was 20.43%, 43.91%, 97.52%, respectively. Each cell used 10,000 throws. Both motor dispersions increased with arm speed in all 1,512 groups. There were [51 descriptive reversals](cx/air/reversals.csv) in 294 adjacent effort pairs, two for which both arcs were nominally reachable. |
| T3 | [162 trajectories](cx/air/reference.csv) agree with independent RK4 within 1%. Full power at 10°, 30° and 45° gave 57.865, 117.437 and 132.086 m. |
| T4 | [1,176 catch rows](cx/air/catch.csv). v50 and modifiers passed. |
| T5 | [Timed jumps](cx/air/timed.csv) gave 966 of 1,986 secured to A in the symmetric case, 48.64%. Raising Jump alone gave 1,861 of 1,861. The fixture ends at first contact. The [fixed-takeoff comparison](cx/air/contest.csv) is descriptive. |
| T6 | [7,588 reachable cells](cx/air/map.csv) in the ideal-position map at Goalkeeping 0.7. Secure 21.62%, saved loose 21.54%, total 43.16%. The owner’s 20–40% yardstick has no lab gate. [Placement chart](cx/air/keeper.png). |
| T7 | [Six first impacts](cx/air/impact.csv) within 7.99 × 10⁻⁹ relative error of the independent reference. The pure-roll fixture starts with matched spin. The settling check allows time for energy in rotation to return to translation and checks both at rest. |
| T8 | [42 dives](cx/air/dive.csv), reach envelope and 380 ms recovery passed. |

The eight unchanged raw signatures are bodies, release, flight, catch, contest, streams, dive and timed. The changes to five existing signatures were

| Raw table | Explanation |
|---|---|
| accuracy | The ceiling now applies to sampled speed. Outcomes changed in 143 of 441 cells. Nominal trajectory and σ columns are identical. |
| precision | The planted arm no longer compensates for residual motion. 1,512 of 4,536 rows changed, confined to arm speed and its two dispersions. |
| moving | Plant entry, residual, release direction and arm ceiling changed. Speed draws also respect the ceiling. 7,623 rows changed in shared columns. Brake time, arm ceiling and ground ratio are new columns. |
| bounce | All six outgoing x speeds differ at floating-point roundoff because one tangential impulse replaces direct multiplication by 0.44. |
| saves | Deflected balls that reach the floor use the new rebound and roll. Only live-save and goal probabilities changed, in 7,693 of 61,740 rows. Total saves went from 43.211% to 43.162%. |

Four new signatures cover `spin` (controlled impact), `spin_touch` (rate and axis errors), `spin_kick` (repeated noisy impacts) and `curve` (zero and optional Magnus). No earlier hash was replaced in a Python reference file.

## Windows compiler evidence

[Compiler notes and commands](../../engine/tests/msvc/README.md) · [raw trials](cx/air/msvc-spin-3c.csv) · [Windows retest of the spin build](https://github.com/drelenj/beastball_simulator/actions/runs/50129511083/job/154572714301)

Native MSVC 19.52 now disables optimization only for `Handling::arms`. The unguarded /O2 standalone, arm and contact probes raised 0xc0000005 on 19.52.37032 and serviced 19.52.37035. The 19.53.37101 preview passed them all. All /Od controls and the shipped configuration passed on all three. This preview check does not establish final 19.53 behavior.

Median time for 100,000 two-player contests including both reaches was 277.318 ms with the guard and 836.689 ms with the file-wide workaround, ten trials per build with identical checksums. Unguarded /O2 crashes before a timing is possible. With contacts precomputed, nine trials per build gave 81.708 ms raw, 85.000 ms guarded, 309.509 ms file-wide. That comparison excludes the guarded function. The [pre-spin trial](cx/air/msvc-full-3c.csv) measured 297.070 and 918.541 ms for both contacts plus resolution on a different runner.

## Proposals for lead and owner review

* **Lead.** Decide whether T9 should compare equal actual arm speeds or full commands. Equal arm speed isolates directional precision. The full-command comparison includes the trade-off between added power and precision. Both are recorded.
* **Owner.** For an upper envelope across spin axes, review the 0.000013 coefficient alongside the vertical-axis measurements. The engine setting remains zero.
* **Engineering.** File the [prepared report](../../engine/tests/msvc/MICROSOFT_REPORT.md) with [repro.cpp](../../engine/tests/msvc/repro.cpp) in an authenticated Microsoft session and attach the resulting ticket link. Confirm the preview result again when final 19.53 ships.
