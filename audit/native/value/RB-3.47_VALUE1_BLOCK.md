RB-3.47 — VALUE-1A: value-of-possession measurement; VALUE-1B: carrier decisions in expected points (switch value_carrier)

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

OWNER INTENT (9 Dec 2026)
Ball carriers take up available space, advance the ball and avoid defenders instead of automatically passing. Off-ball players find advantageous space. Passes have a purpose beyond escaping the immediate defender.

LEAD EVIDENCE (4 full FINAL3_K10 games, 2,353 passes and handoffs)
Handoffs 192 per team-game: median gain 0.2 m, 91% sideways or back, 94% to a spot worth no more than the carrier's, median nearest defender 1.8 m. Passes 102 per team-game: 60% thrown with at least 10 m of open run ahead, 41% to a spot worth no more. Cause: cognition_rb3.carry_value and pass_value are hand-tuned linear scores in different units, pass_value adds PRESSURED_BONUS under pressure, and handoffs are eligible on pressure alone.

BASE
codex/rb-3-47 from codex/rb-3-46c @ 78e57427ed80037f6058e281e3b16f08a5ac3833.

TASKS
1. VALUE-1A (ENGINEERING). Soak game records gain a compact `value_moments` list: at every control, pass or handoff release, tackle and shot release, record live_ms, team in possession, ball distance to the attacked goal, |y − 50|, tackle count, play-clock ms left, nearest-opponent distance to the ball, and the possession's eventual points for that team (own score at the next possession change minus own score now). Off by default in the soak runner behind a `--value-moments` flag; the game's trace and state hashes must not change when the flag is on (records are observational only).
2. A fitter, `audit/native/value/fit.py`: reads soak game files and writes `value_table.json`, V(distance band 10 m, lateral band 0–15/15–30/30–50 m, tackle count 0/1/2, play clock ≤10 s / >10 s, pressure ≤3 m / >3 m) = mean eventual points, with n and SE per cell, and back-off to coarser cells (drop pressure, then clock, then lateral) when n < 30. Deterministic; sha256 of the output reported.
3. VALUE-1B (BEHAVIORAL, lead default), switch `value_carrier`, default OFF. With the switch on, the carrier's carry, shoot, pass and handoff options in native/cognition_rb3.carrier_options and native/prism_core.carrier are valued in expected points of the possession, from beliefs, using the fitted table as league field-position knowledge (the same for every athlete; it never reads true state or opponents' ratings):
   - carry to the existing chosen aim: free_run_m gives the reachable spot and time τ; value = V(spot, tackle count, clock − τ, pressure at arrival) × P(reach it) + (1 − P(reach it)) × V(spot, tackle count + 1, clock − τ, pressured). P(reach it) from the existing free-run / time-to-contact geometry; state your formula.
   - shoot: the existing shot plan's expected points.
   - pass and handoff: P(complete) × V(receiver at the catch, defenders projected by the existing projected-beliefs rule over release + flight + 0.35 s gather) + P(loose) × V_loose − P(intercepted) × V(opponent possession at the interception spot). Use the existing arrival_clearance / lane margin for the probabilities; state your formula. PRESSURED_BONUS and the pressure-only handoff eligibility are not applied under the switch; the RB-3.20b no-immediate-hand-back rule stays.
   - the menu's rating-scaled error applies to these point values unchanged; option owners unchanged.
   Contact-layer, jet, lane and quick-play options keep their current values but are converted to the same scale where they already use continuation_points; list any option you could not convert.
4. Bring in the lead's dead-term fix from claude/sim-support-lane @ 84b086312788c38fd272496cbc7c57c454999102 (native/cognition.py: off-ball support positioning passes the carrier's believed position to choose_position so the existing pos_lane term counts; switch `support_lane`, default OFF; native/ladder.py switch name). Lead soak of support_lane alone (run 48394847931, 210/210): handoffs +19.9 per team-game (z +5.5), everything else within noise, because supporters now stand within reach and the pressure-only handoff rule fires. It is meant to run with value_carrier.
5. Configs, using the value table fitted from a FINAL3_K10 soak run with `--value-moments` (you run it; 210 games): FINAL3_K10_V1 = FINAL3_K10 + value_carrier; FINAL3_K10_V1SL = FINAL3_K10 + value_carrier + support_lane. Pin both Garvian–Ala seed-1 identities.

GATES
a) Full suite `pytest b1 native`; b) legacy rows unchanged, FINAL3_K10 70–105, trace 9c58d15d… unchanged; c) value_moments flag leaves the FINAL3_K10 seed-1 trace and state unchanged; d) fitter deterministic (same input, same sha); e) unit tests: a carrier with ≥ 15 m of open run and no defender within 8 m prefers carrying over a sideways pass to a teammate no better placed; a handoff to an equally pressured teammate beside him is valued below keeping the ball; both pass at rating 1.0 and are reported (not gated) at 0.7; f) determinism 1 vs 4 lanes on a 2-game soak with the switch on.

DELIVERY
Push codex/rb-3-47 with checkpoint; report the value table summary (cells, n, SE ranges, sha), the formulas used, the gate table and the FINAL3_K10_V1 and FINAL3_K10_V1SL references so the lead can soak and lab it. Do not interpret.
