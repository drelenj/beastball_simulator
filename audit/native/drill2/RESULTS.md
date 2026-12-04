# DRILL v2 results

Training used games 2001–2032. All prediction and Gauge rows use games 2033–2040.

Uncertainty is one standard error across moments. Each difference uses paired observations.

## Prediction error

| Stage | Train | Evaluation | Hand MSE | D2 MSE | D2 − hand |
| --- | --- | --- | --- | --- | --- |
| carrier | 896 | 224 | 0.51781 ± 0.08689 | 0.49915 ± 0.08425 | -0.01866 ± 0.00736 |
| archery | 640 | 160 | 0.16912 ± 0.08100 | 0.16909 ± 0.08099 | -0.00003 ± 0.00002 |

## Fit

| Stage | Hand-only slope | Joint slope | Selected k | Zero-SE options | Fallback SE |
| --- | --- | --- | --- | --- | --- |
| carrier | 0.000131 | 0.001292 | 20 | 725 | 0.250121 |
| archery | -0.000022 | 0.001066 | 160 | 1397 | 0.269294 |

## Shrinkage validation MSE

| Stage | Scale | k | MSE |
| --- | --- | --- | --- |
| carrier | unit | 5 | 3.519542 |
| carrier | unit | 10 | 3.514088 |
| carrier | unit | 20 | 3.507665 |
| carrier | unit | 40 | 3.500850 |
| carrier | unit | 80 | 3.494156 |
| carrier | unit | 160 | 3.490220 |
| carrier | fitted | 5 | 0.564624 |
| carrier | fitted | 10 | 0.564238 |
| carrier | fitted | 20 | 0.563932 |
| carrier | fitted | 40 | 0.564062 |
| carrier | fitted | 80 | 0.565014 |
| carrier | fitted | 160 | 0.566982 |
| archery | unit | 5 | 0.262721 |
| archery | unit | 10 | 0.263912 |
| archery | unit | 20 | 0.265230 |
| archery | unit | 40 | 0.266321 |
| archery | unit | 80 | 0.267036 |
| archery | unit | 160 | 0.267416 |
| archery | fitted | 5 | 0.085094 |
| archery | fitted | 10 | 0.085088 |
| archery | fitted | 20 | 0.085084 |
| archery | fitted | 40 | 0.085081 |
| archery | fitted | 80 | 0.085080 |
| archery | fitted | 160 | 0.085079 |

## Scale selection

| Stage | Unit MSE | Fitted MSE | Choice | Return signal |
| --- | --- | --- | --- | --- |
| carrier | 3.490220 | 0.563932 | fitted | True |
| archery | 0.262721 | 0.085079 | fitted | True |

## Archer strike outcomes

| Group | Rollouts | Release | Hit | Freeze |
| --- | --- | --- | --- | --- |
| archery/offball | 14832 | 0.62470 ± 0.04470 | 0.40379 ± 0.03079 | 0.31739 ± 0.02493 |
| archery/carrier | 15720 | 0.77531 ± 0.03794 | 0.49283 ± 0.02759 | 0.36223 ± 0.02286 |

Archer V_ref was 0.25328 ± 0.01122 points per freeze point across 640 training moments.

## Gauge regret in points

| Stage | Values / rating | Moments | Mean regret |
| --- | --- | --- | --- |
| carrier | hand/0.4 | 224 | 0.60525 ± 0.05842 |
| carrier | hand/0.7 | 224 | 0.61030 ± 0.06204 |
| carrier | hand/1.0 | 224 | 0.63080 ± 0.06977 |
| carrier | D2/0.4 | 224 | 0.57184 ± 0.04567 |
| carrier | D2/0.7 | 224 | 0.56952 ± 0.04801 |
| carrier | D2/1.0 | 224 | 0.64981 ± 0.07228 |
| archery | hand/0.4 | 160 | 0.28879 ± 0.02764 |
| archery | hand/0.7 | 160 | 0.28791 ± 0.02792 |
| archery | hand/1.0 | 160 | 0.28552 ± 0.02848 |
| archery | D2/0.4 | 160 | 0.29399 ± 0.02830 |
| archery | D2/0.7 | 160 | 0.29434 ± 0.02830 |
| archery | D2/1.0 | 160 | 0.29818 ± 0.02845 |

## Paired Gauge differences

| Stage | D2 1.00 − 0.40 | D2 − hand at 0.70 |
| --- | --- | --- |
| carrier | 0.07797 ± 0.04590 | -0.04078 ± 0.04317 |
| archery | 0.00420 ± 0.00276 | 0.00644 ± 0.00363 |

## Choice shares at 0.70

| Stage | Values | Option kind | Share |
| --- | --- | --- | --- |
| carrier | hand | carry | 63.86% |
| carrier | hand | other | 25.02% |
| carrier | hand | pass | 1.79% |
| carrier | hand | shoot-2 | 1.34% |
| carrier | hand | shoot-3 | 5.31% |
| carrier | hand | shoot-4 | 2.23% |
| carrier | hand | shoot-release-carry | 0.45% |
| carrier | D2 | carry | 61.34% |
| carrier | D2 | other | 24.62% |
| carrier | D2 | shoot-2 | 1.14% |
| carrier | D2 | shoot-3 | 8.86% |
| carrier | D2 | shoot-4 | 3.84% |
| carrier | D2 | shoot-release-carry | 0.20% |
| archery | hand | carrier | 5.44% |
| archery | hand | hold | 94.38% |
| archery | hand | offball | 0.19% |
| archery | D2 | carrier | 0.16% |
| archery | D2 | hold | 99.16% |
| archery | D2 | offball | 0.69% |

## Cell corrections

| Stage | Cell | Options | Weighted mean residual | Correction |
| --- | --- | --- | --- | --- |
| carrier | carry/20to40/0 | 217 | 0.00114 | 0.00114 |
| carrier | carry/20to40/1 | 365 | 0.00122 | 0.00122 |
| carrier | carry/under20/0 | 1419 | 0.01965 | 0.01959 |
| carrier | carry/under20/1 | 1867 | 0.00045 | 0.00045 |
| carrier | other/20to40/0 | 167 | 0.00550 | 0.00550 |
| carrier | other/20to40/1 | 265 | 0.01553 | 0.01547 |
| carrier | other/under20/0 | 234 | 0.02736 | 0.02667 |
| carrier | other/under20/1 | 326 | -0.00216 | -0.00216 |
| carrier | pass/20to40/0 | 126 | -0.42628 | -0.39892 |
| carrier | pass/20to40/1 | 31 | -0.79229 | -0.60153 |
| carrier | pass/under20/0 | 144 | -0.29364 | -0.28771 |
| carrier | pass/under20/1 | 75 | -0.48453 | -0.47111 |
| carrier | shoot-2/under20/0 | 25 | -0.36594 | -0.25634 |
| carrier | shoot-2/under20/1 | 22 | 0.12339 | 0.08672 |
| carrier | shoot-3/under20/0 | 138 | 0.15615 | 0.15133 |
| carrier | shoot-3/under20/1 | 31 | 0.45125 | 0.32972 |
| carrier | shoot-4/20to40/0 | 55 | -0.00630 | -0.00630 |
| carrier | shoot-4/20to40/1 | 24 | 0.20115 | 0.19254 |
| carrier | stretch/under20/1 | 1 | -0.00455 | -0.00022 |
| archery | carrier/30to60 | 147 | -0.00113 | -0.00112 |
| archery | carrier/over60 | 161 | -0.00115 | -0.00115 |
| archery | carrier/under30 | 12 | -0.00397 | -0.00395 |
| archery | offball/30to60/10to25 | 722 | -0.00009 | -0.00009 |
| archery | offball/30to60/over25 | 937 | 0.00107 | 0.00107 |
| archery | offball/30to60/under10 | 392 | 0.00032 | 0.00032 |
| archery | offball/over60/10to25 | 770 | 0.00020 | 0.00020 |
| archery | offball/over60/over25 | 728 | 0.00131 | 0.00131 |
| archery | offball/over60/under10 | 463 | 0.00034 | 0.00034 |
| archery | offball/under30/10to25 | 255 | 0.00157 | 0.00157 |
| archery | offball/under30/over25 | 542 | 0.00228 | 0.00228 |
| archery | offball/under30/under10 | 75 | -0.00179 | -0.00179 |

## Continuation values in points

| Side / attacking x band / start type | Starts | Mean net points |
| --- | --- | --- |
| A/0/restart | 532 | 0.40789 |
| A/0/turnover | 593 | 0.47049 |
| A/1/restart | 94 | 0.52128 |
| A/1/turnover | 282 | 0.71277 |
| A/2/restart | 1282 | 0.50312 |
| A/2/turnover | 330 | 0.70303 |
| A/3/restart | 152 | 0.96053 |
| A/3/turnover | 212 | 1.68868 |
| A/4/restart | 233 | 1.53219 |
| A/4/turnover | 95 | 1.64211 |
| B/0/restart | 579 | 0.31606 |
| B/0/turnover | 586 | 0.40785 |
| B/1/restart | 98 | 0.40816 |
| B/1/turnover | 237 | 0.67089 |
| B/2/restart | 1310 | 0.52290 |
| B/2/turnover | 321 | 0.78193 |
| B/3/restart | 159 | 1.17610 |
| B/3/turnover | 179 | 1.69274 |
| B/4/restart | 240 | 1.37500 |
| B/4/turnover | 96 | 1.87500 |
| restart | 4679 | 0.60675 |
| turnover | 2931 | 0.80450 |

## Runtime

| Stage | Rollouts | CPU seconds | CPU seconds / rollout |
| --- | --- | --- | --- |
| carrier | 166152 | 159097.58 | 0.95754 |
| archery | 174648 | 295452.24 | 1.69170 |

Mining used 27279.9 CPU seconds. Fit and Gauge used 6.12 CPU seconds.

## Runner minutes through collection

- collect 0.23
- fit 15.55
- grade 2124.68
- mine 238.58
- preflight 5.68
- Total 2384.73
