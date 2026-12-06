RB-3.46 — Adopt Neon's blocking and contact-decision layer; lab and soak configs

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

BASE
codex/rb-3-46-contact from codex/rb-3-43d @ 72bd717cbf68c50fa6fd7a40fe57b6c5e9e9ecca, then bring in the lead's branch claude/neon-blocking @ b0066c92cfc30e569e7a4eb64a0e462f739bef51 (Neon's RB-3.44 / RB-3.45 rounds 1-3 plus the lead's wiring: ladder.SWITCHES names, rulebook/formation.py lane and quick play wiring, substrate.py brace-patch ordering). Merge or cherry-pick; resolve nothing by changing behaviour.

WHAT IT ADDS (all behind switches, default OFF)
- sustained_block: blocks as a pushing contest (rulebook/handoff_block.py), one push model per pair (substrate skips kernel shoves for pairs the sustained block owns).
- lane_plays: LANE_IS / LANE_OS / LANE_IW / LANE_OW plays with seal / lead / double jobs (rulebook/plays.py, play_options.py).
- lane_reading: carrier option to run the open gap (play_options.py, prism_core.py).
- quick_game: QUICK play, short routes and an early pass option.
- contact_layer: carrier DODGE / RUN_THROUGH / BRACE; defender CONTAIN / DRIVE / HIT_STICK; defender vs blocker SHED (rip / swim / spin) / FIGHT_THROUGH / DISENGAGE; off-ball PUSH / STAB / HIP_JOCKEY / AVOID (native/contact_layer.py), with a contact_decision event per decision (native/run.py).
Lead verification on the branch: full suite passes; FINAL2_K10 reference 46-92 unchanged with switches off; Neon's 17 tests pass (4 live-engine); live lab drives reproduce Neon's table (sheds, hit-sticks, quick passes, zero fouls).

TASKS
1. Bring the branch in; re-run all gates.
2. Configs: FINAL2_K10_CL = FINAL2_K10 + all five switches (soak runner); the lab gets the same five switches when a cell asks for them.
3. Lab RB-3.46 (start-of-drive, median teams, 10 ft generic Keeper, all seven spots as RB-3.43c, seeds 1-50 per mirror, the defending Archer active as RB-3.43d): two arms, OLD = today's engine (no new switches) and NEW = all five switches. Offences: OLD {FREE, VERT, BLOCK} (+JET at R-opp10); NEW {FREE, VERT, BLOCK, LANE_IS, LANE_OS, QUICK} (+JET at R-opp10). Defences {FREE, MAN, BASE_ZONE} (man only at R-opp20 and R-opp10). Same seeds everywhere. Push to codex/lab-run-46-1.
4. Measures added to the lab records: block engagements, engagement durations, outcomes (stalemate / drive_back / overpowered / shed), off-ball contacts, hit-sticks, fouls by kind, and every contact_decision (domain, chosen, offered values), plus broken tackles (a carrier engaged by a tackler who is not tackled within the engagement) and strips with and without BRACE.

GATES
a) Full suite; b) legacy rows; c) FINAL2_K10 46-92 (trace 7c1ad1f3...) unchanged with switches off; d) determinism 1 vs 4 lanes with switches on (lab pilot); e) zero illegal-contact fouls in the pilot; f) pilot R-50 and R-opp10, all arms, seeds 1-2 per mirror.

DELIVERY
Push codex/rb-3-46-contact with checkpoint; start the lab; report the run id and the FINAL2_K10_CL Garvian-Ala seed-1 reference (score, trace, state, digest) so the lead can soak it. Do not interpret.
