# HP-002 RB-3.42 / 3.42a review: DRILL v2 run 47319751602 (Claude, 4 Dec 2026)

Run: 40 mining games (FINAL2, real rosters, seeds 2001-2040), 1,120 carrier + 800 Archer moments, 340,800 rollouts
(24 CRN replicates per option), 2,385 runner-minutes, all jobs green. Results branch drill-results/47319751602
@ 6d0b64a. Status: IMPLEMENTED and TESTED. Not kept.

## The fitted artifact is unusable: weighting bug
Fitted scales: carrier 0.0013, Archer 0.0011 (hand values multiplied by about 1/1000). Cause, recomputed from the
3,840 grade files: weights are 1/SE^2 of the CRN paired differences. Many options are nearly identical to the
reference on 23 of 24 replicates, so their SE is tiny and their weight enormous: the top 1% of options carry 99%
(carrier) and 100% (Archer) of the total weight, and they all have r near 0, which drags the scale to 0. Unweighted
slopes are 0.066 (carrier) and 0.035 (Archer).
Consequence: the D2 values are close to pure cell corrections, Archer strikes almost never beat hold (holdout choice
share of hold 94% -> 99%), and the D2 reference game Garvian-Ala s1 is 67-148 (FINAL2 57-117). No D2/D2V soak.

## What the data do show (robust, from the raw grades)
1. Hand values rank options only weakly by actual return: within-moment rank correlation 0.09 +/- 0.02 (carrier),
   0.06 +/- 0.01 (Archer). The hand-best option beats the average option by +0.05 +/- 0.02 points (carrier);
   Archer hand-best beats hold by +0.07 +/- 0.01.
2. Hand values overstate real point differences 15-30x (unweighted slopes 0.066 and 0.035). Middle 50% of hand
   relative values span about 0.7 units; middle 50% of real relative returns span about 0.45 points but mostly noise.
   Because decision error is 0.75 x (1 - r) in hand units, choices are nearly deterministic whatever the rating:
   hand-value Gauge regret is flat across ratings (0.61 at 0.40, 0.61 at 0.70, 0.63 at 1.00).
3. Near goal (cells with enough data), passes are overpriced by 0.3-0.6 points against the moment average and
   3-point shots inside 20 m underpriced by 0.15-0.33 points.
4. Archer: strikes on the carrier gain +0.14 +/- 0.02 points over hold (n 400); off-ball strikes gain
   -0.008 +/- 0.004 (n 6,077), i.e. nothing within the possession plus continuation horizon. Release, hit and
   freeze rates: off-ball 62% / 40% / 32%; carrier-group 78% / 49% / 36%.
5. The Gauge as built measures mostly selection noise (regret against the best of ~8-12 noisy means is about 0.6
   points for every arm). It must use split replicates (choose on half, score on the other half).
6. V_ref 0.25 points per freeze point is inflated by the same max-of-noise selection; carrier strikes average about
   0.07 points per freeze point.

## Decision
- D2 / D2V as fitted: not kept, not soaked.
- RB-3.42b (offline, existing grades, no new rollouts): fix weighting, split-half Gauge, compare value-unit options.
- Behavioural question raised (lead default pending evidence): decision error is defined in hand-value units, which
  are inflated, so decision ratings barely change choices today. RB-3.42b measures what changes if values are put
  in points.

## RB-3.42b refit soaks (engine 66434d4; references re-run here and exact: D2H 59-125 trace 48ac9105..., D2P 83-148
## trace b806d82b...). Runs 47376623958 (D2H) and 47376629513 (D2P), 210/210 each, all final, invariants passed.
Per team per game, change vs FINAL2 soak 47190760661 paired by schedule slot (± SE).

| Measure | FINAL2 | D2H | D2P |
|---|---:|---:|---:|
| Possessions | 120.0 | -3.0 ± 0.7 | -4.6 ± 0.6 |
| Points | 89.1 | -0.6 ± 1.2 | +8.3 ± 1.2 |
| Carry points | 14.9 | -0.5 ± 0.7 | +11.9 ± 0.8 |
| Throw-4 points | 37.0 | +15.6 ± 0.9 | +13.4 ± 0.9 |
| Throw-3 points | 34.0 | -13.9 ± 0.5 | -15.0 ± 0.6 |
| Interceptions | 27.1 | -1.9 ± 0.3 | -2.3 ± 0.3 |
| Out of bounds | 27.8 | -2.6 ± 0.4 | -3.1 ± 0.4 |
| Play clock | 5.8 | **+0.46 ± 0.14** | **+0.39 ± 0.15** |
| Attempt share | 35.7% | +2.4 ± 0.3 | +5.2 ± 0.3 |
| Arrows fired | 23.0 | +9.4 ± 0.5 | -18.7 ± 0.4 |
| Freezes | 9.7 | +3.2 ± 0.1 | -8.1 ± 0.1 |
| Fumbles | 5.1 | -0.8 ± 0.1 | -4.2 ± 0.1 |
| Margin slope | 4.61 ± 0.43 | 4.89 ± 0.42 | 5.52 ± 0.51 |
| Games within 5 | 9.5% | 9.0% | 10.0% |

Verdicts:
- D2P: not kept. In points units the Archer almost stops shooting (4 arrows a game), carry scoring nearly doubles,
  points move away from the owner range and the slope rises.
- D2H: not kept as a whole. Play clock regresses beyond 2 SE (a KEEP gate), and the carrier side swaps about 14
  points of 3-point scoring for 4-point scoring per team per game. That swap comes from a few small cells (e.g.
  shoot-4/20to40/open, n 55, +0.27 points, x 1/a = about +5 hand units), on a carrier Gauge gain that was within
  noise. Too large a style change for the evidence.
- The Archer side of D2H is the one well-supported result (holdout +0.077 ± 0.026 points per decision). Next:
  soak the Archer corrections alone (carrier on hand values) to see whether the gains survive without the carrier
  shift and whether the play-clock regression belongs to the carrier side.
