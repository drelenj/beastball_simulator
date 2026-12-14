RB-3.50a — Playbook v2.2 phase 1: naming, 11 offensive formations, 4 defensive fronts, and the capabilities they need

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

ATLAS FRAME (unchanged)
Coaches read public state only; everything recorded and deterministic; canon holds with FREE fallback; coach quality from Offence/Defence ratings, built at 100.

SOURCE
Owner-supplied "Beastball 13v13 Field Manual V2.2" (playbook designer's plain-English specification) at audit/native/atlas/Beastball-Playbook-v2.2.pdf on branch claude/hp002-audit. Read it from there. This block uses pages 2–9, 12, 15, 18, 21, 24, 27, 30, 33, 36, 39 (standards, defensive fronts, formation sheets) and 43 (builder handoff). Tables govern placements. Where the engine cannot do what a page asks, implement the nearest legal version, label it, and list it; do not invent behaviour beyond the page.

OWNER NAMING CONVENTION (14 Dec 2026)
Offensive name = alignment number XY + spacing + concept (e.g. "54 Trips Flood"). X = attackers left of the snap lane, Y = right, from the offence's view facing the goal it attacks; S and R are in the lane, so X + Y = 9; the higher number is the strong side; 45/54 and 36/63 are mirrors. Labels: S, R, K, Ar; the nine others A–J (no I), strong side inside to outside, then weak side inside to outside. Defenders 1–11 by initial mark (1 S, 2 R, 3… A…). Defensive name = front (near-middle-deep counts) + name + call (e.g. "4-4-3 Anchor Match"). Rename existing entries: BUNCH → 45/54 Bunch, SPREAD → 45/54 Spread (its v2.2 spacing table governs; if it differs from today's, report both), TRIPS → 45/54 Trips, the current man-aligned SET → "10-1-0 Set" (page 96). OPEN stays OPEN. Left/right must be computed from the attack direction so "45" means the same picture for both teams.

BASE
codex/rb-3-50a from codex/rb-3-49e @ 8fe9efa9ab647af2c813344e93bb22759c838827. All existing references unchanged (the rename is presentational: identical behaviour under existing configs, or new configs only).

LEAD FINDINGS ON RB-3.49e (codex/rb-3-49e @ 8fe9efa)
Verified: FINAL4_K10_ATLAS_EB3 seed 1 50–122, trace 962f267d… replays identically; SET 6/9 m depths are gated to playbook4 (PC4) only.
- EB3 both adaptive on prior v3 (soak 49311696241): points 78.3 per team-game (EB 66.5), possessions 113.5, scoring attempts 44.3, handoffs 10.2; formations TRIPS 34%, OPEN 34%, SPREAD 23%, BUNCH 9%; defence SET 70% / OPEN 30%, FREE 73% / MAN 26%.
- PC4 random (soak 49311671244): points 95.2. Play reward relative to the mean (± se): S10 Stretch Counter −0.33 (54) / −0.40 (45); S9 Levels Return −0.19 (45) / +0.05 (54) — check the 45 mirror; Set Exchange −0.23, Set Robber −0.22, Set Switch −0.13 (all better for the defence than MAN −0.16 except Switch; FREE −0.33 best); Set Cloud +0.01; Set Grid +0.24; ZONE_DROP +0.59.

TASK 0 — Prior v4. Build the league table from the lead's PC4 soak (soak-results/FINAL4_K10_PC4-49311671244, all 210 games), commit as prior v4 with source run id and N0 per side; config FINAL4_K10_ATLAS_EB4 = both adaptive on prior v4 with the playbook4 entries legal. Pin it. Also report whether 45 and 54 Bunch Levels Return are exact mirrors (assignments and landmarks).

TASKS (new switch `playbook22`)
1. Offensive formations: all eleven sheets — 45/54 Bunch, Spread, Trips, Stack, Split (pp. 9, 12, 15, 18, 21) and 36/63 Bunch, Spread, Trips, Stack, Split, Twin (pp. 24, 27, 30, 33, 36, 39) — with every lettered player's y and depth behind the line from the tables, and each sheet's timed runner.
2. Capabilities the formations need (page 43 builder decisions; build these, test each):
   a) staggered starting depths per player;
   b) role-bound timed-runner selection (the runner named on each sheet, not a fixed lane);
   c) snap-40 versions (R at 10 m; staging and motion where the page allows);
   d) legality at alignment: snap lane, neutral zone, y 5–95, and the page-2 movement rule (stage 2 m behind R where space allows, aim for y 55/45 at snap initiation, cross behind R only after the snap; otherwise stationary start or cancel).
3. Defensive fronts (pp. 5–8): 4-4-3 Anchor Match and 5-3-3 Tilt Lock (against 45/54), 4-4-3 Hinge Carry and 5-3-3 Over Match (against 36/63), with every defender's y for both mirrors, depth beyond the line (6/10/15 m; snap-40 21/25/30), and each card's Assignments / First read / Counter & exit / K-Ar as the front's general call. Page-3 rules: CHECK family (the defence chooses BASE or STRENGTH blind; the geometry then follows the visible offensive family and mirror — this is the only use of the visible formation in this block), CHECK short (row compression near the end line, with the 10 m example on page 3), contact and Keeper-Zone rules. The Tight width check against Bunch is a coach adjustment after seeing the formation: leave it for the pre-snap block. 5-3-3 Over Match's pattern-match exchange (page 4) needs delayed pair exchanges: in this block run Over Match's geometry and initial marks with man tracking and no exchanges, labelled "Over (no exchange)"; the exchange protocol comes in a later block.
4. Calls. Offence call = (formation, play, mirror) where the play is any existing play legal from that formation by role slot (list the legal pairs; the v2.2 concepts come in phase 2). Defence call = (posture BASE/STRENGTH or the legacy 10-1-0 Set or OPEN, scheme, Archer plan); fronts carry their own general call as the scheme; the legacy alignments keep FREE/MAN/zones.
5. Config FINAL4_K10_PC5 = random calls over everything above (for the lead's league-table soak). Pin it.
6. Zone pursuit (lead behavioural default, new switch `zone_pursuit`, on in PC5 only). Your RB-3.49e diagnosis shows zone defenders holding their anchors 71–74% of the time after the carrier is past the line, first-row breakthrough at 3.6–3.9 s and ~19–20 m, and 5 of 8 / 11 of 17 in-zone catches unclaimed. Rule for every zone-family scheme (Grid, Drop, and the zone parts of fronts): a zone defender releases his anchor and fits the carrier as soon as he believes the carrier will enter his zone before any teammate whose zone the carrier is in can reach him, and a receiver who enters a zone is claimed by that zone's owner until he leaves it or the ball is thrown elsewhere. Beliefs only; same rule for every defender; report anchor-holding share, breakthrough time/distance and unclaimed in-zone catches before/after in the d) sample.
7. Telemetry: formation, mirror, posture, resolved front, staging outcome (staged / stationary / cancelled) and any legality fallback per call.

GATES
a) Full suite; b) all existing references unchanged; c) unit tests: each of the 11 formations aligns to its table on both mirrors for both attack directions; staggered depths; timed runner per sheet; snap-40 alignments; each front's coordinates on both mirrors incl. snap-40 depths and the CHECK-short compression at 10 m (6.33 / 7.67 / 9 m); BASE/STRENGTH resolves to the right front for each family; naming round-trips (45 vs 54 from both attack directions); d) 4-game sample (Garvian–Ala seeds 1–4) on FINAL4_K10_PC5: calls by formation, front and play per team-game, staging outcomes, fallbacks by reason, scores; e) determinism 1 vs 4 lanes; f) no hang.

DELIVERY
Push codex/rb-3-50a with checkpoint; gate table, d) numbers, every place the engine could not follow the manual (page, what was asked, what was built), the N0 per side for prior v4, and the EB4 and PC5 seed-1 references. Facts first; proposals in their own section.
