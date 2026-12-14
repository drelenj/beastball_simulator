RB-3.50b — Playbook v2.2 phase 2: the 22 attack concepts, prior v5, and the capabilities they need

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

ATLAS FRAME (unchanged)
Coaches read public state only; everything recorded and deterministic; canon holds with FREE fallback; coach quality from Offence/Defence ratings, built at 100. Owner naming convention as in RB-3.50a.

SOURCE
Owner-supplied "Beastball 13v13 Field Manual V2.2" at audit/native/atlas/Beastball-Playbook-v2.2.pdf on branch claude/hp002-audit: page 2 (offensive standards), page 43 (builder handoff), and the teal ATTACK halves of pages 10–41 (the rust DEFENSIVE ANSWER halves are RB-3.50c; do not build them here). Diagrams pp. 52–95 illustrate; written assignments and tables govern.

LEAD FINDINGS ON RB-3.50a (codex/rb-3-50a @ ffc9de4)
Verified: FINAL4_K10_PC5 seed 1 82–102, trace 508a0e5b… replays identically.
- EB4 both adaptive on prior v4 (soak 49394900017): points 78.2 per team-game, handoffs 15.1, games within 5 points 16.7%; offence calls VERT 21%, FREE 10%, READ 9%; defence FREE 62%, MAN 19%, Set Exchange 9%, Set Robber 5%.
- PC5 random (soak 49394881781): points 99.7; handoffs 14.8 → 10.8. Play reward relative to the mean (± se): formations 45 Spread +0.08, 45 Stack +0.07, 45 Split +0.07 … 36 Bunch −0.06, OPEN −0.06, 45 Bunch −0.09; defence posture STRENGTH −0.10, 10-1-0 Set −0.07, BASE +0.06, OPEN +0.13; fronts' own general calls (CHECK) −0.01 vs FREE −0.30, Set Robber −0.23, Set Switch −0.21, Set Exchange −0.20, MAN −0.08; zones still concede with zone_pursuit on (ZONE_DROP +0.93, BASE_ZONE +0.28, Set Grid +0.25). Zone pursuit is not adopted: leave the switch in place, off by default, and do not extend it.

BASE
codex/rb-3-50b from codex/rb-3-50a @ ffc9de459aecb28a99cff70c0a1d0b55ce3d38be. All existing references unchanged.

TASK 0 — Prior v5. Build the league table from the lead's PC5 soak (soak-results/FINAL4_K10_PC5-49394881781, all 210 games); commit as prior v5 with source run id and N0 per side. Config FINAL4_K10_ATLAS_EB5 = PC5's switches + both coaches adaptive on prior v5. Pin it.

TASKS (new switch `playbook22_attacks`)
1. The 22 attack concepts, each from its own formation, both mirrors, scrim and (where the card or page 2 allows) snap-40:
   45/54 Bunch Mesh (p.10), Bunch Orbit (p.11), Spread Stick (p.13), Spread Dagger (p.14), Trips Flood (p.16), Trips Return (p.17), Stack Switch (p.19), Stack Leak (p.20), Split Divide (p.22), Split Wheel (p.23);
   36/63 Bunch Wedge (p.25), Bunch Sweep (p.26), Spread Seam (p.28), Spread Mirror (p.29), Trips Sail (p.31), Trips Glance (p.32), Stack Scissors (p.34), Stack Screen (p.35), Split Power (p.37), Split Boot (p.38), Twin Channel (p.40), Twin Relay (p.41).
   Implement each card's Assignments, First read and Counter & exit; its K/Ar line (K covers the central return, Ar holds; if the named job is frozen by the opposing Archer, skip it and take the exit); and page-2 standards (S trails as the legal return outlet unless the card says otherwise; R decides on secure control; quick choices within 1.5 s; scripted work ends by 4 s or earlier on loss, dead ball or release, after which options are live reads; give only if the pair can meet legally in stride, else keep or take the safe outlet; landmarks never beyond the playing surface; on the last tackle prefer a viable finish worth enough points). Each card's "Builder check" line is a required unit/scene test; each "Practice test" is a scene test where feasible.
2. Capabilities (page 43 builder decisions not built in 50a): post-release continuation (a player's scripted job continues after he releases the ball, e.g. passer becomes a route runner or return outlet); pressure-based exits (a card's exit taken when the handler believes he will be reached before the read completes). Same rule for every athlete; beliefs only.
3. Where the engine cannot do what a card asks, build the nearest legal version, label it on the card's entry, and list it (card, line, what was asked, what was built). Do not invent behaviour beyond the card.
4. Config FINAL4_K10_PC6 = PC5 + the 22 concepts in the random call set (for the lead's league-table soak). Pin it.
5. Telemetry per call: card name, which branch of the read was taken (first read / counter / exit), frozen-job skips, and the end reason.

GATES
a) Full suite; b) all existing references unchanged; c) every card's Builder check as a test; each concept aligns and runs legally on both mirrors; post-release continuation and pressure exits tested on synthetic scenes; d) 4-game sample (Garvian–Ala seeds 1–4) on FINAL4_K10_PC6: calls per card per team-game, read branches taken, frozen-job skips, fallbacks by reason, scores; 2 games on FINAL4_K10_ATLAS_EB5: call shares; e) determinism 1 vs 4 lanes; f) no hang.

DELIVERY
Push codex/rb-3-50b with checkpoint; gate table, d) numbers, N0 for prior v5, every adaptation (card, line, asked, built), and the EB5 and PC6 seed-1 references. Facts first; proposals in their own section.
