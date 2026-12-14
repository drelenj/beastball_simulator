RB-3.49d — ATLAS: league table v2, the OPEN alignment, and a formations round

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

ATLAS FRAME (unchanged)
Coaches read public state only; everything recorded and deterministic; canon holds with FREE fallback; coach quality from Offence/Defence ratings, built at 100; playbook entries you add are tagged codex_proposed with inspiration, exploited rule, targeted defence and scene test. Owner decisions: in-game memory and scouting only; formations are open (draw on real football codes, iterate toward schemes that best use Beastball's rules); pre-snap adjustments (coach or snap receiver) and Archer plans are later blocks.

LEAD FINDINGS ON RB-3.49c (codex/rb-3-49c @ d554f72)
Verified: FINAL4_K10_ATLAS_EB seed 1 58–84, trace 6f9714ad… replays identically.
Soaks (210 games each):
- PC2 (random calls incl. READ, FLOOD, CROSS) 49177506089 vs PC 49143517283: points 86.8 → 86.8; handoffs 13.4 → 17.9; otherwise unchanged.
- EB vs 49b head-to-head (ATLAS_EB_AR 49177528785): EB coach +11.8 points per game (paired SE 1.58), wins 145 of 210 (69%).
- EB both sides (ATLAS_EB 49177516208): points 66.5 (49b both sides 71.6; FINAL4 no calls 88.4); tackle turnovers 8.6; defence calls FREE 72%, MAN 27%, zones 1%; offence calls LANE_OW 27%, LANE_OS 24%, FREE 24% (READ/FLOOD/CROSS absent: not in the 49b prior).
Matchups from PC2 (mean play reward for the offence ± se): against FREE defence every offence call is between −0.28 (VERT) and +0.03 (LANE_OS); against MAN between −0.08 and +0.14 (JET, small n; CROSS +0.08). Zones concede +0.24 to +1.13 to every call. READ −0.12 vs FREE, −0.07 vs MAN.
Cause of low scoring, as read by the lead: with calls on, every scrimmage uses the BUNCH alignment for the offence and the man-aligned set for the defence (formation.py install: an offence FREE call still takes setup_positions; a defence FREE call still takes defense_positions). FINAL4 without calls uses rule-required placement only and scores 88.4. Once adaptive defences stop calling zones, no set-formation offence call beats FREE/MAN defence.

BASE
codex/rb-3-49d from codex/rb-3-49c @ d554f727a7f6d1844c40dacf9caa78f14061eb08. All existing references unchanged.

TASKS
1. League table v2. Build the table (with joint cells, pooling and the N0 estimator from 49c) from the lead's PC2 soak (soak-results/FINAL4_K10_PC2-49177506089, all 210 games) and commit it as prior v2 with its source run id; report N0 per side.
2. OPEN alignment. Add formation OPEN for the offence and alignment OPEN for the defence = rule-required placement only, exactly as restarts are placed with play_calls off. Test: an (OPEN, FREE) offence call against an (OPEN, FREE) defence call reproduces the FINAL4_K10 restart placement and behaviour for that restart. OPEN is a legal choice for every play whose jobs do not need set lanes; state which plays can run from OPEN. Defence call becomes (alignment, scheme, Archer plan); alignments: SET (today's man-aligned set) and OPEN.
3. Formations round (your room, 2–4 formations). Aim: use the 100 m width and Beastball's rules against FREE and MAN defence. Draw on real codes (spread / trips / empty / bunch / stack / wing-T / pistol in gridiron; rugby backline alignments; Aussie-rules leads; basketball spacing such as 5-out and horns). Plays address players by role slot so each play can run from each formation where it makes sense; list the legal (formation, play) pairs. Each formation: inspiration, the rule it exploits, the defence it targets, a scene test that it aligns legally (snap lane, neutral zone, snap hold) on both mirrors.
4. Configs. FINAL4_K10_PC3 = random calls over all formations, plays, alignments and schemes (for the lead's table soak). FINAL4_K10_ATLAS_EB2 = both adaptive with EB weights on prior v2. Pin both.
5. Telemetry as before, plus formation and alignment per call.

GATES
a) Full suite; b) all existing references unchanged; c) unit tests: OPEN/OPEN reproduces no-call placement; each new formation aligns legally on both mirrors; legal (formation, play) pairs; prior v2 checksum and source; d) 4-game sample (Garvian–Ala seeds 1–4) on FINAL4_K10_PC3: calls by formation, play, alignment and scheme per team-game, fallbacks by reason, scores, handoffs by kind, shot-clock turnovers; 2 games on FINAL4_K10_ATLAS_EB2: call shares; e) determinism 1 vs 4 lanes; f) no hang.

DELIVERY
Push codex/rb-3-49d with checkpoint; gate table, d) numbers, N0 per side for prior v2, formations with inspiration and legal pairs, seed-1 references of PC3 and ATLAS_EB2. Facts first; proposals in their own section.
