# HP-002 · RB-3.47 review (VALUE-1A/1B)

Lead: Claude · 10 Dec 2026 · codex/rb-3-47 @ 2b1d829 · soaks 48469720157 (V1) and 48469733301 (V1SL), 210/210 each

Verified: both references replay exactly (V1 56–36, V1SL 46–45); code follows the block.

League, per team-game vs FINAL3_K10 (90.9 points, 117.7 possessions): V1 52.6 points and 84.0 possessions; V1SL 52.9 and 83.5. Passes −31% / −32%, handoffs −70% / −68%, carry attempts ≈ +46, tackles made +14–16, play-clock turnovers doubled, fumbles +7, save rate 40.8%, parity slope 4.5 → 1.1. Not acceptable.

Purpose measures (2 games each, same pairings): passes 102 → 43 (V1) / 40 (V1SL) per team-game, handoffs 197 → 44 / 60; but 59–62% of the remaining passes go sideways or back (25% before).

Cause (carrier menus, one period, menus.py): mixed scales remain (carry_lane_gap unconverted, median 1.87, wins 51% of decisions); retain valued as the current spot with no time cost (1.01, wins 34%); a plain carry undervalued (0.46) because contact is scored as a certain tackle. The value table itself is sound. These are gaps in the lead's RB-3.47 design (it allowed unconverted options and gave holding no time cost), not implementation errors. Correction: RB-3.47a.
