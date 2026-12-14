RB-3.49e — ATLAS: prior v3 (formations), the V1 calls from the owner's Playbook V2.2, and a zone diagnosis

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

ATLAS FRAME (unchanged)
Coaches read public state only; everything recorded and deterministic; canon holds with FREE fallback; coach quality from Offence/Defence ratings, built at 100; entries you add are tagged codex_proposed (or owner_manual for entries specified by the owner's manual) with inspiration, exploited rule, targeted defence and scene test.
Owner decisions since 49d (DreLen, 13 Dec 2026): coaching = 15% of real team-strength variance (best vs worst coach ≈ 18 points per game); coaching edges are additive, interactions emerge; defensive coaching may weigh more; the 75–90 scoring target applies to a league of typical coaches, not rating-100 coaches on both sides. Owner-supplied playbook source: "Beastball 13v13 Field Manual V2.2" at audit/native/atlas/Beastball-Playbook-v2.2.pdf on branch claude/hp002-audit (read it from there). It supersedes the earlier 13v13 Field Manual. Owner naming convention (14 Dec 2026): offensive name = alignment number XY + spacing + concept, X = attackers left of the snap lane and Y = right, from the offence's view (S and R in the lane, X + Y = 9, higher number = strong side, 45/54 mirrors); labels S, R, K, Ar and A–J (no I), strong side inside to outside then weak side; defenders 1–11 by initial mark; defensive name = front (near-middle-deep counts) + name. Use these names for every entry you add in this block (the full rename of existing entries comes in RB-3.50a).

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
2. V1 calls (owner_manual entries), from Playbook V2.2 pages 96 and 114–131. Implement as written, respecting each card's own restriction (e.g. "beyond 20 m only"), adapting to engine reality only where needed and stating every adaptation:
   - S9 → 45/54 Bunch Levels Return (pp. 114–115).
   - S10 → 45/54 Bunch Stretch Counter (pp. 116–117).
   - D2 → 10-1-0 Set Grid (pp. 120–121): this is today's BASE_ZONE; rename it, build nothing new unless the card differs, and report any difference.
   - D4 → 10-1-0 Set Switch (pp. 124–125): exchange of crossing runners only on a confirmed "take" call between the two defenders; without confirmation both trail original marks. The call uses the same delivery model as comms.pass_call / comms.run_call (shout, received after perception latency); add `comms.switch_call` to the registry. (Owner has approved signalled exchanges between teammates; flag this entry in your report.)
   - D5 → 10-1-0 Set Cloud (pp. 126–127).
   - D6 → 10-1-0 Set Exchange (pp. 128–129).
   - D7 → 10-1-0 Set Robber (pp. 130–131).
   All start from the page-96 picture: CHECK against 45/54 Bunch, match the y of each original mark, ten defenders 6 m beyond the line and 2 at 9 m (snap-40: 21 and 24 m where space permits). Each with a scene test from the card's "Practice test" line where feasible, both mirrors, and legality checks. List the legal (formation/alignment, play/scheme) pairs.
2b. The rest of Playbook V2.2 (11 formations, 4 fronts, 22 paired calls) is RB-3.50a onward; do not build it here.
3. Zone diagnosis (no behaviour change). For BASE_ZONE and ZONE_DROP in the PC3 records or a fresh 4-game sample, report where the zones lose: time and distance from snap to the first reception or carry past the first zone row; the share of plays where a receiver inside a zone is unclaimed at the catch; carrier yards after first contact; and whether zone defenders hold anchors while the carrier runs (anchor-holding time after the carrier crosses the line). Facts only.
4. Configs. FINAL4_K10_PC4 = random calls over every formation, alignment, play and scheme incl. the V1 calls (for the lead's next table soak). Pin it.

GATES
a) Full suite; b) all existing references unchanged; c) unit tests: prior v3 checksum and source; each V1-call entry aligns and runs legally on both mirrors; D4 switch only on a received call; switch_call delivery timing; legal pairs; d) 4-game sample (Garvian–Ala seeds 1–4) on FINAL4_K10_PC4: calls by formation/alignment/play/scheme per team-game, V1-call entries' outcomes, switch calls sent/received/executed, fallbacks by reason, scores; 2 games on FINAL4_K10_ATLAS_EB3: call shares by formation/alignment/play/scheme; plus the task-3 zone table; e) determinism 1 vs 4 lanes; f) no hang.

DELIVERY
Push codex/rb-3-49e with checkpoint; gate table, d) numbers, N0 for prior v3, every manual adaptation, seed-1 references for EB3 and PC4. Facts first; proposals in their own section.
