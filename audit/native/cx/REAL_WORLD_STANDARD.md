# Beastball real-world standard, version 1.2

Lead: Claude · 21 Dec 2026 · status: v1.0 IMPLEMENTED and TESTED in CX-H; v1.1 changes (sections 4 limbs, 6 hand windows) DESIGN COMPLETE, prototyped by the lead.
Owner rulings, 21 Dec 2026: the sport has left its former IP; human bodies, physiology and real physics; field 100 m x 70 m; **the Archer is removed**; every old team, player and people name goes; men's league first, women's next.

This replaces the scale standard in `IDEAL_SPEC_v1.md` section 1 (lambda factors, 33.72 m/s², 50 mph, 3 m leap, 6-12 ft). Wherever an older spec gives a scaled number, divide it back to human units with the factors in section 2. Section 3 onward overrides the result. Rules come from `BEASTBALL_RULEBOOK.md` v2.0.

Source tags: **[S]** published source, **[P]** follows from physics, **[L]** lead default without a source, to be tested.

## 1. World
Gravity 9.81 m/s² [P]. Air density 1.204 kg/m³ (20 °C, sea level) [P]. All lambda factors are 1.

## 2. Converting a scaled number to human units
| Kind | Divide by |
|---|---|
| speed | 2.170 |
| length, distance, radius, noise in metres | 1.370 |
| time, period, delay | 0.631 |
| acceleration, force per kg | 3.438 |
| spin rate (rad/s), turn rate (deg/s) | 1/0.631 (multiply by 0.631) |
| coefficient per metre (air drag) | 1/1.370 (multiply by 1.370) |
| mass | 1.370³ = 2.571 |
| angles, shares, probabilities, friction, restitution, ratings | unchanged |

Values already marked "human" in `physical-v1.txt` (reaction, cadence, percept, radar, motion noise, drift, palm and strike error, hand jitter) stay as written.

## 3. Rating maps: straight lines, no longer proportional
The old maps were anchor x rating, so a 0.65 athlete had 65% of the best man's speed. Real professionals are much closer together. Physical ratings in the roster run from 0.65 to 1.00 with mean 0.80, so each line passes through the professional average at 0.80 and the elite value at 1.00.

| Quantity | value = a + b x rating | 0.65 | 0.80 | 1.00 | Basis |
|---|---|---|---|---|---|
| Top speed, m/s | 4.3 + 6.0 r | 8.2 | 9.1 | 10.3 | professional rugby mean maximum 9.1 m/s in 2019 [S1]; elite anchor from part 1 |
| Starting acceleration, m/s² | 5.4 + 7.5 r | 10.3 | 11.4 | 12.9 | keeps a time constant near 0.80 s; check below [L] |
| Braking, m/s² | 2.5 + 6.5 r | 6.7 | 7.7 | 9.0 | part 1 elite anchor, average [L] |
| Lateral, m/s² | 3.3 + 6.5 r | 7.5 | 8.5 | 9.8 | same |
| Standing leap, m | max(0.30, -0.515 + 1.685 r) | 0.58 | 0.83 | 1.17 | drafted NFL prospects 32.81 in mean [S2]; combine record 46 in [S3] |
| Hardest standing overhand throw, m/s | -2.5 + 32.5 r | 18.6 | 23.5 | 30.0 | elite handball standing throw 23.5 ± 2.2 m/s [S4]; 1.00 is three SD above |
| Planted (run-up) throw | standing x up to 1.075 (`plant_divisor` 8) | | | | standing throw is 93% of the run-up throw [S4] |

Check: a(v) = a0(1 - v/top) gives 36.576 m (40 yards) in 4.35 s at 1.00 and 4.82 s at 0.80, without reaction time. Drafted prospects average 4.70 ± 0.30 s [S2].

**Lab sweeps:** physical ratings are now swept at 0.65, 0.80 and 1.00 (league minimum, mean, maximum), not 0.4, 0.7 and 1.0. Skill ratings keep 0.4, 0.7 and 1.0.

## 4. Bodies: men's league
`audit/rosters/human-men-0.1.xlsx`, sheet `Players`, built by `audit/rosters/tools/build_human_men.py`: 647 players in 26 numbered teams of 23 to 27, neutral names. Rating vectors are carried over unchanged; bodies are new.
- Field players: height 1.87 ± 0.062 m, mean mass about 100 kg. Pro rugby men average 1.857 m and 101.3 kg [S5]; elite handball men 1.926 m and 95.3 kg [S6].
- Keepers: 1.95 ± 0.045 m, mean about 100 kg [L].
- Arm span 1.03 x height [L]; standing reach from the engine's own shoulder model.
- Mass follows ratings: strong players are heavier for their height, fast ones lighter (mass-speed correlation -0.40, mass-strength +0.66).
- **Limb thickness (v1.1).** Every segment used one radius, 0.045 x height = 84 mm for a 1.87 m man. That is a 17 cm thick forearm and a 17 cm thick chest. Each segment is now as thick as its own mass requires: radius = sqrt(segment mass / (1050 kg/m³ x pi x segment length)) [P form, L density]. For 1.87 m and 100 kg: head and neck 99 mm, trunk 156, arm 49, hand 31, leg 67, foot 40. Heavier men are thicker.
- Women's league: second, from women's data, with its own rating lines and the size 2 ball. Not in this block.

## 5. Ball: the Beastball match ball
Owner ruling, 23 Dec 2026. Design: 20 cm, 450 g, hollow. Until a prototype is measured it keeps the handball's drag curve, bounce and roll, with no credit for its textured cover.

| Property | Value | Basis |
|---|---|---|
| Diameter, mass | 0.200 m (0.197-0.203), 0.45 kg (0.425-0.475) | Owner, 23 Dec 2026. Was 0.188 m, IHF size 3 [S7] |
| Drag coefficient | 0.45 up to 12 m/s, falling linearly to 0.25 at 18 m/s, then constant | shape of the drag crisis seen on sports balls; the numbers are [L]: no measured handball curve was found. Run ± 25% as sensitivity |
| Drag acceleration | ½ x 1.204 x area x Cd / mass x v² = 0.0189 v² (slow), 0.0105 v² (fast) | [P] |
| Spin curve | same formula with Cl = min(spin x radius / speed, 0.25), perpendicular to spin and velocity | [L] size, [P] form. Replaces the no-Magnus ruling, which belonged to the fictional ball |
| Spin inertia ratio | 2/3 | thin shell [P] |
| Bounce | vertical 0.60; along the ground, grip with no rebound (keeps 1/(1 + 2/3) = 0.60 of horizontal speed when it grips); friction 0.6 | horizontal [P], others [L] |
| Rolling | 0.9 m/s² | old value converted [L] |

What it means (lead calculation, thrown from 2.0 m, caught at 1.5 m): longest standing throw 29.9 m at Throw Power 0.70, 42.2 m at 0.85, 54.5 m at 1.00. The handball gave 31.0, 44.1 and 57.2 m. The aiming solver must include drag and spin curve.

## 6. Times, senses and hands
Human values: sense 100 ms, decision cadence 300 ms, response 170 ms, reflex 200 ms, torso 360 deg/s, gaze 600 deg/s, step 0.25 s, hand set 0.30 s, hand speed 5.07 m/s, engagement 2.5 s, credit 0.5 s, contact rewind 0.20 s, avoidance horizon 0.475 s, spoken call 300 ms, hearing 18 m, plant 0.10 s with approach limit 6.18 m/s. **Get-up: 1.0 s** instead of the converted 0.60 s, since 0.60 s from the ground to running is not realistic [L].
Catch law unchanged in human units: 50% speed 10 + 20 x Catching m/s, width 0.1. **Capture windows (v1.1, lead error corrected):** ball radius + 0.068 m for two hands and swats, ball radius + 0.010 m for one hand; 0.162, 0.162 and 0.104 m with the size 3 ball. Version 1.0 converted the old windows by length but swapped in a ball 20% larger than the converted one, so hands reached less far past the ball, and the one-hand window was smaller than the ball itself.

## 7. Contact, per kg of body mass
Wrap 11.6 N/kg, leg drive 14.5, push 14.5, shed 12.98, ball security 5.82; overload time 0.095 s, punch contact 0.032 s; effective hand and forearm mass 1.2 kg. These are the certified ratios moved to Earth gravity. If the even block leaves 45-55% at 2.5 s, re-solve `k_shed`, nothing else.

## 8. What must be refitted, and what only waits
- **Refit now:** the league regressions (`avg_*`, `mean_*`, `coef_*`), flight tables, fall, escape and strip responses, `k_fix`, catch and tackle expectation tables.
- **Provisional until full matches exist:** expected-points table and action priors. Lateral band centres shrink by 0.7 (5.25, 15.75, 28 m).
- **Removed:** every Archer, arrow, bow, freeze, thaw, immunity-from-freeze and platform path, state, rating, budget and event. Keeper immunity stays.

## 9. A question for later: the goal
The goal is a half circle of radius 3 m: 14.1 m². A handball goal is 3 m x 2 m: 6 m². The old Keepers averaged 3.1 m tall; the new ones average 1.95 m. The Keeper lab must report save rates at radius 3.0, 2.5 and 2.0 m (14.1, 9.8 and 6.3 m²) so the owner can rule on the goal with evidence. The rule stays 3 m until he does.

## Sources
S1 Bevan et al., BMJ Open Sport & Exercise Medicine 2022, PMC8867314. S2 Tucker et al., The Sport Journal, 2022 combine data. S3 ESPN and NBC combine records (Sensabaugh, 2005). S4 Wagner et al., J Sports Sci Med 2011;10:73-80, PMC3737895. S5 review of 34 senior studies, PMC7900280. S6 PMID 35270532. S7 IHF Ball Regulations.
