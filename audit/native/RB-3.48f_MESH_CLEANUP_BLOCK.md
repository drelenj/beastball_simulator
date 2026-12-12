RB-3.48f — Read handoffs: two mesh defects (read scheduled after the meet; run ended on a stale ball status)

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

LEAD FINDINGS ON RB-3.48e (codex/rb-3-48e @ e70975a)
Verified: FINAL3_K10_RH seed-1 replay 62–119, trace 643b3746…, state f917388b… identical.
Your 8-gain question: those were lead-side spells following a handoff_start whose next holder was not the receiver; your command-ID join is the correct one. No action.
Why 46 of 56 called meshes reached no read (your two sample games, mesh_runs joined with run_by_runs):
- 10 ended `meet_passed`. In all 10 the scheduled read was AFTER the forecast meet (by 11–127 ms): the reflex-time floor pushed the read past the meet when the meet was 150–270 ms away. The mesh was offered although the carrier could not decide in time.
- 17 ended `run_call_ended`; in 9 of them the runner's run ended `ball_released` at the same millisecond the carrier chose the mesh, or 100 ms later. continue_run ends a run when the runner's view.signals.ball_status is pass_in_flight / shot_in_flight / loose; the carrier holds the ball at that moment.
- 14 ended `read_unavailable` (passing_speed 7, reach_in_window 5): the forecast was optimistic and the real read correctly refused. No behaviour change for these.

BASE
codex/rb-3-48f from codex/rb-3-48e @ e70975a9d0190378436ec16acb88bbda8e5f7598. FINAL3_K10 stays byte-identical; only `read_handoff` behaviour changes (re-pin FINAL3_K10_RH).

TASKS (under `read_handoff`)
1. Feasible meshes only. Offer `mesh` only if the carrier's scheduled read (forecast meet minus one exchange window, floored at his reflex time) falls at or before the forecast meet. A meet too close for that is left to the immediate read.
2. Stale ball status. Record, for each run ending `ball_released`: the runner's view.signals.ball_status and its delivery time, the true ball status and carrier, and the last ball event. If the runner's belief is stale (the carrier secured the ball before the runner's latest delivered signal could show it, or the status reflects the carrier's own securing of a catch), fix the belief/signal path so a run toward a carrier who holds the ball is not ended by an out-of-date in-flight or loose status. If the status is genuine (the ball really was loose or in flight), leave behaviour unchanged and report it.
3. Forecast accuracy. For each called mesh that reached its scheduled read, report forecast vs believed vs true runner speed share, relative speed and gap at the read.

GATES
a) Full suite `pytest b1 native`; b) legacy rows unchanged, FINAL3_K10 70–105, trace 9c58d15d… unchanged; c) unit tests at rating 1.0: a mesh whose scheduled read would fall after the meet is not offered; whichever task 2 outcome applies, a test for it; d) 2-game sample (Garvian–Ala seeds 1 and 2): handoffs by kind, called meshes offered / chosen / end reasons / reads / give / keep, task 2 records, task 3 table, shot-clock turnovers; e) determinism 1 vs 4 lanes; f) zero illegal-contact fouls from screens.

DELIVERY
Push codex/rb-3-48f with checkpoint; report the gate table, the d) numbers, and the new FINAL3_K10_RH reference. Do not interpret and do not tune toward any benchmark figure.
