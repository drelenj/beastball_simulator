# RB-3.41 trial measures

Counts are per team per game except CPU seconds and signed stronger-team margin. Rates are percentages.
The pair is the independent sampling unit. Existing named box scores and event witnesses are in the raw records.
Pass attempts are grouped by intended recipient, completions by actual teammate who secured the pass, and drops by intended recipient.

## Catch security at a 0.4 normalized miss and 0.4 kg ball

| Arm | Catching | Players | 40 m/s | 55 m/s | 70 m/s |
|---|---|---:|---:|---:|---:|
| FINAL2 | <.60 | 92 | 78.51% | 3.61% | 0.08% |
| FINAL2 | .60–.69 | 278 | 99.10% | 60.22% | 8.31% |
| FINAL2 | .70–.79 | 252 | 99.99% | 99.20% | 79.39% |
| FINAL2 | .80+ | 90 | 100.00% | 100.00% | 99.90% |
| FINAL2_C6A | <.60 | 92 | 94.21% | 29.96% | 1.20% |
| FINAL2_C6A | .60–.69 | 278 | 99.90% | 86.89% | 17.61% |
| FINAL2_C6A | .70–.79 | 252 | 99.99% | 98.57% | 62.90% |
| FINAL2_C6A | .80+ | 90 | 100.00% | 99.84% | 93.13% |
| FINAL2_C6B | <.60 | 92 | 84.66% | 36.44% | 8.54% |
| FINAL2_C6B | .60–.69 | 278 | 97.16% | 73.58% | 30.22% |
| FINAL2_C6B | .70–.79 | 252 | 99.11% | 89.82% | 57.09% |
| FINAL2_C6B | .80+ | 90 | 99.70% | 96.34% | 79.54% |

### G2a wide DEV (7/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 24.36 | 24.07 | -0.29 | 3.29 |
| attempt_share_pct | 36.46 | 34.71 | -1.74 | 2.09 |
| attempted_by_target/.60–.69 | 41.00 | 105.71 | +64.71 | 2.63 |
| attempted_by_target/.70–.79 | 135.71 | 142.57 | +6.86 | 4.85 |
| attempted_by_target/.80+ | 85.29 | 1.57 | -83.71 | 6.76 |
| attempted_by_target/<.60 | 2.29 | 1.29 | -1.00 | 0.65 |
| attempted_by_target/unattributed | 9.07 | 8.79 | -0.29 | 1.28 |
| attempts | 44.71 | 41.07 | -3.64 | 3.49 |
| boundary | 29.21 | 28.50 | -0.71 | 2.41 |
| boundary/carrier/sideline | 4.79 | 4.29 | -0.50 | 0.65 |
| boundary/loose/sideline | 8.71 | 7.71 | -1.00 | 1.04 |
| boundary/passed/sideline | 10.93 | 10.71 | -0.21 | 0.98 |
| boundary/shot/sideline | 4.79 | 5.79 | +1.00 | 1.13 |
| box_faced | 48.43 | 45.07 | -3.36 | 3.27 |
| box_save_pct | 22.80 | 22.84 | +0.05 | 1.83 |
| box_saves | 11.07 | 10.29 | -0.79 | 1.02 |
| carry_goals | 2.43 | 1.71 | -0.71 | 0.53 |
| completed_by_target/.60–.69 | 32.71 | 85.79 | +53.07 | 2.85 |
| completed_by_target/.70–.79 | 115.36 | 121.36 | +6.00 | 4.55 |
| completed_by_target/.80+ | 74.64 | 1.57 | -73.07 | 5.40 |
| completed_by_target/<.60 | 1.21 | 1.14 | -0.07 | 0.28 |
| cpu_s | 298.75 | 298.60 | -0.15 | 5.43 |
| drops/.60–.69 | 2.43 | 6.86 | +4.43 | 0.91 |
| drops/.70–.79 | 5.29 | 5.29 | +0.00 | 1.14 |
| drops/.80+ | 1.07 | 0.07 | -1.00 | 0.27 |
| drops/<.60 | 0.14 | 0.00 | -0.14 | 0.14 |
| end/ZR-1 | 1.21 | 1.07 | -0.14 | 0.28 |
| end/ZR-C | 1.71 | 2.00 | +0.29 | 0.39 |
| end/ZR-T | 1.00 | 1.29 | +0.29 | 0.57 |
| end/boundary | 28.07 | 26.07 | -2.00 | 2.22 |
| end/first_tackle | 0.00 | 0.07 | +0.07 | 0.07 |
| end/fumble | 5.14 | 5.29 | +0.14 | 0.30 |
| end/interception | 25.36 | 26.36 | +1.00 | 1.73 |
| end/nth_tackle | 7.50 | 8.50 | +1.00 | 1.11 |
| end/offence_minor_turnover | 0.07 | 0.00 | -0.07 | 0.07 |
| end/opponent_control | 12.57 | 11.43 | -1.14 | 1.73 |
| end/own_goal | 0.21 | 0.71 | +0.50 | 0.22 |
| end/period_end | 2.00 | 2.00 | +0.00 | 0.00 |
| end/possession_expiry | 6.07 | 5.07 | -1.00 | 0.99 |
| end/score | 25.50 | 22.57 | -2.93 | 2.08 |
| end/strip | 1.50 | 1.21 | -0.29 | 0.41 |
| end/turnover | 4.14 | 4.00 | -0.14 | 0.71 |
| end/zone_residence | 0.57 | 0.57 | +0.00 | 0.22 |
| event_faced | 48.43 | 45.07 | -3.36 | 3.27 |
| event_save_pct | 16.61 | 17.40 | +0.79 | 1.66 |
| event_saves | 8.07 | 7.86 | -0.21 | 0.93 |
| freeze_points | 16.71 | 17.43 | +0.71 | 0.43 |
| freezes | 9.50 | 9.86 | +0.36 | 0.47 |
| illegal | 0.36 | 0.36 | +0.00 | 0.31 |
| interceptions | 25.43 | 26.64 | +1.21 | 1.76 |
| play_clock | 6.07 | 5.14 | -0.93 | 1.01 |
| points | 96.93 | 87.21 | -9.71 | 7.99 |
| points/carry | 17.00 | 12.00 | -5.00 | 3.73 |
| points/full_goal_award | 0.21 | 0.00 | -0.21 | 0.21 |
| points/half_goal | 0.21 | 0.14 | -0.07 | 0.20 |
| points/own | 0.57 | 1.43 | +0.86 | 0.51 |
| points/throw_2 | 3.00 | 2.14 | -0.86 | 0.86 |
| points/throw_3 | 39.64 | 32.36 | -7.29 | 2.88 |
| points/throw_4 | 36.29 | 39.14 | +2.86 | 3.49 |
| possessions | 122.64 | 118.21 | -4.43 | 3.52 |
| stretch_goals | 0.50 | 0.14 | -0.36 | 0.26 |
| stretch_starts | 0.64 | 0.64 | +0.00 | 0.33 |
| stronger_margin | 41.86 | 33.57 | -8.29 | 15.48 |

### G2b wide DEV (6/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 22.83 | 25.92 | +3.08 | 2.68 |
| attempt_share_pct | 36.49 | 33.16 | -3.34 | 2.17 |
| attempted_by_target/.60–.69 | 41.08 | 35.67 | -5.42 | 2.87 |
| attempted_by_target/.70–.79 | 138.17 | 142.25 | +4.08 | 5.00 |
| attempted_by_target/.80+ | 77.92 | 76.92 | -1.00 | 5.09 |
| attempted_by_target/<.60 | 2.67 | 1.92 | -0.75 | 0.51 |
| attempted_by_target/unattributed | 8.83 | 9.92 | +1.08 | 0.77 |
| attempts | 44.17 | 39.58 | -4.58 | 3.68 |
| boundary | 28.00 | 31.00 | +3.00 | 1.49 |
| boundary/carrier/sideline | 4.58 | 4.25 | -0.33 | 0.84 |
| boundary/loose/sideline | 8.33 | 8.83 | +0.50 | 1.45 |
| boundary/passed/sideline | 10.42 | 10.67 | +0.25 | 0.80 |
| boundary/shot/sideline | 4.67 | 7.25 | +2.58 | 1.21 |
| box_faced | 47.50 | 42.67 | -4.83 | 3.35 |
| box_save_pct | 22.27 | 19.46 | -2.81 | 1.47 |
| box_saves | 10.58 | 8.25 | -2.33 | 1.10 |
| carry_goals | 2.42 | 1.83 | -0.58 | 0.72 |
| completed_by_target/.60–.69 | 32.17 | 27.67 | -4.50 | 2.08 |
| completed_by_target/.70–.79 | 117.58 | 119.33 | +1.75 | 4.06 |
| completed_by_target/.80+ | 68.50 | 66.33 | -2.17 | 5.60 |
| completed_by_target/<.60 | 1.42 | 1.50 | +0.08 | 0.08 |
| cpu_s | 295.23 | 302.97 | +7.74 | 7.32 |
| drops/.60–.69 | 2.50 | 2.42 | -0.08 | 0.79 |
| drops/.70–.79 | 4.75 | 4.58 | -0.17 | 1.42 |
| drops/.80+ | 1.00 | 1.17 | +0.17 | 0.69 |
| drops/<.60 | 0.17 | 0.17 | +0.00 | 0.13 |
| end/ZR-1 | 1.25 | 0.58 | -0.67 | 0.44 |
| end/ZR-C | 1.58 | 1.42 | -0.17 | 0.48 |
| end/ZR-T | 0.92 | 0.83 | -0.08 | 0.40 |
| end/boundary | 27.08 | 28.92 | +1.83 | 1.41 |
| end/first_tackle | 0.00 | 0.08 | +0.08 | 0.08 |
| end/fumble | 5.17 | 4.67 | -0.50 | 0.63 |
| end/interception | 25.50 | 26.67 | +1.17 | 1.39 |
| end/nth_tackle | 7.00 | 7.83 | +0.83 | 1.30 |
| end/offence_minor_turnover | 0.08 | 0.00 | -0.08 | 0.08 |
| end/opponent_control | 12.17 | 9.25 | -2.92 | 1.52 |
| end/own_goal | 0.08 | 0.58 | +0.50 | 0.18 |
| end/period_end | 2.00 | 2.08 | +0.08 | 0.08 |
| end/possession_expiry | 6.42 | 7.08 | +0.67 | 1.35 |
| end/score | 25.50 | 22.75 | -2.75 | 1.57 |
| end/strip | 1.58 | 2.67 | +1.08 | 0.66 |
| end/turnover | 4.00 | 3.33 | -0.67 | 0.57 |
| end/zone_residence | 0.67 | 0.58 | -0.08 | 0.37 |
| event_faced | 47.50 | 42.67 | -4.83 | 3.35 |
| event_save_pct | 16.60 | 13.61 | -2.99 | 1.94 |
| event_saves | 7.92 | 5.75 | -2.17 | 1.17 |
| freeze_points | 16.83 | 16.92 | +0.08 | 1.15 |
| freezes | 9.50 | 9.58 | +0.08 | 0.96 |
| illegal | 0.33 | 0.42 | +0.08 | 0.20 |
| interceptions | 25.58 | 26.92 | +1.33 | 1.38 |
| play_clock | 6.42 | 7.08 | +0.67 | 1.35 |
| points | 97.25 | 87.08 | -10.17 | 5.95 |
| points/carry | 16.92 | 12.83 | -4.08 | 5.07 |
| points/full_goal_award | 0.25 | 0.00 | -0.25 | 0.25 |
| points/half_goal | 0.25 | 0.33 | +0.08 | 0.08 |
| points/own | 0.33 | 1.33 | +1.00 | 0.52 |
| points/throw_2 | 2.83 | 2.83 | +0.00 | 0.68 |
| points/throw_3 | 40.00 | 31.75 | -8.25 | 5.09 |
| points/throw_4 | 36.67 | 38.00 | +1.33 | 4.67 |
| possessions | 121.00 | 119.33 | -1.67 | 3.62 |
| stretch_goals | 0.58 | 0.75 | +0.17 | 0.33 |
| stretch_starts | 0.67 | 1.08 | +0.42 | 0.47 |
| stronger_margin | 50.50 | 23.83 | -26.67 | 9.52 |

### G3a wide DEV (6/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 22.83 | 21.33 | -1.50 | 1.61 |
| attempt_share_pct | 36.49 | 36.01 | -0.48 | 2.07 |
| attempted_by_target/.60–.69 | 41.08 | 36.00 | -5.08 | 1.12 |
| attempted_by_target/.70–.79 | 138.17 | 140.67 | +2.50 | 4.75 |
| attempted_by_target/.80+ | 77.92 | 71.75 | -6.17 | 4.38 |
| attempted_by_target/<.60 | 2.67 | 2.08 | -0.58 | 0.37 |
| attempted_by_target/unattributed | 8.83 | 11.00 | +2.17 | 0.85 |
| attempts | 44.17 | 42.17 | -2.00 | 2.91 |
| boundary | 28.00 | 29.83 | +1.83 | 2.02 |
| boundary/carrier/sideline | 4.58 | 4.83 | +0.25 | 1.25 |
| boundary/loose/sideline | 8.33 | 7.58 | -0.75 | 1.46 |
| boundary/passed/sideline | 10.42 | 11.00 | +0.58 | 0.77 |
| boundary/shot/sideline | 4.67 | 6.42 | +1.75 | 0.69 |
| box_faced | 47.50 | 45.67 | -1.83 | 2.37 |
| box_save_pct | 22.27 | 20.35 | -1.93 | 0.83 |
| box_saves | 10.58 | 9.33 | -1.25 | 0.42 |
| carry_goals | 2.42 | 1.83 | -0.58 | 0.57 |
| completed_by_target/.60–.69 | 32.17 | 29.83 | -2.33 | 1.51 |
| completed_by_target/.70–.79 | 117.58 | 118.67 | +1.08 | 3.57 |
| completed_by_target/.80+ | 68.50 | 63.25 | -5.25 | 3.17 |
| completed_by_target/<.60 | 1.42 | 1.50 | +0.08 | 0.33 |
| cpu_s | 295.23 | 295.66 | +0.43 | 4.43 |
| drops/.60–.69 | 2.50 | 2.67 | +0.17 | 0.75 |
| drops/.70–.79 | 4.75 | 5.25 | +0.50 | 1.59 |
| drops/.80+ | 1.00 | 0.92 | -0.08 | 0.30 |
| drops/<.60 | 0.17 | 0.08 | -0.08 | 0.20 |
| end/ZR-1 | 1.25 | 0.58 | -0.67 | 0.33 |
| end/ZR-C | 1.58 | 1.25 | -0.33 | 0.28 |
| end/ZR-T | 0.92 | 1.08 | +0.17 | 0.53 |
| end/boundary | 27.08 | 27.75 | +0.67 | 2.33 |
| end/fumble | 5.17 | 5.08 | -0.08 | 0.44 |
| end/interception | 25.50 | 25.25 | -0.25 | 2.14 |
| end/nth_tackle | 7.00 | 9.33 | +2.33 | 0.70 |
| end/offence_minor_turnover | 0.08 | 0.00 | -0.08 | 0.08 |
| end/opponent_control | 12.17 | 10.83 | -1.33 | 1.49 |
| end/own_goal | 0.08 | 0.42 | +0.33 | 0.17 |
| end/period_end | 2.00 | 2.00 | +0.00 | 0.00 |
| end/possession_expiry | 6.42 | 5.67 | -0.75 | 0.76 |
| end/score | 25.50 | 22.75 | -2.75 | 1.27 |
| end/strip | 1.58 | 1.67 | +0.08 | 0.55 |
| end/turnover | 4.00 | 3.17 | -0.83 | 0.77 |
| end/zone_residence | 0.67 | 0.42 | -0.25 | 0.38 |
| event_faced | 47.50 | 45.67 | -1.83 | 2.37 |
| event_save_pct | 16.60 | 14.30 | -2.31 | 1.28 |
| event_saves | 7.92 | 6.58 | -1.33 | 0.44 |
| freeze_points | 16.83 | 17.25 | +0.42 | 0.57 |
| freezes | 9.50 | 9.83 | +0.33 | 0.63 |
| illegal | 0.33 | 0.25 | -0.08 | 0.33 |
| interceptions | 25.58 | 25.33 | -0.25 | 2.22 |
| play_clock | 6.42 | 5.75 | -0.67 | 0.70 |
| points | 97.25 | 89.42 | -7.83 | 3.33 |
| points/carry | 16.92 | 12.83 | -4.08 | 3.98 |
| points/full_goal_award | 0.25 | 0.25 | +0.00 | 0.00 |
| points/half_goal | 0.25 | 0.33 | +0.08 | 0.30 |
| points/own | 0.33 | 0.83 | +0.50 | 0.34 |
| points/throw_2 | 2.83 | 2.67 | -0.17 | 1.30 |
| points/throw_3 | 40.00 | 32.50 | -7.50 | 3.10 |
| points/throw_4 | 36.67 | 40.00 | +3.33 | 3.75 |
| possessions | 121.00 | 117.25 | -3.75 | 3.24 |
| stretch_goals | 0.58 | 0.58 | +0.00 | 0.32 |
| stretch_starts | 0.67 | 1.00 | +0.33 | 0.40 |
| stronger_margin | 50.50 | 54.17 | +3.67 | 16.24 |

### G3b wide DEV (6/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 22.83 | 22.83 | +0.00 | 2.41 |
| attempt_share_pct | 36.49 | 34.45 | -2.04 | 1.08 |
| attempted_by_target/.60–.69 | 41.08 | 37.00 | -4.08 | 3.21 |
| attempted_by_target/.70–.79 | 138.17 | 143.67 | +5.50 | 3.89 |
| attempted_by_target/.80+ | 77.92 | 75.58 | -2.33 | 3.36 |
| attempted_by_target/<.60 | 2.67 | 2.58 | -0.08 | 0.08 |
| attempted_by_target/unattributed | 8.83 | 9.33 | +0.50 | 1.35 |
| attempts | 44.17 | 41.83 | -2.33 | 1.54 |
| boundary | 28.00 | 29.08 | +1.08 | 1.65 |
| boundary/carrier/sideline | 4.58 | 4.25 | -0.33 | 1.08 |
| boundary/loose/sideline | 8.33 | 7.75 | -0.58 | 0.86 |
| boundary/passed/sideline | 10.42 | 11.33 | +0.92 | 0.81 |
| boundary/shot/sideline | 4.67 | 5.75 | +1.08 | 0.72 |
| box_faced | 47.50 | 45.75 | -1.75 | 1.66 |
| box_save_pct | 22.27 | 17.63 | -4.64 | 0.78 |
| box_saves | 10.58 | 8.08 | -2.50 | 0.63 |
| carry_goals | 2.42 | 1.42 | -1.00 | 0.43 |
| completed_by_target/.60–.69 | 32.17 | 27.58 | -4.58 | 1.61 |
| completed_by_target/.70–.79 | 117.58 | 121.75 | +4.17 | 4.48 |
| completed_by_target/.80+ | 68.50 | 67.08 | -1.42 | 3.08 |
| completed_by_target/<.60 | 1.42 | 1.75 | +0.33 | 0.44 |
| cpu_s | 295.23 | 288.53 | -6.71 | 3.70 |
| drops/.60–.69 | 2.50 | 2.75 | +0.25 | 0.62 |
| drops/.70–.79 | 4.75 | 5.92 | +1.17 | 1.01 |
| drops/.80+ | 1.00 | 0.92 | -0.08 | 0.37 |
| drops/<.60 | 0.17 | 0.00 | -0.17 | 0.17 |
| end/ZR-1 | 1.25 | 1.50 | +0.25 | 0.59 |
| end/ZR-C | 1.58 | 1.58 | +0.00 | 0.41 |
| end/ZR-T | 0.92 | 1.50 | +0.58 | 0.44 |
| end/boundary | 27.08 | 27.67 | +0.58 | 1.86 |
| end/fumble | 5.17 | 4.58 | -0.58 | 0.47 |
| end/interception | 25.50 | 26.75 | +1.25 | 1.95 |
| end/nth_tackle | 7.00 | 8.50 | +1.50 | 0.63 |
| end/offence_minor_turnover | 0.08 | 0.00 | -0.08 | 0.08 |
| end/opponent_control | 12.17 | 9.83 | -2.33 | 0.75 |
| end/own_goal | 0.08 | 0.33 | +0.25 | 0.11 |
| end/period_end | 2.00 | 2.00 | +0.00 | 0.00 |
| end/possession_expiry | 6.42 | 6.42 | +0.00 | 0.61 |
| end/score | 25.50 | 24.67 | -0.83 | 0.77 |
| end/strip | 1.58 | 1.83 | +0.25 | 0.53 |
| end/turnover | 4.00 | 3.83 | -0.17 | 1.06 |
| end/zone_residence | 0.67 | 0.42 | -0.25 | 0.34 |
| event_faced | 47.50 | 45.75 | -1.75 | 1.66 |
| event_save_pct | 16.60 | 11.44 | -5.17 | 0.87 |
| event_saves | 7.92 | 5.25 | -2.67 | 0.59 |
| freeze_points | 16.83 | 17.42 | +0.58 | 0.62 |
| freezes | 9.50 | 9.75 | +0.25 | 0.74 |
| illegal | 0.33 | 0.25 | -0.08 | 0.33 |
| interceptions | 25.58 | 26.83 | +1.25 | 1.98 |
| play_clock | 6.42 | 6.42 | +0.00 | 0.61 |
| points | 97.25 | 93.33 | -3.92 | 3.52 |
| points/carry | 16.92 | 9.92 | -7.00 | 3.00 |
| points/full_goal_award | 0.25 | 0.25 | +0.00 | 0.39 |
| points/half_goal | 0.25 | 0.08 | -0.17 | 0.21 |
| points/own | 0.33 | 0.67 | +0.33 | 0.33 |
| points/throw_2 | 2.83 | 2.50 | -0.33 | 1.05 |
| points/throw_3 | 40.00 | 35.25 | -4.75 | 3.25 |
| points/throw_4 | 36.67 | 44.67 | +8.00 | 3.54 |
| possessions | 121.00 | 121.42 | +0.42 | 2.61 |
| stretch_goals | 0.58 | 0.33 | -0.25 | 0.21 |
| stretch_starts | 0.67 | 0.58 | -0.08 | 0.37 |
| stronger_margin | 50.50 | 49.00 | -1.50 | 11.85 |

### FINAL2_C6A DEV (0/12 paired games)

NOT RUN

### FINAL2_C6B DEV (0/12 paired games)

NOT RUN

### FINAL2_C6A HOLDOUT (0/6 paired games)

NOT RUN

### FINAL2_C6B HOLDOUT (0/6 paired games)

NOT RUN
