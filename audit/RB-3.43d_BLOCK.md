RB-3.43d — JET timing fix (lab only)

ROLE AND RULES
Same as RB-3.43c (Codex builder, codex/ branches only, OWNER BRIEFING first, DESIGN COMPLETE / IMPLEMENTED / TESTED, no judgements on which tactic is better).

BASE
codex/rb-3-43d from codex/rb-3-43c @ 873e394ce074eaf368649944dd54606a4893f4c4.

LEAD FINDING (run 47547853253, R-opp10 JET, 200 drives)
Shovels completed 95, intercepted 91. Completed shovels are effectively handoffs (median flight 13 ms, 1.7 m); intercepted ones are slow lobs (median flight 1,058 ms, 7.1 m). The snap is timed for the jet man to be at the lane edge at snap initiation (he is moving about 5 m/s then), the shovel leaves about 1.06 s after the snap, and by then he has run past the receiver, so the soft pass is led several metres and hangs.

TASKS
1. Snap timing: time the snap so the jet man arrives level with, and about 1 m in front of, the receiver at the moment the receiver secures the snap (use the actual snap flight and secure time), while still satisfying R3 (outside the snap lane at snap initiation) and R2. If both cannot hold, start the motion earlier/wider rather than breaking a rule; report the resulting motion distance, snap-initiation lane clearance, and his speed at the catch.
2. Shovel decision: the receiver's JET directive is formed while the snap is in flight (so it is ready at the secure) and is a shovel only if the jet man is within 2.5 m at release; otherwise the receiver keeps the ball and freelances (fallback). No long led shovels.
3. Re-run R-opp10 JET only (FREE and MAN defences, both mirrors, seeds 1-50) by pushing to codex/lab-run-43-4; the other cells are unchanged. Report shovel outcomes, flight time and distance, fallbacks, and the usual drive measures.

GATES
a) Full suite; b) legacy rows; c) FINAL2_K10 46-92 unchanged; d) determinism 1 vs 4 lanes; e) zero R2/R3 violations; f) pilot seeds 1-5 per mirror.

DELIVERY
Push codex/rb-3-43d with checkpoint; OWNER BRIEFING first; do not interpret.
