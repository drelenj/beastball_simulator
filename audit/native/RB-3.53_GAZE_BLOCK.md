RB-3.53 — Gaze: athletes look where they choose, not only where they run; pitch error in match; Keeper long-ball recheck

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any physical or cognitive ability applies to all athletes scaled by ability; no position-only or role-only constants (universal human-anatomy limits that apply to every athlete are allowed and must be documented); ratings are the only knobs; cognition reads beliefs only.
Context: Python is the R&D environment for the form of the sport; the C++ engine (track CX) implements what is learned here.

LEAD REVIEW OF RB-3.52 (codex/rb-3-52 @ 0eeb037)
Accepted as diagnosis. Correction to the lead's RB-3.52 premise: shots do carry vertical error, through Touch (up to 2(1 − Touch) degrees, uniform), but it is small: ±0.60° at Touch 0.70 against a yaw SD of 1.21° at 54 m/s; PC9 vertical error P10/P90 from 60 m+ was −0.23 / +0.49 m.
Main finding: of 364 PC9 goals from 60 m+ with no Keeper contact, 308 had no delivered ball belief at the closest passage, and on 345 the Keeper faced his own net at release. core_src/match.py sets facing to the travel direction only above 0.3 m/s and keeps it on a stop; port.py centres the vision cone on that facing ("PLACEHOLDER sensor"); outside the cone only the awareness radius sees. A Keeper who retreats to his line and stops stands with his back to the field. Turning only the observer toward the field on the same frames removes every late-first-sighting case (164 → 0).
This is not a Keeper problem. Every athlete's vision is locked to his travel direction: a defender dropping into a zone, a receiver running a route away from the passer, and any player who stops after retreating cannot look back at the ball except by radar. Lead hypothesis to test here: this contributes to earlier findings such as zones conceding everywhere and the high share of loose balls won by the opponent.
Field-facing alone still leaves 60 m+ low and mid shots converting 17.5% in the lab (pitch prototype 14.5%), and untouched long goals showed a +4.5 m/s bias in the Keeper's delivered vertical ball speed against +0.5 on touched shots. Those are the next layers, measured after gaze.

BASE
codex/rb-3-53 from codex/rb-3-52 @ 0eeb037a0207de4a69d38304564e91da8fd63805. All existing references unchanged, FINAL5 included. New behaviour behind new switches.

TASK 1 — Gaze (switch `gaze`; behavioural defaults set by the lead)
a) Separate gaze from body heading for every athlete (field players, Keepers; Archers keep their platform model). Body heading follows travel as now while moving. The vision cone and occlusion are centred on gaze, not body heading.
b) Gaze may turn away from body heading within a documented anatomical limit (head plus torso; default ±110° while running at speed, widening to a full turn as speed falls toward a stand), at a documented universal head-turn rate. Reaction governs when a requested turn starts, as for other motor responses; Vision and Awareness are unchanged.
c) Each decision names an attention target from the athlete's beliefs: by default the ball (or its carrier), otherwise what his current choice depends on (his mark, a route landmark, the passer for a receiver). Gaze moves toward it within the limits. A scan that alternates targets is allowed where the existing cognition already scans; do not invent new scan logic.
d) Standing or slow (below 0.3 m/s): the body turns toward the attention target at a rate set by the athlete's own Agility, instead of keeping the last travel heading.
e) Tests: a stopped athlete with the ball behind him turns and sees it within reaction plus turn time; a receiver running a straight route away from the passer sees a pass thrown to him when it is within the gaze limit; nothing is seen through occluding bodies; mirrors; identical evidence gives identical gaze.
f) Measure, FINAL5 vs gaze: share of live time the ball is outside each athlete's cone and outside his radar, by state (carrier, receiver on route, man defender, zone defender, Keeper, loose-ball chase); first-sighting delay of passes and shots by their eventual receivers and defenders.

TASK 2 — Pitch error in match (switch `pitch_error`)
The RB-3.52 lab prototype: a second independent draw on launch elevation after Touch, the same width as yaw, from fatigue-adjusted Throw Accuracy and release speed, preserving speed. Applies to every throw (passes and shots).

TASK 3 — Keeper long-ball recheck (lab, then diagnosis)
Rerun the RB-3.52 lab grid with gaze, with gaze + pitch_error, including high-branch lobs. For every 60 m+ goal still untouched, partition as before (no belief, no believed crossing, late intent, reach) and report the delivered ball velocity bias against truth by sighting count and interval. Propose, without implementing, a fix for any perception bias found.

TASK 4 — Match sample
FINAL5_K10_PC7R vs + gaze vs + gaze + pitch_error, Garvian–Ala seeds 1–4 paired: points and possessions per team, shots by distance band with conversion, turnovers by type, completion by 5 m band, interceptions, loose balls by winner, the Task 1f vision table. Pin the two new configs (FINAL5_K10_PC7R_GZ, FINAL5_K10_PC7R_GZP).

DEFERRED
Learned outcome probabilities (they wait until the physics and perception changes settle, since each change moves them; the RB-3.52 outcome contract and held-out pairings stand). The owner's long-shot conversion profile, defensive answers and Over Match.

GATES
a) Full suite; b) existing references unchanged; c) Task 1e tests; d) Task 1f, 3 and 4 tables; e) determinism 1 vs 4 lanes; f) no hang; g) wall time per game reported.

DELIVERY
Push codex/rb-3-53 with checkpoint: gate table, tables, every anatomical constant with its source, open questions with measured distributions, seed-1 references for the two new configs. Facts first; proposals in their own section.
