RB-3.43c — Lab fixes (BLOCK on the snap-40, JET blocking from the snap, R2 leaks) and BASE ZONE

ROLE AND RULES
Same as RB-3.43ab (Codex builder, codex/ branches only, OWNER BRIEFING first, DESIGN COMPLETE / IMPLEMENTED / TESTED, no judgements on which tactic is better).

BASE
codex/rb-3-43c from codex/rb-3-43ab @ bbb47779ffcea09c1e4d32cd6c1ac45d3d6ccb13.

LEAD FINDINGS (lab run 47527080809, 5,700 drives, recomputed from raw)
1. BLOCK never acts on the first play of a snap-40. At S40 every BLOCK directive record is offered = false and ends with reason 'release' (330 ends in 30 drives); first-play metres for BLOCK equal FREE to the decimal under all three defences. The 10 m snap is still in flight when the directive is evaluated, so there is no carrier yet and the snap flight is treated as a release. At R-50 BLOCK is offered and chosen normally.
2. JET: the shovel is intercepted in 98 of 200 drives (completed 95, dropped 3, fallback 4); drive interception rate 51-56%. The lead's specification put the other ten players on BLOCK only AFTER the shovel, so during the snap and shovel nobody blocks and defenders run free at a soft pass. That is a specification error.
3. R2: 3 offensive neutral-zone entries during snap flight, all on the 2nd-3rd scrimmage of a drive (R-50-BLOCK-MAN-N-28, S40-VERT-FREE-M-22, R-opp30-FREE-MAN-M-42). Authored plays should produce zero.

TASKS
1. Snap-in-flight: for BLOCK (and any directive that refers to the carrier), while the snap is in flight treat the designated receiver as the carrier; the snap itself is not a 'release' trigger. Apply at every restart type. Re-check VERT on snap-40 is unaffected.
2. JET: every offensive field player except the jet man and the receiver takes BLOCK from the snap (protecting the receiver until the shovel, then the jet man), with the usual end triggers counted from the shovel catch. Snapper included. Report shovel outcomes again.
3. R2 leaks: find why an offensive player enters the neutral zone during snap flight on later scrimmages (momentum from the previous play, formation placement, or a directive) and make authored plays legal; the rule check itself stays.
4. BASE ZONE (owner, 5 Dec 2026) replaces the all-drop ZONE scheme in the lab: the two defenders aligned on the snapper and on the receiver play MAN on them for the whole play (same MAN rules, including yielding to the ball); the other 9 drop to zone anchors at the snap. Anchors: 3 rows of 3 (lead default), rows at 1/4, 1/2 and 3/4 of the depth from the neutral-zone edge to 21 m from the defended goal centre, lanes y = 16.7 / 50 / 83.3, outside the own Keeper Zone; zone behaviour and yield rules as RB-3.43ab task 4. Same pre-snap alignment as before (man-on-man at the line). Still not used at R-opp20 and R-opp10 (man only there). Keep the old all-drop scheme in code as ZONE_DROP (not run).
5. Re-run the lab (same 57 cells, seeds 1-50 per mirror, median teams, 10 ft generic Keeper) by pushing to codex/lab-run-43-3. Report run id.

GATES
a) Full suite; b) legacy rows; c) no-tactics references unchanged from RB-3.43ab (FINAL2_K10 46-92); d) determinism 1 vs 4 lanes; e) tests: BASE ZONE binds exactly the snapper's and receiver's defenders to MAN and 9 anchors one-to-one; BLOCK offered and chosen during a snap-40 flight; JET blockers active from the snap; zero R2 violations in a pilot of the three drives listed above plus R-opp10 JET seeds 1-5 per mirror.

DELIVERY
Push codex/rb-3-43c with checkpoint; OWNER BRIEFING first; do not interpret the results.
