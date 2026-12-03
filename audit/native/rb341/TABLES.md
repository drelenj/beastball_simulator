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

### G2b wide DEV (2/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 25.00 | 21.00 | -4.00 | 2.50 |
| attempt_share_pct | 32.75 | 34.43 | +1.68 | 4.67 |
| attempted_by_target/.60–.69 | 47.25 | 36.50 | -10.75 | 8.25 |
| attempted_by_target/.70–.79 | 142.75 | 152.50 | +9.75 | 12.25 |
| attempted_by_target/.80+ | 70.50 | 65.75 | -4.75 | 3.75 |
| attempted_by_target/unattributed | 8.00 | 10.25 | +2.25 | 1.25 |
| attempts | 39.00 | 41.50 | +2.50 | 9.00 |
| boundary | 26.75 | 30.50 | +3.75 | 2.75 |
| boundary/carrier/sideline | 5.00 | 4.50 | -0.50 | 0.50 |
| boundary/loose/sideline | 7.25 | 7.75 | +0.50 | 2.50 |
| boundary/passed/sideline | 11.25 | 11.75 | +0.50 | 2.00 |
| boundary/shot/sideline | 3.25 | 6.50 | +3.25 | 1.75 |
| box_faced | 42.25 | 42.00 | -0.25 | 10.25 |
| box_save_pct | 23.10 | 23.50 | +0.40 | 2.13 |
| box_saves | 9.75 | 9.75 | +0.00 | 1.50 |
| carry_goals | 3.00 | 2.25 | -0.75 | 1.75 |
| completed_by_target/.60–.69 | 35.25 | 29.75 | -5.50 | 5.50 |
| completed_by_target/.70–.79 | 119.75 | 125.25 | +5.50 | 12.50 |
| completed_by_target/.80+ | 65.25 | 58.00 | -7.25 | 2.75 |
| cpu_s | 294.74 | 305.06 | +10.32 | 0.78 |
| drops/.60–.69 | 3.50 | 2.75 | -0.75 | 2.25 |
| drops/.70–.79 | 3.75 | 5.50 | +1.75 | 2.75 |
| drops/.80+ | 1.00 | 0.25 | -0.75 | 0.25 |
| drops/<.60 | 0.00 | 0.00 | +0.00 | 0.00 |
| end/ZR-1 | 1.25 | 0.50 | -0.75 | 1.25 |
| end/ZR-C | 1.50 | 0.75 | -0.75 | 1.25 |
| end/ZR-T | 1.00 | 1.25 | +0.25 | 1.25 |
| end/boundary | 26.25 | 28.50 | +2.25 | 2.25 |
| end/fumble | 5.25 | 4.25 | -1.00 | 1.50 |
| end/interception | 26.25 | 24.75 | -1.50 | 3.00 |
| end/nth_tackle | 8.25 | 8.00 | -0.25 | 3.25 |
| end/opponent_control | 10.25 | 10.75 | +0.50 | 3.50 |
| end/own_goal | 0.00 | 0.25 | +0.25 | 0.25 |
| end/period_end | 2.00 | 2.00 | +0.00 | 0.00 |
| end/possession_expiry | 7.75 | 7.25 | -0.50 | 3.00 |
| end/score | 23.25 | 24.50 | +1.25 | 2.25 |
| end/strip | 1.25 | 2.75 | +1.50 | 0.50 |
| end/turnover | 5.25 | 3.75 | -1.50 | 1.50 |
| end/zone_residence | 0.00 | 1.00 | +1.00 | 0.00 |
| event_faced | 42.25 | 42.00 | -0.25 | 10.25 |
| event_save_pct | 17.68 | 17.08 | -0.61 | 1.85 |
| event_saves | 7.50 | 7.00 | -0.50 | 1.00 |
| freeze_points | 17.50 | 15.75 | -1.75 | 0.75 |
| freezes | 9.75 | 8.25 | -1.50 | 1.50 |
| illegal | 0.75 | 0.50 | -0.25 | 0.25 |
| interceptions | 26.25 | 24.75 | -1.50 | 3.00 |
| play_clock | 7.75 | 7.25 | -0.50 | 3.00 |
| points | 91.75 | 94.75 | +3.00 | 3.00 |
| points/carry | 21.00 | 15.75 | -5.25 | 12.25 |
| points/half_goal | 0.50 | 0.50 | +0.00 | 0.00 |
| points/own | 0.50 | 0.50 | +0.00 | 0.00 |
| points/throw_2 | 2.50 | 1.00 | -1.50 | 0.50 |
| points/throw_3 | 32.25 | 36.00 | +3.75 | 0.75 |
| points/throw_4 | 35.00 | 41.00 | +6.00 | 14.00 |
| possessions | 119.50 | 120.25 | +0.75 | 9.75 |
| stretch_goals | 0.50 | 1.00 | +0.50 | 1.00 |
| stretch_starts | 0.50 | 1.75 | +1.25 | 1.25 |
| stronger_margin | 73.50 | 26.50 | -47.00 | 5.00 |

### G3a wide DEV (2/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 25.00 | 21.25 | -3.75 | 4.75 |
| attempt_share_pct | 32.75 | 35.31 | +2.56 | 5.46 |
| attempted_by_target/.60–.69 | 47.25 | 39.50 | -7.75 | 1.75 |
| attempted_by_target/.70–.79 | 142.75 | 147.50 | +4.75 | 5.75 |
| attempted_by_target/.80+ | 70.50 | 71.25 | +0.75 | 6.25 |
| attempted_by_target/unattributed | 8.00 | 11.25 | +3.25 | 1.75 |
| attempts | 39.00 | 43.50 | +4.50 | 5.00 |
| boundary | 26.75 | 31.25 | +4.50 | 5.50 |
| boundary/carrier/sideline | 5.00 | 5.50 | +0.50 | 1.00 |
| boundary/loose/sideline | 7.25 | 7.25 | +0.00 | 4.00 |
| boundary/passed/sideline | 11.25 | 12.25 | +1.00 | 2.50 |
| boundary/shot/sideline | 3.25 | 6.25 | +3.00 | 0.00 |
| box_faced | 42.25 | 46.25 | +4.00 | 3.50 |
| box_save_pct | 23.10 | 18.93 | -4.17 | 1.45 |
| box_saves | 9.75 | 8.75 | -1.00 | 1.50 |
| carry_goals | 3.00 | 1.75 | -1.25 | 0.75 |
| completed_by_target/.60–.69 | 35.25 | 33.00 | -2.25 | 0.25 |
| completed_by_target/.70–.79 | 119.75 | 121.50 | +1.75 | 8.75 |
| completed_by_target/.80+ | 65.25 | 63.50 | -1.75 | 5.25 |
| cpu_s | 294.74 | 304.28 | +9.54 | 5.35 |
| drops/.60–.69 | 3.50 | 3.00 | -0.50 | 1.00 |
| drops/.70–.79 | 3.75 | 4.75 | +1.00 | 2.00 |
| drops/.80+ | 1.00 | 1.00 | +0.00 | 0.50 |
| drops/<.60 | 0.00 | 0.00 | +0.00 | 0.00 |
| end/ZR-1 | 1.25 | 0.50 | -0.75 | 0.75 |
| end/ZR-C | 1.50 | 0.75 | -0.75 | 0.25 |
| end/ZR-T | 1.00 | 0.00 | -1.00 | 1.00 |
| end/boundary | 26.25 | 29.75 | +3.50 | 6.50 |
| end/fumble | 5.25 | 5.25 | +0.00 | 0.50 |
| end/interception | 26.25 | 27.25 | +1.00 | 1.00 |
| end/nth_tackle | 8.25 | 11.75 | +3.50 | 2.00 |
| end/opponent_control | 10.25 | 11.25 | +1.00 | 2.00 |
| end/own_goal | 0.00 | 0.50 | +0.50 | 0.00 |
| end/period_end | 2.00 | 2.00 | +0.00 | 0.00 |
| end/possession_expiry | 7.75 | 5.50 | -2.25 | 1.25 |
| end/score | 23.25 | 23.00 | -0.25 | 0.25 |
| end/strip | 1.25 | 2.25 | +1.00 | 1.00 |
| end/turnover | 5.25 | 2.75 | -2.50 | 1.50 |
| end/zone_residence | 0.00 | 0.75 | +0.75 | 0.25 |
| event_faced | 42.25 | 46.25 | +4.00 | 3.50 |
| event_save_pct | 17.68 | 12.42 | -5.26 | 1.84 |
| event_saves | 7.50 | 5.75 | -1.75 | 0.25 |
| freeze_points | 17.50 | 17.25 | -0.25 | 1.75 |
| freezes | 9.75 | 9.75 | +0.00 | 2.00 |
| illegal | 0.75 | 0.00 | -0.75 | 0.75 |
| interceptions | 26.25 | 27.50 | +1.25 | 0.75 |
| play_clock | 7.75 | 5.75 | -2.00 | 1.00 |
| points | 91.75 | 90.50 | -1.25 | 5.75 |
| points/carry | 21.00 | 12.25 | -8.75 | 5.25 |
| points/half_goal | 0.50 | 0.00 | -0.50 | 0.50 |
| points/own | 0.50 | 1.00 | +0.50 | 0.50 |
| points/throw_2 | 2.50 | 3.00 | +0.50 | 0.50 |
| points/throw_3 | 32.25 | 32.25 | +0.00 | 6.00 |
| points/throw_4 | 35.00 | 42.00 | +7.00 | 5.00 |
| possessions | 119.50 | 123.25 | +3.75 | 4.75 |
| stretch_goals | 0.50 | 0.50 | +0.00 | 1.00 |
| stretch_starts | 0.50 | 1.00 | +0.50 | 1.00 |
| stronger_margin | 73.50 | 57.00 | -16.50 | 13.50 |

### G3b wide DEV (2/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 25.00 | 22.50 | -2.50 | 6.50 |
| attempt_share_pct | 32.75 | 32.89 | +0.14 | 2.15 |
| attempted_by_target/.60–.69 | 47.25 | 39.00 | -8.25 | 4.75 |
| attempted_by_target/.70–.79 | 142.75 | 146.00 | +3.25 | 11.75 |
| attempted_by_target/.80+ | 70.50 | 72.00 | +1.50 | 3.50 |
| attempted_by_target/unattributed | 8.00 | 10.25 | +2.25 | 1.25 |
| attempts | 39.00 | 39.00 | +0.00 | 2.50 |
| boundary | 26.75 | 28.25 | +1.50 | 1.00 |
| boundary/carrier/sideline | 5.00 | 3.00 | -2.00 | 0.50 |
| boundary/loose/sideline | 7.25 | 7.25 | +0.00 | 2.50 |
| boundary/passed/sideline | 11.25 | 13.00 | +1.75 | 0.75 |
| boundary/shot/sideline | 3.25 | 5.00 | +1.75 | 0.25 |
| box_faced | 42.25 | 42.75 | +0.50 | 4.00 |
| box_save_pct | 23.10 | 18.12 | -4.98 | 1.37 |
| box_saves | 9.75 | 7.75 | -2.00 | 1.50 |
| carry_goals | 3.00 | 1.25 | -1.75 | 0.25 |
| completed_by_target/.60–.69 | 35.25 | 30.00 | -5.25 | 1.75 |
| completed_by_target/.70–.79 | 119.75 | 120.75 | +1.00 | 16.00 |
| completed_by_target/.80+ | 65.25 | 64.25 | -1.00 | 5.00 |
| cpu_s | 294.74 | 292.56 | -2.18 | 5.43 |
| drops/.60–.69 | 3.50 | 4.25 | +0.75 | 1.75 |
| drops/.70–.79 | 3.75 | 5.25 | +1.50 | 2.50 |
| drops/.80+ | 1.00 | 0.75 | -0.25 | 0.25 |
| drops/<.60 | 0.00 | 0.00 | +0.00 | 0.00 |
| end/ZR-1 | 1.25 | 1.00 | -0.25 | 1.25 |
| end/ZR-C | 1.50 | 0.75 | -0.75 | 0.75 |
| end/ZR-T | 1.00 | 2.00 | +1.00 | 1.00 |
| end/boundary | 26.25 | 27.50 | +1.25 | 0.75 |
| end/fumble | 5.25 | 3.50 | -1.75 | 0.25 |
| end/interception | 26.25 | 27.25 | +1.00 | 0.50 |
| end/nth_tackle | 8.25 | 9.50 | +1.25 | 1.25 |
| end/opponent_control | 10.25 | 8.75 | -1.50 | 1.50 |
| end/own_goal | 0.00 | 0.25 | +0.25 | 0.25 |
| end/period_end | 2.00 | 2.00 | +0.00 | 0.00 |
| end/possession_expiry | 7.75 | 7.75 | +0.00 | 1.50 |
| end/score | 23.25 | 23.25 | +0.00 | 1.50 |
| end/strip | 1.25 | 2.00 | +0.75 | 0.75 |
| end/turnover | 5.25 | 2.75 | -2.50 | 2.00 |
| end/zone_residence | 0.00 | 0.50 | +0.50 | 0.50 |
| event_faced | 42.25 | 42.75 | +0.50 | 4.00 |
| event_save_pct | 17.68 | 12.28 | -5.40 | 1.31 |
| event_saves | 7.50 | 5.25 | -2.25 | 1.25 |
| freeze_points | 17.50 | 17.75 | +0.25 | 1.75 |
| freezes | 9.75 | 10.25 | +0.50 | 2.00 |
| illegal | 0.75 | 0.25 | -0.50 | 1.00 |
| interceptions | 26.25 | 27.50 | +1.25 | 0.75 |
| play_clock | 7.75 | 7.75 | +0.00 | 1.50 |
| points | 91.75 | 89.25 | -2.50 | 1.00 |
| points/carry | 21.00 | 8.75 | -12.25 | 1.75 |
| points/half_goal | 0.50 | 0.25 | -0.25 | 0.75 |
| points/own | 0.50 | 0.50 | +0.00 | 1.00 |
| points/throw_2 | 2.50 | 1.50 | -1.00 | 2.00 |
| points/throw_3 | 32.25 | 29.25 | -3.00 | 10.50 |
| points/throw_4 | 35.00 | 49.00 | +14.00 | 10.00 |
| possessions | 119.50 | 118.75 | -0.75 | 0.25 |
| stretch_goals | 0.50 | 0.50 | +0.00 | 0.50 |
| stretch_starts | 0.50 | 1.00 | +0.50 | 1.00 |
| stronger_margin | 73.50 | 57.50 | -16.00 | 21.00 |

### FINAL2_C6A DEV (0/12 paired games)

NOT RUN

### FINAL2_C6B DEV (0/12 paired games)

NOT RUN

### FINAL2_C6A HOLDOUT (0/6 paired games)

NOT RUN

### FINAL2_C6B HOLDOUT (0/6 paired games)

NOT RUN
