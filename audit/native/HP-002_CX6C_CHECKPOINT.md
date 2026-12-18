# OWNER BRIEFING

1. **IMPLEMENTED and TESTED** in the compiled engine. The ball can rebound from an athlete, and players now consider collisions when choosing and following a path.
2. In 42 matched plays the Keeper stopped 0 of 36 shots before, 5 of 37 with body contact and its forecast, and 1 of 37 with movement changes too. A Keeper touch that still scored was credited to the shooter.
3. The longer possessions use controlled running and contact. They demonstrate the mechanics. They cannot establish how often players will choose them. Calibration covers a controlled chest crossing.
4. No blocker for independent replay. The old one-metre pursuit test has no chases to compare. The extended test and cost measurements are below.
5. Claude should replay the matched fixtures and review the assumptions below. DreLen rules on adoption.

## Evidence and gates

Base `codex/cx-6b` at d5701f4c. [Lead review](cx/CX6B_LEAD_REVIEW.md), [part 2 §4.2](cx/IDEAL_SPEC_part2.md) and [part 3c §7.1](cx/IDEAL_SPEC_part3c.md) at d78eb44d0, with the [rulebook](../../BEASTBALL_RULEBOOK.md) at 736481c26. No change in Python play or its reference files. No save or shooting target was used.

| Gate | Evidence |
|---|---|
| Python | 1,830 passed and 23 subtests passed in 1,455.58 s. No changes under b1 or native. |
| C++ and standards | Linux Release CTest 8 of 8 passed in 189.67 s. Physical scan covers the new modules. 289 sourced settings. Rule inventory 36 rows, 86 numeric entries. EPV seed verified. |
| Legacy | Local perception, contact and both moving fixtures including head and pair evidence match. CX workflow checks the other earlier signatures, Windows and Linux parity and ASan/UBSan on the pushed commit. |
| B1 | [Eight impacts](cx/decisions/B1.csv) including both Keeper poses and both sites, field-player equivalents, restitution, friction, spin and momentum. Maximum momentum residual 1.16 × 10⁻¹⁴ kg·m/s. Release clearance, re-entry, priority, failure deflection, tip value and own goal tested. |
| A1 | [Sixteen crossings](cx/decisions/A1.csv). Four visible unintentional crossings avoided. Four deliberate visible and eight unseen crossings made contact, both mirrors. |
| D2 | [61,711 comparisons](cx/decisions/values.csv) including 2,625,702 actions and 77,303 signals. Zero hidden-world differences. Also compare steering on the two delivered views between decisions. |
| D3 | [24,576 controlled body passes](cx/decisions/body_calibration.csv), predicted 65.768%, observed 65.580%, SE 0.222 percentage points, 0.85 SE aggregate, worst cell 1.95 SE. [All seven live marginal rows](cx/decisions/marginal.csv) within two SE, including shots 73.32% forecast vs 81.08% observed. Only five passes and one carry spell. Earlier controlled gates unchanged, including the separate exploratory 32-trial catch miss. |
| D10 and drives | 42/42 ended in each arm. Combined elapsed live time 172.223 s, maximum 29.874 s. All 16 reduced possessions ended. |
| D11 | [Engaged at 1 m](cx/decisions/claims.csv), 0 chases silent and 0 after a claim in 7,680 matched cases. The old strict drop of 812 to 720 is no longer demonstrated in that fixture. Claim still reduced chase EP in every comparison. [Six metres](cx/decisions/approach.csv), unengaged at ordinary line separation, 936 to 846 of 7,680. Retain the original rows, require no increase at either distance and strict reduction on approach and overall. |
| D13 | [Fast-only medians](cx/decisions/cost.csv) in µs, near 57.79, defending near 34.28, Keeper 52.38, Archer 26.14 (limits 60, 60, 60, 50). Far groups 14.60 and 14.29, reported. Active carrier search 6.67 ms, deferred. [Paired costs](cx/decisions/cost-paired.csv) measured separately. Zero allocations counted in 27,041 fast decisions. |
| Cross-platform and sanitizers | See the CX foundation workflow for this commit. |

## Matched live plays

[Reproduction and definitions](cx/decisions/cx6c/README.md) · [Matched per-play rows](cx/decisions/matched.csv) · [10 m bands](cx/decisions/distances.csv) · [Combined by call](cx/decisions/outcomes.csv)

| D10 arm | Goals | Boundaries | Clock | Saves / shots | Mean shot m | Pass | Carry spells | Tackle | Archer releases |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Before |31|11|0|0/36 (0%)|39.73|6|0|0|0|
| Bodies and delivery forecasts |25|14|3|5/37 (13.51%)|40.47|5|1|0|3|
| Combined |30|9|3|1/37 (2.70%)|40.51|5|1|0|4|

[Before shots](cx/decisions/cx6c/pre/shots.csv) · [Bodies](cx/decisions/cx6c/blocks/shots.csv) · [Combined](cx/decisions/shots.csv). Five original non-goals were all untouched boundaries. With bodies alone the Keeper made four first-touch stops and a secondary stop. Combined, plays 38 and 40 scored after defensive deflections, the latter off the Keeper. The other Keeper touch was on play 41. These arms use the same calls and seeds with fresh decisions. Neither contrast isolates the effect of a rebound on an identical trajectory.

[Original six snap-40 throws](cx/decisions/cx6c/pre/passes.csv) all reached the ground without first touch. Hand gaps at closest approach were 4.57–6.91 m against 0.20 m. Only play 2 had an active attempt and nonnegative ready margin (+216 ms, 27.47 m/s vs v50 52.08). [Body-only](cx/decisions/cx6c/blocks/passes.csv) and [combined](cx/decisions/passes.csv) each have five attempts and an opening shot on play 6. Combined gaps 3.98–6.71 m, no active hand attempt at closest approach, relative speeds 25.04–33.73 m/s against unset v50 31.25. No grip roll decided these drops.

[Longer fixtures](cx/decisions/drives.csv) use three participants, a prescribed carry and a controlled descent under a wrap or a punch. Forty scrimmages across 16 possessions produced 32 tackles, eight third-tackle turnovers and eight loose strips. The Archer chose and released twice through the live budget and legality path, with zero freezes. No recovery was assigned on a strip.

## Contact evidence

| Arm | Head segment records | Teammate episodes | Opponent episodes | Flagrant episodes | Applied force p50 / p90 / p99 / max, kN |
|---|---:|---:|---:|---:|---|
| Before |893|113|82|38|4.33 / 21.47 / 198.30 / 2505.23|
| Bodies |1348|159|130|69|2.99 / 10.49 / 99.70 / 2602.87|
| Combined |546|49|73|50|4.15 / 17.07 / 190.91 / 1967.36|

[Incident ledger](cx/decisions/incidents.csv). Continuous head or neck overlap of a pair counts once, including both directions. Before movement changes, the CX-6B event join matches every field except team adjudication. Of the old 528 teammate segment records, 213 had code 4 (flagrant) and 315 had code 5 (no call). The review assigned 315 to flagrant. All 528 are now no-calls. The 109 opponent flagrant records remain. The same rewind and initiator evidence apply. No injury removal. The rules phase owns enforcement.

[Top 20 applied impulses](cx/decisions/impulses.csv) · [Head estimates](cx/decisions/head_forces.csv). Each arm includes both tables and both distributions. With incoming normal closing speed u, support impulses R, effective masses m and restitution e, J(1/m₁ + 1/m₂) = (1+e)u + R₁/m₁ + R₂/m₂. The check ran for each positive applied impulse and each head estimate. No excess was found. The original head peak of 1.128 MN is 1128.34 N·s divided by 1 ms. Play 29 at 671 ms had shin to head contact, 10.99 mm penetration, 11.15 m/s closing, effective masses 161.0 and 177.3 kg. In the combined run the largest applied event was play 2 at 1319 ms, upper arm to thigh, 13.53 mm penetration, 20.32 m/s and 1967.36 N·s. Penetration contributes no impulse term. The test establishes momentum accounting, not tissue load or injury.

## Implementation and limits

* [Solid contact](../../engine/src/solid.cpp) sweeps the free-step ball centre in each translating capsule's frame. Select the earliest incoming root and break equal times by athlete ID then rig order. A pending hand contest owns the ball. A failed hand attempt uses the existing deflection, with body contact eligible on the following tick. Process at most one new solid impact per millisecond, with orientation fixed for that step. Only the releasing arm is excluded from solid contact until the whole ball clears shoulder-to-tip reach. The part 3b postural mass determines the impulse. Apply equal and opposite momentum, cap tangential impulse at 0.5 of normal and at zero slip, and change spin by torque impulse over thin-shell inertia. Normal restitution is 0.35. The scoring witness uses the last offensive contact.
* [Delivery forecast](../../engine/src/delivery.cpp) prices residual body contact after hand windows for tracked lane participants. The target's catch/drop branch already owns reception. Project the closest horizontal meeting on each leg, use the largest leg hazard per body and an upright silhouette using believed dimensions with two-point vertical quadrature. Falling, diving and crowd correlations are approximations. D3 imposes the known chest height and varies offset and transverse uncertainty. It does not certify those other poses.
* [Motion](../../engine/src/navigation.cpp) projects the five inferred intent velocities over 0.30 s with mixture dispersion. Received routes and calls use the planned forecast. Price time lost to stepping and regaining speed, velocity error relative to recoverable step length, and opponent-only frozen and head risk. Head risk uses the narrower head/neck envelope conditional on closing motion. The actual official still runs the 126 ms rewind. The motor steers from delivered tracks only, with intentional contacts exempt for the relevant body. It requests a lateral change through ordinary traction limits. Steering cannot guarantee separation in a crowd.
* Bug reproduced during the solid-only run. An upward velocity of 1.617024 m/s on a diving athlete put the tilt below zero and produced a non-finite joint transform. The integrator now clamps both ends of the existing tilt interval. B1 exercises the upward impulse case. No change to the old dive signatures.
* [Search comparison](cx/decisions/comparison.csv) has 61,193 of 61,203 identical choices, with no missing choices. Eight D8 and two D10 differences lie within 1.46 × 10⁻¹⁶ EP, median and p99 regret zero. All 104 carrier searches matched. D2 also covers the reduced-drive Archer, outside the reference-search comparison.
* [Signature changes](cx/decisions/signature.txt) versus d5701f4c. Body hazard changes delivery prices, refinements and replay probabilities in boundary and replay. Path pricing changes relative carry values in exchanges, meet and duels, and positional or competing options in defence, risk, claims and specialists. Both mechanisms change plays, predictions, roles, heads, pairs and full-menu values. The addendum alone reclassifies teammate verdicts. Quality, forecast, direction, gaze, collision, conditional, imposed and interpolation signatures stay fixed. The remaining rows are new evidence. The timed run reproduces the paired run's plays, actions, predictions, contact records, shots and passes byte for byte.

## Proposals for review

Review the pursuit comparison at both separations and the three clock expirations before extending play adjudication. Keep the controlled-drive counts separate from live incidence estimates. No rate calibration was applied.
