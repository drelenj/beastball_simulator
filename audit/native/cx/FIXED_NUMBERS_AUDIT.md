# Fixed numbers audit (lead) — physics, perception, timing, motor

Lead: Claude. Requested by DreLen, 16 Dec 2026. Audited tree: `codex/rb-3-52` @ `0eeb037a0`, config FINAL5_K10.
Scope: every fixed number that shapes physics, ball flight, catching, contact, movement, perception, timing and the Keeper and Archer motors. Decision value weights are inventoried but belong to the designer's autonomy audit and the expected-points rebuild (FN-11).
Files beside this one:
- `fixed_numbers_inventory.csv` — 399 rows: all 119 kernel assumptions (effective values in a FINAL5 match), 224 module-level numeric constants in `native/` and `b1/`, and the FINAL5 config scalars; whether running code reads each (one full FINAL5_K10 game, seed 1, trace `52ff11dc…`); a class where the lead assigned one.
- `patched_core_FINAL5/*.py.txt` — the kernel source exactly as compiled in a FINAL5 match (captured from `native/substrate.py` during a real build). Saved as `.txt` so it cannot shadow standard modules (`types.py`).

## FN-00 Method correction (important for Codex)
The kernel in `core_src/` never runs as written. `native/substrate.py` text-patches it per config and compiles it under the original file names, then `native/rules.py` and `native/port.py` replace methods at runtime. 117 lines of `match.py` differ in FINAL5. Reading the files on disk gives wrong answers: in this pass it showed the kernel's ball drag (0.015), ball restitution (0.775) and catch arrest force (1100 N x 0.6 m) as live, and Keepers catching with Goalkeeping; all four are replaced in matches. The ratings audit (RT-03, RT-09) has been corrected accordingly. **C0 must audit the patched source** (`patched_core_FINAL5/`), plus runtime method replacements, never `core_src/` alone.

## Findings

### FN-01 Thinking and sensing run on a human clock; bodies run on a Beastball clock (owner question)
- Decisions every 300 ms x (1 + .4 x (.7 − Reaction)) (264–336 ms over the whole rating scale); senses sampled every 100 ms; fixed perceptual latency 200 ms for everyone (`config.decision_ms`, `sense_ms`, `latency_ms`). Match step up to 100 ms; movement and contact integrate in 10 ms substeps (`c3_substep_ms`), ball flight in 5 ms substeps (`ball_material.SUB_S`).
- At 40 m/s a player travels 12 m between decisions and 8 m during the perceptual delay. A human sprinter at 10 m/s travels 3 m and 2 m. Speeds were scaled 4.5x; reaction and decision times were not.
- Consequence: relative to their own bodies, Beastball athletes think and react about 4.5x slower than humans. That shapes interceptions, cuts, Keeper saves and the cat-and-mouse balance as much as the BM-06 acceleration scale.
- **Owner ruling (16 Dec 2026):** yes. Reaction, perceptual latency and decision cadence scale with speed, as acceleration, braking and turning do (BM-06). This needs quicker and more frequent thinking intervals, which the compiled engine's speed makes affordable. Reaction still spreads players by rating around the scaled base.
- CX (engineering, regardless of the answer): a physics step suited to 44 m/s bodies and 134 m/s balls; the 100 ms outer step is coarse at these speeds.

### FN-02 Contact forces mix Pocket human-scale numbers with Beastball-scale canon (CONFIRMED)
Active in `c3_holds_kick`, `c3_contact_kick`, `player_contacts` (patched kernel) and `rulebook/handoff_block.py`:
- Grip and escape: `grip_force_N` 2500 x (.5 + Strength) and `escape_force_N` 2500 x (.5 + Strength): absolute forces, not per kilogram. Canon: strength is force per kg of body mass (Oct 2026); the holder's grip force follows the physical standard, not Pocket's 2.5 kN (Oct 28).
- Bracing: `traction_coefficient` 0.8. Canon: bracing traction 5.2, the cleat standard (Oct 28).
- Toppling: `shock_speed_mps` 6 x (.5 + Balance); `brace_speed_mps` 2; `BALANCE_SHOVE_ACCEL` 8.5 m/s²; `SHED_BURST_MPS` 3. Human-scale thresholds against Beastball closing speeds of tens of m/s.
- Tackle ratio uses Strength x sqrt(mass / 220) (`player_contacts`).
- Meanwhile the block push uses the canon 35 N/kg (`PUSH_FORCE_N_PER_KG`).
So contact outcomes come from a hybrid of two scales. With the BM-06 ruling (scale with speed) and the RT-03 ruling (breaking free is Strength, Balance and physics), CX rebuilds contact from the owner's physical standard (`beastball_physical_standard_v*.py`, BM-11), per kilogram, on one scale.

### FN-03 Catching: one consistent model, rating-only, steep (calibration question)
- Physics and belief share `ladder.catch_capacity` (the kernel capacity is patched to it): capacity = (400 + span x f^3.6) x (1 − miss²), f = (Catching − .4)/.6, span = 2.5 x ½ x 0.4 kg x 134.1² − 400; security = 1 / (1 + (energy / capacity)^8).
- Relative ball speed at which a catch is 50% secure: Catching 0.40 → 45 m/s, 0.70 → 74 m/s, 1.00 → 212 m/s. An average catcher holds passes reliably to about 65 m/s and rarely beyond about 85; maximum arm is 134 m/s.
- The catcher's body (hand size, strength, mass) plays no part; only Catching and miss distance do.
- This is one link in the owner's physics chain (player speed, ball speed, catchability, arrows).
- **Owner ruling (16 Dec 2026):** human physics scales to Beastball. Catching keeps the human relationships between throw speed, body speed and what hands can hold, scaled to Beastball bodies and balls: if humans can hold passes near the speed of a hard human throw, Beastball players can hold passes near the speed of a hard Beastball throw, with Catching spreading players around that. CX: catch capacity derived from scaled physics (hands, body, ball) rather than the current rating-only curve.

### FN-04 Two ball specifications in the code (cleanup; one canon check)
Active: `rb321` ball material (quadratic drag k 0.0005 /m, bounce height factor 0.44, restitution 0.6, roll deceleration 3 m/s², 5 ms substeps). Dead in matches: kernel `ball_drag` 0.015, `ball_restitution` 0.775, kernel roll factors. Ball mass 0.4 kg is live (catch energy, handoff, rules). **Owner ruling (16 Dec 2026):** the ball's weight and size are whatever fits the best throwing mechanics. CX: one ball spec, chosen by a throw lab (grip and release, achievable speed for the canon Throw Power scale, flight and drag, catchability, handling) and brought to the owner with the evidence.

### FN-05 Self-declared placeholders still on the active path
`catch_model = 'CATCH_V2-energy-placeholder'`, `hand_fight = 'intent-gated-placeholder'`, `throw_model = 'THROW_SPLIT-primitive'`, perception "PLACEHOLDER sensor" (BM-01), and `m2 = 'null'` (communication plumbing in null mode by owner decision, Nov 13). Provisional rating-to-physics coefficients: acceleration 12.5, braking 16.875, turning 16.25 m/s² per rating point (BM-06), jump 1.3 m (BM-14). Speed 44.704 m/s is canon.

### FN-06 Role-only motor numbers (BM-08 detail)
Keeper: reaction base 0.2 s (Reflex-scaled), unset 0.1 s, set speed 1.5 m/s, push-off 0.4, extension 0.3, dive hand 0.3, lean 0.35, launch minimum 0.1 s, dive time 0.25 s, parry restitution 0.35 and body 0.3, parry swing 5 m/s; `KEEPER_CENTRE_FRAC` 0.62, `KEEPER_HAND_FRAC` 0.9, `KEEPER_LANE_M` 2.5; `reaction_clock.SET_TIME_S` 0.4. Partly universalised already: FINAL5 switches `universal_set_speed` and `universal_unset`. CX: dive, set and unset as universal athlete motor properties.

### FN-07 Dead numbers in FINAL5 (do not port)
Kernel: `catch_noise`, `pass_aim_error_deg` 3, `arrow_error_scale`, `grip_delay_ms` 300, `bow_draw_ms` 600, `restraint_speed_loss`, `restraint_error_deg`, `keeper_depth_*`, `keeper_attempt_margin_m`, `keeper_aim_frac`, `keeper_confront*`, `keeper_gather_m`, all `ctrl_*`, `ball_drag`, `ball_restitution`, `catch_arrest_force_N`, `catch_hand_travel_m`. Module constants: 49 of 224 not read by running code (CSV).

### FN-08 Empirical tables embedded in kernel source (dead)
`C4C2_EST` (conversion probabilities by distance, angle, height, speed) and `C4C2_POS` (possession value by distance) are hard-coded fits from old C4c1 smoke matches. Only the C4c2 controller reads them, and it is off. Do not port; if such tables are needed, they are learned artifacts with provenance (as DRILL and the RB-3.51 EPV table are).

### FN-09 Body-proportional constants to check at Beastball speed
Gait: stride (0.25 + 0.035 x speed) x height, capped at 1.1 x height; duty and width fractions. At 40 m/s a 2.55 m athlete takes about 2.8 m strides, about 14 steps per second (human top cadence is about 5). Hold heights 0.7 and 0.45 of height, base half-width 0.2 of height. These scale with body size, which is right; whether cadence is plausible for the canon bodies is a check for the physical standard.

### FN-10 Canon conformance of rule numbers (no defect found)
Field 100 m; goal radius 3 m, depth 3 m; Keeper Zone 20 m; Keeper Zone residence 5 s; platform 5 m high, 5 m setback; marking distance 5 m; snap hold 5 m; play clock 30 s; 3 tackles per possession; 4 periods of 600 s, overtime 300 s; carry 7, full award 3, own goal 2, banded throws; arrow speed 250 m/s; review tolerance 0.05 m; rotation thresholds 0.6 and 0.75. Archer budget: FINAL5's `blitz_freeze_budget` switch applies the canon 5 arrows per possession and 5 freeze points per period (3 in overtime) with carrier freezes costing 2; the config fields `arrows=15`, `freezes=5` and the `period` budget (10 and 4) are overridden. CX: one source for each rule number.

### FN-11 Decision value weights (inventory only)
About 100 hand-set value weights in `prism_core.py`, `cognition*.py`, `contact_layer.py`, `play_options.py`, `blitz_archery.py` (e.g. `STRETCH_VALUE` 13, `SHOT_VALUE_OFFSET` −1.4, `EVADE_PRESSURE_VALUE` 2.5, lane and quick-game bonuses). These are the hand-weighted currency RB-3.51 showed cannot price risk. They are listed in the CSV and are REBUILD under expected points; not tuned individually.

## Requests to Codex for CX-1 C0
1. Audit only the patched source plus runtime replacements; confirm FN-07's dead list with function-level tracing.
2. For FN-02, list every contact force, threshold and rate with its unit, whether it is per kg, and its counterpart (if any) in the owner's physical standard files.
3. For FN-01, report distances covered per decision interval and per latency by speed band in a real match.
