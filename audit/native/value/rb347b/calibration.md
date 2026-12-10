# Outcome calibration

The fitted holdout tables use only seeds 6–10. Brier is the mean sum of squared class errors.

## Training coefficients

| Model | Training n | Class | Standardized intercept | Largest absolute standardized slopes |
| --- | ---: | --- | ---: | --- |
| contact | 96,089 | continues (58,823) | +0.2382 | speed +0.1413, strength +0.0943, brace -0.0573 |
| contact | 96,089 | loss (37,266) | -0.2382 | speed -0.1413, strength -0.0943, brace +0.0573 |
| contact_loss | 37,266 | tackled (37,263) | +7.3603 | held -0.4168, balance -0.3798, contact_s -0.2589 |
| contact_loss | 37,266 | fumble (3) | -3.3674 | held +0.5069, balance +0.4572, contact_s +0.3082 |
| contact_loss | 37,266 | strip (0) | -3.9929 | held -0.0901, balance -0.0774, contact_s -0.0493 |
| handoff | 28,174 | complete (28,169) | +6.4532 | excess_gap_m -0.3823, receiver_catching +0.3092, passer_catching -0.1974 |
| handoff | 28,174 | loose_own (3) | -3.0262 | receiver_catching -0.3074, hand_speed +0.1815, max(excess_gap_m − 0, 0) -0.1713 |
| handoff | 28,174 | loose_opponent (2) | -3.4270 | passer_catching +0.2908, excess_gap_m +0.2256, passer_throwing +0.1564 |
| pass | 73,808 | caught_target (30,704) | +1.1416 | distance_m -0.4568, flight_s +0.3891, max(lane_margin − 2, 0) -0.3508 |
| pass | 73,808 | caught_teammate (5,798) | -0.5292 | distance_m +0.6072, max(pressure − 3, 0) -0.5186, pressure +0.4935 |
| pass | 73,808 | intercepted (4,244) | -0.8519 | distance_m -0.3241, flight_s +0.3145, max(pressure − 3, 0) -0.1933 |
| pass | 73,808 | loose_own (12,499) | +0.2004 | distance_m +0.2311, receiver_catching -0.2003, lane_margin -0.1614 |
| pass | 73,808 | loose_opponent (11,447) | +0.1369 | pressure -0.2588, receiver_catching -0.2271, max(lane_margin − 0, 0) +0.1717 |
| pass | 73,808 | out_of_bounds (9,116) | -0.0977 | flight_s -0.4390, max(pressure − 3, 0) +0.3228, max(lane_margin − 2, 0) +0.2723 |

The complete coefficients, feature order, means and scales are in `../outcome_models.json`.

## Held-out Brier

| Outcomes | Holdout n | V1 forecast | Fitted |
| --- | ---: | ---: | ---: |
| contact | 2,438 | 0.495044 | 0.463303 |
| handoff | 769 | 0.005642 | 0.000000 |
| pass | 1,765 | 1.031013 | 0.694513 |

## Held-out deciles

Predicted and observed columns are percentages. Deciles rank each outcome separately.

| Outcomes | Class | Decile | n | Predicted | Observed | Gap (pp) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| contact | continues | 1 | 243 | 44.30% | 51.44% | -7.14 |
| contact | continues | 2 | 244 | 50.52% | 53.28% | -2.76 |
| contact | continues | 3 | 244 | 53.74% | 51.64% | +2.10 |
| contact | continues | 4 | 244 | 56.40% | 55.74% | +0.67 |
| contact | continues | 5 | 244 | 59.00% | 63.52% | -4.52 |
| contact | continues | 6 | 243 | 61.36% | 62.55% | -1.20 |
| contact | continues | 7 | 244 | 63.87% | 63.52% | +0.35 |
| contact | continues | 8 | 244 | 66.72% | 62.70% | +4.02 |
| contact | continues | 9 | 244 | 70.33% | 71.31% | -0.98 |
| contact | continues | 10 | 244 | 76.65% | 77.05% | -0.40 |
| contact | fumble | 1 | 243 | 0.00% | 0.00% | +0.00 |
| contact | fumble | 2 | 244 | 0.00% | 0.00% | +0.00 |
| contact | fumble | 3 | 244 | 0.00% | 0.00% | +0.00 |
| contact | fumble | 4 | 244 | 0.00% | 0.00% | +0.00 |
| contact | fumble | 5 | 244 | 0.00% | 0.00% | +0.00 |
| contact | fumble | 6 | 243 | 0.00% | 0.00% | +0.00 |
| contact | fumble | 7 | 244 | 0.00% | 0.00% | +0.00 |
| contact | fumble | 8 | 244 | 0.00% | 0.00% | +0.00 |
| contact | fumble | 9 | 244 | 0.00% | 0.00% | +0.00 |
| contact | fumble | 10 | 244 | 0.03% | 0.00% | +0.03 |
| contact | strip | 1 | 243 | 0.00% | 0.00% | +0.00 |
| contact | strip | 2 | 244 | 0.00% | 0.00% | +0.00 |
| contact | strip | 3 | 244 | 0.00% | 0.00% | +0.00 |
| contact | strip | 4 | 244 | 0.00% | 0.00% | +0.00 |
| contact | strip | 5 | 244 | 0.00% | 0.00% | +0.00 |
| contact | strip | 6 | 243 | 0.00% | 0.00% | +0.00 |
| contact | strip | 7 | 244 | 0.00% | 0.00% | +0.00 |
| contact | strip | 8 | 244 | 0.00% | 0.00% | +0.00 |
| contact | strip | 9 | 244 | 0.00% | 0.00% | +0.00 |
| contact | strip | 10 | 244 | 0.00% | 0.00% | +0.00 |
| contact | tackled | 1 | 243 | 23.33% | 23.05% | +0.29 |
| contact | tackled | 2 | 244 | 29.65% | 28.69% | +0.96 |
| contact | tackled | 3 | 244 | 33.26% | 37.30% | -4.03 |
| contact | tackled | 4 | 244 | 36.11% | 36.48% | -0.36 |
| contact | tackled | 5 | 244 | 38.64% | 37.30% | +1.34 |
| contact | tackled | 6 | 243 | 40.99% | 36.21% | +4.77 |
| contact | tackled | 7 | 244 | 43.58% | 44.67% | -1.09 |
| contact | tackled | 8 | 244 | 46.25% | 47.95% | -1.71 |
| contact | tackled | 9 | 244 | 49.46% | 46.31% | +3.15 |
| contact | tackled | 10 | 244 | 55.68% | 49.18% | +6.50 |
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
| pass | caught_target | 1 | 176 | 27.06% | 26.70% | +0.36 |
| pass | caught_target | 2 | 177 | 33.25% | 27.12% | +6.13 |
| pass | caught_target | 3 | 176 | 37.09% | 39.77% | -2.69 |
| pass | caught_target | 4 | 177 | 40.08% | 44.07% | -3.99 |
| pass | caught_target | 5 | 176 | 43.05% | 44.32% | -1.26 |
| pass | caught_target | 6 | 177 | 45.87% | 45.20% | +0.67 |
| pass | caught_target | 7 | 176 | 48.59% | 53.98% | -5.38 |
| pass | caught_target | 8 | 177 | 51.89% | 54.24% | -2.35 |
| pass | caught_target | 9 | 176 | 55.88% | 61.36% | -5.48 |
| pass | caught_target | 10 | 177 | 62.31% | 72.32% | -10.01 |
| pass | caught_teammate | 1 | 176 | 4.89% | 4.55% | +0.34 |
| pass | caught_teammate | 2 | 177 | 5.84% | 4.52% | +1.32 |
| pass | caught_teammate | 3 | 176 | 6.49% | 6.25% | +0.24 |
| pass | caught_teammate | 4 | 177 | 6.98% | 10.17% | -3.19 |
| pass | caught_teammate | 5 | 176 | 7.47% | 7.95% | -0.48 |
| pass | caught_teammate | 6 | 177 | 8.07% | 6.21% | +1.86 |
| pass | caught_teammate | 7 | 176 | 8.71% | 9.66% | -0.95 |
| pass | caught_teammate | 8 | 177 | 9.40% | 13.56% | -4.16 |
| pass | caught_teammate | 9 | 176 | 10.50% | 9.09% | +1.41 |
| pass | caught_teammate | 10 | 177 | 12.56% | 14.69% | -2.13 |
| pass | complete_any | 1 | 176 | 35.22% | 36.93% | -1.71 |
| pass | complete_any | 2 | 177 | 41.00% | 40.68% | +0.33 |
| pass | complete_any | 3 | 176 | 44.52% | 46.59% | -2.08 |
| pass | complete_any | 4 | 177 | 47.87% | 50.85% | -2.98 |
| pass | complete_any | 5 | 176 | 51.19% | 53.41% | -2.22 |
| pass | complete_any | 6 | 177 | 54.14% | 58.19% | -4.05 |
| pass | complete_any | 7 | 176 | 57.12% | 61.36% | -4.24 |
| pass | complete_any | 8 | 177 | 60.49% | 60.45% | +0.04 |
| pass | complete_any | 9 | 176 | 64.26% | 69.89% | -5.62 |
| pass | complete_any | 10 | 177 | 70.18% | 77.40% | -7.22 |
| pass | intercepted | 1 | 176 | 2.97% | 4.55% | -1.58 |
| pass | intercepted | 2 | 177 | 3.76% | 5.65% | -1.89 |
| pass | intercepted | 3 | 176 | 4.48% | 4.55% | -0.07 |
| pass | intercepted | 4 | 177 | 5.15% | 7.91% | -2.76 |
| pass | intercepted | 5 | 176 | 5.71% | 4.55% | +1.16 |
| pass | intercepted | 6 | 177 | 6.08% | 6.21% | -0.14 |
| pass | intercepted | 7 | 176 | 6.39% | 1.70% | +4.68 |
| pass | intercepted | 8 | 177 | 6.70% | 8.47% | -1.77 |
| pass | intercepted | 9 | 176 | 7.12% | 6.25% | +0.87 |
| pass | intercepted | 10 | 177 | 8.07% | 7.91% | +0.16 |
| pass | loose_opponent | 1 | 176 | 6.55% | 4.55% | +2.01 |
| pass | loose_opponent | 2 | 177 | 9.20% | 8.47% | +0.73 |
| pass | loose_opponent | 3 | 176 | 10.80% | 13.07% | -2.27 |
| pass | loose_opponent | 4 | 177 | 12.16% | 12.99% | -0.83 |
| pass | loose_opponent | 5 | 176 | 13.51% | 11.93% | +1.58 |
| pass | loose_opponent | 6 | 177 | 14.75% | 9.04% | +5.71 |
| pass | loose_opponent | 7 | 176 | 16.20% | 14.77% | +1.43 |
| pass | loose_opponent | 8 | 177 | 17.73% | 17.51% | +0.22 |
| pass | loose_opponent | 9 | 176 | 19.59% | 18.75% | +0.84 |
| pass | loose_opponent | 10 | 177 | 22.97% | 19.77% | +3.20 |
| pass | loose_own | 1 | 176 | 6.66% | 7.39% | -0.73 |
| pass | loose_own | 2 | 177 | 9.07% | 5.65% | +3.42 |
| pass | loose_own | 3 | 176 | 10.76% | 11.93% | -1.18 |
| pass | loose_own | 4 | 177 | 12.20% | 13.56% | -1.36 |
| pass | loose_own | 5 | 176 | 13.86% | 13.64% | +0.22 |
| pass | loose_own | 6 | 177 | 15.31% | 12.43% | +2.88 |
| pass | loose_own | 7 | 176 | 16.85% | 18.75% | -1.90 |
| pass | loose_own | 8 | 177 | 18.96% | 18.08% | +0.88 |
| pass | loose_own | 9 | 176 | 22.34% | 25.00% | -2.66 |
| pass | loose_own | 10 | 177 | 28.36% | 27.12% | +1.24 |
| pass | out_of_bounds | 1 | 176 | 6.65% | 6.82% | -0.17 |
| pass | out_of_bounds | 2 | 177 | 8.06% | 5.65% | +2.42 |
| pass | out_of_bounds | 3 | 176 | 9.08% | 9.66% | -0.58 |
| pass | out_of_bounds | 4 | 177 | 10.15% | 9.60% | +0.54 |
| pass | out_of_bounds | 5 | 176 | 11.15% | 6.82% | +4.33 |
| pass | out_of_bounds | 6 | 177 | 12.17% | 15.25% | -3.09 |
| pass | out_of_bounds | 7 | 176 | 13.21% | 6.82% | +6.39 |
| pass | out_of_bounds | 8 | 177 | 14.39% | 11.86% | +2.52 |
| pass | out_of_bounds | 9 | 176 | 15.86% | 15.34% | +0.52 |
| pass | out_of_bounds | 10 | 177 | 18.86% | 14.12% | +4.74 |

The three-point gate has 10 failed deciles.

| Outcomes | Class | Decile | n | Predicted | Observed | Gap (pp) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| pass | intercepted | 7 | 176 | 6.39% | 1.70% | +4.68 |
| pass | caught_target | 2 | 177 | 33.25% | 27.12% | +6.13 |
| pass | caught_target | 4 | 177 | 40.08% | 44.07% | -3.99 |
| pass | caught_target | 7 | 176 | 48.59% | 53.98% | -5.38 |
| pass | caught_target | 9 | 176 | 55.88% | 61.36% | -5.48 |
| pass | caught_target | 10 | 177 | 62.31% | 72.32% | -10.01 |
| pass | complete_any | 6 | 177 | 54.14% | 58.19% | -4.05 |
| pass | complete_any | 7 | 176 | 57.12% | 61.36% | -4.24 |
| pass | complete_any | 9 | 176 | 64.26% | 69.89% | -5.62 |
| pass | complete_any | 10 | 177 | 70.18% | 77.40% | -7.22 |
