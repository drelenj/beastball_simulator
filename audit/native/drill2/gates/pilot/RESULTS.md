# DRILL v2 results

Pilot in-sample smoke, seed 2001.

Uncertainty is one standard error across moments. Each difference uses paired observations.

## Prediction error

| Stage | Train | Evaluation | Hand MSE | D2 MSE | D2 − hand |
| --- | --- | --- | --- | --- | --- |
| carrier | 3 | 3 | 0.17064 ± 0.09817 | 0.15634 ± 0.09549 | -0.01430 ± 0.00287 |
| archery | 3 | 3 | 0.00000 ± 0.00000 | 0.00000 ± 0.00000 | 0.00000 ± 0.00000 |

## Fit

| Stage | Hand-only slope | Joint slope | Selected k | Zero-SE options | Fallback SE |
| --- | --- | --- | --- | --- | --- |
| carrier | 0.033179 | 0.023215 | 5 | 0 | 0.196436 |
| archery | 0.000000 | 0.000000 | 160 | 21 | 1.000000 |

## Shrinkage validation MSE

| Stage | k | MSE |
| --- | --- | --- |
| carrier | 5 | 0.156342 |
| carrier | 10 | 0.161823 |
| carrier | 20 | 0.165513 |
| carrier | 40 | 0.167801 |
| carrier | 80 | 0.169129 |
| carrier | 160 | 0.169857 |
| archery | 5 | 0.000000 |
| archery | 10 | 0.000000 |
| archery | 20 | 0.000000 |
| archery | 40 | 0.000000 |
| archery | 80 | 0.000000 |
| archery | 160 | 0.000000 |

Archer V_ref was 0.00000 ± 0.00000 points per freeze point across 3 training moments.

## Gauge regret in points

| Stage | Values / rating | Moments | Mean regret |
| --- | --- | --- | --- |
| carrier | hand/0.4 | 3 | 0.13706 ± 0.09416 |
| carrier | hand/0.7 | 3 | 0.12700 ± 0.10445 |
| carrier | hand/1.0 | 3 | 0.11138 ± 0.11138 |
| carrier | D2/0.4 | 3 | 0.29366 ± 0.10118 |
| carrier | D2/0.7 | 3 | 0.18106 ± 0.06354 |
| carrier | D2/1.0 | 3 | 0.11138 ± 0.11138 |
| archery | hand/0.4 | 3 | 0.00000 ± 0.00000 |
| archery | hand/0.7 | 3 | 0.00000 ± 0.00000 |
| archery | hand/1.0 | 3 | 0.00000 ± 0.00000 |
| archery | D2/0.4 | 3 | 0.00000 ± 0.00000 |
| archery | D2/0.7 | 3 | 0.00000 ± 0.00000 |
| archery | D2/1.0 | 3 | 0.00000 ± 0.00000 |

## Paired Gauge differences

| Stage | D2 1.00 − 0.40 | D2 − hand at 0.70 |
| --- | --- | --- |
| carrier | -0.18229 ± 0.07074 | 0.05405 ± 0.07277 |
| archery | 0.00000 ± 0.00000 | 0.00000 ± 0.00000 |

## Choice shares at 0.70

| Stage | Values | Option kind | Share |
| --- | --- | --- | --- |
| carrier | hand | carry | 95.00% |
| carrier | hand | shoot-4 | 5.00% |
| carrier | D2 | carry | 85.00% |
| carrier | D2 | other | 10.00% |
| carrier | D2 | shoot-4 | 5.00% |
| archery | hand | carrier | 8.33% |
| archery | hand | hold | 75.00% |
| archery | hand | offball | 16.67% |
| archery | D2 | hold | 96.67% |
| archery | D2 | offball | 3.33% |

## Cell corrections

| Stage | Cell | Options | Weighted mean residual | Correction |
| --- | --- | --- | --- | --- |
| carrier | carry/20to40/0 | 3 | 0.28917 | 0.07440 |
| carrier | carry/20to40/1 | 1 | 0.14312 | 0.04095 |
| carrier | other/20to40/0 | 2 | 0.02822 | 0.00554 |
| carrier | other/20to40/1 | 1 | 0.02176 | 0.00899 |
| carrier | pass/20to40/0 | 6 | -0.14454 | -0.09611 |
| carrier | shoot-4/20to40/1 | 1 | -0.16488 | -0.09754 |
| archery | carrier/over60 | 1 | 0.00000 | 0.00000 |
| archery | offball/30to60/10to25 | 3 | 0.00000 | 0.00000 |
| archery | offball/30to60/over25 | 1 | 0.00000 | 0.00000 |
| archery | offball/over60/10to25 | 3 | 0.00000 | 0.00000 |
| archery | offball/over60/over25 | 2 | 0.00000 | 0.00000 |
| archery | offball/over60/under10 | 1 | 0.00000 | 0.00000 |
| archery | offball/under30/10to25 | 7 | 0.00000 | 0.00000 |
| archery | offball/under30/over25 | 3 | 0.00000 | 0.00000 |

## Continuation values in points

| Side / attacking x band / start type | Starts | Mean net points |
| --- | --- | --- |
| A/0/restart | 18 | 0.38889 |
| A/0/turnover | 21 | 0.00000 |
| A/1/restart | 3 | 0.00000 |
| A/1/turnover | 13 | 1.61538 |
| A/2/restart | 36 | 0.25000 |
| A/2/turnover | 10 | 0.10000 |
| A/3/restart | 7 | 1.57143 |
| A/3/turnover | 8 | 1.00000 |
| A/4/restart | 4 | 0.75000 |
| A/4/turnover | 4 | 1.75000 |
| B/0/restart | 23 | 0.04348 |
| B/0/turnover | 25 | 0.28000 |
| B/1/restart | 2 | 0.00000 |
| B/1/turnover | 9 | 1.55556 |
| B/2/restart | 35 | 0.28571 |
| B/2/turnover | 10 | 1.40000 |
| B/3/restart | 5 | 1.40000 |
| B/3/turnover | 4 | 0.00000 |
| B/4/restart | 8 | 2.00000 |
| B/4/turnover | 3 | 1.00000 |
| restart | 141 | 0.45390 |
| turnover | 107 | 0.70093 |

## Runtime

| Stage | Rollouts | CPU seconds | CPU seconds / rollout |
| --- | --- | --- | --- |
| carrier | 336 | 174.11 | 0.51818 |
| archery | 576 | 496.67 | 0.86227 |

Mining used 596.3 CPU seconds. Fit and Gauge used 0.03 CPU seconds.
