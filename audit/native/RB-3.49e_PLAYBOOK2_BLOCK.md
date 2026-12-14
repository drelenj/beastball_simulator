RB-3.49e — ATLAS: prior v3 (formations), playbook round 2 from the owner's 13v13 Field Manual, and a zone diagnosis

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

ATLAS FRAME (unchanged)
Coaches read public state only; everything recorded and deterministic; canon holds with FREE fallback; coach quality from Offence/Defence ratings, built at 100; entries you add are tagged codex_proposed (or owner_manual for entries specified by the owner's manual) with inspiration, exploited rule, targeted defence and scene test.
Owner decisions since 49d (DreLen, 13 Dec 2026): coaching = 15% of real team-strength variance (best vs worst coach ≈ 18 points per game); coaching edges are additive, interactions emerge; defensive coaching may weigh more; the 75–90 scoring target applies to a league of typical coaches, not rating-100 coaches on both sides. Owner-supplied playbook source: "Beastball 13v13 Field Manual" at audit/native/atlas/Beastball-13v13-Field-Manual.pdf on branch claude/hp002-audit (read it from there; pages 10–22 and 35–36 are relevant to this block).

LEAD FINDINGS ON RB-3.49d (codex/rb-3-49d @ c8f07c8)
Verified: FINAL4_K10_PC3 seed 1 62–79, trace cd1f3f56… replays identically.
Soaks (210 games each):
- PC3 random over formations/alignments 49206048137 vs PC2 49177506089: points 86.8 → 98.3 (z +5.7); possessions 113.4 → 117.7; scoring attempts 51.5 → 54.0; games within 5 points 15.7% → 19.5%.
- EB2 both adaptive on prior v2 49206059142: points 63.7 (EB 66.5); BUNCH/SET 100% because prior v2 has no other formation.
PC3 play rewards (offence view, mean ± se): defence alignment SET +0.18 vs OPEN +0.35 (the set defence is clearly better); offence formation BUNCH +0.24 vs TRIPS +0.28, OPEN +0.28, SPREAD +0.27; against a SET defence BUNCH +0.09 vs TRIPS +0.23, OPEN +0.21, SPREAD +0.21. Schemes: ZONE_DROP +0.80/+0.94 (SET/OPEN), BASE_ZONE +0.47/+0.44, MAN +0.04/+0.23, FREE −0.10/+0.09. Zones still concede far more than FREE or MAN in every alignment.

BASE
codex/rb-3-49e from codex/rb-3-49d @ c8f07c8b3b535031d7428589de918f7994488cf3. All existing references unchanged.

TASKS
1. Prior v3. Build the league table (joint cells, pooling, N0 estimator) from the lead's PC3 soak (soak-results/FINAL4_K10_PC3-49206048137, all 210 games); commit as prior v3 with source run id; report N0 per side. Config FINAL4_K10_ATLAS_EB3 = both adaptive on prior v3 (formations and alignments now learnable). Pin it.
2. Playbook round 2 (owner_manual entries). Implement from the manual, adapting to engine reality where the manual's geometry does not fit and stating every adaptation:
   - S9 LEVELS (p.14): two receivers at 4 m and 9 m depth in the same channel 15 m strong, E clears wide, F weak return; read the helper.
   - S10 COUNTER (p.15): R shows strong and bends weak; D/E sell width, F/G lead weak, B folds behind the snap lane once clear.
   - D2 SLIDE (p.17): BASE_ZONE variant where the middle neighbour slides one lane toward an overloaded column while the far player protects centre.
   - D4 SWITCH (p.19): MAN with an exchange of crossing runners only on a confirmed "take" call between the two defenders; without confirmation both trail original marks. The call uses the same delivery model as comms.pass_call / comms.run_call (shout, received after perception latency); add `comms.switch_call` to the registry. (Owner has approved signalled exchanges between teammates as realistic; flag this entry in your report.)
   - D5 CLOUD (p.20): shallow edge defender on the flat, middle helper between the first two throws, cap above the deepest route; weak side split short/deep.
   - D6 EXCHANGE (p.21): separate responsibility for carrier, motion runner and cutback against READ/COUNTER; read control, not the fake.
   - D7 ROBBER (p.22): one direct mark (on S) becomes an underneath reader; nearest of the adjacent markers takes S if he releases.
   Each with a scene test from the manual's "Practice test" line where feasible, both mirrors, and legality checks. List the legal (formation/alignment, play/scheme) pairs.
2b. Formation-specific plays (your room, codex_proposed). RB-3.49d added SPREAD and TRIPS but no plays built for them: the existing plays were re-hosted by role slot. Design 2–3 plays for each of SPREAD and TRIPS (and OPEN if one makes sense) that use what the formation creates, drawing on real codes, e.g. SPREAD: four verticals / seam read, bubble or tunnel screen, choice routes, spread option; TRIPS: trips flood, X-iso backside, trips screen, stick/snag. Each states the formation it belongs to, inspiration, the rule or asset it exploits, the defence it targets, a scene test on both mirrors, and its legal formations.
3. Zone diagnosis (no behaviour change). For BASE_ZONE and ZONE_DROP in the PC3 records or a fresh 4-game sample, report where the zones lose: time and distance from snap to the first reception or carry past the first zone row; the share of plays where a receiver inside a zone is unclaimed at the catch; carrier yards after first contact; and whether zone defenders hold anchors while the carrier runs (anchor-holding time after the carrier crosses the line). Facts only.
4. Configs. FINAL4_K10_PC4 = random calls over every formation, alignment, play and scheme incl. round 2 (for the lead's next table soak). Pin it.

GATES
a) Full suite; b) all existing references unchanged; c) unit tests: prior v3 checksum and source; each round-2 and 2b entry aligns and runs legally on both mirrors; D4 switch only on a received call; switch_call delivery timing; legal pairs; d) 4-game sample (Garvian–Ala seeds 1–4) on FINAL4_K10_PC4: calls by formation/alignment/play/scheme per team-game, round-2 entries' outcomes, switch calls sent/received/executed, fallbacks by reason, scores; 2 games on FINAL4_K10_ATLAS_EB3: call shares by formation/alignment/play/scheme; plus the task-3 zone table; e) determinism 1 vs 4 lanes; f) no hang.

DELIVERY
Push codex/rb-3-49e with checkpoint; gate table, d) numbers, N0 for prior v3, every manual adaptation, the 2b plays with inspiration, seed-1 references for EB3 and PC4. Facts first; proposals in their own section.
