# Archer timing within a period (Claude, 5 Dec 2026)

Six full league games on codex/rb-3-43d @ 72bd717 (FINAL2_K10, 10 ft Keepers, RB-3.43ab rules, full-match
period horizon), soak schedule games r000-r002 seeds 1-2, event logs. 48 Archer-periods.

| Minute | Arrows | Carrier freezes | Off-ball freezes | Median ball distance to nearest end |
|---|---:|---:|---:|---:|
| 0-1 | 0.00 | 0.00 | 0.00 | - |
| 1-2 | 0.02 | 0.00 | 0.02 | 1 m |
| 2-3 | 0.10 | 0.04 | 0.00 | 4 m |
| 3-4 | 0.12 | 0.06 | 0.02 | 12 m |
| 4-5 | 0.33 | 0.12 | 0.02 | 20 m |
| 5-6 | 0.54 | 0.31 | 0.04 | 22 m |
| 6-7 | 0.71 | 0.27 | 0.02 | 28 m |
| 7-8 | 1.27 | 0.42 | 0.06 | 33 m |
| 8-9 | 1.17 | 0.48 | 0.00 | 37 m |
| 9-10 | 0.98 | 0.15 | 0.35 | 29 m |
Per Archer-period: 5.25 arrows, 2.40 freezes. Freeze points left at period end: 0 in 19, 1 in 25, 2 in 1, 3 in 3
(mean 0.75 of 5).

Reading: strongly back-loaded. First 4 minutes: 0.24 arrows (5% of the period's arrows), and then only with the
ball within a few metres of goal. Last 3 minutes: 3.4 arrows (65%). In the final minute the Archer dumps the rest
of his budget on off-ball players (0.35 off-ball freezes, worth about nothing per DRILL v2). He spends almost all of
the budget, but late. Cause: blitz_archery.shadow_price = 1.5 x (1 - points / (0.45 x remaining_ms / mean
possession ms)); about 1.16 per point with 9 minutes left (a carrier freeze must clear about 2.3 against a value
ceiling of 3), falling to 0 in the last ~2 minutes.
