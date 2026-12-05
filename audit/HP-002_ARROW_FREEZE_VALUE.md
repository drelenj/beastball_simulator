# Value of a spent arrow and freeze, from the paired lab runs (Claude, 5 Dec 2026)

Same 5,500 drives (all cells except JET, same seeds) in run 47547853253 (Archer holds: 0 arrows) and run
47556148165 (Archer spends with a one-drive budget horizon). Change in the attacking team's drive points, divided by
the defending Archer's activity in the active run. Counts only the attacking drive's points (not the value of the
defence's next possession after a freeze turnover), so these are lower bounds on the Archer's value.

| Start | Drive points change | Arrows | Freezes (carrier) | Per arrow | Per freeze | Per freeze point |
|---|---:|---:|---:|---:|---:|---:|
| All | -0.179 +/- 0.019 | 0.76 | 0.32 (0.19) | -0.24 +/- 0.03 | -0.55 +/- 0.06 | -0.35 +/- 0.04 |
| Snap-40 | -0.287 +/- 0.058 | 1.02 | 0.44 (0.27) | -0.28 | -0.66 | -0.40 |
| Own 40 | -0.301 +/- 0.047 | 0.98 | 0.42 (0.28) | -0.31 | -0.72 | -0.43 |
| 50 | -0.179 +/- 0.048 | 0.90 | 0.39 (0.24) | -0.20 | -0.46 | -0.29 |
| Opp 40 | -0.141 +/- 0.047 | 0.78 | 0.33 (0.17) | -0.18 | -0.43 | -0.28 |
| Opp 30 | -0.108 +/- 0.048 | 0.60 | 0.27 (0.14) | -0.18 | -0.40 | -0.26 |
| Opp 20 | -0.050 +/- 0.039 | 0.37 | 0.17 (0.07) | -0.14 | -0.30 | -0.21 |
| Opp 10 | -0.100 +/- 0.045 | 0.20 | 0.08 (0.04) | (noisy) | (noisy) | (noisy) |

Within the active run (descriptive): drives with a carrier freeze scored 0.44 points, drives with no freeze 1.13,
drives with only off-ball freezes 1.16. A carrier freeze is worth about 0.7 points to the defence; an off-ball freeze
about nothing (matches DRILL v2: +0.14 per carrier strike attempt, -0.008 per off-ball strike).

Revision of the lead's earlier reading of the Archer's pacing: in points, a freeze point is worth about 0.35 (carrier
freeze about 0.7 for 2 points). The early-period price (about 1.16 hand units per point; a carrier strike's hand
ceiling of 3 corresponds to about 0.7 points, so about 0.27 points per point) is roughly in line with that, not
grossly inflated. The back-loading is therefore close to rational patience given today's values; the end-of-period
off-ball dump costs nothing because unused points expire. The earlier 'miscalibrated' claim (based on DRILL's
0.03-0.07 V_ref) is withdrawn.
