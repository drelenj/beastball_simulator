RB-3.43b — Pre-snap movement (owner ruling) and the JET sweep at the 10 m

ROLE AND RULES
Same as RB-3.43 (Codex builder, codex/ branches only, OWNER BRIEFING first, DESIGN COMPLETE / IMPLEMENTED / TESTED, no judgements on which tactic is better). Plays are coach choices executed by athletes through PRISM menus; no position-only constants.

BASE
codex/rb-3-43b-jet from the tip of codex/rb-3-43a-zone. If RB-3.43a's lab rerun has not been started yet, do not start it there: run the lab once, at the end of this block.

OWNER RULING (CANON, 5 Dec 2026) — amends the RB-3.10 snap hold
1. The hold now restricts only the neutral zone: no player, offence or defence, may enter or cross the neutral zone before the snap, or after it until the snap has travelled 5 m or been touched (the existing hold condition). Movement anywhere else is free before and during the snap (offence also stays behind its formation line before the snap, as today).
2. At the instant the snap is initiated, no offensive player other than the snapper and the designated receiver may be inside the snap lane (the existing corridor).
3. Plays without pre-snap movement snap immediately at the formation, exactly as today; a play may call a pre-snap phase (the play clock keeps running during it).
Implement the neutral-zone and snap-lane checks as rule checks (violations recorded with the existing pre-snap/offside handling) and report how often they fire in the lab (should be zero for authored plays). Note: players who used to be pinned during the snap may now move outside the neutral zone, so full-match play changes.

LAB CHANGES (owner, 5 Dec 2026)
A. Remove VERT at R-opp10 (it stays at all other spots, with RB-3.43a's 1 m trigger at R-opp20).
B. Add JET at R-opp10 only:
 - Formation BUNCH-5/4 as before. Jet man = the widest strong-side player (y = 63, or 37 in the mirror).
 - Pre-snap motion: the jet man runs laterally across the formation toward and past y = 50, about 3 m behind the ball line (between the snapper and the receiver), at full effort through his own acceleration. The offence times the snap so that at snap initiation he is just outside the snap lane (lane half-width + 0.5 m from y = 50) and still behind the line; he then crosses in front of the receiver after the snap is away (outside the neutral zone throughout). Everyone else holds his formation spot before the snap.
 - Snap: unchanged (straight back to the receiver).
 - Shovel pass: the receiver's directive on securing the snap is a short, soft pass (Touch-governed release speed) to the jet man, led to where he will be. If at that moment the jet man is not within 8 m or the pass is not available, the receiver falls back to freelance.
 - After the shovel: the jet man is the carrier (freelance carrier behaviour). Every other offensive field player (including the snapper and the passer once the ball is out) takes the BLOCK directive for the carrier, with the usual end triggers (ball released by the carrier or loose, dead ball, 4 s after the catch).
 - Defence at R-opp10: FREE and MAN (ZONE not used at 10 m). Pre-snap, the MAN defender of the jet man follows him laterally (goal-side, outside the neutral zone); all other defenders hold. FREE defenders hold their alignment pre-snap.
 Cells at R-opp10: offence {FREE, BLOCK, JET} x defence {FREE, MAN} x mirror {N, M} x seeds 1-50.
C. Extra measures for JET: motion distance and snap timing, shovel attempted / completed / intercepted / dropped, jet carrier metres gained and outcome (carry goal, throw, tackle, out of bounds), and any neutral-zone or snap-lane violations.

GATES
a) Full suite; b) legacy rows; c) no-tactics references: the amended hold changes full-match play, so record new references for FINAL2_K10 (and any others affected) and report old vs new; d) determinism 1 vs 4 lanes; e) tests: movement into the neutral zone before the snap or before the snap has travelled 5 m is flagged; movement elsewhere during that time is allowed; an offensive player other than snapper/receiver in the lane at snap initiation is flagged; JET motion is legal in both mirrors at R-opp10 and the jet man is outside the lane at snap initiation; f) local pilot of JET at R-opp10, seeds 1-2 per mirror, with the extra measures.

DELIVERY
Push codex/rb-3-43b-jet with checkpoint; push the same commit to codex/lab-run-43-2 (or -3 if -2 exists) to run the full lab (RB-3.43 cells, with A and B applied, median teams with the 10 ft generic Keeper). Report run id. OWNER BRIEFING first.
