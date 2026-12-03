# FINAL2 league soak (210 games, GitHub Actions run 47190760661, branch soak-results/FINAL2-47190760661 @ 1f78f5c)

Engine claude/soak-actions (= codex/blitz-1-data 7360932 + soak runner); FINAL2 = E1 + Archer rebuild + C4 + C5. Preflight reproduced 57-117 / 06cf5d64 on GitHub runners. 210 finished, 0 failed.

```
games 210  team-games 420  statuses Counter({'final': 210})

| Per team per game | mean | median | SD | P10 | P90 |
|---|---|---|---|---|---|
| Points | 89.1 | 90.0 | 22.6 | 59.0 | 118.1 |
| Possessions | 120.0 | 120.0 | 6.9 | 112.0 | 129.0 |
| Possessions ending in attempt (%) | 35.7 | 35.7 | 6.3 | 27.3 | 44.0 |
| Points from carry | 14.8 | 14.0 | 11.4 | 0.0 | 28.0 |
| Points from throw_2 | 2.3 | 2.0 | 2.1 | 0.0 | 6.0 |
| Points from throw_3 | 34.0 | 33.0 | 10.1 | 21.0 | 48.0 |
| Points from throw_4 | 37.0 | 36.0 | 13.7 | 20.0 | 56.0 |
| Points from half_goal | 0.2 | 0.0 | 0.4 | 0.0 | 1.0 |
| Points from full_goal_award | 0.1 | 0.0 | 0.5 | 0.0 | 0.0 |
| Points from own | 0.7 | 0.0 | 1.2 | 0.0 | 2.0 |
| Carry goals | 2.1 | 2.0 | 1.6 | 0.0 | 4.0 |
| Stretch attempts | 0.8 | 1.0 | 1.0 | 0.0 | 2.0 |
| Turnovers (all) | 118.0 | 118.0 | 6.8 | 110.0 | 127.0 |
| Turnovers: interception | 27.1 | 27.0 | 6.4 | 19.0 | 36.0 |
| Turnovers: out_of_bounds | 27.8 | 27.0 | 5.5 | 21.0 | 35.0 |
| Turnovers: fumble | 5.1 | 5.0 | 1.4 | 3.0 | 7.0 |
| Turnovers: strip | 1.8 | 2.0 | 1.3 | 0.0 | 4.0 |
| Turnovers: tackle | 7.8 | 8.0 | 2.9 | 4.0 | 12.0 |
| Turnovers: zone_violation | 4.1 | 4.0 | 1.9 | 2.0 | 7.0 |
| Turnovers: play_clock | 5.8 | 6.0 | 2.5 | 3.0 | 9.0 |
| Passes attempted | 260.8 | 261.0 | 18.7 | 237.0 | 284.0 |
| Pass completion (%) | 80.8 | 80.9 | 3.0 | 76.8 | 84.5 |
| Drops | 11.2 | 11.0 | 5.0 | 4.0 | 17.1 |
| Keeper save rate (% shots faced) | 22.5 | 22.2 | 6.7 | 14.3 | 31.0 |
| Shots faced | 46.1 | 45.0 | 9.2 | 35.0 | 58.0 |
| Tackles made | 74.7 | 75.0 | 9.2 | 63.0 | 87.0 |
| Tackles attempted | 274.6 | 275.5 | 39.9 | 225.9 | 323.1 |

Median absolute margin 27.0; within 5: 9.5%; within 10: 22.9%
Margin vs minutes-weighted OVR 0.422 gap: slope 4.61 points per OVR point, r 0.60; stronger side won 77% of 164 games with gap >= 1
  gap 0-1: n 46, mean margin for stronger side 4.3, stronger won 52%
  gap 1-2: n 28, mean margin for stronger side 2.8, stronger won 61%
  gap 2-3: n 28, mean margin for stronger side 9.9, stronger won 71%
  gap 3-5: n 41, mean margin for stronger side 15.0, stronger won 63%
  gap 5-99: n 67, mean margin for stronger side 41.0, stronger won 96%

Strength range (team-games): 77.2 - 89.7
```

Extra (lead): gap 5-7 n 31 margin +52.4 won 100%; 7-10 n 32 +33.0 won 94%; 10+ n 4 +16.0 won 75%.
Best records over the 200 league games: Ala Apex 15-1, Guunlekia Serpents 13-1, Ala Marauders 14-2, Moonhawks 12-4;
worst Ashkara 2-12, Ndumba 2-14, Bibi Nupi 2-14. Archer: 23.0 arrows and 9.7 freezes per team per game.
Paired vs E1 (77 common games): possessions +1.5 +/- 1.1, points -2.5 +/- 2.1, absolute margin -1.2 +/- 3.5 (Archer
rebuild neutral on league outcomes). Paired vs A6 (78): possessions -39.7 +/- 1.0, points -10.7 +/- 2.2.
