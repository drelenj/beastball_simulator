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

### FINAL2_C6A HOLDOUT (5/6 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 20.80 | 24.20 | +3.40 | 4.42 |
| attempt_share_pct | 34.33 | 33.93 | -0.39 | 2.53 |
| attempted_by_target/.60–.69 | 71.50 | 70.30 | -1.20 | 4.73 |
| attempted_by_target/.70–.79 | 110.40 | 116.70 | +6.30 | 4.54 |
| attempted_by_target/.80+ | 55.40 | 54.50 | -0.90 | 2.86 |
| attempted_by_target/<.60 | 4.10 | 3.70 | -0.40 | 0.94 |
| attempted_by_target/unattributed | 11.00 | 9.30 | -1.70 | 1.45 |
| attempts | 40.00 | 39.20 | -0.80 | 2.93 |
| boundary | 29.50 | 28.50 | -1.00 | 3.19 |
| boundary/carrier/sideline | 5.30 | 4.60 | -0.70 | 1.57 |
| boundary/loose/sideline | 7.60 | 6.70 | -0.90 | 1.24 |
| boundary/passed/sideline | 10.20 | 11.10 | +0.90 | 2.04 |
| boundary/shot/sideline | 6.40 | 6.10 | -0.30 | 0.25 |
| box_faced | 44.30 | 43.70 | -0.60 | 3.08 |
| box_save_pct | 25.08 | 22.75 | -2.33 | 3.11 |
| box_saves | 11.10 | 9.90 | -1.20 | 1.19 |
| carry_goals | 1.50 | 1.70 | +0.20 | 0.51 |
| completed_by_target/.60–.69 | 57.70 | 61.20 | +3.50 | 2.31 |
| completed_by_target/.70–.79 | 95.10 | 99.00 | +3.90 | 3.41 |
| completed_by_target/.80+ | 48.20 | 43.60 | -4.60 | 4.61 |
| completed_by_target/<.60 | 4.00 | 2.80 | -1.20 | 0.85 |
| cpu_s | 297.00 | 291.64 | -5.36 | 5.11 |
| drops | 9.90 | 12.00 | +2.10 | 0.64 |
| drops/.60–.69 | 5.30 | 4.80 | -0.50 | 0.50 |
| drops/.70–.79 | 3.10 | 4.80 | +1.70 | 0.25 |
| drops/.80+ | 1.20 | 2.10 | +0.90 | 0.46 |
| drops/<.60 | 0.30 | 0.30 | +0.00 | 0.27 |
| end/ZR-1 | 1.00 | 1.40 | +0.40 | 0.29 |
| end/ZR-C | 1.50 | 1.70 | +0.20 | 0.60 |
| end/ZR-T | 0.40 | 0.90 | +0.50 | 0.22 |
| end/boundary | 28.00 | 26.00 | -2.00 | 3.41 |
| end/fumble | 5.30 | 5.60 | +0.30 | 0.49 |
| end/interception | 26.00 | 25.40 | -0.60 | 4.70 |
| end/nth_tackle | 8.80 | 8.90 | +0.10 | 0.46 |
| end/offence_minor_turnover | 0.10 | 0.00 | -0.10 | 0.10 |
| end/opponent_control | 11.10 | 9.90 | -1.20 | 1.30 |
| end/own_goal | 0.20 | 0.20 | +0.00 | 0.16 |
| end/period_end | 2.00 | 2.00 | +0.00 | 0.00 |
| end/possession_expiry | 6.40 | 5.80 | -0.60 | 1.35 |
| end/score | 20.90 | 21.10 | +0.20 | 2.16 |
| end/strip | 1.60 | 2.70 | +1.10 | 0.48 |
| end/turnover | 3.20 | 3.50 | +0.30 | 0.64 |
| end/zone_residence | 0.20 | 0.70 | +0.50 | 0.35 |
| event_faced | 44.30 | 43.70 | -0.60 | 3.08 |
| event_save_pct | 16.77 | 14.77 | -2.00 | 2.83 |
| event_saves | 7.40 | 6.40 | -1.00 | 0.94 |
| freeze_points | 17.60 | 17.70 | +0.10 | 0.33 |
| freezes | 9.90 | 10.20 | +0.30 | 0.25 |
| illegal | 0.20 | 0.10 | -0.10 | 0.19 |
| interception_turnovers | 26.00 | 25.50 | -0.50 | 4.67 |
| interceptions | 29.30 | 29.20 | -0.10 | 5.01 |
| pass_completion_pct | 81.24 | 81.21 | -0.03 | 2.09 |
| passes_attempted | 252.40 | 254.50 | +2.10 | 9.91 |
| passes_completed | 205.00 | 206.60 | +1.60 | 7.87 |
| play_clock | 6.40 | 5.80 | -0.60 | 1.35 |
| points | 79.10 | 81.40 | +2.30 | 10.32 |
| points/carry | 10.50 | 11.90 | +1.40 | 3.60 |
| points/full_goal_award | 0.30 | 0.30 | +0.00 | 0.47 |
| points/half_goal | 0.20 | 0.00 | -0.20 | 0.20 |
| points/own | 0.80 | 1.00 | +0.20 | 0.37 |
| points/throw_2 | 2.40 | 2.80 | +0.40 | 0.87 |
| points/throw_3 | 32.10 | 27.00 | -5.10 | 3.93 |
| points/throw_4 | 32.80 | 38.40 | +5.60 | 7.68 |
| possessions | 116.70 | 115.80 | -0.90 | 7.39 |
| stretch_goals | 0.20 | 1.00 | +0.80 | 0.51 |
| stretch_starts | 0.30 | 1.50 | +1.20 | 0.56 |
| stronger_margin | 17.00 | 1.20 | -15.80 | 10.07 |

### FINAL2_C6B HOLDOUT (4/6 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 19.00 | 25.88 | +6.88 | 2.10 |
| attempt_share_pct | 33.62 | 33.47 | -0.15 | 2.69 |
| attempted_by_target/.60–.69 | 68.25 | 64.38 | -3.88 | 4.55 |
| attempted_by_target/.70–.79 | 111.12 | 109.62 | -1.50 | 4.16 |
| attempted_by_target/.80+ | 58.62 | 60.62 | +2.00 | 2.44 |
| attempted_by_target/<.60 | 4.62 | 4.00 | -0.62 | 0.62 |
| attempted_by_target/unattributed | 11.50 | 8.75 | -2.75 | 1.09 |
| attempts | 39.50 | 37.00 | -2.50 | 3.09 |
| boundary | 31.12 | 26.62 | -4.50 | 3.62 |
| boundary/carrier/sideline | 5.12 | 3.88 | -1.25 | 1.45 |
| boundary/loose/sideline | 8.12 | 7.50 | -0.62 | 0.94 |
| boundary/passed/sideline | 11.50 | 9.00 | -2.50 | 1.59 |
| boundary/shot/sideline | 6.38 | 6.25 | -0.12 | 1.60 |
| box_faced | 44.00 | 41.12 | -2.88 | 2.66 |
| box_save_pct | 26.68 | 18.92 | -7.77 | 4.12 |
| box_saves | 11.75 | 7.88 | -3.88 | 1.91 |
| carry_goals | 1.50 | 1.25 | -0.25 | 0.66 |
| completed_by_target/.60–.69 | 54.62 | 50.38 | -4.25 | 2.99 |
| completed_by_target/.70–.79 | 95.38 | 96.00 | +0.62 | 5.95 |
| completed_by_target/.80+ | 51.12 | 48.12 | -3.00 | 3.10 |
| completed_by_target/<.60 | 4.62 | 3.88 | -0.75 | 0.60 |
| cpu_s | 300.52 | 296.18 | -4.35 | 8.05 |
| drops | 8.88 | 13.00 | +4.12 | 2.09 |
| drops/.60–.69 | 4.75 | 3.50 | -1.25 | 1.36 |
| drops/.70–.79 | 2.75 | 6.50 | +3.75 | 0.63 |
| drops/.80+ | 1.12 | 2.88 | +1.75 | 0.72 |
| drops/<.60 | 0.25 | 0.12 | -0.12 | 0.31 |
| end/ZR-1 | 1.25 | 0.62 | -0.62 | 0.83 |
| end/ZR-C | 1.12 | 0.50 | -0.62 | 0.31 |
| end/ZR-T | 0.50 | 1.62 | +1.12 | 0.62 |
| end/boundary | 29.50 | 23.75 | -5.75 | 3.65 |
| end/fumble | 5.38 | 4.88 | -0.50 | 0.20 |
| end/interception | 25.62 | 27.62 | +2.00 | 3.21 |
| end/major | 0.00 | 0.12 | +0.12 | 0.12 |
| end/nth_tackle | 9.00 | 8.25 | -0.75 | 0.83 |
| end/offence_minor_turnover | 0.12 | 0.00 | -0.12 | 0.12 |
| end/opponent_control | 11.00 | 8.75 | -2.25 | 1.75 |
| end/own_goal | 0.12 | 0.88 | +0.75 | 0.32 |
| end/period_end | 2.00 | 2.00 | +0.00 | 0.00 |
| end/possession_expiry | 6.88 | 6.00 | -0.88 | 1.53 |
| end/score | 20.38 | 20.38 | +0.00 | 1.51 |
| end/strip | 1.50 | 2.00 | +0.50 | 0.91 |
| end/turnover | 3.00 | 2.75 | -0.25 | 0.32 |
| end/zone_residence | 0.25 | 0.50 | +0.25 | 0.32 |
| event_faced | 44.00 | 41.12 | -2.88 | 2.66 |
| event_save_pct | 17.94 | 14.50 | -3.44 | 2.57 |
| event_saves | 7.88 | 6.00 | -1.88 | 1.07 |
| freeze_points | 17.62 | 17.75 | +0.12 | 0.85 |
| freezes | 9.88 | 10.12 | +0.25 | 0.83 |
| illegal | 0.25 | 0.50 | +0.25 | 0.43 |
| interception_turnovers | 25.62 | 28.00 | +2.38 | 3.10 |
| interceptions | 28.75 | 31.25 | +2.50 | 3.25 |
| pass_completion_pct | 80.98 | 80.16 | -0.82 | 0.72 |
| passes_attempted | 254.12 | 247.38 | -6.75 | 9.78 |
| passes_completed | 205.75 | 198.38 | -7.38 | 7.08 |
| play_clock | 6.88 | 6.12 | -0.75 | 1.61 |
| points | 77.25 | 78.50 | +1.25 | 8.18 |
| points/carry | 10.50 | 8.75 | -1.75 | 4.63 |
| points/full_goal_award | 0.38 | 0.00 | -0.38 | 0.38 |
| points/half_goal | 0.25 | 0.38 | +0.12 | 0.12 |
| points/own | 0.50 | 1.75 | +1.25 | 0.48 |
| points/throw_2 | 2.50 | 1.50 | -1.00 | 0.91 |
| points/throw_3 | 31.12 | 31.12 | +0.00 | 2.67 |
| points/throw_4 | 32.00 | 35.00 | +3.00 | 4.65 |
| possessions | 117.62 | 110.62 | -7.00 | 6.90 |
| stretch_goals | 0.25 | 0.25 | +0.00 | 0.00 |
| stretch_starts | 0.38 | 0.62 | +0.25 | 0.32 |
| stronger_margin | 10.00 | 35.00 | +25.00 | 11.33 |
