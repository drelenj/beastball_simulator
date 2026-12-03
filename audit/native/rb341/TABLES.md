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

### G2a wide DEV (6/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 22.83 | 24.58 | +1.75 | 3.06 |
| attempt_share_pct | 36.49 | 35.01 | -1.49 | 2.45 |
| attempted_by_target/.60–.69 | 41.08 | 105.00 | +63.92 | 2.97 |
| attempted_by_target/.70–.79 | 138.17 | 144.33 | +6.17 | 5.68 |
| attempted_by_target/.80+ | 77.92 | 0.25 | -77.67 | 3.57 |
| attempted_by_target/<.60 | 2.67 | 1.50 | -1.17 | 0.75 |
| attempted_by_target/unattributed | 8.83 | 9.33 | +0.50 | 1.19 |
| attempts | 44.17 | 41.25 | -2.92 | 4.04 |
| boundary | 28.00 | 27.83 | -0.17 | 2.78 |
| boundary/carrier/sideline | 4.58 | 3.92 | -0.67 | 0.75 |
| boundary/loose/sideline | 8.33 | 7.58 | -0.75 | 1.20 |
| boundary/passed/sideline | 10.42 | 10.50 | +0.08 | 1.11 |
| boundary/shot/sideline | 4.67 | 5.83 | +1.17 | 1.32 |
| box_faced | 47.50 | 45.42 | -2.08 | 3.56 |
| box_save_pct | 22.27 | 22.38 | +0.11 | 2.17 |
| box_saves | 10.58 | 10.17 | -0.42 | 1.12 |
| carry_goals | 2.42 | 1.92 | -0.50 | 0.58 |
| completed_by_target/.60–.69 | 32.17 | 86.17 | +54.00 | 3.19 |
| completed_by_target/.70–.79 | 117.58 | 123.58 | +6.00 | 5.38 |
| completed_by_target/.80+ | 68.50 | 0.25 | -68.25 | 2.88 |
| completed_by_target/<.60 | 1.42 | 1.33 | -0.08 | 0.33 |
| cpu_s | 295.23 | 297.74 | +2.50 | 5.60 |
| drops/.60–.69 | 2.50 | 6.92 | +4.42 | 1.08 |
| drops/.70–.79 | 4.75 | 5.42 | +0.67 | 1.10 |
| drops/.80+ | 1.00 | 0.00 | -1.00 | 0.32 |
| drops/<.60 | 0.17 | 0.00 | -0.17 | 0.17 |
| end/ZR-1 | 1.25 | 1.08 | -0.17 | 0.33 |
| end/ZR-C | 1.58 | 2.17 | +0.58 | 0.30 |
| end/ZR-T | 0.92 | 1.42 | +0.50 | 0.62 |
| end/boundary | 27.08 | 25.25 | -1.83 | 2.62 |
| end/first_tackle | 0.00 | 0.08 | +0.08 | 0.08 |
| end/fumble | 5.17 | 5.08 | -0.08 | 0.24 |
| end/interception | 25.50 | 25.67 | +0.17 | 1.79 |
| end/nth_tackle | 7.00 | 8.50 | +1.50 | 1.17 |
| end/offence_minor_turnover | 0.08 | 0.00 | -0.08 | 0.08 |
| end/opponent_control | 12.17 | 11.50 | -0.67 | 1.96 |
| end/own_goal | 0.08 | 0.75 | +0.67 | 0.17 |
| end/period_end | 2.00 | 2.00 | +0.00 | 0.00 |
| end/possession_expiry | 6.42 | 5.17 | -1.25 | 1.14 |
| end/score | 25.50 | 22.83 | -2.67 | 2.44 |
| end/strip | 1.58 | 1.17 | -0.42 | 0.45 |
| end/turnover | 4.00 | 4.33 | +0.33 | 0.63 |
| end/zone_residence | 0.67 | 0.67 | +0.00 | 0.26 |
| event_faced | 47.50 | 45.42 | -2.08 | 3.56 |
| event_save_pct | 16.60 | 17.00 | +0.40 | 1.91 |
| event_saves | 7.92 | 7.75 | -0.17 | 1.10 |
| freeze_points | 16.83 | 17.42 | +0.58 | 0.49 |
| freezes | 9.50 | 9.92 | +0.42 | 0.55 |
| illegal | 0.33 | 0.42 | +0.08 | 0.35 |
| interceptions | 25.58 | 26.00 | +0.42 | 1.85 |
| play_clock | 6.42 | 5.17 | -1.25 | 1.14 |
| points | 97.25 | 89.00 | -8.25 | 9.30 |
| points/carry | 16.92 | 13.42 | -3.50 | 4.04 |
| points/full_goal_award | 0.25 | 0.00 | -0.25 | 0.25 |
| points/half_goal | 0.25 | 0.17 | -0.08 | 0.24 |
| points/own | 0.33 | 1.50 | +1.17 | 0.48 |
| points/throw_2 | 2.83 | 2.00 | -0.83 | 1.01 |
| points/throw_3 | 40.00 | 33.25 | -6.75 | 3.35 |
| points/throw_4 | 36.67 | 38.67 | +2.00 | 4.00 |
| possessions | 121.00 | 117.67 | -3.33 | 3.96 |
| stretch_goals | 0.58 | 0.08 | -0.50 | 0.26 |
| stretch_starts | 0.67 | 0.58 | -0.08 | 0.37 |
| stronger_margin | 50.50 | 42.00 | -8.50 | 18.31 |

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

### G3b wide DEV (5/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 22.40 | 23.00 | +0.60 | 2.86 |
| attempt_share_pct | 35.79 | 34.48 | -1.31 | 0.97 |
| attempted_by_target/.60–.69 | 41.00 | 36.80 | -4.20 | 3.93 |
| attempted_by_target/.70–.79 | 140.30 | 144.70 | +4.40 | 4.57 |
| attempted_by_target/.80+ | 75.50 | 74.40 | -1.10 | 3.83 |
| attempted_by_target/<.60 | 3.20 | 3.10 | -0.10 | 0.10 |
| attempted_by_target/unattributed | 8.20 | 9.70 | +1.50 | 1.11 |
| attempts | 43.00 | 41.90 | -1.10 | 1.12 |
| boundary | 28.10 | 29.20 | +1.10 | 2.02 |
| boundary/carrier/sideline | 4.40 | 4.30 | -0.10 | 1.29 |
| boundary/loose/sideline | 8.30 | 7.80 | -0.50 | 1.05 |
| boundary/passed/sideline | 10.70 | 11.50 | +0.80 | 0.98 |
| boundary/shot/sideline | 4.70 | 5.60 | +0.90 | 0.86 |
| box_faced | 46.50 | 45.60 | -0.90 | 1.74 |
| box_save_pct | 22.35 | 18.15 | -4.20 | 0.79 |
| box_saves | 10.40 | 8.30 | -2.10 | 0.60 |
| carry_goals | 2.40 | 1.60 | -0.80 | 0.46 |
| completed_by_target/.60–.69 | 32.70 | 27.50 | -5.20 | 1.83 |
| completed_by_target/.70–.79 | 118.40 | 123.10 | +4.70 | 5.44 |
| completed_by_target/.80+ | 66.50 | 65.40 | -1.10 | 3.76 |
| completed_by_target/<.60 | 1.70 | 2.10 | +0.40 | 0.53 |
| cpu_s | 295.96 | 288.15 | -7.80 | 4.33 |
| drops/.60–.69 | 2.40 | 2.90 | +0.50 | 0.69 |
| drops/.70–.79 | 5.10 | 5.90 | +0.80 | 1.15 |
| drops/.80+ | 0.90 | 1.00 | +0.10 | 0.40 |
| drops/<.60 | 0.20 | 0.00 | -0.20 | 0.20 |
| end/ZR-1 | 1.30 | 1.60 | +0.30 | 0.72 |
| end/ZR-C | 1.70 | 1.70 | +0.00 | 0.50 |
| end/ZR-T | 1.00 | 1.60 | +0.60 | 0.53 |
| end/boundary | 27.20 | 27.90 | +0.70 | 2.27 |
| end/fumble | 5.20 | 4.40 | -0.80 | 0.51 |
| end/interception | 25.10 | 26.70 | +1.60 | 2.35 |
| end/nth_tackle | 6.90 | 8.50 | +1.60 | 0.76 |
| end/opponent_control | 11.60 | 9.90 | -1.70 | 0.49 |
| end/own_goal | 0.10 | 0.30 | +0.20 | 0.12 |
| end/period_end | 2.00 | 2.00 | +0.00 | 0.00 |
| end/possession_expiry | 6.80 | 6.50 | -0.30 | 0.64 |
| end/score | 24.70 | 24.40 | -0.30 | 0.68 |
| end/strip | 1.60 | 1.80 | +0.20 | 0.64 |
| end/turnover | 4.30 | 3.70 | -0.60 | 1.19 |
| end/zone_residence | 0.70 | 0.50 | -0.20 | 0.41 |
| event_faced | 46.50 | 45.60 | -0.90 | 1.74 |
| event_save_pct | 16.30 | 11.57 | -4.73 | 0.93 |
| event_saves | 7.60 | 5.30 | -2.30 | 0.56 |
| freeze_points | 17.00 | 17.40 | +0.40 | 0.73 |
| freezes | 9.60 | 9.80 | +0.20 | 0.90 |
| illegal | 0.40 | 0.20 | -0.20 | 0.37 |
| interceptions | 25.20 | 26.80 | +1.60 | 2.39 |
| play_clock | 6.80 | 6.50 | -0.30 | 0.64 |
| points | 94.90 | 93.80 | -1.10 | 2.59 |
| points/carry | 16.80 | 11.20 | -5.60 | 3.25 |
| points/full_goal_award | 0.30 | 0.30 | +0.00 | 0.47 |
| points/half_goal | 0.30 | 0.10 | -0.20 | 0.25 |
| points/own | 0.40 | 0.60 | +0.20 | 0.37 |
| points/throw_2 | 2.80 | 2.40 | -0.40 | 1.29 |
| points/throw_3 | 38.70 | 33.60 | -5.10 | 3.96 |
| points/throw_4 | 35.60 | 45.60 | +10.00 | 3.58 |
| possessions | 120.20 | 121.50 | +1.30 | 3.00 |
| stretch_goals | 0.70 | 0.40 | -0.30 | 0.25 |
| stretch_starts | 0.80 | 0.60 | -0.20 | 0.44 |
| stronger_margin | 43.00 | 46.40 | +3.40 | 13.21 |

### FINAL2_C6A DEV (0/12 paired games)

NOT RUN

### FINAL2_C6B DEV (0/12 paired games)

NOT RUN

### FINAL2_C6A HOLDOUT (0/6 paired games)

NOT RUN

### FINAL2_C6B HOLDOUT (0/6 paired games)

NOT RUN
