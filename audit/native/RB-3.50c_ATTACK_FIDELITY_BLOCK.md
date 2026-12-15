RB-3.50c — Playbook v2.2: attack-card fidelity audit (why first reads rarely fire), prior v6

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

ATLAS FRAME (unchanged)
Coaches read public state only; everything recorded and deterministic; canon holds with FREE fallback; coach quality from Offence/Defence ratings, built at 100. Owner naming convention as in RB-3.50a. Source: Playbook V2.2 (audit/native/atlas/Beastball-Playbook-v2.2.pdf on claude/hp002-audit), teal ATTACK halves of pp. 10–41 and page 2.

LEAD FINDINGS ON RB-3.50b (codex/rb-3-50b @ efb2be2)
Verified: FINAL4_K10_PC6 seed 1 68–89, trace 2ff902a4… replays identically.
- EB5 both adaptive on prior v5 (soak 49444234207): points 83.6 per team-game (EB4 78.2), possessions 116.1, handoffs 7.9 (EB4 15.1) although READ is 22% of offence calls, tackle turnovers 5.7; formations 36 Spread 22%, 36 Split 17%, 45 Split 15%; defence 10-1-0 Set 72%, FREE 62%.
- PC6 random (soak 49444219309): points 96.0. The 22 cards average −0.30 points per play against the older plays (−0.26 ± 0.03 vs +0.04 ± 0.01 relative to the mean; 3,567 card plays). Best: Split Boot +0.04, Stack Switch −0.03, Spread Mirror −0.04, Split Wheel −0.04; worst: Bunch Wedge −0.70, Bunch Orbit −0.68, Trips Return −0.42, Bunch Mesh −0.38, Stack Screen −0.38.
- Branches over all card plays: first 26%, counter 15%, exit 56%, none 2%. By branch (absolute play reward; all plays average ≈ +0.21): first +0.16, exit −0.04, counter −0.11, none −0.91. Pressure flagged on 36% of card plays (−0.10 vs +0.04 unflagged). End reasons: release 47%, 4 s timeout 30%, dead ball 15%.
- First-read share by card is 0–6% for Trips Return, Twin Channel, Trips Glance, Stack Leak, Spread Dagger, Bunch Orbit, Bunch Sweep, Twin Relay, Spread Seam, Trips Flood (10 cards), against 61–79% for Bunch Mesh, Spread Stick, Spread Mirror, Stack Scissors, Stack Switch. A card whose first read almost never fires is either keyed to a defender behaviour that does not happen in this engine, or its condition is implemented differently from the card.

BASE
codex/rb-3-50c from codex/rb-3-50b @ efb2be2c4ca619cd22891ccf445f51886272bc18. All existing references unchanged.

TASK 0 — Prior v6. Build the league table from the lead's PC6 soak (soak-results/FINAL4_K10_PC6-49444219309, all 210 games); commit as prior v6 with source run id and N0 per side (if tau² ≤ 0 on a side, report it and cap N0 at the largest finite value seen in priors v3–v5 for that side). Config FINAL4_K10_ATLAS_EB6 = PC6's switches + both adaptive on prior v6. Pin it. Also: report why EB5 handoffs are 7.9 per team-game with READ at 22% of calls (READ give / keep / no-read counts and staging outcomes in a 2-game EB5 sample).

TASKS (diagnosis first; fixes only where the implementation departs from the card)
1. For each of the 22 cards, from the PC6 records or a fresh 4-game sample, report: how often each first-read condition in native/attack_options.py progression() is true at each handler decision; when false, what the referenced defenders were actually doing (their numbered position and velocity relative to the condition's threshold); how often the card's scripted landmarks were reached by the time of the read; how often pressure (time to contact < release time) or lateness forced the exit; and the end reason.
2. Side by side, each card's written First read / Counter & exit (quote the card) and the implemented condition and option order. Mark every place where they differ (wrong defender number, wrong mirror sign, a missing branch, a condition the card does not state, a threshold the card does not state, an order different from the card).
3. Fix only those departures (switch `playbook22_attacks_v2`, new config FINAL4_K10_PC7 = PC6 with the fixes, pinned), with a test per fix. Do not tune thresholds the card leaves open; list them instead as questions for the owner's playbook designer, each with the measured distribution that would answer it.
4. Same report for the pressure exit: the distribution of time to contact vs release time at card decisions, by card.

GATES
a) Full suite; b) all existing references unchanged; c) a test per fidelity fix; d) the task 1/2/4 tables for all 22 cards; if fixes were made, a 4-game PC7 sample (Garvian–Ala seeds 1–4) with first-read share by card before/after; 2 games on EB6: call shares; e) determinism 1 vs 4 lanes; f) no hang.

DELIVERY
Push codex/rb-3-50c with checkpoint; gate table, the tables, every departure found and fixed, open threshold questions for the designer, N0 for prior v6, and the EB6 (and PC7 if made) seed-1 references. Facts first; proposals in their own section.
