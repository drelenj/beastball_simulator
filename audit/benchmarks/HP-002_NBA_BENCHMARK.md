# HP-002 · Basketball benchmark (NBA SportVU) vs soccer and Beastball

Lead: Claude · 10 Dec 2026 · data: NBA SportVU 2015-16 sample (github.com/linouk23/NBA-Player-Movements), 8 games spread over the season: 0021500010, …091, …166, …251, …345, …428, …492 and one more (see nba_x list in nba_compare.txt); 25 fps positions of all players and the ball, no pass events.

Method (nba_purpose.py): holder = player within 3.5 ft of the ball with the ball below 9 ft, debounced to 3 consecutive frames; pass = change of holder between teammates after ≥ 5 frames without a holder and > 2 m apart; handoff = change of holder between teammates within ≤ 4 frames and < 1.5 m apart. Gain = reduction in distance to the attacked basket. Purpose features as the Beastball and Metrica probes. Top speed: league median 6.4 m/s (99.9th percentile of 1-s wall-clock windows, 64 players, 3 games); a first estimate that used game-clock time (15.4 m/s) was contaminated by dead-ball jumps and discarded. Court length 28.65 m. Inferred events: approximate, typical of SportVU pass inference.

| Passes | NBA | Soccer | Beastball |
| --- | ---: | ---: | ---: |
| Median hold, field-crossing times | 0.4 | 0.1 | 0.4 |
| Median open run ahead, s of running | 0.0 | 0.2 | 0.4 |
| Median gain toward goal, % of field | 4.5 | 2.0 | 9.0 |
| Sideways or back, all passes | 58% | 48% | 24% |
| Share of passes thrown with ≥ 0.25 s open run | 16% | 47% | 63% |
| Sideways or back when ≥ 0.25 s open run | 19% | 40% | 18% |
| Sideways or back when ≥ 0.5 s open run | 14% | 40% | 21% |
| No reachable teammate ahead | 87% | 52% | 20% |

| Handoffs | NBA (431) | Beastball (147) |
| --- | ---: | ---: |
| Receiver speed, median % of own top speed | 29% | 10% |
| Receiver at ≥ 50% of top speed | 25% | 0% |
| Receiver passing the giver at ≥ 25% of top speed | 68% | 10% |
| Receiver moving toward goal at ≥ 25% of top speed | 14% | 1% |
| Nearest defender to giver, median | 1.3 m | 1.7 m |
| Handoffs per pass | about 1 per 8 | about 2 per 1 |

Reading
- Passing: basketball, with no offside and free pass direction, is the fair comparator. When the carrier has open space ahead, NBA players pass sideways or back 14–19% of the time; Beastball 18–21%. Hold times in field-crossing units are the same (0.4). Beastball passes gain more ground. Beastball passing is in line with basketball; no passing defect on this evidence. (Overall NBA sideways share is high because half-court offence swings the ball around a point-shaped target.)
- Handoffs: NBA handoffs are exchanges on the move: two in three have the receiver passing the giver at a quarter of top speed or more. Beastball's are static (one in ten). And the NBA makes about one handoff per eight passes; Beastball about two per pass.
- Calibration for RB-3.48: only a quarter of NBA handoffs have the receiver at half his top speed, so that threshold is stricter than basketball; the defining feature is the receiver coming past the giver (≥ 25% of top speed), which two thirds of NBA handoffs show.
