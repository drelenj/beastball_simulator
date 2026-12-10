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
