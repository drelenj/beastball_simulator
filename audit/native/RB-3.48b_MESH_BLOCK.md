RB-3.48b — Read handoffs: the mesh (carrier and runner meet on purpose)

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

LEAD FINDINGS ON RB-3.48a (codex/rb-3-48a @ ac31c83)
Verified: branch and diff scope; full suite 1,026 passed; FINAL3_K10_RH seed-1 replay 63–79 with identical trace 325ac925…, state 55d92692…, config 09a6fee7….
League soak (210 games, 47750277981 vs 48883025588), per team-game: handoffs 155.1 → 7.8; passes 249.9 → 244.2; points 90.9 → 85.8 (z −2.5); shot-clock turnovers 3.7 → 6.1 (z +9.6); carry attempts 56.7 → 49.1; tackles attempted 237 → 200; parity slope unchanged.
Run-by records (seed 1 and 2, 801 runs): the carrier saw the runner eligible on 25 runs (3%).
- 267 of 386 seed-1 runs (69%) ended because the carrier gave up the ball (pass, tackle, other exchange) before the runner arrived; median run 0.3 s of a planned 1.1 s.
- Of the 113 runs that lasted the full window or passed the exchange point, the median closest approach was 4.3 m; 37 came within 2.7 m; the carrier saw 5 of those eligible.
Benchmark (8 NBA games): about 1 handoff per 8 passes; 68% with the receiver passing the giver at ≥ 25% of top speed. RB-3.48a: about 1 per 31 passes; 43% in stride.
Diagnosis: the exchange is one-sided. The runner plans a meet; the carrier ignores him until he is already within one exchange window (about 0.14 s), so the carrier passes, is tackled, or wanders off the line first. And the runner commits to carriers who are believed to be caught before any meet.

BASE
codex/rb-3-48b from codex/rb-3-48a @ ac31c83b490ae04211f6d4316c354f328d37115f. FINAL3_K10 stays byte-identical; only `read_handoff` behaviour changes (re-pin FINAL3_K10_RH).

TASKS (under `read_handoff`)
1. The carrier sees the run coming (mesh option). At each carrier decision, for each perceived teammate meeting the RB-3.48a stride rule (passing at ≥ PASSING_SHARE of his believed top speed, moving toward the attacked goal), compute the closest approach of the two projected paths over the horizon exchange window + APPROACH_EXTRA_S (the existing run-by horizon). If that closest approach is within combined reach but later than the exchange window, offer a carrier option `mesh`: carry toward the meet spot (the carrier's position at closest approach, with the runner's position projected to the same time). Value it with the existing read(): give and keep evaluated at the meet time with the runner, the carrier and the conflict defender all projected to that time; the option's value is the better of the two, by the same carry valuation used for KEEP/GIVE. Not offered if any perceived opponent is believed to reach the carrier before the meet time. Decision quality comes only from the menu's rating-scaled error. When the meet arrives, the RB-3.48a read (give/keep) runs as now.
2. The runner only runs meshes the carrier can ride. In read_handoff.support, do not offer `run_by` if any perceived opponent is believed to reach the carrier before the planned exchange time (same test as task 1, from the runner's beliefs). In continue_run, end the commitment with reason `carrier_caught` when that becomes true.
3. Telemetry. (a) At every carrier decision while a run-by toward him is active: the first eligibility condition that failed for that runner (passing speed, forward, reach in window, zone, handback, none), his closest approach distance and time over the mesh horizon, and whether `mesh` was offered and chosen. (b) Per run: whether the carrier chose `mesh` at any point, and the end reason (including `carrier_caught`). (c) Per handoff_start: stride measures as in RB-3.48a.

GATES
a) Full suite `pytest b1 native`; b) legacy rows unchanged, FINAL3_K10 70–105, trace 9c58d15d… unchanged; c) unit tests at rating 1.0: a runner who will pass within reach 0.6 s from now, with no opponent reaching the carrier first, gives the carrier a `mesh` option; the same with an opponent reaching the carrier at 0.3 s gives none; a teammate is not offered `run_by` toward a carrier believed caught before the exchange; d) 2-game sample (Garvian–Ala seeds 1 and 2): run_by runs per team-game, share seen eligible, end reasons, mesh offered/chosen per team-game, handoff starts per team-game, share of starts meeting the stride definition, give/keep split, run-by distributions as in RB-3.48a, shot-clock turnovers; e) determinism 1 vs 4 lanes; f) zero illegal-contact fouls from screens.

DELIVERY
Push codex/rb-3-48b with checkpoint; report the gate table, the d) numbers, and the new FINAL3_K10_RH reference. Do not interpret and do not tune toward any benchmark figure above.
