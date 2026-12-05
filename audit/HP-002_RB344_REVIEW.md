# HP-002 RB-3.44 Keeper height sweep review (Claude, 5 Dec 2026)

Run 47491244684 on 6d9567b (base codex/rb-3-43-plays0), results keeper-results/47491244684 @ 87156d4. 400/400 matches
final, invariants passed. Median teams, both Keepers at height h (mass, span, reach scaled with h), median ratings.
Recomputed here from the raw records. Box save rate = saves / shots faced (historical ledger definition).
SE is seed-paired (20 seeds; 2 Keepers x 2 side orders averaged within seed).

| Height (m) | Box save % | per-match SD | SE | Points per team |
|---:|---:|---:|---:|---:|
| 2.28 | 22.2 | 7.0 | 0.88 | 87.0 |
| 2.45 | 24.0 | 6.4 | 0.58 | 87.4 |
| 2.60 | 24.9 | 5.9 | 0.62 | 85.8 |
| 2.75 | 24.4 | 6.3 | 0.75 | 80.0 |
| 2.90 | 24.0 | 6.5 | 0.71 | 81.8 |
| 3.05 | 26.6 | 6.1 | 0.79 | 81.3 |
| 3.20 | 25.8 | 5.9 | 0.54 | 83.6 |
| 3.35 | 25.9 | 6.1 | 0.79 | 81.8 |
| 3.50 | 25.8 | 6.2 | 0.75 | 78.6 |
| 3.66 | 26.6 | 5.9 | 0.65 | 79.9 |

Paired contrasts: 2.60 -> mean(2.75, 2.90) -0.73 +/- 0.58; mean(2.60-2.90) -> mean(3.05-3.66) +1.72 +/- 0.55;
mean(3.05, 3.20) -> mean(3.35-3.66) -0.09 +/- 0.43; 2.28 -> mean(3.05-3.66) +3.89 +/- 0.96 pp, points -6.0 +/- 2.1.
Overall slope about 2.6 pp per metre: height is a weak lever.

Owner definitions applied:
- Target 20%, minimum = shortest height within 1 SD (about 6-7 pp) of the target: every tested height qualifies,
  including today's 2.28 m (22.2%). Height is not needed to reach 20%.
- Target 40%: no height qualifies. The best is 26.6%, 13.4 pp short (about 2 SD). Height alone cannot reach 40%.
- Optimum (diminishing returns stop): about 3.05 m (10 ft 0 in). Gains are real up to the 3.05 m step and nil beyond
  it (-0.09 +/- 0.43 pp from 3.05-3.20 to 3.35-3.66).
