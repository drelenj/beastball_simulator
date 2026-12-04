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
| drops | 9.50 | 12.38 | +2.88 | 1.05 |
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
| interception_turnovers | 25.88 | 27.00 | +1.12 | 1.52 |
| interceptions | 29.31 | 30.75 | +1.44 | 1.79 |
| pass_completion_pct | 82.04 | 80.59 | -1.45 | 1.08 |
| passes_attempted | 279.62 | 262.88 | -16.75 | 7.47 |
| passes_completed | 229.56 | 211.75 | -17.81 | 7.92 |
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
| drops | 9.50 | 8.69 | -0.81 | 1.18 |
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
| interception_turnovers | 25.88 | 26.50 | +0.62 | 1.35 |
| interceptions | 29.31 | 29.88 | +0.56 | 1.44 |
| pass_completion_pct | 82.04 | 80.63 | -1.41 | 0.45 |
| passes_attempted | 279.62 | 265.94 | -13.69 | 10.90 |
| passes_completed | 229.56 | 214.31 | -15.25 | 9.71 |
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
| drops | 9.50 | 8.44 | -1.06 | 1.41 |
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
| interception_turnovers | 25.88 | 25.12 | -0.75 | 1.84 |
| interceptions | 29.31 | 28.56 | -0.75 | 1.93 |
| pass_completion_pct | 82.04 | 81.44 | -0.60 | 0.92 |
| passes_attempted | 279.62 | 265.31 | -14.31 | 6.26 |
| passes_completed | 229.56 | 216.00 | -13.56 | 6.27 |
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
| drops | 9.50 | 9.25 | -0.25 | 1.10 |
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
| interception_turnovers | 25.88 | 27.69 | +1.81 | 1.60 |
| interceptions | 29.31 | 30.69 | +1.38 | 1.48 |
| pass_completion_pct | 82.04 | 81.33 | -0.71 | 0.95 |
| passes_attempted | 279.62 | 268.00 | -11.62 | 8.94 |
| passes_completed | 229.56 | 218.00 | -11.56 | 9.03 |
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

### FINAL2_C6A DEV (12/12 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 23.96 | 24.21 | +0.25 | 2.07 |
| attempt_share_pct | 36.33 | 34.63 | -1.70 | 1.17 |
| attempted_by_target/.60–.69 | 61.92 | 59.25 | -2.67 | 2.45 |
| attempted_by_target/.70–.79 | 133.71 | 134.00 | +0.29 | 2.82 |
| attempted_by_target/.80+ | 59.12 | 58.17 | -0.96 | 2.19 |
| attempted_by_target/<.60 | 0.71 | 0.67 | -0.04 | 0.34 |
| attempted_by_target/unattributed | 9.25 | 9.54 | +0.29 | 0.58 |
| attempts | 43.96 | 41.17 | -2.79 | 1.28 |
| boundary | 29.00 | 30.54 | +1.54 | 1.68 |
| boundary/carrier/sideline | 4.46 | 4.38 | -0.08 | 0.84 |
| boundary/loose/sideline | 7.38 | 8.29 | +0.92 | 0.66 |
| boundary/passed/sideline | 10.71 | 10.67 | -0.04 | 0.97 |
| boundary/shot/sideline | 6.46 | 7.21 | +0.75 | 0.30 |
| box_faced | 46.92 | 44.38 | -2.54 | 1.64 |
| box_save_pct | 24.78 | 22.06 | -2.71 | 1.55 |
| box_saves | 11.62 | 9.71 | -1.92 | 0.69 |
| carry_goals | 2.25 | 2.25 | +0.00 | 0.44 |
| completed_by_target/.60–.69 | 49.88 | 49.00 | -0.88 | 2.35 |
| completed_by_target/.70–.79 | 112.83 | 112.38 | -0.46 | 3.21 |
| completed_by_target/.80+ | 51.79 | 49.04 | -2.75 | 1.64 |
| completed_by_target/<.60 | 0.38 | 0.54 | +0.17 | 0.17 |
| cpu_s | 301.61 | 298.18 | -3.43 | 2.74 |
| drops | 10.58 | 12.75 | +2.17 | 1.31 |
| drops/.60–.69 | 4.58 | 3.88 | -0.71 | 0.78 |
| drops/.70–.79 | 5.04 | 7.17 | +2.12 | 1.16 |
| drops/.80+ | 0.96 | 1.71 | +0.75 | 0.40 |
| drops/<.60 | 0.00 | 0.00 | +0.00 | 0.00 |
| end/ZR-1 | 1.21 | 1.00 | -0.21 | 0.25 |
| end/ZR-C | 1.33 | 1.50 | +0.17 | 0.45 |
| end/ZR-T | 1.00 | 0.79 | -0.21 | 0.32 |
| end/boundary | 26.83 | 27.54 | +0.71 | 1.63 |
| end/fumble | 5.21 | 5.21 | +0.00 | 0.36 |
| end/interception | 27.33 | 27.29 | -0.04 | 1.75 |
| end/nth_tackle | 8.08 | 8.29 | +0.21 | 0.97 |
| end/opponent_control | 12.92 | 9.46 | -3.46 | 0.54 |
| end/own_goal | 0.25 | 0.38 | +0.12 | 0.12 |
| end/period_end | 2.00 | 2.00 | +0.00 | 0.00 |
| end/possession_expiry | 6.00 | 6.12 | +0.12 | 0.38 |
| end/score | 23.42 | 24.29 | +0.88 | 0.84 |
| end/strip | 1.83 | 1.54 | -0.29 | 0.34 |
| end/turnover | 3.12 | 2.88 | -0.25 | 0.52 |
| end/zone_residence | 0.58 | 0.58 | +0.00 | 0.18 |
| event_faced | 46.92 | 44.38 | -2.54 | 1.64 |
| event_save_pct | 17.45 | 14.68 | -2.78 | 1.63 |
| event_saves | 8.21 | 6.54 | -1.67 | 0.75 |
| freeze_points | 17.04 | 16.79 | -0.25 | 0.30 |
| freezes | 9.54 | 9.42 | -0.12 | 0.32 |
| illegal | 0.42 | 0.08 | -0.33 | 0.17 |
| interception_turnovers | 27.33 | 27.50 | +0.17 | 1.74 |
| interceptions | 30.83 | 30.54 | -0.29 | 2.02 |
| pass_completion_pct | 81.13 | 80.69 | -0.44 | 1.04 |
| passes_attempted | 264.71 | 261.62 | -3.08 | 3.56 |
| passes_completed | 214.88 | 210.96 | -3.92 | 4.27 |
| play_clock | 6.00 | 6.12 | +0.12 | 0.38 |
| points | 89.29 | 91.71 | +2.42 | 2.93 |
| points/carry | 15.75 | 15.75 | +0.00 | 3.05 |
| points/full_goal_award | 0.12 | 0.00 | -0.12 | 0.12 |
| points/half_goal | 0.21 | 0.00 | -0.21 | 0.11 |
| points/own | 0.50 | 0.83 | +0.33 | 0.28 |
| points/throw_2 | 2.92 | 2.92 | +0.00 | 0.72 |
| points/throw_3 | 35.62 | 36.38 | +0.75 | 2.47 |
| points/throw_4 | 34.17 | 35.83 | +1.67 | 3.33 |
| possessions | 121.12 | 118.88 | -2.25 | 2.40 |
| stretch_goals | 0.92 | 0.83 | -0.08 | 0.27 |
| stretch_starts | 1.12 | 1.08 | -0.04 | 0.29 |
| stronger_margin | -0.25 | 25.75 | +26.00 | 8.22 |

### FINAL2_C6B DEV (12/12 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 23.96 | 24.00 | +0.04 | 1.83 |
| attempt_share_pct | 36.33 | 33.99 | -2.34 | 1.06 |
| attempted_by_target/.60–.69 | 61.92 | 59.38 | -2.54 | 1.85 |
| attempted_by_target/.70–.79 | 133.71 | 133.33 | -0.38 | 2.88 |
| attempted_by_target/.80+ | 59.12 | 53.71 | -5.42 | 2.90 |
| attempted_by_target/<.60 | 0.71 | 0.75 | +0.04 | 0.46 |
| attempted_by_target/unattributed | 9.25 | 10.75 | +1.50 | 0.89 |
| attempts | 43.96 | 40.17 | -3.79 | 1.58 |
| boundary | 29.00 | 31.00 | +2.00 | 1.32 |
| boundary/carrier/sideline | 4.46 | 4.96 | +0.50 | 0.69 |
| boundary/loose/sideline | 7.38 | 7.79 | +0.42 | 0.64 |
| boundary/passed/sideline | 10.71 | 11.12 | +0.42 | 0.78 |
| boundary/shot/sideline | 6.46 | 7.12 | +0.67 | 0.85 |
| box_faced | 46.92 | 44.88 | -2.04 | 2.03 |
| box_save_pct | 24.78 | 22.48 | -2.30 | 1.87 |
| box_saves | 11.62 | 10.04 | -1.58 | 0.81 |
| carry_goals | 2.25 | 1.58 | -0.67 | 0.36 |
| completed_by_target/.60–.69 | 49.88 | 48.58 | -1.29 | 2.30 |
| completed_by_target/.70–.79 | 112.83 | 110.62 | -2.21 | 2.56 |
| completed_by_target/.80+ | 51.79 | 46.75 | -5.04 | 2.05 |
| completed_by_target/<.60 | 0.38 | 0.75 | +0.38 | 0.30 |
| cpu_s | 301.61 | 295.20 | -6.41 | 3.13 |
| drops | 10.58 | 12.25 | +1.67 | 1.15 |
| drops/.60–.69 | 4.58 | 3.46 | -1.12 | 0.58 |
| drops/.70–.79 | 5.04 | 6.92 | +1.88 | 0.89 |
| drops/.80+ | 0.96 | 1.88 | +0.92 | 0.57 |
| drops/<.60 | 0.00 | 0.00 | +0.00 | 0.00 |
| end/ZR-1 | 1.21 | 1.21 | +0.00 | 0.38 |
| end/ZR-C | 1.33 | 1.29 | -0.04 | 0.35 |
| end/ZR-T | 1.00 | 1.33 | +0.33 | 0.40 |
| end/boundary | 26.83 | 28.29 | +1.46 | 1.29 |
| end/fumble | 5.21 | 4.83 | -0.38 | 0.45 |
| end/interception | 27.33 | 27.17 | -0.17 | 1.71 |
| end/nth_tackle | 8.08 | 7.33 | -0.75 | 0.85 |
| end/opponent_control | 12.92 | 10.67 | -2.25 | 0.84 |
| end/own_goal | 0.25 | 0.29 | +0.04 | 0.13 |
| end/period_end | 2.00 | 1.96 | -0.04 | 0.04 |
| end/possession_expiry | 6.00 | 7.00 | +1.00 | 0.51 |
| end/score | 23.42 | 22.12 | -1.29 | 1.25 |
| end/strip | 1.83 | 1.79 | -0.04 | 0.25 |
| end/turnover | 3.12 | 2.58 | -0.54 | 0.57 |
| end/zone_residence | 0.58 | 0.42 | -0.17 | 0.23 |
| event_faced | 46.92 | 44.88 | -2.04 | 2.03 |
| event_save_pct | 17.45 | 15.76 | -1.69 | 1.66 |
| event_saves | 8.21 | 7.04 | -1.17 | 0.69 |
| freeze_points | 17.04 | 17.17 | +0.12 | 0.43 |
| freezes | 9.54 | 9.75 | +0.21 | 0.38 |
| illegal | 0.42 | 0.38 | -0.04 | 0.21 |
| interception_turnovers | 27.33 | 27.29 | -0.04 | 1.73 |
| interceptions | 30.83 | 30.88 | +0.04 | 1.89 |
| pass_completion_pct | 81.13 | 80.21 | -0.92 | 0.80 |
| passes_attempted | 264.71 | 257.92 | -6.79 | 4.83 |
| passes_completed | 214.88 | 206.71 | -8.17 | 5.07 |
| play_clock | 6.00 | 7.04 | +1.04 | 0.50 |
| points | 89.29 | 83.25 | -6.04 | 5.18 |
| points/carry | 15.75 | 11.08 | -4.67 | 2.52 |
| points/full_goal_award | 0.12 | 0.00 | -0.12 | 0.12 |
| points/half_goal | 0.21 | 0.21 | +0.00 | 0.12 |
| points/own | 0.50 | 0.75 | +0.25 | 0.22 |
| points/throw_2 | 2.92 | 2.58 | -0.33 | 0.80 |
| points/throw_3 | 35.62 | 32.62 | -3.00 | 2.82 |
| points/throw_4 | 34.17 | 36.00 | +1.83 | 2.89 |
| possessions | 121.12 | 118.29 | -2.83 | 2.32 |
| stretch_goals | 0.92 | 0.38 | -0.54 | 0.25 |
| stretch_starts | 1.12 | 0.67 | -0.46 | 0.26 |
| stronger_margin | -0.25 | 19.83 | +20.08 | 12.16 |

### FINAL2_C6A HOLDOUT (3/6 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 18.00 | 27.33 | +9.33 | 2.17 |
| attempt_share_pct | 31.84 | 35.05 | +3.21 | 1.71 |
| attempted_by_target/.60–.69 | 87.00 | 83.17 | -3.83 | 6.96 |
| attempted_by_target/.70–.79 | 118.67 | 128.33 | +9.67 | 7.37 |
| attempted_by_target/.80+ | 27.33 | 30.50 | +3.17 | 1.59 |
| attempted_by_target/<.60 | 6.17 | 5.33 | -0.83 | 1.64 |
| attempted_by_target/unattributed | 12.33 | 9.50 | -2.83 | 2.03 |
| attempts | 38.00 | 39.50 | +1.50 | 4.51 |
| boundary | 32.83 | 28.17 | -4.67 | 4.06 |
| boundary/carrier/sideline | 5.83 | 3.83 | -2.00 | 1.89 |
| boundary/loose/sideline | 8.33 | 7.33 | -1.00 | 2.25 |
| boundary/passed/sideline | 12.33 | 10.83 | -1.50 | 1.15 |
| boundary/shot/sideline | 6.33 | 6.17 | -0.17 | 0.33 |
| box_faced | 41.50 | 44.17 | +2.67 | 4.13 |
| box_save_pct | 27.81 | 20.49 | -7.32 | 0.88 |
| box_saves | 11.67 | 9.00 | -2.67 | 1.30 |
| carry_goals | 1.83 | 2.17 | +0.33 | 0.88 |
| completed_by_target/.60–.69 | 69.67 | 72.17 | +2.50 | 0.50 |
| completed_by_target/.70–.79 | 101.67 | 109.83 | +8.17 | 3.84 |
| completed_by_target/.80+ | 23.50 | 24.50 | +1.00 | 3.21 |
| completed_by_target/<.60 | 6.17 | 4.50 | -1.67 | 1.42 |
| cpu_s | 291.51 | 287.43 | -4.07 | 3.35 |
| drops | 10.00 | 12.00 | +2.00 | 0.58 |
| drops/.60–.69 | 6.17 | 6.00 | -0.17 | 0.60 |
| drops/.70–.79 | 3.17 | 4.83 | +1.67 | 0.44 |
| drops/.80+ | 0.33 | 1.00 | +0.67 | 0.33 |
| drops/<.60 | 0.33 | 0.17 | -0.17 | 0.44 |
| end/ZR-1 | 1.33 | 1.33 | +0.00 | 0.29 |
| end/ZR-C | 1.17 | 1.83 | +0.67 | 0.44 |
| end/ZR-T | 0.67 | 0.83 | +0.17 | 0.17 |
| end/boundary | 31.17 | 25.83 | -5.33 | 4.91 |
| end/fumble | 5.17 | 5.00 | -0.17 | 0.67 |
| end/interception | 27.33 | 22.83 | -4.50 | 6.61 |
| end/nth_tackle | 8.83 | 9.17 | +0.33 | 0.67 |
| end/opponent_control | 10.50 | 9.00 | -1.50 | 1.73 |
| end/own_goal | 0.17 | 0.33 | +0.17 | 0.17 |
| end/period_end | 2.00 | 2.00 | +0.00 | 0.00 |
| end/possession_expiry | 6.67 | 6.17 | -0.50 | 2.25 |
| end/score | 19.50 | 22.33 | +2.83 | 2.52 |
| end/strip | 1.83 | 2.67 | +0.83 | 0.60 |
| end/turnover | 2.50 | 3.17 | +0.67 | 1.09 |
| end/zone_residence | 0.33 | 0.33 | +0.00 | 0.29 |
| event_faced | 41.50 | 44.17 | +2.67 | 4.13 |
| event_save_pct | 18.42 | 12.61 | -5.82 | 2.67 |
| event_saves | 7.67 | 5.50 | -2.17 | 0.83 |
| freeze_points | 17.50 | 17.67 | +0.17 | 0.60 |
| freezes | 9.83 | 10.50 | +0.67 | 0.17 |
| illegal | 0.17 | 0.00 | -0.17 | 0.17 |
| interception_turnovers | 27.33 | 23.00 | -4.33 | 6.58 |
| interceptions | 30.33 | 26.67 | -3.67 | 7.54 |
| pass_completion_pct | 79.98 | 82.23 | +2.25 | 2.66 |
| passes_attempted | 251.50 | 256.83 | +5.33 | 16.81 |
| passes_completed | 201.00 | 211.00 | +10.00 | 8.13 |
| play_clock | 6.67 | 6.17 | -0.50 | 2.25 |
| points | 74.50 | 88.67 | +14.17 | 13.38 |
| points/carry | 12.83 | 15.17 | +2.33 | 6.17 |
| points/half_goal | 0.33 | 0.00 | -0.33 | 0.33 |
| points/own | 0.67 | 1.33 | +0.67 | 0.33 |
| points/throw_2 | 2.00 | 2.00 | +0.00 | 1.00 |
| points/throw_3 | 30.00 | 27.50 | -2.50 | 4.00 |
| points/throw_4 | 28.67 | 42.67 | +14.00 | 10.26 |
| possessions | 119.17 | 112.83 | -6.33 | 11.98 |
| stretch_goals | 0.33 | 1.17 | +0.83 | 0.83 |
| stretch_starts | 0.50 | 1.33 | +0.83 | 0.83 |
| stronger_margin | -1.67 | -14.67 | -13.00 | 5.29 |

### FINAL2_C6B HOLDOUT (2/6 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 17.00 | 27.00 | +10.00 | 2.50 |
| attempt_share_pct | 30.26 | 33.55 | +3.29 | 3.17 |
| attempted_by_target/.60–.69 | 111.25 | 102.75 | -8.50 | 9.00 |
| attempted_by_target/.70–.79 | 115.25 | 114.00 | -1.25 | 9.25 |
| attempted_by_target/.80+ | 7.00 | 7.50 | +0.50 | 1.00 |
| attempted_by_target/<.60 | 9.25 | 8.00 | -1.25 | 1.25 |
| attempted_by_target/unattributed | 12.50 | 9.25 | -3.25 | 1.25 |
| attempts | 36.25 | 35.75 | -0.50 | 7.00 |
| boundary | 33.25 | 26.25 | -7.00 | 6.00 |
| boundary/carrier/sideline | 6.25 | 3.50 | -2.75 | 1.75 |
| boundary/loose/sideline | 9.50 | 8.25 | -1.25 | 0.75 |
| boundary/passed/sideline | 11.00 | 9.25 | -1.75 | 0.25 |
| boundary/shot/sideline | 6.50 | 5.25 | -1.25 | 3.25 |
| box_faced | 39.50 | 39.75 | +0.25 | 4.75 |
| box_save_pct | 24.68 | 16.93 | -7.75 | 1.17 |
| box_saves | 9.75 | 6.75 | -3.00 | 1.50 |
| carry_goals | 2.25 | 1.00 | -1.25 | 0.25 |
| completed_by_target/.60–.69 | 86.75 | 77.50 | -9.25 | 0.75 |
| completed_by_target/.70–.79 | 99.75 | 100.50 | +0.75 | 14.25 |
| completed_by_target/.80+ | 8.25 | 5.75 | -2.50 | 1.00 |
| completed_by_target/<.60 | 9.25 | 7.75 | -1.50 | 1.00 |
| cpu_s | 288.97 | 283.13 | -5.84 | 2.75 |
| drops | 12.25 | 13.75 | +1.50 | 3.50 |
| drops/.60–.69 | 8.50 | 5.25 | -3.25 | 1.75 |
| drops/.70–.79 | 3.25 | 7.75 | +4.50 | 1.00 |
| drops/.80+ | 0.00 | 0.50 | +0.50 | 0.00 |
| drops/<.60 | 0.50 | 0.25 | -0.25 | 0.75 |
| end/ZR-1 | 0.75 | 0.25 | -0.50 | 1.00 |
| end/ZR-C | 1.00 | 0.75 | -0.25 | 0.25 |
| end/ZR-T | 0.75 | 1.25 | +0.50 | 0.00 |
| end/boundary | 31.00 | 23.50 | -7.50 | 7.00 |
| end/fumble | 5.25 | 4.50 | -0.75 | 0.25 |
| end/interception | 28.00 | 26.75 | -1.25 | 4.25 |
| end/nth_tackle | 9.00 | 7.00 | -2.00 | 0.00 |
| end/opponent_control | 8.25 | 8.75 | +0.50 | 1.50 |
| end/own_goal | 0.00 | 1.00 | +1.00 | 0.50 |
| end/period_end | 2.00 | 2.00 | +0.00 | 0.00 |
| end/possession_expiry | 7.00 | 6.25 | -0.75 | 2.25 |
| end/score | 20.50 | 19.00 | -1.50 | 0.50 |
| end/strip | 2.75 | 1.75 | -1.00 | 0.50 |
| end/turnover | 3.00 | 3.00 | +0.00 | 0.50 |
| end/zone_residence | 0.25 | 0.75 | +0.50 | 0.50 |
| event_faced | 39.50 | 39.75 | +0.25 | 4.75 |
| event_save_pct | 16.65 | 13.86 | -2.78 | 3.14 |
| event_saves | 6.50 | 5.50 | -1.00 | 0.50 |
| freeze_points | 17.25 | 17.00 | -0.25 | 1.75 |
| freezes | 9.75 | 9.50 | -0.25 | 1.75 |
| illegal | 0.25 | 0.25 | +0.00 | 0.00 |
| interception_turnovers | 28.00 | 27.25 | -0.75 | 4.25 |
| interceptions | 31.00 | 31.25 | +0.25 | 6.25 |
| pass_completion_pct | 80.01 | 79.29 | -0.72 | 0.71 |
| passes_attempted | 255.25 | 241.50 | -13.75 | 21.75 |
| passes_completed | 204.00 | 191.50 | -12.50 | 15.50 |
| play_clock | 7.00 | 6.25 | -0.75 | 2.25 |
| points | 79.00 | 72.00 | -7.00 | 5.00 |
| points/carry | 15.75 | 7.00 | -8.75 | 1.75 |
| points/half_goal | 0.00 | 0.25 | +0.25 | 0.25 |
| points/own | 0.50 | 2.00 | +1.50 | 0.50 |
| points/throw_2 | 3.00 | 1.50 | -1.50 | 1.50 |
| points/throw_3 | 27.75 | 32.25 | +4.50 | 1.50 |
| points/throw_4 | 32.00 | 29.00 | -3.00 | 3.00 |
| possessions | 119.50 | 106.50 | -13.00 | 11.50 |
| stretch_goals | 0.50 | 0.50 | +0.00 | 0.00 |
| stretch_starts | 0.75 | 0.75 | +0.00 | 0.50 |
| stronger_margin | 11.00 | 21.00 | +10.00 | 8.00 |
