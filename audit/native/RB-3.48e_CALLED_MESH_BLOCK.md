RB-3.48e — Read handoffs: trust the call (a called mesh is judged on the runner's forecast, not his current speed)

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

LEAD FINDINGS ON RB-3.48d (codex/rb-3-48d @ cd68609)
Verified: FINAL3_K10_RH seed-1 replay 78–116, trace c77b0901…, state a243b354… identical.
Aftermath (lead, 3 games, 46 handoffs): receivers gain a median 6.5 m after a handoff (pass catch 5.5 m, other gains of the ball 2.5 m); possession points after a handoff 2.40 (pass catch 1.98). In-stride receivers 9.1 m. Coordinated 3, opportunity 35, untagged 8 (not matched to a tagged handoff_complete within 300 ms; please check the tag covers every handoff_complete).
Why called meshes are rare (your two sample games: 360 called runs, 13 mesh offers, 8 chosen):
- Carrier decisions during called runs: 338 of 458 failed `passing_speed`, 75 `reach_in_window`, 29 none. The runner is still accelerating when the carrier checks him.
- The call takes 200 ms to arrive; the median run lasts 300 ms; runs end mostly on carrier_changed 141, carrier_caught 74, ball_released 83.
So the carrier judges a called runner on his current velocity, which the call was meant to replace.

BASE
codex/rb-3-48e from codex/rb-3-48d @ cd68609669b39c5a21066c272cd44dd720a5bdfe. FINAL3_K10 stays byte-identical; only `read_handoff` behaviour changes (re-pin FINAL3_K10_RH).

TASKS (under `read_handoff`)
1. Called-mesh eligibility. For a teammate with a current, received run call naming this carrier, the carrier's `mesh` check uses the call: the runner's path is the one from his believed position to the called exchange spot, arriving at the called time, with his speed at arrival forecast from his believed acceleration and top speed over that path (the same motion model the runner used to plan). The stride rule (relative speed ≥ PASSING_SHARE of his top speed, toward the attacked goal) and reach are tested on that forecast at the called time. The carrier's own path is his projected path to the meet as in RB-3.48b. Uncalled teammates keep the current-velocity test.
2. The read itself is unchanged: at the scheduled read the RB-3.48a eligibility (current beliefs) decides give/keep/other, so a runner who did not get there in stride is not given the ball.
3. Handoff kind coverage. Every handoff_complete carries a kind; report any untagged path.
4. Telemetry: for called runs, at each carrier decision, the forecast speed share, relative speed and gap at the called time, and the first failed condition under the forecast; keep RB-3.48d telemetry.

GATES
a) Full suite `pytest b1 native`; b) legacy rows unchanged, FINAL3_K10 70–105, trace 9c58d15d… unchanged; c) unit tests at rating 1.0: a called runner starting at 10% of top speed whose forecast reaches 30% at the called spot gives a mesh offer; the same runner uncalled does not; a called mesh whose runner arrives slow is not given the ball at the read; d) 2-game sample (Garvian–Ala seeds 1 and 2): handoff starts and completions by kind, called meshes offered / chosen / reaching a read / give / keep, first failed condition under the forecast, receiver-speed table, shot-clock turnovers; e) determinism 1 vs 4 lanes; f) zero illegal-contact fouls from screens.

DELIVERY
Push codex/rb-3-48e with checkpoint; report the gate table, the d) numbers, and the new FINAL3_K10_RH reference. Do not interpret and do not tune toward any benchmark figure.
