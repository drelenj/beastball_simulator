# OWNER BRIEFING

1. CX-6I separates hand skill from body reach, revises the catch motion and measures head contact at the struck segment. All 420 live plays ended.
2. The engine can replay the same throws with seven catching ratings and compare 81 body pairings. The original start with overlapping teammates remains reproducible.
3. **All four owner gates were missed.** The expanded sample also misses calibration for goals, tackles and strips.
4. Of 53 live passes, only ten intended receivers came within two-hand reach on their actual paths. Forearm-first impacts remain. Head contacts still count at every severity.
5. Have Claude review the paired receiver paths and strike records before any decision on a severity rule.

## Results

IMPLEMENTED and TESTED on branch `codex/cx-6i`. [Tables](cx/decisions/cx6i) and [workflow](https://github.com/drelenj/beastball_simulator/actions/workflows/cx.yml?query=branch%3Acodex%2Fcx-6i).

| Gate | Result |
|---|---|
| Floating hands at 0.7 ≥93% | MISS 1,640/1,800 (91.11%) |
| Median receiver and passer ≥90% of catchable | MISS 633/935 (67.70%). 935/1,800 catchable, 633/1,800 overall |
| Opponent flagrants ≤0.01/play | MISS 38/420 (0.0905) |
| Teammate head incidents ≤0.02/play | MISS 184/420 (0.4381) |
| D3 within two SE | MISS 4/7 passed on the expanded sample. All seven passed on first 42 |
| D2 | PASS 156,533 mirrored evaluations in the main run. All ten batches complete. FH twins compare filter outputs given the same delivered observations |
| M1–M7 | PASS in the motor fixtures. Live M1 had no eligible example in first 42 |
| Python | 1,830 tests and 23 subtests passed, one warning |
| Linux | Seven non-decision CTest cases and decision executable with report gate passed. Both moving-contact witness sets unchanged, 299 sourced parameters |
| Windows, sanitizer, CI | See the branch workflow for the final push |

[Expanded outcomes](cx/decisions/cx6i/summary.csv) include 194 carries, two tackles, 360 shots, 93 goals, 86 hand saves and 137 body saves (61.94% saves). Direct / high / bounce counts were 320 / 11 / 29. There were 2.702 dives and 0.131 lunges per play. No tuning against the 20–40% band. The [expanded D3](cx/decisions/cx6i/D3.csv) goal forecast was 34.95% versus 25.83% observed, tackle 12.43% versus 1.03%, strip 0.057% versus 1.03%. Catch, interception, drop and boundary were within two SE. CI's original 42-play D3 check remains separate.

All four completions reached the intended receiver. Meet appeared during 47/53 flights. Fourteen hands-ready margins were negative. The median forecast centre-to-aim distance was 0.393 m. At release the median actual separation was 3.616 m, and the median closest recorded horizontal separation was 3.261 m. The receiver changes have **not** resolved the live path mismatch.

Of 38 opponent flagrants, 32 were recorded during avoidance. Twenty-two struck prone athletes, 15 standing and one diving. Offline strict cuts reaching the requested rates were 581.206 N·s or 2.471 m/s for opponent flagrants, 1,380.888 N·s or 8.327 m/s for teammates. Use full-precision crossings in the table. These are sample statistics only.

## Test design and evidence

Base `92c08a01`. [Part 3b §9.1](cx/IDEAL_SPEC_part3b.md) matches the lead revision at `33d090f4e`. Neither the Python simulation nor its references changed. All lab comparisons used the same standards, including the CX-6H fixation factor. No severity cutoff, save target or shot preference enters play.

### Paired catches

[Build inputs](cx/decisions/cx6i/grid.csv) come from 589 field players after removing 58 Keepers and 65 Archers. For the nine specified height and span-ratio pairs, mass is height cubed times the mean mass/height³. Standing reach is half the span plus height times the mean of (standing reach − half span)/height. These are estimated proportions. The centre build is 2.37 m tall, spans 2.5122 m, reaches 3.0336 m and weighs 229.65 kg. [Estimator](../../engine/tests/decision/morphology.py).

The centre pairing has 1,800 warned trials covering 5, 10, 15 and 20 m, facing the passer, three P1 routes, 150 seeds for each distance/route combination. The other 80 ordered pairs have 24 throws each, two per distance and route. The same release is replayed on floating hands at each Catching rating. The body grid uses 0.7. The body controller sees the ordinary warning path. A warning request does not guarantee receipt. The floating skill is isolated with an imposed warning and scheduled commitment after speech and reaction.

The lab models a 0.5 m vertical rest offset below the announced point. Eyes are 0.5 m behind and 0.3 m above rest. It centres the camera on the projected incoming bearing at each frame. The first command aims for the announced location. Delivered measurements drive ballistic projection to the nearest approach to that location. Movement is limited to 11 m/s for each palm, with the same set, Reflex deadline, placement scatter, relative-speed catch curve and paired random draws. An expired meeting can be reacquired. The floating oracle checks whether both hands can get to the stepped ball from rest at that speed, without arm or body constraints. All 1,800 are catchable under that definition. The body oracle checks two-arm reach and slew on the actual recorded path through first contact. The denominators therefore differ. [Per build](cx/decisions/cx6i/builds.csv), FH-minus-body is the difference in **overall** completion on identical releases.

| Catching | Secured / 1,800 | Median palm gap, cm | Median set margin, ms | Median belief error, cm |
|---|---:|---:|---:|---:|
| 0.4 | 1,282 | 19.26 | 1,435.5 | 6.79 |
| 0.5 | 1,466 | 19.22 | 1,435 | 6.79 |
| 0.6 | 1,568 | 19.14 | 1,434 | 6.79 |
| 0.7 | 1,640 | 19.10 | 1,433.5 | 6.81 |
| 0.8 | 1,670 | 19.07 | 1,433.5 | 6.80 |
| 0.9 | 1,681 | 19.09 | 1,432.5 | 6.80 |
| 1.0 | 1,696 | 19.02 | 1,432.5 | 6.81 |

The palm measurement uses the farther hand at first entry, or the smallest gap on misses. Belief error compares the current forecast against the observed trajectory at that instant. Eight trials per rating have no usable forecast and are omitted only from the error median. At 0.7 there were 112 window misses and 48 failed secure rolls. [Floating rows](cx/decisions/cx6i/floating.csv.gz).

The old shoulder predictor coasted during an ordered brake. The revised predictor stops extrapolating once braking would stop the body. The hand target moves upstream along the full 3D arrival direction to clear the wrists of both arms. The actuator still enforces slew, scatter and reach. No forearm gets a collision exemption. The contact site previously grouped the forearm with the solid hand. The new lab distinguishes them by the actual capsule. With the old motor the median builds had 195 forearm-first contacts and 121 solid-hand contacts. CX-6I had 186 and 125. A horizontal-only development control secured 567 of 889 reachable passes. The 3D version secured 633 of 935 compared with 616 of 935 under the old motor. [Matched counts](cx/decisions/cx6i/paired.csv).

On the separate original 4,704-case P1 grid, completions rose from 504 to 513 and body-first contacts fell from 1,178 to 1,167. The controlled M1 perfect-information arm put 1,659 of 1,667 reachable balls inside the window. [P1](cx/decisions/cx6i/P1.csv.gz), [catch breakdown](cx/decisions/cx6i/P1_catch.csv.gz), [four arms](cx/decisions/cx6i/P1_arms.csv.gz).

### Live controls

The receiver previously could steer toward a still-carried ball during the passer's windup. A warned, unsighted receiver retains the announced aim when the delivered motion points away and the forecast moves farther from it. All subsequent corrections use delivered evidence and exact self motion. [Passer projections](cx/decisions/cx6i/leads.csv), [receiver paths](cx/decisions/cx6i/paths.csv.gz), [decisions](cx/decisions/cx6i/choices.csv), [joined results](cx/decisions/cx6i/receivers.csv). The forecast gap is the horizontal distance from the projected teammate to the aim. The actual release gap is measured earlier, so it is not an arrival-error estimate.

The original short-field fixture placed B:01 at the Keeper's position. Moving B:01 three metres across the field with the mirror removes the six initial overlaps. The old motor and old alignment reproduced every CX-6H play row. Repositioning alone left 32 teammate incidents and 12 opponent flagrants. The revised motor on the corrected 42 starts had 18 and zero. The intended receiver had no reachable path in any of these three small samples. In [summary](cx/decisions/cx6i/summary.csv) the first 42 are included in the expanded 420, never added to them.

K1 hard saves were 277/350, lob saves 75/147 and bounce saves 261/413. CX-6H had 277, 76 and 260. [All cells](cx/decisions/cx6i/K1.csv) retain unbracketed trials. The [16 longer possessions](cx/decisions/cx6i/drives.csv) exercise 40 imposed runs, 32 tackles, eight strips and no head incidents. They do not sample live pass or shot selection.

### Contact severity

The resolver applies one normal constraint per pair each tick. Only the winning segment pair receives that impulse. A head or neck overlap that did not carry the constraint contributes zero. The [contact ledger](cx/decisions/cx6i/contacts.csv.gz) sums the scalar impulses over continuous contact of the same segment pair. Head Δv is the magnitude of the difference between incoming head-segment velocity and the last contacting frame's head velocity including the resolved translation. It includes motion from other simultaneous forces. The head follows the segment model without an independent neck joint. The historical isolated force remains in the old rewind witness for bitwise regression only. Neither force nor severity changes the verdict.

[Incidents](cx/decisions/cx6i/episodes.csv) combine both directions for one continuous athlete-pair episode. Movement and state use the first initiating contact, otherwise first recorded contact. Each severity curve uses the maximum qualifying segment episode in the pair, restricted to offending contacts for flagrants. A strict cut counts events above the listed number. [Raw and crossing rates](cx/decisions/cx6i/severity.csv), [curves](cx/decisions/cx6i/curves.csv), [movement and state](cx/decisions/cx6i/states.csv). The zero-event long fixture has zero rate at every cut.

## Reproduction

Run `bash engine/tests/decision/repeat_layers.sh /tmp/cx6i-replay` from the root on a machine with CMake, C++20 and Python. It reconstructs the old motor on the new observer, runs its two start controls, compares both motor grids, runs the ordinary proof and ten 42-play batches, then builds the tables. The original overlapping control uses CX_OVERLAP. CX_BATCH selects seed blocks 1–42 through 379–420. The expanded run uses the fast search with mirrored hidden-world checks. Linux and Windows CI compare the ordinary decision signature and independently check all 3,720 body and 26,040 floating rows. Run `python engine/tests/decision/morphology.py` with openpyxl to regenerate the measured body inputs.

[Signature changes](cx/decisions/cx6i/signature_changes.csv) identify the 33 changed decision evidence files. The new menu witness covers the revised paths, candidate values, draws and choice order. [Search comparison](cx/decisions/cx6i/comparison.csv) includes 87,709 comparisons, 13 different choices and zero median and p99 regret. Maximum regret was 1.028 EP. [Costs](cx/decisions/cx6i/cost.csv) were measured concurrently with the expanded run.

## Proposals for lead review

* Replay a fixed pass twice with identical feet up to the warning. Compare following the announced point to following the latest delivered flight, with the existing movement limits. The frequent Meet choice alone does not establish physical arrival.
* Split remaining misses by slew and shoulder workspace before considering any change to the catch law. Of 935 reachable median-body passes, 638 entered a window and 633 were secured.
* Inspect repeated constrained pushes separately from short strikes. Integrated contact impulse and instantaneous head speed change can rank the same incident very differently. No severity cutoff is recommended here.
