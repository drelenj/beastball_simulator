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
