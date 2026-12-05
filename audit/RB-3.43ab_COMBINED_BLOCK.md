RB-3.43ab — Keeper Zone and snap-hold rulings, defensive directive fix, the JET sweep, and the lab rerun

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly; never claim ACCEPTED. Report starts with an OWNER BRIEFING in plain English: 1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action; then evidence. Do not judge which tactic is better; report numbers with standard errors.
Standing principles: internal realism; any change to a cognitive or physical ability applies to all athletes scaled by ability (no position-only constants); decision ratings measure decision QUALITY. Plays are coach choices executed by athletes through PRISM menus (prism_core.Menu.choose); never move players directly after the snap.

BASE
codex/rb-3-43ab from the tip of codex/rb-3-45-keepers10 @ 857a18a7c4b702d4243531a117b46e3eabcf4435 (10 ft Keeper roster is the default; generic Keepers stand 3.048 m). It already contains the RB-3.43 plays layer (975a5c3) and the RB-3.44 keeper44 code; confirm.

OWNER RULINGS (CANON)
R1 (4 Dec 2026) Keeper Zone at the snap: offensive and defensive players may line up inside a Keeper Zone at a scrimmage or snap40. The Keeper Zone residence clock (rulebook/zone_residence.py: attacker zone_residence, defender zone_unmarked, 5 s, marked within 5 m) does not start until the snap hold ends (snap travelled 5 m or touched). Lead correction: the RB-3.43 block wrongly said defensive field players must stay out of their own zone; they may be in it, and the residence rule is the only limit.
R2 (5 Dec 2026) Snap hold amended: the hold now restricts only the neutral zone. No player, offence or defence, may enter or cross the neutral zone before the snap, or after it until the snap has travelled 5 m or been touched. Movement anywhere else is free before and during the snap (the offence also stays behind its formation line before the snap, as today).
R3 (5 Dec 2026) Snap lane: at the instant the snap is initiated, no offensive player other than the snapper and the designated receiver may be inside the snap lane (the existing corridor).
R4 Plays without pre-snap movement snap immediately at the formation, exactly as today; a play may call a pre-snap phase (the play clock keeps running during it).
Implement R2 and R3 as rule checks (violations recorded with the existing pre-snap/offside handling) and report how often they fire in the lab (should be zero for authored plays). R1 and R2 change full-match play (players are no longer pinned during the snap outside the neutral zone).

ENGINE TASKS
1. zone_residence.residence(): a player's residence start is never earlier than the live time at which the current snap hold ended (restarts with a formation); no residence time accrues during the hold. Tosses and live play unchanged.
2. Snap hold per R2: replace the pin-everyone hold with the neutral-zone restriction (before the snap and until the hold condition is met). Snap-lane check per R3.
3. Remove the RB-3.43 departure that shifted defenders laterally out of the Keeper Zone at the attacking 20 m and 10 m spots: defenders take their man-on-man spot (neutral-zone edge + 0.5 m on the man's y) even inside the zone. ZONE anchors stay outside the zone.
4. DEFENSIVE DIRECTIVES MUST YIELD TO THE BALL (lead finding, run 47462314185): in MAN and ZONE the scheme directive (value 3.5) was chosen about 95% of the time even with the carrier on the defender, so tackles rarely happened (first-play tackle rate under ZONE about 0-3% vs 70-86% for FREE defence; carrier gains 40-58 m; MAN 13-58%). Make the directive NOT OFFERED (the athlete is on today's freelance defensive options) while:
   - MAN: his assigned man is the carrier, or the carrier is within 5 m of him;
   - ZONE: the carrier is within 12.5 m of his anchor, or he is the nearest defender to the carrier;
   - both: the ball is loose, or a pass is in flight to a player within 5 m of him.
   The directive returns when the condition clears (MAN binding unchanged). Report offer/decline counts.
5. lab.yml: install numpy==2.5.3 and openpyxl==3.1.5 in EVERY job including collect (run 47462314185's collect failed on a missing numpy).

LAB CHANGES (owner, 4-5 Dec 2026)
A. VERT: removed at R-opp10. At R-opp20 the 21 m end trigger fired at the snap (VERT equalled FREE); there, end VERT at 1 m from the end line instead (Keeper Zone residence applies after the hold). Other spots unchanged.
B. JET at R-opp10 only (new offensive play):
 - Formation BUNCH-5/4 as before. Jet man = the widest strong-side player (y = 63, or 37 in the mirror).
 - Pre-snap motion: the jet man runs laterally across the formation toward and past y = 50, about 3 m behind the ball line (between the snapper and the receiver), at full effort through his own acceleration, never entering the neutral zone. The offence times the snap so that at snap initiation he is just outside the snap lane (lane half-width + 0.5 m from y = 50) and behind the line; he crosses in front of the receiver after the snap is away. Everyone else holds his formation spot before the snap.
 - Snap: unchanged (straight back to the receiver).
 - Shovel pass: the receiver's directive on securing the snap is a short, soft pass (Touch-governed release speed) to the jet man, led to where he will be. If the jet man is not within 8 m or the pass is not available, the receiver falls back to freelance.
 - After the shovel: the jet man is the carrier (freelance carrier behaviour). Every other offensive field player (including the snapper, and the passer once the ball is out) takes the BLOCK directive for the carrier, with the usual end triggers (ball released by the carrier or loose, dead ball, 4 s after the catch).
 - Defence at R-opp10: FREE and MAN. Pre-snap, the MAN defender of the jet man follows him laterally (goal-side, outside the neutral zone); all other defenders hold. FREE defenders hold their alignment pre-snap.
C. Resulting cells: S40, R-own40, R-50, R-opp40, R-opp30: offence {FREE, VERT, BLOCK} x defence {FREE, MAN, ZONE}. R-opp20: offence {FREE, VERT, BLOCK} x defence {FREE, MAN}. R-opp10: offence {FREE, BLOCK, JET} x defence {FREE, MAN}. Each cell x mirror {N, M} x seeds 1-50 (same seeds in every arm). Median teams MED-A/MED-B with the 10 ft generic Keeper. Horizon: the whole drive, cap 40 s.
D. Measures: as RB-3.43 (first-play metres and end reason; drive points, method/band, end reason, tackles, metres, time, passes, interceptions, arrows, freezes; directive offers/declines), plus for JET: motion distance and snap timing, shovel attempted / completed / intercepted / dropped, jet carrier metres and outcome, and any R2/R3 violations.

GATES
a) Full suite; b) legacy rows; c) no-tactics references: R1/R2 change full-match play, so record new references for FINAL2_K10 (and any others affected) and report old vs new; d) determinism 1 vs 4 lanes; e) tests: a defender starting inside his own zone at R-opp10 accrues no residence time during the hold and is fouled only after 5 s unmarked live time after it (and an attacker likewise); entering the neutral zone before the snap or before the hold condition is flagged, movement elsewhere is allowed; an offensive player other than snapper/receiver in the lane at snap initiation is flagged; formation spots at R-opp20/R-opp10 equal the man-on-man spots; JET motion is legal in both mirrors and the jet man is outside the lane at snap initiation; directives are not offered under the task 4 conditions; f) local pilot: R-50 all arms and R-opp10 all arms, seeds 1-2 per mirror, with the JET measures and CPU s per drive.

DELIVERY
1. Push codex/rb-3-43ab (code, tests, pilot, checkpoint audit/native/HP-002_RB343AB_CHECKPOINT.md).
2. Start the lab by pushing the same commit to codex/lab-run-43-2; report the run id. Do not interpret the results.
3. Report: OWNER BRIEFING, gates, new references, pilot, run id, and any departure from this specification with the reason.
