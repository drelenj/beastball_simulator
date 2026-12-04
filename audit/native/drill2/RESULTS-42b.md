# DRILL v2b refit results

Recomputed from 1,920 archived moment grades. Training uses games 2001–2032 and evaluation uses games 2033–2040.

Each moment contributes one unit of weight, shared across its options. The fixed Archer hold row contributes zero residual. Shrinkage uses the existing median option-weight units.

Split-replicate TRAIN V_ref is **0.032050 ± 0.012028 points per freeze point** across 640 moments. The runtime reference is 0.032050.

The Gauge reports chosen relative return in points. Carrier returns are centered within each scoring-half menu and Archer returns are relative to hold on that half. The oracle chooses the best mean on the opposite half. HAND, D2-H and D2-P use only frozen hand or TRAIN values, so their seeded selections can score against both halves. Standard errors use moments as paired units.

## Scale and shrinkage

| Stage | Train | Holdout | Scale | Choice | k | Unit CV MSE | Fitted CV MSE |
| --- | --- | --- | --- | --- | --- | --- | --- |
| carrier | 896 | 224 | 0.052802 | fitted | 10 | 2.021265 | 0.553436 |
| archery | 640 | 160 | 0.030542 | fitted | 160 | 0.208044 | 0.074540 |

## Fold curve

| Stage | Scale mode | k | CV MSE |
| --- | --- | --- | --- |
| carrier | unit | 5 | 2.021265 |
| carrier | unit | 10 | 2.022526 |
| carrier | unit | 20 | 2.027427 |
| carrier | unit | 40 | 2.042324 |
| carrier | unit | 80 | 2.080804 |
| carrier | unit | 160 | 2.164227 |
| carrier | fitted | 5 | 0.553526 |
| carrier | fitted | 10 | 0.553436 |
| carrier | fitted | 20 | 0.553690 |
| carrier | fitted | 40 | 0.554736 |
| carrier | fitted | 80 | 0.556954 |
| carrier | fitted | 160 | 0.560222 |
| archery | unit | 5 | 0.208044 |
| archery | unit | 10 | 0.210625 |
| archery | unit | 20 | 0.215717 |
| archery | unit | 40 | 0.226137 |
| archery | unit | 80 | 0.248183 |
| archery | unit | 160 | 0.290955 |
| archery | fitted | 5 | 0.074703 |
| archery | fitted | 10 | 0.074678 |
| archery | fitted | 20 | 0.074645 |
| archery | fitted | 40 | 0.074608 |
| archery | fitted | 80 | 0.074570 |
| archery | fitted | 160 | 0.074540 |

## Held-out prediction

| Stage | Hand-only MSE | Corrected MSE | Corrected minus hand MSE |
| --- | --- | --- | --- |
| carrier | 0.518358 ± 0.086085 | 0.491974 ± 0.080801 | -0.026383 ± 0.010896 |
| archery | 0.149722 ± 0.072280 | 0.149511 ± 0.072563 | -0.000211 ± 0.000524 |

## Held-out Gauge

| Stage | Arm | Rating | Relative return | Paired difference from HAND |
| --- | --- | --- | --- | --- |
| carrier | HAND | 0.40 | 0.041757 ± 0.036669 | 0.000000 ± 0.000000 |
| carrier | HAND | 0.70 | 0.036711 ± 0.040155 | 0.000000 ± 0.000000 |
| carrier | HAND | 1.00 | 0.016212 ± 0.047875 | 0.000000 ± 0.000000 |
| carrier | D2-H | 0.40 | 0.059070 ± 0.035146 | 0.017314 ± 0.023064 |
| carrier | D2-H | 0.70 | 0.045271 ± 0.039888 | 0.008560 ± 0.026108 |
| carrier | D2-H | 1.00 | 0.050399 ± 0.046223 | 0.034187 ± 0.038562 |
| carrier | D2-P | 0.40 | 0.078837 ± 0.023168 | 0.037081 ± 0.031793 |
| carrier | D2-P | 0.70 | 0.076767 ± 0.024948 | 0.040056 ± 0.033658 |
| carrier | D2-P | 1.00 | 0.050399 ± 0.046223 | 0.034187 ± 0.038562 |
| archery | HAND | 0.40 | 0.004226 ± 0.003370 | 0.000000 ± 0.000000 |
| archery | HAND | 0.70 | 0.005112 ± 0.003542 | 0.000000 ± 0.000000 |
| archery | HAND | 1.00 | 0.007494 ± 0.005458 | 0.000000 ± 0.000000 |
| archery | D2-H | 0.40 | 0.078134 ± 0.025517 | 0.073908 ± 0.024105 |
| archery | D2-H | 0.70 | 0.081759 ± 0.026741 | 0.076647 ± 0.025696 |
| archery | D2-H | 1.00 | 0.080674 ± 0.027857 | 0.073180 ± 0.027443 |
| archery | D2-P | 0.40 | 0.010441 ± 0.012706 | 0.006215 ± 0.011177 |
| archery | D2-P | 0.70 | 0.017629 ± 0.015330 | 0.012518 ± 0.014188 |
| archery | D2-P | 1.00 | 0.084425 ± 0.028420 | 0.076931 ± 0.028021 |

## Split oracle

| Stage | Relative return |
| --- | --- |
| carrier | 0.441480 ± 0.051533 |
| archery | 0.068716 ± 0.028696 |

## Choice shares at 0.70

| Stage | Arm | Option kind | Share |
| --- | --- | --- | --- |
| carrier | HAND | carry | 64.31% |
| carrier | HAND | other | 25.02% |
| carrier | HAND | pass | 1.79% |
| carrier | HAND | shoot-2 | 1.34% |
| carrier | HAND | shoot-3 | 5.31% |
| carrier | HAND | shoot-4 | 2.23% |
| carrier | D2-H | carry | 78.88% |
| carrier | D2-H | other | 14.20% |
| carrier | D2-H | shoot-3 | 1.94% |
| carrier | D2-H | shoot-4 | 4.98% |
| carrier | D2-P | carry | 77.08% |
| carrier | D2-P | other | 15.76% |
| carrier | D2-P | pass | 0.02% |
| carrier | D2-P | shoot-3 | 2.77% |
| carrier | D2-P | shoot-4 | 4.38% |
| archery | HAND | carrier | 5.44% |
| archery | HAND | hold | 94.38% |
| archery | HAND | offball | 0.19% |
| archery | D2-H | carrier | 43.06% |
| archery | D2-H | hold | 53.16% |
| archery | D2-H | offball | 3.78% |
| archery | D2-P | carrier | 14.88% |
| archery | D2-P | hold | 53.97% |
| archery | D2-P | offball | 31.16% |

## Cell corrections

| Stage | Cell | Options | Weighted mean residual | Correction in points |
| --- | --- | --- | --- | --- |
| carrier | carry/20to40/0 | 217 | -0.036480 | -0.035829 |
| carrier | carry/20to40/1 | 365 | 0.032628 | 0.032288 |
| carrier | carry/under20/0 | 1419 | 0.075582 | 0.075036 |
| carrier | carry/under20/1 | 1867 | 0.029164 | 0.029003 |
| carrier | other/20to40/0 | 167 | 0.152750 | 0.149489 |
| carrier | other/20to40/1 | 265 | 0.008715 | 0.008588 |
| carrier | other/under20/0 | 234 | -0.018258 | -0.017488 |
| carrier | other/under20/1 | 326 | -0.116153 | -0.112527 |
| carrier | pass/20to40/0 | 126 | -0.392597 | -0.374969 |
| carrier | pass/20to40/1 | 31 | -0.598053 | -0.508396 |
| carrier | pass/under20/0 | 144 | -0.794402 | -0.731318 |
| carrier | pass/under20/1 | 75 | -0.255402 | -0.218847 |
| carrier | shoot-2/under20/0 | 25 | -0.490997 | -0.344647 |
| carrier | shoot-2/under20/1 | 22 | -0.308509 | -0.210466 |
| carrier | shoot-3/under20/0 | 138 | 0.029245 | 0.027138 |
| carrier | shoot-3/under20/1 | 31 | 0.197548 | 0.145515 |
| carrier | shoot-4/20to40/0 | 55 | 0.293689 | 0.270062 |
| carrier | shoot-4/20to40/1 | 24 | -0.057522 | -0.048305 |
| carrier | stretch/under20/1 | 1 | -0.185982 | -0.015182 |
| archery | carrier/30to60 | 147 | 0.100423 | 0.049648 |
| archery | carrier/over60 | 161 | 0.053813 | 0.028636 |
| archery | carrier/under30 | 12 | -0.008599 | -0.000687 |
| archery | offball/30to60/10to25 | 722 | 0.003780 | 0.003130 |
| archery | offball/30to60/over25 | 937 | 0.028930 | 0.024823 |
| archery | offball/30to60/under10 | 392 | 0.014966 | 0.010925 |
| archery | offball/over60/10to25 | 770 | 0.000098 | 0.000083 |
| archery | offball/over60/over25 | 728 | 0.036920 | 0.030794 |
| archery | offball/over60/under10 | 463 | 0.022491 | 0.017205 |
| archery | offball/under30/10to25 | 255 | 0.000151 | 0.000099 |
| archery | offball/under30/over25 | 542 | 0.016780 | 0.012970 |
| archery | offball/under30/under10 | 75 | 0.010676 | 0.003795 |
