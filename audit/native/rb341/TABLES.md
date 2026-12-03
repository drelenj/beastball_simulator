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

### G2b wide DEV (5/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 22.40 | 25.60 | +3.20 | 3.28 |
| attempt_share_pct | 35.79 | 33.35 | -2.45 | 2.42 |
| attempted_by_target/.60–.69 | 41.00 | 34.60 | -6.40 | 3.30 |
| attempted_by_target/.70–.79 | 140.30 | 143.00 | +2.70 | 5.88 |
| attempted_by_target/.80+ | 75.50 | 76.70 | +1.20 | 5.63 |
| attempted_by_target/<.60 | 3.20 | 2.30 | -0.90 | 0.60 |
| attempted_by_target/unattributed | 8.20 | 9.80 | +1.60 | 0.70 |
| attempts | 43.00 | 39.90 | -3.10 | 4.13 |
| boundary | 28.10 | 30.80 | +2.70 | 1.79 |
| boundary/carrier/sideline | 4.40 | 4.40 | +0.00 | 0.95 |
| boundary/loose/sideline | 8.30 | 8.10 | -0.20 | 1.56 |
| boundary/passed/sideline | 10.70 | 10.60 | -0.10 | 0.89 |
| boundary/shot/sideline | 4.70 | 7.70 | +3.00 | 1.39 |
| box_faced | 46.50 | 42.80 | -3.70 | 3.86 |
| box_save_pct | 22.35 | 20.26 | -2.09 | 1.57 |
| box_saves | 10.40 | 8.60 | -1.80 | 1.18 |
| carry_goals | 2.40 | 2.10 | -0.30 | 0.82 |
| completed_by_target/.60–.69 | 32.70 | 26.80 | -5.90 | 1.89 |
| completed_by_target/.70–.79 | 118.40 | 120.80 | +2.40 | 4.91 |
| completed_by_target/.80+ | 66.50 | 65.90 | -0.60 | 6.58 |
| completed_by_target/<.60 | 1.70 | 1.80 | +0.10 | 0.10 |
| cpu_s | 295.96 | 302.87 | +6.92 | 8.91 |
| drops/.60–.69 | 2.40 | 2.40 | +0.00 | 0.96 |
| drops/.70–.79 | 5.10 | 4.50 | -0.60 | 1.65 |
| drops/.80+ | 0.90 | 1.30 | +0.40 | 0.80 |
| drops/<.60 | 0.20 | 0.20 | +0.00 | 0.16 |
| end/ZR-1 | 1.30 | 0.60 | -0.70 | 0.54 |
| end/ZR-C | 1.70 | 1.60 | -0.10 | 0.58 |
| end/ZR-T | 1.00 | 0.90 | -0.10 | 0.48 |
| end/boundary | 27.20 | 28.60 | +1.40 | 1.64 |
| end/first_tackle | 0.00 | 0.10 | +0.10 | 0.10 |
| end/fumble | 5.20 | 5.10 | -0.10 | 0.60 |
| end/interception | 25.10 | 26.70 | +1.60 | 1.62 |
| end/nth_tackle | 6.90 | 7.60 | +0.70 | 1.59 |
| end/opponent_control | 11.60 | 9.20 | -2.40 | 1.75 |
| end/own_goal | 0.10 | 0.50 | +0.40 | 0.19 |
| end/period_end | 2.00 | 2.10 | +0.10 | 0.10 |
| end/possession_expiry | 6.80 | 7.30 | +0.50 | 1.64 |
| end/score | 24.70 | 22.90 | -1.80 | 1.54 |
| end/strip | 1.60 | 2.50 | +0.90 | 0.78 |
| end/turnover | 4.30 | 3.30 | -1.00 | 0.57 |
| end/zone_residence | 0.70 | 0.60 | -0.10 | 0.46 |
| event_faced | 46.50 | 42.80 | -3.70 | 3.86 |
| event_save_pct | 16.30 | 14.19 | -2.11 | 2.12 |
| event_saves | 7.60 | 6.00 | -1.60 | 1.25 |
| freeze_points | 17.00 | 17.30 | +0.30 | 1.38 |
| freezes | 9.60 | 9.60 | +0.00 | 1.17 |
| illegal | 0.40 | 0.50 | +0.10 | 0.24 |
| interceptions | 25.20 | 26.90 | +1.70 | 1.63 |
| play_clock | 6.80 | 7.30 | +0.50 | 1.64 |
| points | 94.90 | 88.10 | -6.80 | 6.01 |
| points/carry | 16.80 | 14.70 | -2.10 | 5.71 |
| points/full_goal_award | 0.30 | 0.00 | -0.30 | 0.30 |
| points/half_goal | 0.30 | 0.40 | +0.10 | 0.10 |
| points/own | 0.40 | 1.20 | +0.80 | 0.58 |
| points/throw_2 | 2.80 | 2.80 | +0.00 | 0.84 |
| points/throw_3 | 38.70 | 33.00 | -5.70 | 5.40 |
| points/throw_4 | 35.60 | 36.00 | +0.40 | 5.60 |
| possessions | 120.20 | 119.60 | -0.60 | 4.23 |
| stretch_goals | 0.70 | 0.80 | +0.10 | 0.40 |
| stretch_starts | 0.80 | 1.20 | +0.40 | 0.58 |
| stronger_margin | 43.00 | 19.80 | -23.20 | 10.86 |

### G3a wide DEV (4/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 23.25 | 21.12 | -2.12 | 2.19 |
| attempt_share_pct | 34.92 | 36.43 | +1.51 | 2.60 |
| attempted_by_target/.60–.69 | 40.00 | 34.12 | -5.88 | 1.36 |
| attempted_by_target/.70–.79 | 144.38 | 141.38 | -3.00 | 5.08 |
| attempted_by_target/.80+ | 72.75 | 70.88 | -1.88 | 5.38 |
| attempted_by_target/<.60 | 4.00 | 3.12 | -0.88 | 0.52 |
| attempted_by_target/unattributed | 7.75 | 10.88 | +3.12 | 0.94 |
| attempts | 41.38 | 43.12 | +1.75 | 2.66 |
| boundary | 26.88 | 30.38 | +3.50 | 2.33 |
| boundary/carrier/sideline | 3.75 | 5.38 | +1.62 | 1.36 |
| boundary/loose/sideline | 8.50 | 6.88 | -1.62 | 2.10 |
| boundary/passed/sideline | 10.88 | 12.00 | +1.12 | 1.07 |
| boundary/shot/sideline | 3.75 | 6.12 | +2.38 | 0.80 |
| box_faced | 45.12 | 45.25 | +0.12 | 2.81 |
| box_save_pct | 21.68 | 19.00 | -2.69 | 1.04 |
| box_saves | 9.75 | 8.62 | -1.12 | 0.62 |
| carry_goals | 2.50 | 2.00 | -0.50 | 0.89 |
| completed_by_target/.60–.69 | 32.25 | 28.12 | -4.12 | 1.11 |
| completed_by_target/.70–.79 | 121.38 | 121.12 | -0.25 | 5.32 |
| completed_by_target/.80+ | 64.50 | 61.75 | -2.75 | 4.21 |
| completed_by_target/<.60 | 2.12 | 2.25 | +0.12 | 0.52 |
| cpu_s | 294.54 | 297.41 | +2.87 | 6.39 |
| drops/.60–.69 | 2.12 | 2.50 | +0.38 | 0.72 |
| drops/.70–.79 | 5.75 | 4.62 | -1.12 | 1.56 |
| drops/.80+ | 1.12 | 1.00 | -0.12 | 0.24 |
| drops/<.60 | 0.25 | 0.12 | -0.12 | 0.31 |
| end/ZR-1 | 1.50 | 0.50 | -1.00 | 0.35 |
| end/ZR-C | 1.50 | 1.38 | -0.12 | 0.38 |
| end/ZR-T | 1.12 | 1.00 | -0.12 | 0.72 |
| end/boundary | 26.00 | 28.50 | +2.50 | 2.75 |
| end/fumble | 5.25 | 4.62 | -0.62 | 0.43 |
| end/interception | 24.88 | 24.88 | +0.00 | 3.34 |
| end/nth_tackle | 7.50 | 10.25 | +2.75 | 1.01 |
| end/opponent_control | 10.88 | 11.62 | +0.75 | 1.03 |
| end/own_goal | 0.12 | 0.38 | +0.25 | 0.14 |
| end/period_end | 2.00 | 2.00 | +0.00 | 0.00 |
| end/possession_expiry | 6.62 | 6.12 | -0.50 | 1.14 |
| end/score | 25.00 | 21.75 | -3.25 | 1.88 |
| end/strip | 1.75 | 1.75 | +0.00 | 0.82 |
| end/turnover | 4.00 | 3.25 | -0.75 | 1.20 |
| end/zone_residence | 0.62 | 0.62 | +0.00 | 0.54 |
| event_faced | 45.12 | 45.25 | +0.12 | 2.81 |
| event_save_pct | 15.57 | 12.37 | -3.20 | 1.75 |
| event_saves | 7.00 | 5.62 | -1.38 | 0.47 |
| freeze_points | 16.75 | 17.12 | +0.38 | 0.90 |
| freezes | 9.25 | 9.75 | +0.50 | 0.96 |
| illegal | 0.50 | 0.12 | -0.38 | 0.43 |
| interceptions | 25.00 | 25.00 | +0.00 | 3.46 |
| play_clock | 6.62 | 6.25 | -0.38 | 1.03 |
| points | 95.12 | 86.25 | -8.88 | 4.99 |
| points/carry | 17.50 | 14.00 | -3.50 | 6.23 |
| points/full_goal_award | 0.38 | 0.38 | +0.00 | 0.00 |
| points/half_goal | 0.38 | 0.12 | -0.25 | 0.32 |
| points/own | 0.50 | 0.75 | +0.25 | 0.25 |
| points/throw_2 | 3.25 | 1.75 | -1.50 | 1.19 |
| points/throw_3 | 37.12 | 32.25 | -4.88 | 4.03 |
| points/throw_4 | 36.00 | 37.00 | +1.00 | 5.45 |
| possessions | 118.75 | 118.62 | -0.12 | 3.60 |
| stretch_goals | 0.75 | 0.75 | +0.00 | 0.46 |
| stretch_starts | 0.75 | 1.25 | +0.50 | 0.46 |
| stronger_margin | 40.75 | 38.50 | -2.25 | 24.17 |

### G3b wide DEV (4/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 23.25 | 23.62 | +0.38 | 3.68 |
| attempt_share_pct | 34.92 | 33.56 | -1.36 | 1.25 |
| attempted_by_target/.60–.69 | 40.00 | 38.00 | -2.00 | 4.20 |
| attempted_by_target/.70–.79 | 144.38 | 146.62 | +2.25 | 5.21 |
| attempted_by_target/.80+ | 72.75 | 72.50 | -0.25 | 4.82 |
| attempted_by_target/<.60 | 4.00 | 3.88 | -0.12 | 0.12 |
| attempted_by_target/unattributed | 7.75 | 10.00 | +2.25 | 1.05 |
| attempts | 41.38 | 40.88 | -0.50 | 1.22 |
| boundary | 26.88 | 29.50 | +2.62 | 1.71 |
| boundary/carrier/sideline | 3.75 | 4.25 | +0.50 | 1.47 |
| boundary/loose/sideline | 8.50 | 8.25 | -0.25 | 1.31 |
| boundary/passed/sideline | 10.88 | 11.50 | +0.62 | 1.25 |
| boundary/shot/sideline | 3.75 | 5.50 | +1.75 | 0.14 |
| box_faced | 45.12 | 44.88 | -0.25 | 2.09 |
| box_save_pct | 21.68 | 17.79 | -3.90 | 0.94 |
| box_saves | 9.75 | 8.00 | -1.75 | 0.63 |
| carry_goals | 2.50 | 1.50 | -1.00 | 0.54 |
| completed_by_target/.60–.69 | 32.25 | 28.38 | -3.88 | 1.62 |
| completed_by_target/.70–.79 | 121.38 | 124.62 | +3.25 | 6.77 |
| completed_by_target/.80+ | 64.50 | 63.62 | -0.88 | 4.84 |
| completed_by_target/<.60 | 2.12 | 2.62 | +0.50 | 0.68 |
| cpu_s | 294.54 | 289.62 | -4.92 | 4.17 |
| drops/.60–.69 | 2.12 | 3.00 | +0.88 | 0.75 |
| drops/.70–.79 | 5.75 | 6.25 | +0.50 | 1.43 |
| drops/.80+ | 1.12 | 1.00 | -0.12 | 0.43 |
| drops/<.60 | 0.25 | 0.00 | -0.25 | 0.25 |
| end/ZR-1 | 1.50 | 1.25 | -0.25 | 0.60 |
| end/ZR-C | 1.50 | 1.62 | +0.12 | 0.62 |
| end/ZR-T | 1.12 | 1.75 | +0.62 | 0.69 |
| end/boundary | 26.00 | 28.00 | +2.00 | 2.41 |
| end/fumble | 5.25 | 4.38 | -0.88 | 0.66 |
| end/interception | 24.88 | 27.50 | +2.62 | 2.73 |
| end/nth_tackle | 7.50 | 8.50 | +1.00 | 0.61 |
| end/opponent_control | 10.88 | 9.25 | -1.62 | 0.62 |
| end/own_goal | 0.12 | 0.38 | +0.25 | 0.14 |
| end/period_end | 2.00 | 2.00 | +0.00 | 0.00 |
| end/possession_expiry | 6.62 | 6.75 | +0.12 | 0.62 |
| end/score | 25.00 | 24.75 | -0.25 | 0.88 |
| end/strip | 1.75 | 1.62 | -0.12 | 0.72 |
| end/turnover | 4.00 | 3.62 | -0.38 | 1.51 |
| end/zone_residence | 0.62 | 0.38 | -0.25 | 0.52 |
| event_faced | 45.12 | 44.88 | -0.25 | 2.09 |
| event_save_pct | 15.57 | 11.11 | -4.46 | 1.14 |
| event_saves | 7.00 | 5.00 | -2.00 | 0.61 |
| freeze_points | 16.75 | 17.50 | +0.75 | 0.83 |
| freezes | 9.25 | 10.00 | +0.75 | 0.92 |
| illegal | 0.50 | 0.12 | -0.38 | 0.43 |
| interceptions | 25.00 | 27.62 | +2.62 | 2.79 |
| play_clock | 6.62 | 6.75 | +0.12 | 0.62 |
| points | 95.12 | 94.25 | -0.88 | 3.33 |
| points/carry | 17.50 | 10.50 | -7.00 | 3.78 |
| points/full_goal_award | 0.38 | 0.00 | -0.38 | 0.38 |
| points/half_goal | 0.38 | 0.12 | -0.25 | 0.32 |
| points/own | 0.50 | 0.75 | +0.25 | 0.48 |
| points/throw_2 | 3.25 | 2.25 | -1.00 | 1.47 |
| points/throw_3 | 37.12 | 34.12 | -3.00 | 4.33 |
| points/throw_4 | 36.00 | 46.50 | +10.50 | 4.57 |
| possessions | 118.75 | 121.75 | +3.00 | 3.20 |
| stretch_goals | 0.75 | 0.38 | -0.38 | 0.31 |
| stretch_starts | 0.75 | 0.62 | -0.12 | 0.55 |
| stronger_margin | 40.75 | 47.50 | +6.75 | 16.49 |

### FINAL2_C6A DEV (0/12 paired games)

NOT RUN

### FINAL2_C6B DEV (0/12 paired games)

NOT RUN

### FINAL2_C6A HOLDOUT (0/6 paired games)

NOT RUN

### FINAL2_C6B HOLDOUT (0/6 paired games)

NOT RUN
