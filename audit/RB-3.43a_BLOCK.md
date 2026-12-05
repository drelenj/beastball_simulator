RB-3.43a — Keeper Zone at the snap (owner ruling) and the collect fix

ROLE AND RULES
Same as RB-3.43 (Codex builder, codex/ branches only, OWNER BRIEFING first, DESIGN COMPLETE / IMPLEMENTED / TESTED, no judgements on which tactic is better).

BASE
codex/rb-3-43a-zone from codex/rb-3-43-plays0 @ 975a5c38aa7567e7ab8cd906169734062306e54a.

OWNER RULING (CANON, 4 Dec 2026)
Offensive and defensive players may line up inside a Keeper Zone at a scrimmage or snap40. The Keeper Zone residence clock (rulebook/zone_residence.py: attacker zone_residence, defender zone_unmarked, 5 s, marked within 5 m) does not start until players can legally move after the snap, i.e. when the RB-3.10 snap hold ends (snap travelled 5 m or touched).
Lead correction: the RB-3.43 block wrongly said defensive field players must stay out of their own zone. They may be in it; the residence rule above is the only limit.

TASKS
1. zone_residence.residence(): a player's residence start is never earlier than the live time at which the current snap hold ended (for restarts with a formation); during the hold no residence time accrues. Tosses and live play unchanged.
2. Remove the RB-3.43 departure that shifted defenders laterally out of the Keeper Zone at the attacking 20 m and 10 m spots: defenders take their man-on-man spot (neutral-zone edge + 0.5 m on the man's y) even inside the zone. ZONE anchors: keep them outside the zone (they are defensive spots held for seconds; the residence rule would foul an unmarked defender there).
3. lab.yml collect job: install numpy==2.5.3 with openpyxl (the run 47462314185 collect failed on a missing numpy; the lead re-ran it from claude/lab-collect-43).
4. DEFENSIVE DIRECTIVES MUST YIELD TO THE BALL (lead finding from run 47462314185). In MAN and ZONE the scheme directive (value 3.5) is chosen about 95% of the time even when the carrier is on the defender, so tackling options rarely win: first-play tackle rate under ZONE is about 0-3% (FREE defence 70-86%) and the carrier gains 40-58 m; under MAN 13-58%. The specification intended the directive to give way, not to compete. Make the directive NOT OFFERED (the athlete is on today's freelance defensive options) while:
   - MAN: his assigned man is the carrier, or the carrier is within 5 m of him;
   - ZONE: the carrier is within 12.5 m of his anchor, or he is the nearest defender to the carrier;
   - both: the ball is loose or a pass is in flight to a player within 5 m of him (today's ball pursuit applies).
   The directive comes back when the condition clears (MAN binding unchanged). Report decline/offer counts again.
5. VERT at the attacking 20 m and 10 m: the 21 m end trigger fires at the snap there, so VERT equals FREE in those cells (identical results under common random numbers). For the goal-line cases end VERT at 1 m from the end line instead (or at the Keeper Zone residence rule, which applies once the hold ends); report it.
6. Tests: a defender starting inside his own zone at R-opp10 accrues no residence time during the hold and is fouled only after 5 s unmarked live time after the hold; an attacker likewise; formation spots at R-opp20/R-opp10 equal the man-on-man spots.

GATES
a) Full suite; b) legacy rows; c) FINAL2 57-117 / C6A / C6B / D2H / D2P identities with no tactics: report whether they change (the hold-time rule may change full-match traces; if so record new references and say so); d) determinism 1 vs 4 lanes.

DELIVERY
Push codex/rb-3-43a-zone with checkpoint; then push the same commit to codex/lab-run-43-2 to re-run the lab (only R-opp20 and R-opp10 cells need to change, but run all for one consistent set). Report run id. OWNER BRIEFING first.
