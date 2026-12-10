RB-3.47a — VALUE-1B correction: every carrier option on one scale; holding the ball costs time; contact is not a certain tackle

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

LEAD FINDINGS ON RB-3.47 (codex/rb-3-47 @ 2b1d829)
Your implementation follows the block; the block's design left gaps. Lead replays reproduce both references (V1 56–36, V1SL 46–45).
- League soak FINAL3_K10_V1 (run 48469720157, 210/210), per team-game vs FINAL3_K10: points 90.9 → 52.6; possessions 117.7 → 84.0; passes −31%; handoffs −70%; carry attempts 56.7 → 103.0; tackles made +16; play-clock turnovers 3.7 → 7.4; fumbles +7; save rate 27.9% → 40.8%; parity slope 4.5 → 1.1. Not acceptable as a default.
- Carrier menus recorded over one period of Garvian–Ala seed 1 (every Menu.choose('carrier') call; lead script menus.py):
  - Mixed scales remain. `carry_lane_gap` (lane_reading) keeps its old value, median 1.87, against converted options at 0.3–1.0 points; it wins 731 of 1,424 decisions. Likewise unconverted: carry_diversion, evade, cut_inside, brace and the contact:* options.
  - `retain` is valued as carrier_values.carry(None) = V(current spot) with no time cost, median 1.01; it wins 491 of 1,424 (299 of 1,155 in FINAL3_K10, where it is worth 0).
  - A plain carry is worth median 0.46, because CarrierValues.carry treats any contact before the aim as a certain tackle (tackle count + 1, pressured), weighted by reachable / horizon.
  - Passes and handoffs are now chosen on value (34 of 39 above the best carry), so the pass side behaves as designed.
- The fitted table is sound in distance (tackle count 0: about 1.3–1.4 points 10–30 m from goal, 0.5–0.6 beyond 60 m). Excluding tackle moments moves pressured cells by at most 0.16 and unpressured cells by under 0.01, so no refit is needed for that reason.

BASE
codex/rb-3-47a from codex/rb-3-47 @ 2b1d829ed5ac70fe059571fe9712b373afd3cafb. Same value table (sha 88725071…). Switches and configs unchanged in name; only `value_carrier` behaviour changes. FINAL3_K10 must stay byte-identical.

TASKS (all under `value_carrier`)
1. One scale, no exemptions. Every option in the carrier menu (native/prism_core.carrier, including carry_lane_gap, carry_lane_called, carry_diversion, carry_mouth, carry_goal, evade, cut_inside, brace, contact:*, JET, QUICK and lane-play options, Archer-threat alternatives, retain, shoot, pass, handoff) is valued in expected points of the possession through CarrierValues. Every carry-type option is valued by CarrierValues.carry with its own aim; contact options by the same carry formula using the contact layer's own expected outcome (task 3). Scripted JET may keep its priority only as a play call before the menu, not as a value inside it. Add a provenance tag on Option (`scale='points'`) and a test that, with the switch on, every carrier option in a full-game sample of at least 2,000 decisions carries it.
2. Holding costs time. All options are valued at the same decision horizon H = the carrier's own re-decision interval (state it). `retain` = V(current spot, clock − H, pressure from opponents projected over H). A carry's value uses the spot reached within its run and the clock after that run; a pass or handoff uses its own elapsed time as now.
3. Contact is not a certain tackle. Replace probability = reachable / horizon and the certain-tackle branch with: P(contact before the aim) from the existing time-to-contact geometry; on contact, P(carrier keeps going) from the contact layer's own outcome model for that carrier against the first defender (run-through, dodge or brace as chosen there; use the same quantities contact_layer.py already computes from beliefs), else the measured league rate of tackles per carrier contact from the FINAL3_K10 training soak (public league knowledge; report the number). Value = (no contact) V(aim spot) + (contact, carrier continues) V(contact spot, pressured) + (contact, tackled) V(contact spot, tackle count + 1).
4. Loose ball is not worth zero. Fit from the training soak the probability that the passing team recovers a loose ball (incomplete pass or failed handoff), by distance band; value a loose outcome as P(recover) × V(spot) − (1 − P(recover)) × V_opponent(spot). Report the fitted probabilities.
5. Lead instrumentation: add `audit/native/value/menus.py` (records every carrier Menu.choose: labels, values, scale tags, chosen) so the lead can repeat the menu check.

GATES
a) Full suite `pytest b1 native`; b) legacy rows unchanged, FINAL3_K10 70–105, trace 9c58d15d… unchanged; c) the scale test (task 1); d) scenario tests from RB-3.47 still pass at rating 1.0, plus: a carrier with 15 m of open run is valued above retain; retain is valued below the same spot without the time cost; a carry into one defender is valued between the no-contact and certain-tackle extremes; e) a 2-game sample with the switch on: carrier decisions by chosen label, median value per label (all in points); f) determinism 1 vs 4 lanes on a 2-game soak with the switch on.

DELIVERY
Push codex/rb-3-47a with checkpoint; report formulas, H, the measured tackle-per-contact rate and loose-ball recovery probabilities, the gate table and new FINAL3_K10_V1 and FINAL3_K10_V1SL references. Do not run the league soak; the lead will. Do not interpret.
