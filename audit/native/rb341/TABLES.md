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

### G2a wide DEV (8/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 24.69 | 23.25 | -1.44 | 3.08 |
| attempt_share_pct | 36.39 | 34.34 | -2.05 | 1.84 |
| attempted_by_target/.60–.69 | 41.94 | 107.69 | +65.75 | 2.51 |
| attempted_by_target/.70–.79 | 134.56 | 142.00 | +7.44 | 4.24 |
| attempted_by_target/.80+ | 92.19 | 2.88 | -89.31 | 8.10 |
| attempted_by_target/<.60 | 2.00 | 1.12 | -0.88 | 0.58 |
| attempted_by_target/unattributed | 8.94 | 9.19 | +0.25 | 1.23 |
| attempts | 45.38 | 41.06 | -4.31 | 3.09 |
| boundary | 29.88 | 28.94 | -0.94 | 2.10 |
| boundary/carrier/sideline | 4.88 | 3.88 | -1.00 | 0.76 |
| boundary/loose/sideline | 8.56 | 8.00 | -0.56 | 1.00 |
| boundary/passed/sideline | 11.56 | 11.12 | -0.44 | 0.88 |
| boundary/shot/sideline | 4.88 | 5.94 | +1.06 | 0.98 |
| box_faced | 49.38 | 45.00 | -4.38 | 3.01 |
| box_save_pct | 22.74 | 22.94 | +0.20 | 1.60 |
| box_saves | 11.25 | 10.31 | -0.94 | 0.89 |
| carry_goals | 2.19 | 1.81 | -0.38 | 0.57 |
| completed_by_target/.60–.69 | 33.56 | 87.06 | +53.50 | 2.51 |
| completed_by_target/.70–.79 | 114.75 | 120.81 | +6.06 | 3.94 |
| completed_by_target/.80+ | 80.19 | 2.88 | -77.31 | 6.31 |
| completed_by_target/<.60 | 1.06 | 1.00 | -0.06 | 0.24 |
| cpu_s | 303.34 | 299.81 | -3.53 | 5.79 |
| drops/.60–.69 | 2.50 | 7.00 | +4.50 | 0.79 |
| drops/.70–.79 | 5.69 | 5.25 | -0.44 | 1.08 |
| drops/.80+ | 1.19 | 0.12 | -1.06 | 0.24 |
| drops/<.60 | 0.12 | 0.00 | -0.12 | 0.12 |
| end/ZR-1 | 1.12 | 1.00 | -0.12 | 0.25 |
| end/ZR-C | 1.62 | 2.00 | +0.38 | 0.35 |
| end/ZR-T | 0.94 | 1.31 | +0.38 | 0.50 |
| end/boundary | 28.56 | 26.50 | -2.06 | 1.92 |
| end/first_tackle | 0.00 | 0.06 | +0.06 | 0.06 |
| end/fumble | 5.12 | 5.50 | +0.38 | 0.35 |
| end/held_ball | 0.06 | 0.00 | -0.06 | 0.06 |
| end/interception | 25.81 | 26.69 | +0.88 | 1.50 |
| end/nth_tackle | 8.00 | 9.12 | +1.12 | 0.97 |
| end/offence_minor_turnover | 0.06 | 0.00 | -0.06 | 0.06 |
| end/opponent_control | 12.62 | 11.31 | -1.31 | 1.51 |
| end/own_goal | 0.25 | 0.69 | +0.44 | 0.20 |
| end/period_end | 2.06 | 2.00 | -0.06 | 0.06 |
| end/possession_expiry | 6.12 | 4.94 | -1.19 | 0.88 |
| end/score | 25.81 | 22.81 | -3.00 | 1.80 |
| end/strip | 1.56 | 1.25 | -0.31 | 0.35 |
| end/turnover | 4.31 | 3.88 | -0.44 | 0.68 |
| end/zone_residence | 0.62 | 0.50 | -0.12 | 0.23 |
| event_faced | 49.38 | 45.00 | -4.38 | 3.01 |
| event_save_pct | 16.43 | 17.47 | +1.04 | 1.46 |
| event_saves | 8.12 | 7.88 | -0.25 | 0.81 |
| freeze_points | 17.19 | 17.56 | +0.38 | 0.51 |
| freezes | 9.75 | 9.94 | +0.19 | 0.44 |
| illegal | 0.31 | 0.31 | +0.00 | 0.27 |
| interceptions | 25.88 | 27.00 | +1.12 | 1.52 |
| play_clock | 6.12 | 5.00 | -1.12 | 0.90 |
| points | 97.38 | 88.19 | -9.19 | 6.94 |
| points/carry | 15.31 | 12.69 | -2.62 | 4.01 |
| points/full_goal_award | 0.19 | 0.00 | -0.19 | 0.19 |
| points/half_goal | 0.19 | 0.12 | -0.06 | 0.18 |
| points/own | 0.62 | 1.38 | +0.75 | 0.45 |
| points/throw_2 | 3.00 | 2.25 | -0.75 | 0.75 |
| points/throw_3 | 41.06 | 33.00 | -8.06 | 2.61 |
| points/throw_4 | 37.00 | 38.75 | +1.75 | 3.22 |
| possessions | 124.69 | 119.56 | -5.12 | 3.13 |
| stretch_goals | 0.44 | 0.12 | -0.31 | 0.23 |
| stretch_starts | 0.56 | 0.56 | +0.00 | 0.28 |
| stronger_margin | 38.00 | 33.38 | -4.62 | 13.89 |

### G2b wide DEV (8/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 24.69 | 24.94 | +0.25 | 2.70 |
| attempt_share_pct | 36.39 | 33.16 | -3.23 | 1.59 |
| attempted_by_target/.60–.69 | 41.94 | 36.12 | -5.81 | 2.32 |
| attempted_by_target/.70–.79 | 134.56 | 131.94 | -2.62 | 6.01 |
| attempted_by_target/.80+ | 92.19 | 86.69 | -5.50 | 5.27 |
| attempted_by_target/<.60 | 2.00 | 1.44 | -0.56 | 0.39 |
| attempted_by_target/unattributed | 8.94 | 9.75 | +0.81 | 0.62 |
| attempts | 45.38 | 39.75 | -5.62 | 2.81 |
| boundary | 29.88 | 31.50 | +1.62 | 1.49 |
| boundary/carrier/sideline | 4.88 | 4.44 | -0.44 | 0.66 |
| boundary/loose/sideline | 8.56 | 8.31 | -0.25 | 1.23 |
| boundary/passed/sideline | 11.56 | 11.62 | +0.06 | 0.66 |
| boundary/shot/sideline | 4.88 | 7.12 | +2.25 | 0.97 |
| box_faced | 49.38 | 43.31 | -6.06 | 2.68 |
| box_save_pct | 22.74 | 21.53 | -1.21 | 1.64 |
| box_saves | 11.25 | 9.31 | -1.94 | 0.86 |
| carry_goals | 2.19 | 1.94 | -0.25 | 0.59 |
| completed_by_target/.60–.69 | 33.56 | 28.75 | -4.81 | 1.66 |
| completed_by_target/.70–.79 | 114.75 | 110.06 | -4.69 | 5.40 |
| completed_by_target/.80+ | 80.19 | 74.38 | -5.81 | 4.99 |
| completed_by_target/<.60 | 1.06 | 1.12 | +0.06 | 0.06 |
| cpu_s | 303.34 | 305.12 | +1.78 | 6.91 |
| drops/.60–.69 | 2.50 | 2.75 | +0.25 | 0.75 |
| drops/.70–.79 | 5.69 | 4.44 | -1.25 | 1.26 |
| drops/.80+ | 1.19 | 1.38 | +0.19 | 0.53 |
| drops/<.60 | 0.12 | 0.12 | +0.00 | 0.09 |
| end/ZR-1 | 1.12 | 0.69 | -0.44 | 0.38 |
| end/ZR-C | 1.62 | 1.31 | -0.31 | 0.43 |
| end/ZR-T | 0.94 | 0.75 | -0.19 | 0.35 |
| end/boundary | 28.56 | 29.31 | +0.75 | 1.26 |
| end/first_tackle | 0.00 | 0.06 | +0.06 | 0.06 |
| end/fumble | 5.12 | 4.94 | -0.19 | 0.56 |
| end/held_ball | 0.06 | 0.00 | -0.06 | 0.06 |
| end/interception | 25.81 | 26.25 | +0.44 | 1.33 |
| end/nth_tackle | 8.00 | 8.19 | +0.19 | 1.07 |
| end/offence_minor_turnover | 0.06 | 0.00 | -0.06 | 0.06 |
| end/opponent_control | 12.62 | 10.12 | -2.50 | 1.30 |
| end/own_goal | 0.25 | 0.56 | +0.31 | 0.19 |
| end/period_end | 2.06 | 2.06 | +0.00 | 0.09 |
| end/possession_expiry | 6.12 | 7.00 | +0.88 | 1.00 |
| end/score | 25.81 | 22.06 | -3.75 | 1.50 |
| end/strip | 1.56 | 2.81 | +1.25 | 0.52 |
| end/turnover | 4.31 | 3.12 | -1.19 | 0.54 |
| end/zone_residence | 0.62 | 0.56 | -0.06 | 0.33 |
| event_faced | 49.38 | 43.31 | -6.06 | 2.68 |
| event_save_pct | 16.43 | 14.35 | -2.08 | 1.55 |
| event_saves | 8.12 | 6.19 | -1.94 | 0.87 |
| freeze_points | 17.19 | 17.00 | -0.19 | 0.94 |
| freezes | 9.75 | 9.69 | -0.06 | 0.76 |
| illegal | 0.31 | 0.44 | +0.12 | 0.16 |
| interceptions | 25.88 | 26.50 | +0.62 | 1.35 |
| play_clock | 6.12 | 7.00 | +0.88 | 1.00 |
| points | 97.38 | 85.44 | -11.94 | 5.07 |
| points/carry | 15.31 | 13.56 | -1.75 | 4.13 |
| points/full_goal_award | 0.19 | 0.19 | +0.00 | 0.28 |
| points/half_goal | 0.19 | 0.25 | +0.06 | 0.06 |
| points/own | 0.62 | 1.25 | +0.62 | 0.46 |
| points/throw_2 | 3.00 | 3.00 | +0.00 | 0.53 |
| points/throw_3 | 41.06 | 30.94 | -10.12 | 4.76 |
| points/throw_4 | 37.00 | 36.25 | -0.75 | 3.72 |
| possessions | 124.69 | 119.81 | -4.88 | 3.49 |
| stretch_goals | 0.44 | 0.62 | +0.19 | 0.25 |
| stretch_starts | 0.56 | 1.00 | +0.44 | 0.35 |
| stronger_margin | 38.00 | 18.12 | -19.88 | 11.14 |

### G3a wide DEV (8/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 24.69 | 22.44 | -2.25 | 1.36 |
| attempt_share_pct | 36.39 | 35.89 | -0.51 | 1.52 |
| attempted_by_target/.60–.69 | 41.94 | 36.94 | -5.00 | 0.86 |
| attempted_by_target/.70–.79 | 134.56 | 132.12 | -2.44 | 4.92 |
| attempted_by_target/.80+ | 92.19 | 82.94 | -9.25 | 4.11 |
| attempted_by_target/<.60 | 2.00 | 1.56 | -0.44 | 0.29 |
| attempted_by_target/unattributed | 8.94 | 11.75 | +2.81 | 0.77 |
| attempts | 45.38 | 42.38 | -3.00 | 2.30 |
| boundary | 29.88 | 30.19 | +0.31 | 1.81 |
| boundary/carrier/sideline | 4.88 | 4.44 | -0.44 | 1.02 |
| boundary/loose/sideline | 8.56 | 8.19 | -0.38 | 1.36 |
| boundary/passed/sideline | 11.56 | 11.31 | -0.25 | 0.89 |
| boundary/shot/sideline | 4.88 | 6.25 | +1.38 | 0.56 |
| box_faced | 49.38 | 45.69 | -3.69 | 2.13 |
| box_save_pct | 22.74 | 19.90 | -2.84 | 0.89 |
| box_saves | 11.25 | 9.12 | -2.12 | 0.67 |
| carry_goals | 2.19 | 1.69 | -0.50 | 0.44 |
| completed_by_target/.60–.69 | 33.56 | 30.88 | -2.69 | 1.18 |
| completed_by_target/.70–.79 | 114.75 | 112.12 | -2.62 | 3.89 |
| completed_by_target/.80+ | 80.19 | 71.88 | -8.31 | 3.18 |
| completed_by_target/<.60 | 1.06 | 1.12 | +0.06 | 0.24 |
| cpu_s | 303.34 | 297.61 | -5.73 | 5.30 |
| drops/.60–.69 | 2.50 | 2.50 | +0.00 | 0.59 |
| drops/.70–.79 | 5.69 | 4.81 | -0.88 | 1.48 |
| drops/.80+ | 1.19 | 1.06 | -0.12 | 0.23 |
| drops/<.60 | 0.12 | 0.06 | -0.06 | 0.15 |
| end/ZR-1 | 1.12 | 0.69 | -0.44 | 0.29 |
| end/ZR-C | 1.62 | 1.12 | -0.50 | 0.37 |
| end/ZR-T | 0.94 | 1.00 | +0.06 | 0.39 |
| end/boundary | 28.56 | 28.31 | -0.25 | 1.83 |
| end/fumble | 5.12 | 4.94 | -0.19 | 0.33 |
| end/held_ball | 0.06 | 0.00 | -0.06 | 0.06 |
| end/interception | 25.81 | 25.00 | -0.81 | 1.82 |
| end/nth_tackle | 8.00 | 9.31 | +1.31 | 0.91 |
| end/offence_minor_turnover | 0.06 | 0.00 | -0.06 | 0.06 |
| end/opponent_control | 12.62 | 11.12 | -1.50 | 1.10 |
| end/own_goal | 0.25 | 0.44 | +0.19 | 0.16 |
| end/period_end | 2.06 | 2.00 | -0.06 | 0.06 |
| end/possession_expiry | 6.12 | 5.50 | -0.62 | 0.65 |
| end/score | 25.81 | 23.31 | -2.50 | 0.95 |
| end/strip | 1.56 | 1.62 | +0.06 | 0.42 |
| end/turnover | 4.31 | 3.19 | -1.12 | 0.60 |
| end/zone_residence | 0.62 | 0.62 | +0.00 | 0.46 |
| event_faced | 49.38 | 45.69 | -3.69 | 2.13 |
| event_save_pct | 16.43 | 14.28 | -2.16 | 1.01 |
| event_saves | 8.12 | 6.56 | -1.56 | 0.38 |
| freeze_points | 17.19 | 16.94 | -0.25 | 0.65 |
| freezes | 9.75 | 9.56 | -0.19 | 0.57 |
| illegal | 0.31 | 0.31 | +0.00 | 0.25 |
| interceptions | 25.88 | 25.12 | -0.75 | 1.84 |
| play_clock | 6.12 | 5.56 | -0.56 | 0.62 |
| points | 97.38 | 90.19 | -7.19 | 2.53 |
| points/carry | 15.31 | 11.81 | -3.50 | 3.10 |
| points/full_goal_award | 0.19 | 0.19 | +0.00 | 0.00 |
| points/half_goal | 0.19 | 0.31 | +0.12 | 0.23 |
| points/own | 0.62 | 0.88 | +0.25 | 0.31 |
| points/throw_2 | 3.00 | 2.75 | -0.25 | 1.00 |
| points/throw_3 | 41.06 | 33.75 | -7.31 | 2.38 |
| points/throw_4 | 37.00 | 40.50 | +3.50 | 2.97 |
| possessions | 124.69 | 118.19 | -6.50 | 3.36 |
| stretch_goals | 0.44 | 0.50 | +0.06 | 0.24 |
| stretch_starts | 0.56 | 0.94 | +0.38 | 0.30 |
| stronger_margin | 38.00 | 47.62 | +9.62 | 16.08 |

### G3b wide DEV (8/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 24.69 | 22.88 | -1.81 | 2.19 |
| attempt_share_pct | 36.39 | 34.31 | -2.08 | 0.94 |
| attempted_by_target/.60–.69 | 41.94 | 37.88 | -4.06 | 2.50 |
| attempted_by_target/.70–.79 | 134.56 | 133.69 | -0.88 | 5.18 |
| attempted_by_target/.80+ | 92.19 | 85.75 | -6.44 | 4.59 |
| attempted_by_target/<.60 | 2.00 | 1.94 | -0.06 | 0.06 |
| attempted_by_target/unattributed | 8.94 | 8.75 | -0.19 | 1.20 |
| attempts | 45.38 | 41.94 | -3.44 | 1.47 |
| boundary | 29.88 | 28.56 | -1.31 | 2.12 |
| boundary/carrier/sideline | 4.88 | 4.31 | -0.56 | 0.84 |
| boundary/loose/sideline | 8.56 | 8.12 | -0.44 | 0.85 |
| boundary/passed/sideline | 11.56 | 11.00 | -0.56 | 1.20 |
| boundary/shot/sideline | 4.88 | 5.12 | +0.25 | 0.83 |
| box_faced | 49.38 | 45.44 | -3.94 | 1.89 |
| box_save_pct | 22.74 | 18.56 | -4.18 | 1.00 |
| box_saves | 11.25 | 8.44 | -2.81 | 0.60 |
| carry_goals | 2.19 | 1.25 | -0.94 | 0.35 |
| completed_by_target/.60–.69 | 33.56 | 28.44 | -5.12 | 1.31 |
| completed_by_target/.70–.79 | 114.75 | 112.56 | -2.19 | 5.52 |
| completed_by_target/.80+ | 80.19 | 75.69 | -4.50 | 4.12 |
| completed_by_target/<.60 | 1.06 | 1.31 | +0.25 | 0.33 |
| cpu_s | 303.34 | 290.64 | -12.70 | 4.79 |
| drops/.60–.69 | 2.50 | 2.62 | +0.12 | 0.56 |
| drops/.70–.79 | 5.69 | 5.38 | -0.31 | 1.22 |
| drops/.80+ | 1.19 | 1.25 | +0.06 | 0.31 |
| drops/<.60 | 0.12 | 0.00 | -0.12 | 0.12 |
| end/ZR-1 | 1.12 | 1.50 | +0.38 | 0.50 |
| end/ZR-C | 1.62 | 1.62 | +0.00 | 0.31 |
| end/ZR-T | 0.94 | 1.25 | +0.31 | 0.37 |
| end/boundary | 28.56 | 27.19 | -1.38 | 1.97 |
| end/fumble | 5.12 | 4.56 | -0.56 | 0.36 |
| end/held_ball | 0.06 | 0.00 | -0.06 | 0.06 |
| end/interception | 25.81 | 27.62 | +1.81 | 1.58 |
| end/nth_tackle | 8.00 | 8.88 | +0.88 | 0.68 |
| end/offence_minor_turnover | 0.06 | 0.00 | -0.06 | 0.06 |
| end/opponent_control | 12.62 | 10.31 | -2.31 | 0.55 |
| end/own_goal | 0.25 | 0.31 | +0.06 | 0.18 |
| end/period_end | 2.06 | 2.00 | -0.06 | 0.06 |
| end/possession_expiry | 6.12 | 6.19 | +0.06 | 0.47 |
| end/score | 25.81 | 24.50 | -1.31 | 0.89 |
| end/strip | 1.56 | 1.88 | +0.31 | 0.43 |
| end/turnover | 4.31 | 3.88 | -0.44 | 0.83 |
| end/zone_residence | 0.62 | 0.62 | +0.00 | 0.30 |
| event_faced | 49.38 | 45.44 | -3.94 | 1.89 |
| event_save_pct | 16.43 | 12.93 | -3.50 | 1.54 |
| event_saves | 8.12 | 5.88 | -2.25 | 0.63 |
| freeze_points | 17.19 | 17.69 | +0.50 | 0.57 |
| freezes | 9.75 | 10.12 | +0.38 | 0.56 |
| illegal | 0.31 | 0.19 | -0.12 | 0.25 |
| interceptions | 25.88 | 27.69 | +1.81 | 1.60 |
| play_clock | 6.12 | 6.19 | +0.06 | 0.47 |
| points | 97.38 | 91.50 | -5.88 | 3.52 |
| points/carry | 15.31 | 8.75 | -6.56 | 2.42 |
| points/full_goal_award | 0.19 | 0.19 | +0.00 | 0.28 |
| points/half_goal | 0.19 | 0.06 | -0.12 | 0.16 |
| points/own | 0.62 | 0.62 | +0.00 | 0.38 |
| points/throw_2 | 3.00 | 2.38 | -0.62 | 0.84 |
| points/throw_3 | 41.06 | 35.25 | -5.81 | 2.62 |
| points/throw_4 | 37.00 | 44.25 | +7.25 | 3.36 |
| possessions | 124.69 | 122.31 | -2.38 | 2.65 |
| stretch_goals | 0.44 | 0.25 | -0.19 | 0.16 |
| stretch_starts | 0.56 | 0.44 | -0.12 | 0.28 |
| stronger_margin | 38.00 | 46.75 | +8.75 | 11.51 |

### FINAL2_C6A DEV (3/12 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 24.17 | 21.67 | -2.50 | 3.28 |
| attempt_share_pct | 36.18 | 34.38 | -1.79 | 2.39 |
| attempted_by_target/.60–.69 | 102.17 | 104.83 | +2.67 | 6.81 |
| attempted_by_target/.70–.79 | 139.00 | 143.17 | +4.17 | 2.35 |
| attempted_by_target/.80+ | 3.00 | 4.17 | +1.17 | 1.69 |
| attempted_by_target/unattributed | 9.67 | 9.83 | +0.17 | 1.01 |
| attempts | 43.00 | 42.17 | -0.83 | 3.49 |
| boundary | 27.67 | 30.67 | +3.00 | 2.18 |
| boundary/carrier/sideline | 3.83 | 4.33 | +0.50 | 1.76 |
| boundary/loose/sideline | 5.33 | 7.00 | +1.67 | 1.30 |
| boundary/passed/sideline | 11.00 | 10.67 | -0.33 | 0.73 |
| boundary/shot/sideline | 7.50 | 8.67 | +1.17 | 0.67 |
| box_faced | 46.33 | 46.50 | +0.17 | 3.37 |
| box_save_pct | 25.62 | 23.75 | -1.87 | 1.67 |
| box_saves | 12.00 | 11.00 | -1.00 | 0.29 |
| carry_goals | 2.83 | 2.67 | -0.17 | 1.17 |
| completed_by_target/.60–.69 | 83.67 | 84.17 | +0.50 | 8.43 |
| completed_by_target/.70–.79 | 117.50 | 124.00 | +6.50 | 2.57 |
| completed_by_target/.80+ | 3.00 | 3.83 | +0.83 | 1.36 |
| cpu_s | 297.77 | 289.21 | -8.57 | 5.21 |
| drops/.60–.69 | 8.50 | 6.83 | -1.67 | 2.40 |
| drops/.70–.79 | 7.67 | 6.83 | -0.83 | 1.17 |
| drops/.80+ | 0.17 | 0.00 | -0.17 | 0.17 |
| drops/<.60 | 0.00 | 0.00 | +0.00 | 0.00 |
| end/ZR-1 | 2.00 | 1.33 | -0.67 | 0.60 |
| end/ZR-C | 0.50 | 2.00 | +1.50 | 0.87 |
| end/ZR-T | 0.33 | 1.17 | +0.83 | 0.88 |
| end/boundary | 24.83 | 26.83 | +2.00 | 2.29 |
| end/fumble | 5.17 | 5.83 | +0.67 | 0.60 |
| end/interception | 29.17 | 28.50 | -0.67 | 1.42 |
| end/nth_tackle | 8.33 | 9.67 | +1.33 | 2.24 |
| end/opponent_control | 12.33 | 9.50 | -2.83 | 0.93 |
| end/own_goal | 0.17 | 0.33 | +0.17 | 0.17 |
| end/period_end | 2.00 | 2.00 | +0.00 | 0.00 |
| end/possession_expiry | 5.33 | 5.50 | +0.17 | 0.83 |
| end/score | 23.17 | 23.83 | +0.67 | 3.28 |
| end/strip | 2.17 | 2.33 | +0.17 | 1.17 |
| end/turnover | 3.00 | 2.83 | -0.17 | 1.33 |
| end/zone_residence | 0.50 | 0.17 | -0.33 | 0.17 |
| event_faced | 46.33 | 46.50 | +0.17 | 3.37 |
| event_save_pct | 16.16 | 17.61 | +1.44 | 2.50 |
| event_saves | 7.67 | 8.33 | +0.67 | 0.83 |
| freeze_points | 16.50 | 16.33 | -0.17 | 1.01 |
| freezes | 8.83 | 8.67 | -0.17 | 1.01 |
| illegal | 1.00 | 0.17 | -0.83 | 0.44 |
| interceptions | 29.17 | 28.67 | -0.50 | 1.50 |
| play_clock | 5.33 | 5.50 | +0.17 | 0.83 |
| points | 91.67 | 91.67 | +0.00 | 9.00 |
| points/carry | 19.83 | 18.67 | -1.17 | 8.17 |
| points/half_goal | 0.67 | 0.00 | -0.67 | 0.33 |
| points/own | 0.33 | 0.67 | +0.33 | 0.33 |
| points/throw_2 | 2.33 | 1.33 | -1.00 | 1.00 |
| points/throw_3 | 30.50 | 37.00 | +6.50 | 8.19 |
| points/throw_4 | 38.00 | 34.00 | -4.00 | 9.45 |
| possessions | 119.00 | 121.83 | +2.83 | 2.19 |
| stretch_goals | 1.67 | 1.00 | -0.67 | 0.93 |
| stretch_starts | 1.83 | 1.00 | -0.83 | 0.83 |
| stronger_margin | -23.33 | 26.67 | +50.00 | 17.62 |

### FINAL2_C6B DEV (3/12 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 24.17 | 21.50 | -2.67 | 3.38 |
| attempt_share_pct | 36.18 | 34.33 | -1.84 | 1.54 |
| attempted_by_target/.60–.69 | 102.17 | 96.00 | -6.17 | 4.68 |
| attempted_by_target/.70–.79 | 139.00 | 142.17 | +3.17 | 5.63 |
| attempted_by_target/.80+ | 3.00 | 3.67 | +0.67 | 1.20 |
| attempted_by_target/unattributed | 9.67 | 11.17 | +1.50 | 2.08 |
| attempts | 43.00 | 40.00 | -3.00 | 1.04 |
| boundary | 27.67 | 29.50 | +1.83 | 1.01 |
| boundary/carrier/sideline | 3.83 | 5.33 | +1.50 | 1.80 |
| boundary/loose/sideline | 5.33 | 7.50 | +2.17 | 1.17 |
| boundary/passed/sideline | 11.00 | 8.67 | -2.33 | 0.60 |
| boundary/shot/sideline | 7.50 | 8.00 | +0.50 | 1.32 |
| box_faced | 46.33 | 44.00 | -2.33 | 2.67 |
| box_save_pct | 25.62 | 24.79 | -0.83 | 0.79 |
| box_saves | 12.00 | 10.83 | -1.17 | 0.33 |
| carry_goals | 2.83 | 1.83 | -1.00 | 1.15 |
| completed_by_target/.60–.69 | 83.67 | 80.67 | -3.00 | 6.66 |
| completed_by_target/.70–.79 | 117.50 | 119.83 | +2.33 | 3.09 |
| completed_by_target/.80+ | 3.00 | 3.67 | +0.67 | 0.93 |
| cpu_s | 297.77 | 285.04 | -12.74 | 4.10 |
| drops/.60–.69 | 8.50 | 5.17 | -3.33 | 0.88 |
| drops/.70–.79 | 7.67 | 7.67 | +0.00 | 0.76 |
| drops/.80+ | 0.17 | 0.00 | -0.17 | 0.17 |
| drops/<.60 | 0.00 | 0.00 | +0.00 | 0.00 |
| end/ZR-1 | 2.00 | 1.17 | -0.83 | 0.88 |
| end/ZR-C | 0.50 | 1.17 | +0.67 | 0.17 |
| end/ZR-T | 0.33 | 1.83 | +1.50 | 1.04 |
| end/boundary | 24.83 | 26.67 | +1.83 | 1.09 |
| end/fumble | 5.17 | 4.33 | -0.83 | 0.44 |
| end/interception | 29.17 | 27.50 | -1.67 | 0.44 |
| end/nth_tackle | 8.33 | 7.00 | -1.33 | 1.59 |
| end/opponent_control | 12.33 | 11.50 | -0.83 | 1.69 |
| end/own_goal | 0.17 | 0.00 | -0.17 | 0.17 |
| end/period_end | 2.00 | 2.00 | +0.00 | 0.00 |
| end/possession_expiry | 5.33 | 6.67 | +1.33 | 1.45 |
| end/score | 23.17 | 21.83 | -1.33 | 1.01 |
| end/strip | 2.17 | 2.00 | -0.17 | 0.60 |
| end/turnover | 3.00 | 2.00 | -1.00 | 1.04 |
| end/zone_residence | 0.50 | 0.67 | +0.17 | 0.67 |
| event_faced | 46.33 | 44.00 | -2.33 | 2.67 |
| event_save_pct | 16.16 | 16.85 | +0.68 | 1.67 |
| event_saves | 7.67 | 7.33 | -0.33 | 0.83 |
| freeze_points | 16.50 | 17.17 | +0.67 | 0.73 |
| freezes | 8.83 | 9.67 | +0.83 | 0.83 |
| illegal | 1.00 | 0.50 | -0.50 | 0.76 |
| interceptions | 29.17 | 27.50 | -1.67 | 0.44 |
| play_clock | 5.33 | 6.67 | +1.33 | 1.45 |
| points | 91.67 | 81.00 | -10.67 | 2.95 |
| points/carry | 19.83 | 12.83 | -7.00 | 8.08 |
| points/half_goal | 0.67 | 0.33 | -0.33 | 0.33 |
| points/own | 0.33 | 0.00 | -0.33 | 0.33 |
| points/throw_2 | 2.33 | 3.33 | +1.00 | 1.00 |
| points/throw_3 | 30.50 | 32.50 | +2.00 | 2.50 |
| points/throw_4 | 38.00 | 32.00 | -6.00 | 3.06 |
| possessions | 119.00 | 116.33 | -2.67 | 3.19 |
| stretch_goals | 1.67 | 0.33 | -1.33 | 0.83 |
| stretch_starts | 1.83 | 0.50 | -1.33 | 0.60 |
| stronger_margin | -23.33 | -8.00 | +15.33 | 6.89 |

### FINAL2_C6A HOLDOUT (0/6 paired games)

NOT RUN

### FINAL2_C6B HOLDOUT (0/6 paired games)

NOT RUN
