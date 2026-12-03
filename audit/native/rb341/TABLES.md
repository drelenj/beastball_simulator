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

### G2a wide DEV (4/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 23.25 | 25.50 | +2.25 | 4.82 |
| attempt_share_pct | 34.92 | 36.27 | +1.35 | 2.61 |
| attempted_by_target/.60–.69 | 40.00 | 104.25 | +64.25 | 4.59 |
| attempted_by_target/.70–.79 | 144.38 | 145.25 | +0.88 | 7.20 |
| attempted_by_target/.80+ | 72.75 | 0.12 | -72.62 | 2.48 |
| attempted_by_target/<.60 | 4.00 | 2.25 | -1.75 | 1.03 |
| attempted_by_target/unattributed | 7.75 | 9.25 | +1.50 | 1.54 |
| attempts | 41.38 | 43.00 | +1.62 | 4.48 |
| boundary | 26.88 | 28.50 | +1.62 | 2.93 |
| boundary/carrier/sideline | 3.75 | 4.00 | +0.25 | 0.43 |
| boundary/loose/sideline | 8.50 | 7.38 | -1.12 | 1.75 |
| boundary/passed/sideline | 10.88 | 10.88 | +0.00 | 1.67 |
| boundary/shot/sideline | 3.75 | 6.25 | +2.50 | 1.24 |
| box_faced | 45.12 | 46.50 | +1.38 | 4.44 |
| box_save_pct | 21.68 | 21.17 | -0.51 | 2.95 |
| box_saves | 9.75 | 9.88 | +0.12 | 1.48 |
| carry_goals | 2.50 | 2.38 | -0.12 | 0.83 |
| completed_by_target/.60–.69 | 32.25 | 86.88 | +54.62 | 4.70 |
| completed_by_target/.70–.79 | 121.38 | 123.38 | +2.00 | 6.95 |
| completed_by_target/.80+ | 64.50 | 0.00 | -64.50 | 2.49 |
| completed_by_target/<.60 | 2.12 | 2.00 | -0.12 | 0.52 |
| cpu_s | 294.54 | 293.94 | -0.60 | 8.18 |
| drops/.60–.69 | 2.12 | 7.62 | +5.50 | 0.94 |
| drops/.70–.79 | 5.75 | 5.12 | -0.62 | 1.16 |
| drops/.80+ | 1.12 | 0.00 | -1.12 | 0.38 |
| drops/<.60 | 0.25 | 0.00 | -0.25 | 0.25 |
| end/ZR-1 | 1.50 | 0.88 | -0.62 | 0.24 |
| end/ZR-C | 1.50 | 2.25 | +0.75 | 0.43 |
| end/ZR-T | 1.12 | 1.00 | -0.12 | 0.75 |
| end/boundary | 26.00 | 25.88 | -0.12 | 2.77 |
| end/first_tackle | 0.00 | 0.12 | +0.12 | 0.12 |
| end/fumble | 5.25 | 5.00 | -0.25 | 0.32 |
| end/interception | 24.88 | 25.50 | +0.62 | 2.70 |
| end/nth_tackle | 7.50 | 7.62 | +0.12 | 1.12 |
| end/opponent_control | 10.88 | 12.00 | +1.12 | 2.54 |
| end/own_goal | 0.12 | 0.75 | +0.62 | 0.24 |
| end/period_end | 2.00 | 2.00 | +0.00 | 0.00 |
| end/possession_expiry | 6.62 | 4.75 | -1.88 | 1.64 |
| end/score | 25.00 | 24.25 | -0.75 | 2.92 |
| end/strip | 1.75 | 1.25 | -0.50 | 0.71 |
| end/turnover | 4.00 | 4.50 | +0.50 | 0.89 |
| end/zone_residence | 0.62 | 0.62 | +0.00 | 0.35 |
| event_faced | 45.12 | 46.50 | +1.38 | 4.44 |
| event_save_pct | 15.57 | 15.13 | -0.44 | 2.49 |
| event_saves | 7.00 | 7.12 | +0.12 | 1.56 |
| freeze_points | 16.75 | 17.12 | +0.38 | 0.62 |
| freezes | 9.25 | 9.62 | +0.38 | 0.62 |
| illegal | 0.50 | 0.50 | +0.00 | 0.54 |
| interceptions | 25.00 | 26.00 | +1.00 | 2.78 |
| play_clock | 6.62 | 4.75 | -1.88 | 1.64 |
| points | 95.12 | 96.00 | +0.88 | 10.70 |
| points/carry | 17.50 | 16.62 | -0.88 | 5.78 |
| points/full_goal_award | 0.38 | 0.00 | -0.38 | 0.38 |
| points/half_goal | 0.38 | 0.12 | -0.25 | 0.32 |
| points/own | 0.50 | 1.50 | +1.00 | 0.71 |
| points/throw_2 | 3.25 | 2.00 | -1.25 | 1.55 |
| points/throw_3 | 37.12 | 33.75 | -3.38 | 4.03 |
| points/throw_4 | 36.00 | 42.00 | +6.00 | 3.65 |
| possessions | 118.75 | 118.38 | -0.38 | 5.44 |
| stretch_goals | 0.75 | 0.00 | -0.75 | 0.25 |
| stretch_starts | 0.75 | 0.50 | -0.25 | 0.48 |
| stronger_margin | 40.75 | 42.50 | +1.75 | 23.94 |

### G2b wide DEV (4/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 23.25 | 24.12 | +0.88 | 3.00 |
| attempt_share_pct | 34.92 | 33.99 | -0.93 | 2.43 |
| attempted_by_target/.60–.69 | 40.00 | 33.38 | -6.62 | 4.25 |
| attempted_by_target/.70–.79 | 144.38 | 145.88 | +1.50 | 7.44 |
| attempted_by_target/.80+ | 72.75 | 75.75 | +3.00 | 6.88 |
| attempted_by_target/<.60 | 4.00 | 2.88 | -1.12 | 0.72 |
| attempted_by_target/unattributed | 7.75 | 9.75 | +2.00 | 0.74 |
| attempts | 41.38 | 40.88 | -0.50 | 4.14 |
| boundary | 26.88 | 30.88 | +4.00 | 1.59 |
| boundary/carrier/sideline | 3.75 | 4.50 | +0.75 | 0.75 |
| boundary/loose/sideline | 8.50 | 7.25 | -1.25 | 1.49 |
| boundary/passed/sideline | 10.88 | 11.38 | +0.50 | 0.84 |
| boundary/shot/sideline | 3.75 | 7.75 | +4.00 | 1.24 |
| box_faced | 45.12 | 43.38 | -1.75 | 4.30 |
| box_save_pct | 21.68 | 20.69 | -0.99 | 1.46 |
| box_saves | 9.75 | 8.88 | -0.88 | 0.94 |
| carry_goals | 2.50 | 2.50 | +0.00 | 0.98 |
| completed_by_target/.60–.69 | 32.25 | 26.38 | -5.88 | 2.44 |
| completed_by_target/.70–.79 | 121.38 | 122.12 | +0.75 | 5.97 |
| completed_by_target/.80+ | 64.50 | 65.50 | +1.00 | 8.24 |
| completed_by_target/<.60 | 2.12 | 2.25 | +0.12 | 0.12 |
| cpu_s | 294.54 | 301.53 | +6.99 | 11.51 |
| drops/.60–.69 | 2.12 | 2.38 | +0.25 | 1.20 |
| drops/.70–.79 | 5.75 | 4.75 | -1.00 | 2.07 |
| drops/.80+ | 1.12 | 0.88 | -0.25 | 0.60 |
| drops/<.60 | 0.25 | 0.25 | +0.00 | 0.20 |
| end/ZR-1 | 1.50 | 0.62 | -0.88 | 0.66 |
| end/ZR-C | 1.50 | 1.38 | -0.12 | 0.75 |
| end/ZR-T | 1.12 | 1.12 | +0.00 | 0.61 |
| end/boundary | 26.00 | 28.75 | +2.75 | 1.20 |
| end/first_tackle | 0.00 | 0.12 | +0.12 | 0.12 |
| end/fumble | 5.25 | 5.00 | -0.25 | 0.75 |
| end/interception | 24.88 | 26.25 | +1.38 | 2.07 |
| end/nth_tackle | 7.50 | 7.00 | -0.50 | 1.34 |
| end/opponent_control | 10.88 | 9.38 | -1.50 | 1.94 |
| end/own_goal | 0.12 | 0.38 | +0.25 | 0.14 |
| end/period_end | 2.00 | 2.12 | +0.12 | 0.12 |
| end/possession_expiry | 6.62 | 7.88 | +1.25 | 1.89 |
| end/score | 25.00 | 24.12 | -0.88 | 1.59 |
| end/strip | 1.75 | 2.62 | +0.88 | 1.01 |
| end/turnover | 4.00 | 2.75 | -1.25 | 0.66 |
| end/zone_residence | 0.62 | 0.75 | +0.12 | 0.52 |
| event_faced | 45.12 | 43.38 | -1.75 | 4.30 |
| event_save_pct | 15.57 | 14.96 | -0.61 | 1.94 |
| event_saves | 7.00 | 6.38 | -0.62 | 1.01 |
| freeze_points | 16.75 | 17.38 | +0.62 | 1.74 |
| freezes | 9.25 | 9.62 | +0.38 | 1.43 |
| illegal | 0.50 | 0.62 | +0.12 | 0.31 |
| interceptions | 25.00 | 26.38 | +1.38 | 2.07 |
| play_clock | 6.62 | 7.88 | +1.25 | 1.89 |
| points | 95.12 | 92.88 | -2.25 | 5.07 |
| points/carry | 17.50 | 17.50 | +0.00 | 6.85 |
| points/full_goal_award | 0.38 | 0.00 | -0.38 | 0.38 |
| points/half_goal | 0.38 | 0.50 | +0.12 | 0.12 |
| points/own | 0.50 | 0.75 | +0.25 | 0.25 |
| points/throw_2 | 3.25 | 2.75 | -0.50 | 0.87 |
| points/throw_3 | 37.12 | 36.38 | -0.75 | 2.77 |
| points/throw_4 | 36.00 | 35.00 | -1.00 | 7.00 |
| possessions | 118.75 | 120.25 | +1.50 | 4.75 |
| stretch_goals | 0.75 | 1.00 | +0.25 | 0.48 |
| stretch_starts | 0.75 | 1.50 | +0.75 | 0.60 |
| stronger_margin | 40.75 | 11.25 | -29.50 | 11.41 |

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
