RB-3.43 — Plays layer v0 and the start-of-drive tactics lab (median players, tactics as the only variable)

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly; never claim ACCEPTED. Report starts with an OWNER BRIEFING in plain English: 1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action; then evidence. Do not judge which tactic is better; report numbers with standard errors.
Standing principles: internal realism; any change to a cognitive or physical ability applies to all athletes scaled by ability (no position-only constants); decision ratings measure decision QUALITY. Plays are team (coach) choices: they set formation spots and post-snap jobs; athletes still perceive and decide through PRISM, and every directive is executed as an option through the existing Menu (prism_core.Menu.choose), never by moving players directly after the snap. Canon in force: 11 field players + Keeper + Archer per side; scrimmage formation rules in native/rulebook/formation.py (snapper at the spot on y = 50, receiver 5 m behind (10 m on snap40), offence at least 1 m behind the ball line, defence outside the neutral zone (5 m; 20 m on snap40) by 0.5 m, clear snap corridor, snap hold 5 m); 3 tackles; 30 s play clock; Keeper Zone radius 20 m (defensive field players must stay out of their own zone); Archer budget unchanged.

BASE
codex/rb-3-43-plays0 from codex/rb-3-42b-refit @ 66434d43bd75c2ab932dd6affdf7dfd9eb641a84. Baseline config FINAL2. With no play/scheme installed every config must stay bit-identical (FINAL2 Garvian-Ala s1 57-117 trace 06cf5d64f966b8f96843b039a9a6bc4b38ba6a0616d3e4620107488122816c13).

WHY
DRILL v2 and Neon's review found the engine has no plays: off-ball attackers aim at a ball-relative support spot (cognition.py ~505-509) and off-ball defenders mark a ball-relative point blended toward the carrier (~510-521); nobody runs a route or guards a man. The owner has specified the first, most basic plays, measured at the start of a drive with identical median players on both sides, so tactics are the only variable.

PART A — PLAY LAYER (runtime tactic slots on the port, NOT config, so oracle snapshots restore; snapshot.restore rejects config changes)
A1 Slots: port.tactics[team] = (offence_play, defence_scheme) or None. None = today's behaviour exactly. The play applies at every scrimmage and snap40 of that team's drive (re-bound at each formation); tosses are unchanged. Own-team play directives may be put on AthleteView; nothing about the opponent's play.
A2 Formation hook: extend rulebook/formation.form() (the receiver_designation hook is the model) so an installed play/scheme supplies the spots for non-snapper, non-receiver players, after which the existing legality rules (offence 1 m behind, defence outside the zone, corridor clear) still apply unchanged and must leave the requested spots untouched (test it).
A3 Directive execution: in cognition, an athlete with an active directive gets the directive as a menu option (value high enough that it is the policy's choice at rating 0.70 when nothing urgent competes; report the value used and how often it is not chosen). Directives end on the first of the end triggers below, then the athlete is on today's freelance behaviour for the rest of the play.

PART B — THE PLAYS (owner specification, 4 Dec 2026; lead defaults marked LD)
Offence formation BUNCH-5/4 (all offensive plays): snapper and receiver per canon on y = 50. The other 9 field players at the closest legal distance behind the ball line (1 m). Strong side 5 players starting at y = 55 going outward, weak side 4 starting at y = 45 going outward, lateral spacing 2.0 m (LD): strong 55/57/59/61/63, weak 45/43/41/39. Mirror M = strong side at y < 50 (45/43/41/39/37 and 55/57/59/61). The same formation at the attacking 10 m (goal-line case).
Offence plays (post-snap):
 - VERT (all verticals): every non-carrier field attacker (including the snapper) runs straight toward the attacked end line on his own y, full effort.
 - BLOCK (all blocking): every non-carrier field attacker blocks for the carrier using the existing block intent (cognition_rb3 ~868-910: engage the nearest threat to the carrier), legal contact band only.
 - FREE (control): the same BUNCH-5/4 formation, then today's freelance behaviour.
 Offence end triggers (LD): the carrier releases the ball (pass or shot) or the ball is loose; a dead ball; 4.0 s after the snap hold ends; for VERT also reaching 21 m from the attacked end line. Carrier: always today's PRISM carrier behaviour.
Defence alignment (all schemes): man-on-man at the line: each defender bound to one attacker by minimum total lateral distance at the formation (field players only; Keeper and Archer unchanged), placed at the neutral-zone edge + 0.5 m on his man's y. The snapper's man and the receiver's man share y = 50: the receiver's man 1.5 m deeper (LD).
Defence schemes (post-snap):
 - MAN: each defender's mark target is his man: aim goal-side of the man by 2 m (LD) on the line from the man to the defended goal centre. When his man is the carrier he uses today's pursuit/press/tackle options; he may also take today's press option when the carrier is within 5 m of him (help, LD). Binding lasts the whole play.
 - ZONE (not at the attacking 20 m and 10 m spots; man only there): at the snap each defender drops to a zone anchor. Anchors: 3 rows of 4 / 4 / 3 (LD); rows at 1/4, 1/2 and 3/4 of the depth from the neutral-zone edge to the Keeper Zone arc + 1 m (21 m from the defended goal centre); lanes equally spaced across the field (4: y = 12.5/37.5/62.5/87.5; 3: y = 16.7/50/83.3). Anchors projected outside the own Keeper Zone. Defenders assigned to anchors by minimum total distance at the snap. Behaviour: hold the anchor; mark the attacker nearest the anchor within 10 m (goal-side 2 m); today's press when the carrier is within 12.5 m of the anchor or he is the nearest defender to the carrier.
 - FREE (control): the same man-on-man alignment, then today's freelance defence.
Keepers and Archers: today's FINAL2 behaviour in every arm.

PART C — MEDIAN TEAMS
From audit/native/soak/ratings-0.4.xlsx (sha 47b48af7...): one median NBL field player (median of every rating and body measurement over all NBL field players), one median Keeper (over Keepers), one median Archer (over Archers). Team MED-A and MED-B: 11 identical median field players + median Keeper + median Archer, distinct ids. Report the median values. No substitutions needed (single drives).

PART D — SCENARIOS (all tackle count 0, fresh 30 s play clock, period 1 at 60 s game time, score 0-0; spots are metres from the attacking team's own end line x_own)
 S40: snap40 restart (canon: own 40 m, receiver 10 m, neutral zone 20 m).
 R-own40: regular scrimmage at own 40 m.   R-50: at 50 m.
 R-opp40, R-opp30, R-opp20, R-opp10: regular scrimmage 40 / 30 / 20 / 10 m from the attacked end line.
Start state: author with native/oracle/scenes.py (true-state scene) a dead-ball restart of the right kind at the spot with the attacking team in possession; players anywhere legal before formation; then the formation hook places everyone. Prove legality in tests.
Arms per scenario: offence {FREE, VERT, BLOCK} x defence {FREE, MAN, ZONE} (ZONE omitted at R-opp20 and R-opp10) x mirror {N, M}. Seeds 1-50 per mirror (100 drives per cell), the SAME seeds in every arm (common random numbers). Total 5 x 9 + 2 x 6 = 57 cells x 100 = 5,700 drives.
Horizon: the whole drive (until the possession ends: score, turnover incl. third tackle, play-clock expiry), cap 40 s game time.

PART E — MEASURES (per drive, raw records kept)
First play (snap to the first dead ball or possession end): metres gained (ball spot at the dead ball, or at the end event, minus the line; toward the attacked goal positive), end reason (tackle, score + method/band, interception, out of bounds, fumble, other turnover), time from snap, passes, Archer arrows/freezes, whether each directive was chosen and how it ended.
Drive: points and method/band, end reason, tackles used, total metres (end spot minus start), time used, passes, interceptions, arrows, freezes.
Tables per scenario x offence x defence: mean and SE (over seeds, mirrors pooled; plus per mirror) of first-play metres, drive points, score rate, carry-goal rate, turnover rate by type; paired differences vs FREE/FREE with paired SE.

PART F — RUN ON GITHUB ACTIONS
Add .github/workflows/lab.yml modelled on drill.yml: push trigger codex/lab-run-** and workflow_dispatch; preflight (FINAL2 57-117 trace 06cf5d64...); matrix 20 jobs x 4 lanes, deterministic sharding by (scenario, arm, mirror, seed), resumable; a collect job committing raw records + RESULTS-43.md to lab-results/<run_id>.

GATES
a) Full suite; b) legacy hash rows; c) FINAL2 57-117 / C6A 97-112 / C6B 41-117 / D2H 59-125 / D2P 83-148 identities unchanged with no tactics installed; d) determinism: same scenario + arm + seed -> identical hashes on 1 vs 4 lanes; e) formation legality tests for BUNCH-5/4 both mirrors at every scenario and for the defensive alignment; f) directive tests: VERT runners hold their y until a trigger, BLOCK targets the nearest threat, MAN binding is one-to-one, ZONE anchors are outside the own Keeper Zone; g) local pilot: R-50 and R-opp20, all arms, seeds 1-2 per mirror; report CPU s per drive and projected runner hours.

DELIVERY
1. Push codex/rb-3-43-plays0 (code, tests, median roster, pilot, checkpoint audit/native/HP-002_RB343_CHECKPOINT.md).
2. Start the run by pushing the same commit to codex/lab-run-43-1; report the run id. Do not interpret the results.
3. Report: OWNER BRIEFING, gates, pilot, run id, the median player values, and every place you departed from this specification with the reason.
