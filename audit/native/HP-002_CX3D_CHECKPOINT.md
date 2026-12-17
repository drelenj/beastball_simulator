# OWNER BRIEFING

1. **Accomplished.** Throw precision now depends on the share of the athlete’s available arm speed used for the throw. Every full-effort throw uses the same effort factor.
2. **Available now.** The engine accounts for technique, direction of travel, braking before a plant and spin when it measures effort. It can compare throwing directions at full effort and at equal arm speed.
3. **Unproven.** These are controlled releases. The labs do not measure which throws an athlete would choose in a match.
4. **Blocking.** No design blocker. The CX-3C review waived the Microsoft ticket.
5. **Recommended action.** Review the two comparisons together. The disk hit rates include range and trajectory effects, so the precision verdict uses the angular error.

## Evidence

**DESIGN COMPLETE** under the owner's 17 Dec ruling and [part 2 v2.4 §§2.2, 6](cx/IDEAL_SPEC_part2.md) from `claude/hp002-audit` at `53334cec848bec1e4450b18356ea5990aa1cf301`. **IMPLEMENTED** and **TESTED** on `codex/cx-3d` from `codex/cx-3c` at `2ec994edec9102bf9414f7a07b06776b5eea4015`.

The [CX-3C review](cx/CX3C_LEAD_REVIEW.md) reclassified the original full-command misses as descriptive under the old law. The new owner ruling gates both comparisons under the revised law. Magnus remains zero. The 19.52 guard stays scoped to `Handling::arms` until a released 19.53 passes the CI probe. No external filing is pending.

| Gate | Result |
|---|---|
| Python | PASS. [1,830 tests and 23 subtests](cx/air/python-suite-3d.txt). No changes to the Python simulator or reference files. |
| C++ | PASS. All five Linux Release contracts. |
| Standards and foundation | PASS. 114 sourced parameters, 36 rulebook rows and 83 keys. Seven RNG checks of a million draws each, 100 snapshot hashes, 100 apertures, 4,400 zones, both SPEC proofs and the movement signatures reproduced. |
| T1–T10 | PASS for all 66 [gated rows](cx/air/gates.csv). T6 descriptive. |
| T9 full effort | PASS. 8,918 cells, 11,564,000 launches. |
| T9 equal arm speed | PASS. 2,058 cardinal cells, 4,704,000 launches. |
| Signature scope | PASS. 15 prior signatures identical, 2 changed as explained below, 2 added. |
| Linux / Windows and CI | [![CX CI](https://github.com/drelenj/beastball_simulator/actions/workflows/cx.yml/badge.svg?branch=codex%2Fcx-3d&event=push)](https://github.com/drelenj/beastball_simulator/actions/workflows/cx.yml?query=branch%3Acodex%2Fcx-3d) Linux GCC and Windows ClangCL must reproduce 19 signatures and all verdicts. Native MSVC runs Debug and Release contracts. |

### The change

The [release motor](../../engine/src/throw.cpp) computes `E = intended arm speed / current arm ceiling` before the Touch draw, excluding body velocity. Both speeds include technique, the running loss or plant boost after braking, and the same spin cost. A full throw has E = 1. Angular σ for both yaw and elevation in degrees is

```text
(0.6 + 3 × (1 − Throw Accuracy)) × (0.6 + 0.4 × E) × movement × technique error multiplier
```

The movement term still uses direction and body speed, with the existing residual and half coefficients for a plant. The [physical standards](../../engine/rules/physical-v1.txt) keep the same numerical values. Touch SD is still the chosen speed times `0.01 + 0.08 × (1 − Touch)`. We retain the speed clamp, body addition, trajectory solver and named random streams. [Tests](../../engine/tests/air/motion_contracts.cpp) also check that at an identical 25 m/s arm speed, the higher-power athlete has lower angular σ and the same Touch SD.

### T9 · Directional precision

Each moving comparison passed all 49 Throw Power × Throw Accuracy pairs at each of six positive speeds in both modes, **588 of 588 per protocol**. The two zero-speed cases per protocol gave equality in all 98 pairs. The matched fixture uses the fastest nominal speed all three directions can produce for a given mode, approach speed and power, before Touch variation. This is the away ceiling. The full grid uses 0–180° in 15° steps. Gated directions are always **toward / away / across**.

| At 22.352 m/s | Full σ / standing σ | Full arm m/s at TP 1 | Matched arm m/s at TP 1 |
|---|---|---|---|
| Run | 1.500 / 1.800 / 2.250 | 53.648 / 40.236 / 46.942 | 40.236 / 40.236 / 40.236 |
| Plant | 1.075 / 1.200 / 1.3125 | 80.471 / 67.060 / 67.060 | 67.060 / 67.060 / 67.060 |

The forward plant uses exactly `1 + 13.41/(8 × 22.352)` = 1.07499329. The brake, residual body speed and plant timing reproduced CX-3C. A horizontal full-power forward plant at the limit gives 80.471 m/s from the arm plus 6.705 m/s from the body.

[Full σ order](cx/air/motor_order.csv) · [Matched σ order](cx/air/matched_motor_order.csv) · [Full observations](cx/air/moving.csv) · [Matched observations](cx/air/matched.csv)

![Throw direction and bounce response](cx/air/moving-spin.png)

### T9 · 25 m disk hit rates

The examples use Throw Power 1, Throw Accuracy 0.7, Touch 1, 10,000 seeded launches per cell and a 0.7 m disk radius. Each triplet is toward / away / across. Each rate has binomial SE at most 0.50 percentage points. The files include cell SEs. A missed plane counts as a miss. The nominal solver found no common-height arc in 1,547 full-effort cells and 441 matched cells. No hit rate determines the direction verdict.

**Running**

| Approach m/s | Full σ ° | Full hits % | Matched σ ° | Matched hits % |
|---:|---:|---:|---:|---:|
| 0 | 1.5000 / 1.5000 / 1.5000 | 43.91 / 43.91 / 43.91 | 1.5000 / 1.5000 / 1.5000 | 43.91 / 43.91 / 43.91 |
| 5.588 | 1.6875 / 1.8000 / 1.9688 | 41.80 / 28.76 / 29.31 | 1.6520 / 1.8000 / 1.9475 | 43.59 / 28.76 / 30.02 |
| 11.176 | 1.8750 / 2.1000 / 2.4375 | 40.75 / 17.68 / 21.13 | 1.7917 / 2.1000 / 2.3801 | 44.95 / 17.68 / 22.21 |
| 13.41 | 1.9500 / 2.2199 / 2.6249 | 40.51 / 14.01 / 19.09 | 1.8436 / 2.2199 / 2.5481 | 46.08 / 14.01 / 20.53 |
| 16.764 | 2.0625 / 2.4000 / 2.9063 | 40.33 / 10.02 / 16.89 | 1.9169 / 2.4000 / 2.7938 | 48.54 / 10.02 / 18.76 |
| 22.35 | 2.2499 / 2.6999 / 3.3748 | 40.62 / 0.00 / 14.95 | 2.0250 / 2.6999 / 3.1820 | 54.24 / 0.00 / 18.74 |
| 22.352 | 2.2500 / 2.7000 / 3.3750 | 40.62 / 0.00 / 14.95 | 2.0250 / 2.7000 / 3.1821 | 54.25 / 0.00 / 18.75 |

**Planted**

| Approach m/s | Full σ ° | Full hits % | Matched σ ° | Matched hits % |
|---:|---:|---:|---:|---:|
| 0 | 1.5000 / 1.5000 / 1.5000 | 43.91 / 43.91 / 43.91 | 1.5000 / 1.5000 / 1.5000 | 43.91 / 43.91 / 43.91 |
| 5.588 | 1.5469 / 1.5750 / 1.6172 | 44.26 / 38.59 / 39.62 | 1.4993 / 1.5750 / 1.6172 | 46.78 / 38.59 / 39.62 |
| 11.176 | 1.5938 / 1.6500 / 1.7344 | 44.35 / 33.21 / 35.71 | 1.5027 / 1.6500 / 1.7344 | 49.32 / 33.21 / 35.71 |
| 13.41 | 1.6125 / 1.6800 / 1.7812 | 44.29 / 31.41 / 34.24 | 1.5050 / 1.6800 / 1.7812 | 50.29 / 31.41 / 34.24 |
| 16.764 | 1.6125 / 1.7250 / 1.8516 | 44.29 / 28.89 / 32.39 | 1.5050 / 1.7250 / 1.8516 | 50.29 / 28.89 / 32.39 |
| 22.35 | 1.6125 / 1.8000 / 1.9687 | 44.29 / 24.70 / 30.10 | 1.5050 / 1.8000 / 1.9687 | 50.29 / 24.70 / 30.10 |
| 22.352 | 1.6125 / 1.8000 / 1.9688 | 44.29 / 24.70 / 30.10 | 1.5050 / 1.8000 / 1.9688 | 50.29 / 24.70 / 30.10 |

[Hit rates across rating pairs](cx/air/order.csv) · [Matched rates](cx/air/matched_order.csv) · [Full pair-level detail](cx/air/order_cells.csv) · [Matched pair-level detail](cx/air/matched_order_cells.csv)

### T2 and T10

* **T2.** All 441 [prescribed-speed disk rows](cx/air/accuracy.csv), including the 147 standing rows, reproduced exactly. As in CX-3C this control sets the speed factor to one to isolate the prescribed arm speed. The moving [motor precision grid](cx/air/precision.csv) uses the true situation ceiling. All 1,512 groups increased angular and speed SD with arm speed. At 25 m standing full power, Throw Accuracy 0.4, 0.7 and 1.0 gave 20.43%, 43.91% and 97.52% hits. Disk-rate changes with speed remain [descriptive](cx/air/monotonicity.csv).
* **T10.** The [new spin precision rows](cx/air/spin_precision.csv) measure 13 spin settings × 3 efforts at Throw Accuracy and Touch 0.7. At full standing effort, moving from zero to 190 rad/s changes the ceiling from 67.060 to 57.001 m/s and speed SD from 2.280 to 1.938 m/s. Angular σ remains 1.500°. The [spin contracts](../../engine/tests/air/spin.cpp) check both modes, all three directions and partial efforts. At equal arm speed the spun throw requires greater effort. All 429 independent impact comparisons and 9.24 million noisy impacts retained the original energy and impulse checks. No change to grip, flight or bounce parameters.

### Signature audit

[All old and new hashes with field counts](cx/air/signature-change-3d.csv). For each shared grid, the [comparison](../../engine/tests/effort_diff.py) requires every change to occur where the previous standing fraction differs from E and checks the expected angular ratio to 10⁻¹² relative tolerance. No shared row with equal ratios changed.

| Signature | Change and reason |
|---|---|
| precision | 2,016 of 4,536 rows changed, exclusively angular σ. These are all running throws with nonzero movement and planted throws with a positive approach component. |
| moving | 5,586 of 8,918 rows changed. The field counts are `angle_sd_deg=5586 hits=4689 rate=4689 se=4688`. The new angular spread alters disk hits under the same draws. All speed SDs, arm and ground speeds, timings, elevations and reach flags reproduced. |
| matched | New equal-arm-speed fixture, same observation schema as moving. |
| spin_precision | New nominal motor evidence for spin costs. The previous spin tables measure impact or isolate the two spin-noise streams. |
| Other 15 | Identical. Bodies, release, disk accuracy, flight, catch, contest, streams, saves, bounce, dive, timed jumps, spin, spin Touch, spin kick and curve. |

[Build and reproduction steps](../../engine/README.md). From the repository root, run `python -m engine.tests.throw_labs --bin build --jobs 4`, then `python -m engine.tests.effort_diff` with the CX-3C commit available locally. The checkpoint uses the same seed and trials per cell across comparisons.
