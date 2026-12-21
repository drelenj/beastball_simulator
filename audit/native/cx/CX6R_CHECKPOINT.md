# OWNER BRIEFING

1. **IMPLEMENTED** on `codex/cx-6r` from `codex/cx-6n` at `60067ef7`. The bench separates airborne passes from rebounds and tests carrying-arm impacts, low and diving wraps, delayed defence, willing handoffs and obstacle clearance.
2. **TESTED** with scripted movement and perfect information. The paired tackle tests record who held the ball at grounding. The price logs preserve all the alternatives evaluated in the two comparisons.
3. The live ladders are reports. A scripted re-aim does not establish that the passer will choose that throw in live play. No Archer change.
4. See the failed cells in the certification register. Rung N remains open.
5. Review the failure traces before moving any action up the ladder. Claude reviews the evidence and DreLen decides acceptance.

## Evidence

The reference is [the CX-6N review](https://github.com/drelenj/beastball_simulator/blob/926c71a81/audit/native/cx/CX6N_LEAD_REVIEW.md), the amended [ladder](https://github.com/drelenj/beastball_simulator/blob/926c71a81/audit/native/cx/BUILD_LADDER.md) and [part 3b v1.4](https://github.com/drelenj/beastball_simulator/blob/926c71a81/audit/native/cx/IDEAL_SPEC_part3b.md). [Certification](nulla-r/CERTIFICATION.md) and [changes by cell](nulla-r/changes.csv) include the original action names. NOT POSSIBLE marks missing comparisons, such as an unspecified anchor. Every comparison is for the stated fixture only. CI checks reproducibility separately from the sport targets.

### Air and floor

The [new bank](nulla-r/air.csv) has 72 cells. The two p50 athletes use the middle field-player anatomy and 0.7 ratings. The script sets the separation at release, with 0, 1 and 2 denoting stationary, led and timed rails. The latter two travel at half and quarter of rated pace respectively. Facing 0, 1 and 2 denote facing the passer, crossing and facing away. A stationary athlete holds the named heading. These are straight prescribed routes with a warning of one cadence plus one sensory frame.

The pocket is half an arm ahead of the shoulder centre along the incoming relative path. The nominal direct clock is distance divided by 30 m/s. The loft clock is the square root of twice the distance divided by gravity, limited for a closing runner to the time to close half the initial gap. This avoids an over-vertical throw at 5 m. Both are lab scripts. The solver corrects the launch vector against the 1 ms flight integrator and checks each nominal arrival before the floor. Each trial then applies normal aim, speed and palm error. There are at least 600 trials per cell, extended until at least 500 are catchable. The two-arm radial and slew oracle is independent of the wrist solver. A throw is eligible only if the oracle can intercept it before the first floor. Solids, palm direction, set, velocity and grip are still tested. Reachability is decided before those outcomes.

| Arc | Catchable | Secured | Rate |
|---|---:|---:|---:|
| Direct | 20,324 | 19,176 | 94.35% |
| Loft | 19,088 | 17,446 | 91.40% |
| Total | 39,412 | 36,622 | 92.92% |

48,490 deliveries include 65 whose execution error brought the floor before the prescribed clock. 36,941 of the catchable trials entered a capture window. The losses split into 1,797 forearm, 510 solid hand, 85 other body, 79 with no touch and 319 drops after window entry. The pooled gate passes. **23/72 individual cells are below 90%**. At 20 m the direct and loft counts are 4,080/4,546 and 3,955/4,500. [Trial rows](nulla-r/raw/air_trials.csv.gz) use the one-based cell id of the summary. The joint and palm constraints can still stop a throw counted reachable by the radial oracle.

[Legacy bank](nulla-r/legacy.csv), scored separately with no anchor. The old 1,800 launches include 1,650 planned floor contacts. Of 1,354 reachable trials, 866/1,050 secured after the floor and 230/304 before. As in the lead split, the after-floor denominator includes 15 with no first touch. The [toe trace](nulla-r/toe.csv) covers the 61 moving 10 m losses. All were descending into the runner from behind before the floor. The runner was moving away at 7.28–7.65 m/s. The ball centre at impact was 0.050–0.490 m behind the runner, median height 0.193 m. First contact was foot 36, shin 10 or thigh 15. On 40 it preceded the first reachable hand sample. The planned rebound pocket lay 0.395 m behind the moving centre at the original rendezvous. A body-free rebound trajectory did not guarantee a clear first leg.

The [paired re-aim](nulla-r/reaim.csv) retains each release point, rail, warning and palm draws. It substitutes nominal overhand flights through the airborne working depth. All 122 entered the window, 59/61 direct and 61/61 loft secured. This isolates a feasible aiming repair in the scripted bank. The noisy bank above measures actual dispersion. Neither test removes live bounce passes.

### Why bounce wins

[Per choice](nulla-r/prices.csv) compares the selected throw with the largest raw EP of each in-air family to the same athlete. The action loop validates zero floor impacts for direct and high, one for bounce. The [P1 records](nulla-r/P1_prices.csv.gz) cover the 1,800 p50 bank calls. The [PL1 records](nulla-r/PL1_prices.csv.gz) cover all 621 pass choices, including redecisions before release, with 607 high alternatives. PL1 had 107 releases. Catch includes immediate control under pressure. Rank includes decision error. The loose column accumulates both Drop contributions at their respective endpoints inside Score::add without changing any total.

| Fixture, selected floor | Option | n | Mean flight s | P(catch) | Loose EP | Total EP |
|---|---|---:|---:|---:|---:|---:|
| P1 | selected | 1650 | 1.320 | .549 | −.255 | −.282 |
| P1 | direct | 1650 | .666 | .365 | −.359 | −.389 |
| P1 | loft | 1650 | 1.382 | .248 | −.425 | −.445 |
| PL1 | selected | 541 | 1.293 | .359 | −.362 | −.305 |
| PL1 | direct | 541 | 1.000 | .197 | −.454 | −.446 |
| PL1 | loft | 535 | 1.736 | .128 | −.493 | −.479 |

The dominant P1 advantage is **avoiding the modeled loose-ball loss**. Search::deliver multiplies spatial fit by grip. Its correction reach credits time after the receiver can react. On these unopposed plays a drop has negative value. Every selected bounce had higher catch probability and a smaller expected drop loss than its best in-air comparator. Subtracting just the Drop contribution from both ranks flips 1,050/1,650 P1 and 106/541 PL1 comparisons. This is arithmetic on logged scores, not an alternate policy run. A positive floor reward or a forced bounce rule was not found. The model does not replay the receiver's own lower limbs through the first leg. No tactical bonus, penalty or exclusion was added.

### Contact, transfers and blocks

For a carrying forearm or hand, or the ball, the struck assembly is 0.022 times carrier mass plus ball mass. The normal change of velocity is 1.2 times closing speed times striking capsule mass divided by the sum of the two masses. Only its positive projection away from the closest trunk point contributes, multiplied by assembly mass and divided by 0.02 s. The body impulse remains in the collision solver. A deliberate punch or rip still uses its strip law. [Load controls](nulla-r/raw/jar.csv.gz) include inward, upper-arm and opposite-arm exclusions. The old C6 upper-arm assertion now requires possession to survive.

[Mirrored p50 results](nulla-r/mirror.csv) use the same three rails, four gaps and six repetitions, for both carrying arms. CX-6N had 52/72 credited. Now each arm has 24/24 straight, 24/24 curved and 24/24 cut, with zero forced loose balls in 144 groundings. These are paired paths, not 144 independent plays. [All body and rating sweeps](nulla-r/raw/approach.csv.gz) include the one-frame control.

The low motor shortens the vertical projection of each leg, reconstructs the knee from its two link lengths, translates the upper body and recomputes the centre of mass. One step reaches 0.45 H, locomotion uses 0.8 of forward capacity and rising reverses the projection. The ankle dive uses the actual horizontal leap share, arm extension and landing clock. The bench tests the gripped segment and leg pin. [Dive trials](nulla-r/dive_wrap.csv) and [wrap sites](nulla-r/raw/engagement.csv.gz) are separate.

For a willing run, exchange compatibility now tests actual reach with no approach sign. The previous requirement for a run remains. A nonparticipant, a stationary partner, a closing partner and a departing partner are explicit probes. [Exchange results](nulla-r/raw/exchanges.csv.gz) separate physical reach from compatibility.

The D10 measurement uses the first 42 unmodified plays, [3,110 rip/swim commands](nulla-r/shed_attempts.csv.gz). Of 2,799 consecutive same-athlete intervals, 1,888 kept the same opponent. Their p10/median/p90 are 108/131/189 ms. This is the command interval, including motor jitter only when a command is executed. The block fixture repeats at the observed median and draws new hand execution error each attempt. The [paired bisection](nulla-r/solve.csv) consumes the same complete command rail even after disengagement. With push fixed at 50 N/kg the original shed 50 held 154/1,024. **44.63 N/kg** held 512/1,024. CX-6N had 21/128 at the old 189 ms rhythm. Only the approved shed knob changed. The independent CX-5 block grid keeps its original scripts.

### Throw precision and avoidance

[Speed measurements](nulla-r/ceiling.csv) compare the motor command before clipping and the delivered velocity at 0.5, 0.9 and 1.0 effort. The delivered reference integrates a normal to the motor ceiling and puts the remaining probability at the ceiling. The lower stop is more than 17 standard deviations away. At full effort the shift is −σ/√(2π). Measured bias at Touch 0.7 is −0.63746 m/s against −0.63672 predicted. The [T2 rerun](nulla-r/T2.csv) at full power, Touch 1 and 25 m inside 0.7 m gave 20.43%, 43.91%, 97.52% at Throw Accuracy 0.4, 0.7, 1.0, all in the specified intervals. The 20 m figures are retained as reports.

[All 31 old avoidance misses](nulla-r/avoidance.csv) have constructive witnesses. The independent oracle integrates constant-heading cuts from 1° through 90° at 1 ms, checks actual segment pairs and requires passage in the fixture time. A straight approach to a stationary obstacle could project onto pure braking on the cutoff circle. The new projection supplies the tangent on the passing side when the requested velocity crosses that obstacle. All other half-planes and the shared traction polygon participate. 84/84 now clear, formerly 53/84. The certificate concerns the stationary fixture.

### Delayed intercept

The defender starts 10 m away. Both enter at half pace. The defender re-solves the interception every sensory frame on the delayed track, extrapolated with the last known velocity. The delay is 63 + 107 ms. The defender lowers for the hurdle. The runner keeps steering after initiating the move. Six cue leads, both sides and the three builds give 36 trials per technique level. Getting past means clearing the defender by one body height, still up and never held. Stiff arm tests 320 ms without a hold. Truck tests remaining up with positive forward speed. [All exposures](nulla-r/raw/delayed.csv.gz) include the first contact, hold, grounding and loss times. [Counts](nulla-r/moves.csv) are paired fixtures, so there is no independent-binomial confidence claim.

| Move | .4 | .5 | .6 | .7 | .8 | .9 | 1 | Rising rate |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Juke | 24 | 24 | 24 | 24 | 24 | 20 | 18 | FAIL |
| Spin | 16 | 18 | 18 | 20 | 22 | 22 | 24 | PASS |
| Hurdle | 10 | 10 | 10 | 10 | 12 | 10 | 12 | FAIL |
| Stiff arm | 0 | 0 | 0 | 0 | 0 | 0 | 0 | FAIL |
| Truck | 0 | 0 | 0 | 0 | 0 | 0 | 0 | FAIL |

* The motor entry checks reproduce the prescribed retained speed, takeoff delay, force and effective mass. The failures occur after entry. Juke preserves more speed as the rating rises, with the same lateral limit. From .4 to 1.0, first contacts rose from 12 to 18 and holds from 10 to 16. The exit is a fixed 45° command to either side.
* Hurdle changes launch timing at fixed jump height. Between .8 and .9, two more runs met a hold. The rate decreases on this part of the sweep.
* All 252 stiff arms met a hold at 71–301 ms, median 152. Truck grounded in 252/252 at 321–655 ms, median 492.5. In 168 trials the first contact was later than the first 160 ms. 238 acquired a hold. No move lost the ball on these rails.
* Two additional ordering failures remain in [approach time](nulla-r/ordering.csv). Changing the size of the tackling placement error moves mean first contact by 0.25–0.5 ms across four gaps in the curve and cut sweeps. The all-success condition for shedding against resistance also fails. Rip clears 297/672 and swim 302/672. The grip and resistance comparison precedes clearance. These outcomes include unequal matchups.
* The two legacy hand-window failures and three air hand-window failures compare **every** reachable trial against entry, separate from the aggregate secure-rate gate. The air bank tests only .7, so it cannot establish an optimum or a skill slope for that bank.

### Ladders after repair

One unchanged run per ladder. These scores have no rung N target.

| Test | CX-6M | CX-6R |
|---|---:|---:|
| [PL1](nulla-r/PL1.csv) targets secured / throws | 54/107 | 54/107 |
| PL1 reachable / throws | 69/107 | 69/107 |
| [TL1](nulla-r/TL1.csv) made / committed | 176/475 | 217/481 |
| TL1 even .7 | 23/56 | 28/56 |

Of [108 passing starts](nulla-r/PL1_plays.csv), one ended without release. 53 throws became loose. Of [756 tackle starts](nulla-r/TL1_plays.csv), 275 ended without commitment. The 28 even misses were 17 approach, four evasion, four wrap and three grip loss. These ladders include the live choice and the opponent's response. The new air rail and the scripted tackle do not substitute for those choices.

### Verification

| Check | Result |
|---|---|
| Catchable airborne, ≥90% | PASS pooled, 92.92%. 49 of 72 cells reach 90% individually |
| Scripted tackle, ≥90% | PASS 144/144 |
| Even block beyond 1.58 s, 45–55% | PASS 512/1,024 |
| Low hip, thigh, ankle, dive | PASS 84/84 each standing low, 63/63 dive pins |
| Delayed evasion | Spin passes. Four moves miss as above |
| Opportunity exchange | PASS 2,048/2,048 compatible with a willing partner |
| Avoidance | PASS 31/31 prior failures cleared, 84/84 total |
| Motor precision and T2 | PASS |
| Rung N table | 100 rows, 348 PASS, 15 FAIL, 137 NOT POSSIBLE |
| [Viewer clips](nulla-r/replays) | 177 across 14 groups, at least 12 per group, scripted intent |
| D2 | PL1 and TL1 mirrored evaluations checked. The full decision job also tests D2 |
| Platforms and sanitizers | [Commit-specific checks on GitHub](https://github.com/drelenj/beastball_simulator/actions?query=branch%3Acodex%2Fcx-6r) run both proof builds and ASan/UBSan with leak detection |

### Regression register

31 of the prior 42 failures became passes. Ten failures persisted and the old mixed catch anchor became report-only. Two hurdle cells changed from pass to fail on the delayed opponent. Avoidance gained a constructive optimum comparison. The four new action rows add ten passes, three failures and seven unavailable comparisons.

D2 checked **157,075** mirrored evaluations, including the loose contribution. PL1 and TL1 checked a further 2,923 and 152,132. The [42-play decision regression](nulla-r/D10.csv) contains 32 shots, eight goals, four tackles, no passes and no exchanges. The exact-versus-fast comparison agreed on 57,756 of 57,761 live choices with maximum recorded gap 3.06 × 10⁻¹⁶ EP or less. This comparison is separate from hidden-state invariance. No population save or passing claim follows from this sample.

| Reference | Change from CX-6N and source |
|---|---|
| Contact | Only the block signature changed. Repeated hand actions now use the solved shed coefficient. This also changes the derived hold-time summary. The shared moving hashes, witness files and tackle grid reproduced byte for byte. |
| Decision counts and prices | 160,360 → 157,075 menus and 8,847,817 → 8,697,571 alternatives. The carrying-arm impulse, low wrap posture, stationary-obstacle tangent and shed force change which contacts, groundings and subsequent views occur. The price logger adds no term to the total. |
| plays, persistence, predictions, pairs, roles, arrows | The new paths and stopping times change the number and timing of subsequent choices and target opportunities. A1 arrow evidence and the bow law are unchanged. |
| heads, incidents, impulses, head_impulses, both impulse distributions, strike_context | Contact geometry, participants and impulse histories follow the new paths. No severity threshold or verdict change. |
| shots, launches, responses, tracking, oracle, controls, errors | The shot sample and Keeper responses follow those changed plays. The independent K1 rows are unchanged. |
| grounds, dives, landings, lunges | The motor and contact histories changed. The scripted movement and isolated flight evidence is retained. |

Those are the 24 changed files in the 64-file decision signature. The remaining 40 include P1, conditional trials and the drive fixture. Group attribution is by dependency, without a separate causal ablation of each motor change. No edits to the Python simulator, its references, ratings or bow law. The standards check found 308 sourced values. Physical additions implement the specified jar and low-posture constants. The observed 131 ms interval is a lab input.

### Reproduction

Run from the repository root. The lab compares the regenerated trials, table, cell changes and clips with the committed data. The solve is independent of the pinned result. The reducer reads the compressed logs.

```sh
cmake -S engine -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
python engine/tests/nulla/certify.py build/nulla
python engine/tests/nulla/review.py
build/cx_nulla engine/rules/section13.txt engine/rules/epv-v1.txt build/fit audit/native/cx/decisions/cx6j/grid.csv audit/native/cx/nulla/launch_bank.csv solve 131
python engine/tests/decision/report.py build/decisions --gate
python -m engine.tests.standards
python -m pytest b1 native -q
```

For the ladders, set `CX_FAST_ONLY=1` and `CX_GRID=audit/native/cx/decisions/cx6j/grid.csv` and run `build/cx_decide engine/rules/section13.txt engine/rules/epv-v1.txt build/PL1 ladder PL1` once per rung, substituting TL1 in both positions. The P1 pricing log comes from the same executable with output directory and `p1`. The full D10 command log includes `shed_attempts.csv`. The archived interval measurement precedes the fit. The crossing and dive fixtures prescribe the intent. The low motor serves existing low wrap choices. There is no new autonomous dive selector or valuation model in this rung.

## Proposals for lead review

1. Replay the 23 low catch cells against a joint wrist and forearm sweep. Keep the radial denominator visible. Test the first bounce leg against the runner's feet before pricing the catch from a body-free trajectory.
2. Separate cue lead from technique by comparing a common cue and each move's best legal cue on the same approach. Inspect when the stiff arm can reach the opponent before the wrap closes and how long truck posture survives.
3. For rip and swim, test whether a particular attempt could have reached the clearance edge under the same force history. Retain the even hold curve and the prescribed yardstick.
