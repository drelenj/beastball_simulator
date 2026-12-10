# Outcome calibration

The fitted holdout tables use only seeds 6–10. Brier is the mean sum of squared class errors.

## Training coefficients

| Model | Training n | Class | Standardized intercept | Largest absolute standardized slopes |
| --- | ---: | --- | ---: | --- |
| contact | 96,089 | continues (50,607) | +0.0569 | speed +0.1568, strength +0.0866, brace -0.0651 |
| contact | 96,089 | loss (45,482) | -0.0569 | speed -0.1568, strength -0.0866, brace +0.0651 |
| contact_loss | 45,482 | tackled (37,263) | +1.5045 | balance_load +0.1125, strength -0.0932, drive -0.0298 |
| contact_loss | 45,482 | fumble (4,296) | -0.6941 | balance_load -0.1853, strength -0.1374, pressure +0.0792 |
| contact_loss | 45,482 | strip (3,923) | -0.8105 | strength +0.2306, speed +0.0862, balance_load +0.0728 |
| handoff | 28,174 | complete (28,169) | +6.4532 | excess_gap_m -0.3823, receiver_catching +0.3092, passer_catching -0.1974 |
| handoff | 28,174 | loose_own (3) | -3.0262 | receiver_catching -0.3074, hand_speed +0.1815, max(excess_gap_m − 0, 0) -0.1713 |
| handoff | 28,174 | loose_opponent (2) | -3.4270 | passer_catching +0.2908, excess_gap_m +0.2256, passer_throwing +0.1564 |
| pass | 73,808 | caught_target (30,704) | +1.1532 | distance_m -0.4406, flight_s +0.3800, max(lane_margin − 2, 0) -0.3519 |
| pass | 73,808 | caught_teammate (5,798) | -0.5170 | distance_m +0.6052, max(pressure − 3, 0) -0.5222, pressure +0.4966 |
| pass | 73,808 | intercepted (4,244) | -0.8411 | distance_m -0.3395, flight_s +0.3266, max(pressure − 3, 0) -0.1915 |
| pass | 73,808 | loose_own (12,499) | +0.2035 | distance_m +0.1968, receiver_catching -0.1785, max(pressure − 3, 0) +0.1671 |
| pass | 73,808 | loose_opponent (11,447) | +0.1412 | pressure -0.2802, receiver_catching -0.2066, flight_s +0.1658 |
| pass | 73,808 | out_of_bounds (9,116) | -0.1399 | flight_s -0.4902, release_height_m -0.3504, max(pressure − 3, 0) +0.2889 |

The complete coefficients, feature order, means and scales are in `../outcome_models.json`.

## Held-out Brier

| Outcomes | Holdout n | V1 forecast | Fitted |
| --- | ---: | ---: | ---: |
| contact | 2,438 | 0.613936 | 0.552309 |
| handoff | 769 | 0.005642 | 0.000000 |
| pass | 1,765 | 1.031013 | 0.692123 |

## Held-out deciles

Predicted and observed columns are percentages. Deciles rank each outcome separately.

| Outcomes | Class | Decile | n | Predicted | Observed | Gap (pp) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| contact | continues | 1 | 243 | 35.11% | 38.27% | -3.16 |
| contact | continues | 2 | 244 | 41.28% | 42.62% | -1.34 |
| contact | continues | 3 | 244 | 44.68% | 47.95% | -3.27 |
| contact | continues | 4 | 244 | 47.33% | 45.90% | +1.43 |
| contact | continues | 5 | 244 | 50.06% | 52.05% | -1.99 |
| contact | continues | 6 | 243 | 52.66% | 56.38% | -3.72 |
| contact | continues | 7 | 244 | 55.46% | 52.46% | +3.00 |
| contact | continues | 8 | 244 | 58.70% | 58.20% | +0.50 |
| contact | continues | 9 | 244 | 62.80% | 63.93% | -1.13 |
| contact | continues | 10 | 244 | 70.55% | 71.31% | -0.76 |
| contact | fumble | 1 | 243 | 1.84% | 1.65% | +0.19 |
| contact | fumble | 2 | 244 | 2.92% | 2.46% | +0.46 |
| contact | fumble | 3 | 244 | 3.45% | 0.82% | +2.63 |
| contact | fumble | 4 | 244 | 3.89% | 3.69% | +0.20 |
| contact | fumble | 5 | 244 | 4.32% | 3.28% | +1.04 |
| contact | fumble | 6 | 243 | 4.75% | 3.29% | +1.45 |
| contact | fumble | 7 | 244 | 5.16% | 4.10% | +1.06 |
| contact | fumble | 8 | 244 | 5.63% | 3.28% | +2.35 |
| contact | fumble | 9 | 244 | 6.18% | 4.51% | +1.67 |
| contact | fumble | 10 | 244 | 7.17% | 5.74% | +1.43 |
| contact | strip | 1 | 243 | 2.21% | 3.70% | -1.49 |
| contact | strip | 2 | 244 | 2.83% | 3.69% | -0.85 |
| contact | strip | 3 | 244 | 3.18% | 5.33% | -2.15 |
| contact | strip | 4 | 244 | 3.42% | 7.38% | -3.96 |
| contact | strip | 5 | 244 | 3.64% | 2.05% | +1.59 |
| contact | strip | 6 | 243 | 3.89% | 4.53% | -0.64 |
| contact | strip | 7 | 244 | 4.22% | 4.51% | -0.29 |
| contact | strip | 8 | 244 | 4.56% | 5.33% | -0.77 |
| contact | strip | 9 | 244 | 4.98% | 6.97% | -1.99 |
| contact | strip | 10 | 244 | 6.00% | 7.38% | -1.38 |
| contact | tackled | 1 | 243 | 22.94% | 22.63% | +0.31 |
| contact | tackled | 2 | 244 | 29.65% | 29.92% | -0.27 |
| contact | tackled | 3 | 244 | 33.40% | 36.48% | -3.08 |
| contact | tackled | 4 | 244 | 36.32% | 36.07% | +0.26 |
| contact | tackled | 5 | 244 | 38.84% | 36.89% | +1.95 |
| contact | tackled | 6 | 243 | 41.20% | 35.80% | +5.40 |
| contact | tackled | 7 | 244 | 43.75% | 45.08% | -1.33 |
| contact | tackled | 8 | 244 | 46.30% | 48.77% | -2.47 |
| contact | tackled | 9 | 244 | 49.34% | 47.13% | +2.21 |
| contact | tackled | 10 | 244 | 55.24% | 48.36% | +6.88 |
| handoff | complete | 1 | 76 | 99.92% | 100.00% | -0.08 |
| handoff | complete | 2 | 77 | 99.96% | 100.00% | -0.04 |
| handoff | complete | 3 | 77 | 99.97% | 100.00% | -0.03 |
| handoff | complete | 4 | 77 | 99.98% | 100.00% | -0.02 |
| handoff | complete | 5 | 77 | 99.98% | 100.00% | -0.02 |
| handoff | complete | 6 | 77 | 99.99% | 100.00% | -0.01 |
| handoff | complete | 7 | 77 | 99.99% | 100.00% | -0.01 |
| handoff | complete | 8 | 77 | 99.99% | 100.00% | -0.01 |
| handoff | complete | 9 | 77 | 99.99% | 100.00% | -0.01 |
| handoff | complete | 10 | 77 | 100.00% | 100.00% | -0.00 |
| handoff | loose_opponent | 1 | 76 | 0.00% | 0.00% | +0.00 |
| handoff | loose_opponent | 2 | 77 | 0.00% | 0.00% | +0.00 |
| handoff | loose_opponent | 3 | 77 | 0.00% | 0.00% | +0.00 |
| handoff | loose_opponent | 4 | 77 | 0.00% | 0.00% | +0.00 |
| handoff | loose_opponent | 5 | 77 | 0.01% | 0.00% | +0.01 |
| handoff | loose_opponent | 6 | 77 | 0.01% | 0.00% | +0.01 |
| handoff | loose_opponent | 7 | 77 | 0.01% | 0.00% | +0.01 |
| handoff | loose_opponent | 8 | 77 | 0.01% | 0.00% | +0.01 |
| handoff | loose_opponent | 9 | 77 | 0.02% | 0.00% | +0.02 |
| handoff | loose_opponent | 10 | 77 | 0.05% | 0.00% | +0.05 |
| handoff | loose_own | 1 | 76 | 0.00% | 0.00% | +0.00 |
| handoff | loose_own | 2 | 77 | 0.00% | 0.00% | +0.00 |
| handoff | loose_own | 3 | 77 | 0.00% | 0.00% | +0.00 |
| handoff | loose_own | 4 | 77 | 0.00% | 0.00% | +0.00 |
| handoff | loose_own | 5 | 77 | 0.01% | 0.00% | +0.01 |
| handoff | loose_own | 6 | 77 | 0.01% | 0.00% | +0.01 |
| handoff | loose_own | 7 | 77 | 0.01% | 0.00% | +0.01 |
| handoff | loose_own | 8 | 77 | 0.01% | 0.00% | +0.01 |
| handoff | loose_own | 9 | 77 | 0.02% | 0.00% | +0.02 |
| handoff | loose_own | 10 | 77 | 0.04% | 0.00% | +0.04 |
| pass | caught_target | 1 | 176 | 26.46% | 22.73% | +3.73 |
| pass | caught_target | 2 | 177 | 33.11% | 31.07% | +2.04 |
| pass | caught_target | 3 | 176 | 37.00% | 40.34% | -3.34 |
| pass | caught_target | 4 | 177 | 40.00% | 42.37% | -2.38 |
| pass | caught_target | 5 | 176 | 42.98% | 44.32% | -1.34 |
| pass | caught_target | 6 | 177 | 45.95% | 42.94% | +3.01 |
| pass | caught_target | 7 | 176 | 48.55% | 56.25% | -7.70 |
| pass | caught_target | 8 | 177 | 51.79% | 54.24% | -2.45 |
| pass | caught_target | 9 | 176 | 55.87% | 61.93% | -6.06 |
| pass | caught_target | 10 | 177 | 62.35% | 72.88% | -10.53 |
| pass | caught_teammate | 1 | 176 | 4.91% | 4.55% | +0.37 |
| pass | caught_teammate | 2 | 177 | 5.86% | 4.52% | +1.34 |
| pass | caught_teammate | 3 | 176 | 6.55% | 6.82% | -0.27 |
| pass | caught_teammate | 4 | 177 | 7.07% | 9.60% | -2.53 |
| pass | caught_teammate | 5 | 176 | 7.56% | 9.66% | -2.10 |
| pass | caught_teammate | 6 | 177 | 8.14% | 3.95% | +4.18 |
| pass | caught_teammate | 7 | 176 | 8.78% | 10.80% | -2.02 |
| pass | caught_teammate | 8 | 177 | 9.47% | 12.43% | -2.95 |
| pass | caught_teammate | 9 | 176 | 10.62% | 9.66% | +0.97 |
| pass | caught_teammate | 10 | 177 | 12.70% | 14.69% | -1.99 |
| pass | complete_any | 1 | 176 | 34.69% | 35.23% | -0.54 |
| pass | complete_any | 2 | 177 | 41.01% | 41.24% | -0.24 |
| pass | complete_any | 3 | 176 | 44.59% | 47.73% | -3.14 |
| pass | complete_any | 4 | 177 | 48.08% | 49.72% | -1.64 |
| pass | complete_any | 5 | 176 | 51.17% | 52.27% | -1.10 |
| pass | complete_any | 6 | 177 | 54.23% | 62.71% | -8.49 |
| pass | complete_any | 7 | 176 | 57.07% | 57.95% | -0.89 |
| pass | complete_any | 8 | 177 | 60.41% | 63.28% | -2.87 |
| pass | complete_any | 9 | 176 | 64.30% | 68.18% | -3.88 |
| pass | complete_any | 10 | 177 | 70.22% | 77.40% | -7.18 |
| pass | intercepted | 1 | 176 | 2.99% | 3.98% | -0.98 |
| pass | intercepted | 2 | 177 | 3.79% | 5.65% | -1.86 |
| pass | intercepted | 3 | 176 | 4.51% | 6.25% | -1.74 |
| pass | intercepted | 4 | 177 | 5.23% | 7.91% | -2.68 |
| pass | intercepted | 5 | 176 | 5.78% | 4.55% | +1.23 |
| pass | intercepted | 6 | 177 | 6.16% | 3.39% | +2.77 |
| pass | intercepted | 7 | 176 | 6.50% | 5.68% | +0.82 |
| pass | intercepted | 8 | 177 | 6.84% | 3.39% | +3.45 |
| pass | intercepted | 9 | 176 | 7.29% | 10.80% | -3.51 |
| pass | intercepted | 10 | 177 | 8.28% | 6.21% | +2.06 |
| pass | loose_opponent | 1 | 176 | 6.80% | 3.41% | +3.39 |
| pass | loose_opponent | 2 | 177 | 9.50% | 9.60% | -0.11 |
| pass | loose_opponent | 3 | 176 | 11.04% | 11.36% | -0.32 |
| pass | loose_opponent | 4 | 177 | 12.48% | 10.17% | +2.31 |
| pass | loose_opponent | 5 | 176 | 13.72% | 12.50% | +1.22 |
| pass | loose_opponent | 6 | 177 | 14.97% | 9.60% | +5.37 |
| pass | loose_opponent | 7 | 176 | 16.38% | 19.32% | -2.93 |
| pass | loose_opponent | 8 | 177 | 17.90% | 18.08% | -0.18 |
| pass | loose_opponent | 9 | 176 | 20.07% | 16.48% | +3.59 |
| pass | loose_opponent | 10 | 177 | 24.02% | 20.34% | +3.68 |
| pass | loose_own | 1 | 176 | 6.83% | 6.25% | +0.58 |
| pass | loose_own | 2 | 177 | 9.30% | 9.04% | +0.26 |
| pass | loose_own | 3 | 176 | 10.94% | 9.66% | +1.28 |
| pass | loose_own | 4 | 177 | 12.41% | 10.17% | +2.24 |
| pass | loose_own | 5 | 176 | 13.96% | 13.64% | +0.33 |
| pass | loose_own | 6 | 177 | 15.67% | 16.38% | -0.71 |
| pass | loose_own | 7 | 176 | 17.34% | 18.75% | -1.41 |
| pass | loose_own | 8 | 177 | 19.58% | 16.38% | +3.19 |
| pass | loose_own | 9 | 176 | 23.01% | 22.16% | +0.85 |
| pass | loose_own | 10 | 177 | 29.59% | 31.07% | -1.49 |
| pass | out_of_bounds | 1 | 176 | 4.00% | 4.55% | -0.55 |
| pass | out_of_bounds | 2 | 177 | 6.52% | 6.21% | +0.31 |
| pass | out_of_bounds | 3 | 176 | 8.01% | 7.39% | +0.63 |
| pass | out_of_bounds | 4 | 177 | 9.24% | 7.91% | +1.33 |
| pass | out_of_bounds | 5 | 176 | 10.23% | 11.36% | -1.13 |
| pass | out_of_bounds | 6 | 177 | 11.30% | 9.60% | +1.69 |
| pass | out_of_bounds | 7 | 176 | 12.57% | 10.80% | +1.77 |
| pass | out_of_bounds | 8 | 177 | 14.07% | 14.12% | -0.05 |
| pass | out_of_bounds | 9 | 176 | 15.87% | 14.20% | +1.67 |
| pass | out_of_bounds | 10 | 177 | 19.40% | 15.82% | +3.58 |

The three-point gate has 12 failed deciles.

| Outcomes | Class | Decile | n | Predicted | Observed | Gap (pp) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| pass | intercepted | 8 | 177 | 6.84% | 3.39% | +3.45 |
| pass | intercepted | 9 | 176 | 7.29% | 10.80% | -3.51 |
| pass | caught_target | 1 | 176 | 26.46% | 22.73% | +3.73 |
| pass | caught_target | 3 | 176 | 37.00% | 40.34% | -3.34 |
| pass | caught_target | 6 | 177 | 45.95% | 42.94% | +3.01 |
| pass | caught_target | 7 | 176 | 48.55% | 56.25% | -7.70 |
| pass | caught_target | 9 | 176 | 55.87% | 61.93% | -6.06 |
| pass | caught_target | 10 | 177 | 62.35% | 72.88% | -10.53 |
| pass | complete_any | 3 | 176 | 44.59% | 47.73% | -3.14 |
| pass | complete_any | 6 | 177 | 54.23% | 62.71% | -8.49 |
| pass | complete_any | 9 | 176 | 64.30% | 68.18% | -3.88 |
| pass | complete_any | 10 | 177 | 70.22% | 77.40% | -7.18 |
