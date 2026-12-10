# HP-002 · Soccer passing benchmark vs Beastball FINAL3_K10

Lead: Claude · 10 Dec 2026 · data: Metrica Sports sample games 1–2 (github.com/metrica-sports/sample-data; 25 fps tracking of all players and ball + event data; 1,763 passes, 691 possessions) · Beastball: 4 instrumented FINAL3_K10 games (audit/native/value/games/m1–m4)

Same definitions both sides (audit/native/value/purpose.py ≡ metrica_purpose.py): open run ahead in a forward cone, nearest opponent, hold time since gaining the ball, gain toward the attacked goal (< 2 m = sideways or back), teammates reachable through an open lane (4–35 m, no opponent within 2.5 m of the line) and ahead (> 3 m).

Speed-fair units: times are converted with each sport's median top speed: soccer 7.7 m/s (Metrica game 1, 99.9th percentile of 1-s displacement, 14 players), Beastball 35.8 m/s (median field Speed rating 0.80 × 44.704 m/s). Field length 105 m vs 100 m.

| Passes | Soccer | Beastball |
| --- | ---: | ---: |
| Median hold before passing | 1.04 s (0.08 field-crossing times) | 1.16 s (0.41) |
| Median open run ahead, seconds of running | 0.22 | 0.40 |
| Median nearest defender, seconds to arrive | 0.53 | 0.22 |
| Median gain, % of field length | 2% | 9% |
| Sideways or back | 48% | 24% |
| Sideways or back when the carrier has ≥ 0.25 s of open run | 40% | 18% |
| Sideways or back when the carrier has ≥ 0.5 s of open run | 40% | 21% |
| No teammate reachable ahead of the ball | 52% | 20% |

| Beastball handoffs (no soccer equivalent) | |
| --- | ---: |
| Count, 4 games | 1,554 (≈ 194 per team-game) |
| Sideways or back | 91% |
| Median nearest defender, seconds to arrive | 0.05 |
| No teammate reachable ahead | 86% |

Reading
- By these measures Beastball's passes are more purposeful than professional soccer's: half as often sideways or back, about four times the gain, and about half as often sideways when the carrier has open space. Off-ball support leaves a reachable teammate ahead far more often than in soccer. Sideways passing is normal in a passing code; it is not by itself a defect.
- Beastball carriers hold the ball about five times longer than soccer players in field-crossing terms: they carry, as a football code should.
- The circulation is the handoffs: about 194 per team-game, nine in ten sideways or back, made with a defender about 0.05 s away. That is contact offloading. Soccer has no comparator; rugby (offloads) and gridiron (handoffs, laterals) do. No public rugby tracking exists; the NFL Big Data Bowl data (Kaggle, login required) would give handoff and lateral rates.
- Soccer is a much denser game in space but a slower one in time; it is a benchmark for passing shape, not for values or rates.

Proposals for the owner (CANON or feel targets; none applied)
1. Passing shape: keep FINAL3_K10's; it already beats the soccer benchmark on every purpose measure.
2. Handoffs: target a football-code rate. Proposal: in-contact handoffs at most about one per possession (≈ 118 per team-game today vs 194), with most moving the ball forward or to a clearly freer teammate. The exact rate is the owner's call; NFL data would anchor it.
3. Off-ball support: no target change on this evidence.

## Addendum (owner question, 10 Dec): offside inflates soccer's lateral passing
Offside applies only in the opponent's half, so the data separates it: passes in the own half (offside cannot apply) are 40% sideways or back with median gain 4.2 m; in the opponent's half 56% and 0.0 m; within 25 m of goal 67%. Confounded with defensive compactness near goal, but consistent with the owner's point. The fairer soccer figure for an offside-free game is the own-half 40%; Beastball's 24% remains below it, so the conclusion stands with less margin. Basketball (no frontcourt offside, free pass direction) is the better comparator for passing direction; its SportVU sample is on GitHub.
