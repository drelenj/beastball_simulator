# DRILL v2 results

Pilot in-sample smoke, seed 2001.

Uncertainty is one standard error across moments. Each difference uses paired observations.

## Prediction error

| Stage | Train | Evaluation | Hand MSE | D2 MSE | D2 − hand |
| --- | --- | --- | --- | --- | --- |
| carrier | 3 | 3 | 0.17064 ± 0.09817 | 4.75470 ± 4.33357 | 4.58407 ± 4.34912 |
| archery | 3 | 3 | 0.08221 ± 0.03716 | 0.46339 ± 0.14347 | 0.38118 ± 0.15059 |

## Fit

| Stage | Hand-only slope | Joint slope | Selected k | Zero-SE options | Fallback SE |
| --- | --- | --- | --- | --- | --- |
| carrier | 0.033179 | 1.000000 | 5 | 0 | 0.196436 |
| archery | -0.093248 | 1.000000 | 5 | 7 | 0.358470 |

## Shrinkage validation MSE

| Stage | Scale | k | MSE |
| --- | --- | --- | --- |
| carrier | unit | 5 | 4.754704 |
| carrier | unit | 10 | 4.868691 |
| carrier | unit | 20 | 5.045028 |
| carrier | unit | 40 | 5.237551 |
| carrier | unit | 80 | 5.394264 |
| carrier | unit | 160 | 5.497679 |
| carrier | fitted | 5 | 0.156342 |
| carrier | fitted | 10 | 0.161823 |
| carrier | fitted | 20 | 0.165513 |
| carrier | fitted | 40 | 0.167801 |
| carrier | fitted | 80 | 0.169129 |
| carrier | fitted | 160 | 0.169857 |
| archery | unit | 5 | 0.463395 |
| archery | unit | 10 | 0.535104 |
| archery | unit | 20 | 0.589664 |
| archery | unit | 40 | 0.628456 |
| archery | unit | 80 | 0.654083 |
| archery | unit | 160 | 0.669572 |
| archery | fitted | 5 | 0.077620 |
| archery | fitted | 10 | 0.079298 |
| archery | fitted | 20 | 0.080486 |
| archery | fitted | 40 | 0.081249 |
| archery | fitted | 80 | 0.081698 |
| archery | fitted | 160 | 0.081946 |

## Scale selection

| Stage | Unit MSE | Fitted MSE | Choice | Return signal |
| --- | --- | --- | --- | --- |
| carrier | 4.754704 | 0.156342 | unit | True |
| archery | 0.463395 | 0.077620 | unit | True |

## Archer strike outcomes

| Group | Rollouts | Release | Hit | Freeze |
| --- | --- | --- | --- | --- |
| archery/offball | 336 | 0.87500 ± 0.12500 | 0.66753 ± 0.22309 | 0.49392 ± 0.23003 |
| archery/carrier | 168 | 0.16667 (one moment) | 0.08929 (one moment) | 0.04762 (one moment) |

## Pilot strikes versus hold

| Moment | Option | Release | Hit | Freeze | Paired return ± SE |
| --- | --- | --- | --- | --- | --- |
| 2001/native/1831337/B:NBL24-14-12/obs/136836/decision/archery | draw_release:A:NBL24-15-02 | 100.0% | 91.7% | 91.7% | 0.43615 ± 0.47721 |
| 2001/native/1831337/B:NBL24-14-12/obs/136836/decision/archery | draw_release:A:NBL24-15-04 | 100.0% | 100.0% | 0.0% | 0.21729 ± 0.35542 |
| 2001/native/1831337/B:NBL24-14-12/obs/136836/decision/archery | draw_release:A:NBL24-15-06 | 100.0% | 91.7% | 83.3% | 0.47934 ± 0.40095 |
| 2001/native/1831337/B:NBL24-14-12/obs/136836/decision/archery | draw_release:A:NBL24-15-08 | 100.0% | 66.7% | 54.2% | 0.46571 ± 0.48986 |
| 2001/native/1831337/B:NBL24-14-12/obs/136836/decision/archery | draw_release:A:NBL24-15-13 | 100.0% | 100.0% | 95.8% | 0.36600 ± 0.50279 |
| 2001/native/1831337/B:NBL24-14-12/obs/136836/decision/archery | draw_release:A:NBL24-15-17 | 100.0% | 66.7% | 58.3% | 0.30862 ± 0.34834 |
| 2001/native/1831337/B:NBL24-14-12/obs/136836/decision/archery | draw_release:A:NBL25-D04 | 100.0% | 95.8% | 95.8% | 0.33219 ± 0.47269 |
| 2001/native/1831337/B:NBL24-14-12/obs/136836/decision/archery | draw_release:A:UFA26-GEN-638 | 100.0% | 100.0% | 100.0% | -0.17495 ± 0.63524 |
| 2001/native/3343247/B:NBL24-14-12/obs/204410/decision/archery | draw_release:A:NBL24-15-02 | 87.5% | 45.8% | 16.7% | -0.43753 ± 0.36152 |
| 2001/native/3343247/B:NBL24-14-12/obs/204410/decision/archery | draw_release:A:NBL24-15-04 | 87.5% | 41.7% | 4.2% | 0.19614 ± 0.19667 |
| 2001/native/3343247/B:NBL24-14-12/obs/204410/decision/archery | draw_release:A:NBL24-15-20 | 87.5% | 54.2% | 45.8% | 0.38577 ± 0.32953 |
| 2001/native/3343247/B:NBL24-14-12/obs/204410/decision/archery | draw_release:A:NBL24-15-21 | 37.5% | 25.0% | 25.0% | -0.07372 ± 0.18988 |
| 2001/native/3343247/B:NBL24-14-12/obs/204410/decision/archery | draw_release:A:NBL24-15-22 | 62.5% | 33.3% | 29.2% | -0.28134 ± 0.17613 |
| 2001/native/3343247/B:NBL24-14-12/obs/204410/decision/archery | draw_release:A:UFA26-GEN-641 | 87.5% | 66.7% | 37.5% | -0.54282 ± 0.32610 |
| 2001/native/814419/B:NBL24-14-12/obs/63007/decision/archery | draw_release:A:NBL24-15-13 | 16.7% | 12.5% | 8.3% | 0.00000 ± 0.00000 |
| 2001/native/814419/B:NBL24-14-12/obs/63007/decision/archery | draw_release:A:NBL24-15-05 | 16.7% | 8.3% | 0.0% | 0.00000 ± 0.00000 |
| 2001/native/814419/B:NBL24-14-12/obs/63007/decision/archery | draw_release:A:NBL24-15-06 | 16.7% | 4.2% | 4.2% | 0.00000 ± 0.00000 |
| 2001/native/814419/B:NBL24-14-12/obs/63007/decision/archery | draw_release:A:NBL24-15-17 | 16.7% | 4.2% | 4.2% | 0.00000 ± 0.00000 |
| 2001/native/814419/B:NBL24-14-12/obs/63007/decision/archery | draw_release:A:NBL24-15-20 | 16.7% | 16.7% | 8.3% | 0.00000 ± 0.00000 |
| 2001/native/814419/B:NBL24-14-12/obs/63007/decision/archery | draw_release:A:NBL24-15-22 | 16.7% | 0.0% | 0.0% | 0.00000 ± 0.00000 |
| 2001/native/814419/B:NBL24-14-12/obs/63007/decision/archery | draw_release:A:UFA26-GEN-641 | 16.7% | 16.7% | 8.3% | 0.00000 ± 0.00000 |

Archer V_ref was 0.28837 ± 0.14669 points per freeze point across 3 training moments.

## Gauge regret in points

| Stage | Values / rating | Moments | Mean regret |
| --- | --- | --- | --- |
| carrier | hand/0.4 | 3 | 0.13706 ± 0.09416 |
| carrier | hand/0.7 | 3 | 0.12700 ± 0.10445 |
| carrier | hand/1.0 | 3 | 0.11138 ± 0.11138 |
| carrier | D2/0.4 | 3 | 0.01042 ± 0.01042 |
| carrier | D2/0.7 | 3 | 0.00000 ± 0.00000 |
| carrier | D2/1.0 | 3 | 0.00000 ± 0.00000 |
| archery | hand/0.4 | 3 | 0.23597 ± 0.11975 |
| archery | hand/0.7 | 3 | 0.23060 ± 0.11757 |
| archery | hand/1.0 | 3 | 0.18549 ± 0.11161 |
| archery | D2/0.4 | 3 | 0.26661 ± 0.13356 |
| archery | D2/0.7 | 3 | 0.25937 ± 0.12970 |
| archery | D2/1.0 | 3 | 0.28837 ± 0.14669 |

## Paired Gauge differences

| Stage | D2 1.00 − 0.40 | D2 − hand at 0.70 |
| --- | --- | --- |
| carrier | -0.01042 ± 0.01042 | -0.12700 ± 0.10445 |
| archery | 0.02176 ± 0.02176 | 0.02877 ± 0.02877 |

## Choice shares at 0.70

| Stage | Values | Option kind | Share |
| --- | --- | --- | --- |
| carrier | hand | carry | 95.00% |
| carrier | hand | shoot-4 | 5.00% |
| carrier | D2 | carry | 66.67% |
| carrier | D2 | pass | 33.33% |
| archery | hand | carrier | 8.33% |
| archery | hand | hold | 75.00% |
| archery | hand | offball | 16.67% |
| archery | D2 | carrier | 1.67% |
| archery | D2 | hold | 86.67% |
| archery | D2 | offball | 11.67% |

## Cell corrections

| Stage | Cell | Options | Weighted mean residual | Correction |
| --- | --- | --- | --- | --- |
| carrier | carry/20to40/0 | 3 | -3.01986 | -0.77700 |
| carrier | carry/20to40/1 | 1 | -0.76663 | -0.21935 |
| carrier | other/20to40/0 | 2 | 0.47026 | 0.09240 |
| carrier | other/20to40/1 | 1 | 1.65166 | 0.68208 |
| carrier | pass/20to40/0 | 6 | 3.04758 | 2.02644 |
| carrier | shoot-4/20to40/1 | 1 | -0.88503 | -0.52356 |
| archery | carrier/over60 | 1 | -1.38499 | -0.23083 |
| archery | offball/30to60/10to25 | 3 | -0.12993 | -0.04828 |
| archery | offball/30to60/over25 | 1 | 1.88158 | 0.19410 |
| archery | offball/over60/10to25 | 3 | 0.74734 | 0.28025 |
| archery | offball/over60/over25 | 2 | 1.16387 | 0.33253 |
| archery | offball/over60/under10 | 1 | 0.21164 | 0.03527 |
| archery | offball/under30/10to25 | 7 | -0.49388 | -0.36662 |
| archery | offball/under30/over25 | 3 | 0.45871 | 0.12359 |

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
| carrier | 336 | 179.06 | 0.53291 |
| archery | 576 | 491.77 | 0.85377 |

Mining used 596.3 CPU seconds. Fit and Gauge used 0.02 CPU seconds.
