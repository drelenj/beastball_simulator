# HP-002 · RB-3.47 review (VALUE-1A/1B)

Lead: Claude · 10 Dec 2026 · codex/rb-3-47 @ 2b1d829 · soaks 48469720157 (V1) and 48469733301 (V1SL), 210/210 each

Verified: both references replay exactly (V1 56–36, V1SL 46–45); code follows the block.

League, per team-game vs FINAL3_K10 (90.9 points, 117.7 possessions): V1 52.6 points and 84.0 possessions; V1SL 52.9 and 83.5. Passes −31% / −32%, handoffs −70% / −68%, carry attempts ≈ +46, tackles made +14–16, play-clock turnovers doubled, fumbles +7, save rate 40.8%, parity slope 4.5 → 1.1. Not acceptable.

Purpose measures (2 games each, same pairings): passes 102 → 43 (V1) / 40 (V1SL) per team-game, handoffs 197 → 44 / 60; but 59–62% of the remaining passes go sideways or back (25% before).

Cause (carrier menus, one period, menus.py): mixed scales remain (carry_lane_gap unconverted, median 1.87, wins 51% of decisions); retain valued as the current spot with no time cost (1.01, wins 34%); a plain carry undervalued (0.46) because contact is scored as a certain tackle. The value table itself is sound. These are gaps in the lead's RB-3.47 design (it allowed unconverted options and gave holding no time cost), not implementation errors. Correction: RB-3.47a.

## RB-3.47a (codex/rb-3-47a @ 12f0ec7), lead check 10 Dec 2026
- References replay exactly (V1 39–74, V1SL 64–59). Scale fix works: one period's carrier menus hold carry-type options at 0.7–1.3 points, no unconverted option dominates; retain chosen 29% (FINAL3_K10 26%). Shooting, when offered, is the top value 17–19% of the time (26% today).
- Soaks 48513545096 (V1) and 48513563961 (V1SL), 210/210 each, per team-game vs FINAL3_K10: points 55.7 / 54.8; possessions +11; passes +82 / +80 (+33%); handoffs −86 / −81; interception turnovers +13; tackle turnovers +5; zone turnovers +3.5; attempt share 31.7% / 31.2% (40.5%); play-clock turnovers −1.3; parity slope 2.4.
- Purpose (2 games each): passes 176 / 163 per team-game, handoffs 84 / 89, pass gain median 4.6 / 4.4 m, passes improving the spot 37% / 31% (today 51%).
- Cause measured (calib.py, two periods): chosen passes predicted P(intercepted) 0.002 and P(complete) 0.981; observed of 136 releases: 50% to target, 20% other teammate, 24% intercepted, 7% out. The interception ramp was never calibrated. Next: RB-3.47b (fit outcome odds from measured outcomes; one round of value-table refit).

## RB-3.47b (codex/rb-3-47b @ 01f654d), lead check 10 Dec 2026
- Calibration: the lead's gate (±3 pp per decile, n ≥ 50) was set inside sampling noise (n ≈ 176 per pass decile → SE ≈ 3.7 pp). Most misses are noise; the real miss is the top target-catch decile (62% predicted, 73% observed), on the cautious side. The contact scenario gate was also wrong: contact can be worth less than a certain tackle because it can end in a fumble or strip. Both gate errors are the lead's.
- Soak FINAL3_K10_V2 (run 48560896975, 210/210), per team-game vs FINAL3_K10: points 166.7 (+75.8); possessions 146.6 (+28.9); attempt share 53.8% (+13.3 pp); carry points −12.7; handoffs −48; interception turnovers +8.7; tackle turnovers −3.9; play-clock turnovers −3.0; parity slope 8.7; games within 5 6.7%. Outside canon.
- Purpose (2 games): passes now purposeful (132 per team-game, median gain 11.8 m, 19% sideways or back, 8% sideways with 10+ m open; 51% improve the spot). Handoffs still circulate (136, 90% sideways or back): fitted handoff failure is 5 in 28,174, so a sideways handoff costs nothing.
- Cause of the scoring swing: the refitted table (from V1's low-scoring games) halves spot values (pooled 0.46 vs 0.82; tc0 10–30 m 0.67–0.81 vs 1.33–1.37) while shots stay valued in rulebook points, so shooting dominates. One-step policy iteration oscillates: FINAL3 table → V1 undershoots; V1 table → V2 overshoots.
