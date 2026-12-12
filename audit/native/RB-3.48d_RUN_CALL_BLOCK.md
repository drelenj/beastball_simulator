RB-3.48d — Read handoffs: the run call (mesh only with a runner who has called the run)

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

LEAD FINDINGS ON RB-3.48c (codex/rb-3-48c @ 4e18a56)
Verified: FINAL3_K10_RH seed-1 replay 82–86, trace 3f835e00…, state a986fef2… identical.
League soak 48978068572 vs 48b 48921791581, per team-game: handoffs 6.5 → 7.1; points 85.1 → 85.8; shot-clock turnovers 6.2 → 6.2. No league change.
Scheduled reads work: every read that happened was at the scheduled millisecond.
Why 44 of 75 meshes had no read (joined mesh_runs with run_by_runs in your two sample games):
- 61 of 75 meshes were with a teammate who was NOT on a committed run-by toward this carrier; he only satisfied the stride rule in passing. Of those 61, 20 reached a read; 37 ended read_unavailable because he changed course.
- 14 of 75 were with a committed run-by runner; 11 of those 14 reached a read.
So the mechanism works when both sides are committed, and fails when the carrier commits to a teammate who has not.
Owner direction (DreLen): what matters is that the read handoff works and is useful when it is set up; freelance volume is not a target. There must be room for three kinds of handoff:
- PLANNED: scripted from scrimmage (today JET; none occurred in your two sample games, all 42 starts were unscripted reads).
- COORDINATED: freelance, signalled between carrier and runner (this block).
- OPPORTUNITY: the conditions arise from carrier and receiver acting independently, each aware of the possibility in the moment (the RB-3.48a in-window read without a call). This path must stay open.

DESIGN DECISION (approved by DreLen)
b1/registry.py `comms.pass_call` currently states "no other communication exists". This block adds one primitive alongside it, `comms.run_call`, with the same delivery model: a shout reaching teammates losslessly after their perception latency.

BASE
codex/rb-3-48d from codex/rb-3-48c @ 4e18a56ce4fd4377e0d2560160ab80efac1cc726. FINAL3_K10 stays byte-identical; only `read_handoff` behaviour changes (re-pin FINAL3_K10_RH). The new primitive is inert when `read_handoff` is off.

TASKS (under `read_handoff`)
1. Run call. When a run_by is admitted, the runner shouts (runner, carrier, forecast exchange ms, exchange spot), delivered exactly like pass_call. He shouts again whenever task 3 of RB-3.48c renews his deadline, and shouts a cancel when the run ends. A call expires at its forecast exchange ms plus one exchange window if not renewed. Add the registry entry.
2. Mesh only with a called runner. The carrier offers `mesh` only toward a teammate whose current, received run call names him. Immediate (in-window) reads of RB-3.48a are unchanged: a teammate passing within reach in stride can still be read without a call.
3. Mesh answer. When the carrier commits to a mesh, he shouts it back (carrier, runner, scheduled read ms) by the same primitive. A runner who has received it keeps his run (no deadline end) until the scheduled read plus one exchange window, unless another end condition fires.
4. Handoff kind. Tag every handoff_start and handoff_complete with kind: planned (scripted play), coordinated (read at a mesh with a called runner), or opportunity (any other read). Carry the tag into the box score as handoffs_planned / handoffs_coordinated / handoffs_opportunity, keeping the existing total.
5. Telemetry. Calls sent, delivered and latency; meshes split by called / immediate; share of meshes reaching a read, split the same way; mesh-answer received before the scheduled read; RB-3.48c receiver-speed table.

GATES
a) Full suite `pytest b1 native`; b) legacy rows unchanged, FINAL3_K10 70–105, trace 9c58d15d… unchanged; c) unit tests at rating 1.0: a teammate in stride with no call gets no mesh offer but is still read (opportunity) when he passes within reach inside the window; the same teammate with a received call gets a mesh offer; a call is not usable before its delivery time; an expired or cancelled call gives no offer; a runner who received a mesh answer does not end on deadline before the scheduled read; d) 2-game sample (Garvian–Ala seeds 1 and 2): handoff starts and completions per team-game by kind (each kind reported, even if zero); meshes per team-game, share reaching a read (RB-3.48c: 31 of 75 overall, 11 of 14 with committed runners), read outcomes, handoff starts and completions in stride, receiver-speed table, shot-clock turnovers; e) determinism 1 vs 4 lanes; f) zero illegal-contact fouls from screens.

DELIVERY
Push codex/rb-3-48d with checkpoint; report the gate table, the d) numbers, and the new FINAL3_K10_RH reference. Do not interpret and do not tune toward any benchmark figure.
