RB-3.46c — Adopt Neon round 5; contact layer ON by default (FINAL3)

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

OWNER RULING (6 Dec 2026)
The contact layer is ON by default: sustained_block, lane_plays, lane_reading, quick_game, contact_layer. The resulting rates of sideline turnovers and fumbles are accepted as the nature of the sport.

BASE
codex/rb-3-46c from codex/rb-3-46b @ 7e235fe4c24be53f8e9f86e351e0045c5356e0dd. Bring in Neon round 5 from claude/rb-3-46b-r5 @ 30b359b3: the five native files (contact_layer.py, play_options.py, port.py, prism_core.py, rulebook/test_rb344_blocking.py) and audit/native/neon346r5/DESIGN_ROUND5.md. On 7e235fe those five files are still exactly Neon round 4, so take them whole.
Lead verification of that merge: 27 tests pass (Neon 24 + contact clock 3); FINAL2_K10 46-92, trace 7c1ad1f3... unchanged; FINAL2_K10_CL Garvian-Ala seed 1 = 70-105, trace 9c58d15de4642bb45413dbd120f3541b25f071d38eb1ed9554724e0e804cd268, digest e9f94544... (state hash not taken); league soak 210/210 finished (run 47681789497 on 56111fc).

TASKS
1. Bring round 5 in; re-run all gates.
2. New default configuration FINAL3 = FINAL2 + the five switches, and FINAL3_K10 on the 10-ft Keeper workbook (sha 6b68219a...). Every entry point that today defaults to FINAL2 / FINAL2_K10 (soak runner, game runner, replay/visualizer export, the median-team lab's default arm) now defaults to FINAL3 / FINAL3_K10. FINAL2, FINAL2_K10 and FINAL2_K10_CL stay as frozen legacy configs with their pinned identities; nothing about them changes. FINAL3_K10 must produce exactly the same games as FINAL2_K10_CL on this engine (same switches, same seeds); prove it on the Garvian-Ala seed-1 reference.
3. Pin FINAL3_K10's Garvian-Ala seed-1 identity (score, trace, state, digest) in audit/native/soak/identities-k10.json and add it to the legacy-row gate.
4. Measurement change (lead, ENGINEERING): the soak summary splits boundary turnovers by what preceded them, using possessions[].terminal: boundary_after_pass, boundary_after_attempt, boundary_after_control. The KEEP boundary gate is boundary_after_pass from now on; the other two are reported, not gated.
5. Docs: one paragraph in the technical change log recording the owner ruling, the FINAL3 switch set, and that FINAL2* are legacy.

GATES
a) Full suite `pytest b1 native`; b) legacy rows (now including FINAL3_K10); c) FINAL2_K10 46-92, trace 7c1ad1f3... unchanged; d) FINAL3_K10 seed-1 identical to FINAL2_K10_CL seed-1 (score, trace, state); e) the three formerly hung games (r017-s2, r026-s1, ga-s07) finish under FINAL3_K10 with invariants passed; f) a default-path test: running the soak and game runners with no config argument uses FINAL3_K10.

DELIVERY
Push codex/rb-3-46c with checkpoint; report the gate table and the FINAL3_K10 reference so the lead can soak it as the new baseline. Do not run a lab. Do not interpret.
