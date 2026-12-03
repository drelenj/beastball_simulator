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

### G2a wide DEV (2/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 25.00 | 25.25 | +0.25 | 6.75 |
| attempt_share_pct | 32.75 | 36.71 | +3.96 | 4.77 |
| attempted_by_target/.60–.69 | 47.25 | 109.50 | +62.25 | 1.75 |
| attempted_by_target/.70–.79 | 142.75 | 155.75 | +13.00 | 3.50 |
| attempted_by_target/.80+ | 70.50 | 0.25 | -70.25 | 0.75 |
| attempted_by_target/unattributed | 8.00 | 7.75 | -0.25 | 2.25 |
| attempts | 39.00 | 47.00 | +8.00 | 5.00 |
| boundary | 26.75 | 28.50 | +1.75 | 6.25 |
| boundary/carrier/sideline | 5.00 | 4.75 | -0.25 | 0.75 |
| boundary/loose/sideline | 7.25 | 8.25 | +1.00 | 2.50 |
| boundary/passed/sideline | 11.25 | 10.75 | -0.50 | 4.00 |
| boundary/shot/sideline | 3.25 | 4.75 | +1.50 | 1.00 |
| box_faced | 42.25 | 47.75 | +5.50 | 9.00 |
| box_save_pct | 23.10 | 18.50 | -4.61 | 2.93 |
| box_saves | 9.75 | 9.00 | -0.75 | 3.25 |
| carry_goals | 3.00 | 3.00 | +0.00 | 1.00 |
| completed_by_target/.60–.69 | 35.25 | 87.50 | +52.25 | 0.25 |
| completed_by_target/.70–.79 | 119.75 | 130.50 | +10.75 | 8.75 |
| completed_by_target/.80+ | 65.25 | 0.00 | -65.25 | 1.75 |
| cpu_s | 294.74 | 305.24 | +10.49 | 0.58 |
| drops/.60–.69 | 3.50 | 7.75 | +4.25 | 0.75 |
| drops/.70–.79 | 3.75 | 4.75 | +1.00 | 1.50 |
| drops/.80+ | 1.00 | 0.00 | -1.00 | 0.50 |
| drops/<.60 | 0.00 | 0.00 | +0.00 | 0.00 |
| end/ZR-1 | 1.25 | 1.00 | -0.25 | 0.25 |
| end/ZR-C | 1.50 | 1.75 | +0.25 | 0.25 |
| end/ZR-T | 1.00 | 1.50 | +0.50 | 1.00 |
| end/boundary | 26.25 | 26.75 | +0.50 | 6.50 |
| end/fumble | 5.25 | 5.50 | +0.25 | 0.25 |
| end/interception | 26.25 | 30.50 | +4.25 | 2.25 |
| end/nth_tackle | 8.25 | 8.00 | -0.25 | 2.25 |
| end/opponent_control | 10.25 | 13.00 | +2.75 | 5.75 |
| end/own_goal | 0.00 | 0.50 | +0.50 | 0.50 |
| end/period_end | 2.00 | 2.00 | +0.00 | 0.00 |
| end/possession_expiry | 7.75 | 3.25 | -4.50 | 1.50 |
| end/score | 23.25 | 27.00 | +3.75 | 0.25 |
| end/strip | 1.25 | 1.75 | +0.50 | 0.00 |
| end/turnover | 5.25 | 5.00 | -0.25 | 0.75 |
| end/zone_residence | 0.00 | 0.50 | +0.50 | 0.00 |
| event_faced | 42.25 | 47.75 | +5.50 | 9.00 |
| event_save_pct | 17.68 | 14.73 | -2.95 | 4.94 |
| event_saves | 7.50 | 7.25 | -0.25 | 3.75 |
| freeze_points | 17.50 | 17.00 | -0.50 | 0.50 |
| freezes | 9.75 | 9.50 | -0.25 | 0.75 |
| illegal | 0.75 | 0.25 | -0.50 | 1.00 |
| interceptions | 26.25 | 31.00 | +4.75 | 2.75 |
| play_clock | 7.75 | 3.25 | -4.50 | 1.50 |
| points | 91.75 | 107.00 | +15.25 | 5.75 |
| points/carry | 21.00 | 21.00 | +0.00 | 7.00 |
| points/half_goal | 0.50 | 0.25 | -0.25 | 0.75 |
| points/own | 0.50 | 1.00 | +0.50 | 1.50 |
| points/throw_2 | 2.50 | 2.50 | +0.00 | 3.00 |
| points/throw_3 | 32.25 | 35.25 | +3.00 | 1.50 |
| points/throw_4 | 35.00 | 47.00 | +12.00 | 2.00 |
| possessions | 119.50 | 128.00 | +8.50 | 2.50 |
| stretch_goals | 0.50 | 0.00 | -0.50 | 0.50 |
| stretch_starts | 0.50 | 0.50 | +0.00 | 1.00 |
| stronger_margin | 73.50 | 57.00 | -16.50 | 16.50 |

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

### G3a wide DEV (1/8 paired games)

| Measure | FINAL2 | Trial | Paired change | SE |
|---|---:|---:|---:|---:|
| arrows | 23.00 | 24.00 | +1.00 | — |
| attempt_share_pct | 36.64 | 33.73 | -2.90 | — |
| attempted_by_target/.60–.69 | 51.00 | 45.00 | -6.00 | — |
| attempted_by_target/.70–.79 | 145.00 | 144.00 | -1.00 | — |
| attempted_by_target/.80+ | 70.00 | 77.00 | +7.00 | — |
| attempted_by_target/unattributed | 5.50 | 10.50 | +5.00 | — |
| attempts | 42.50 | 42.00 | -0.50 | — |
| boundary | 21.50 | 31.50 | +10.00 | — |
| boundary/carrier/sideline | 4.50 | 4.00 | -0.50 | — |
| boundary/loose/sideline | 6.50 | 10.50 | +4.00 | — |
| boundary/passed/sideline | 7.50 | 11.00 | +3.50 | — |
| boundary/shot/sideline | 3.00 | 6.00 | +3.00 | — |
| box_faced | 46.00 | 46.50 | +0.50 | — |
| box_save_pct | 22.83 | 17.20 | -5.62 | — |
| box_saves | 10.50 | 8.00 | -2.50 | — |
| carry_goals | 2.00 | 1.50 | -0.50 | — |
| completed_by_target/.60–.69 | 38.50 | 36.50 | -2.00 | — |
| completed_by_target/.70–.79 | 126.50 | 119.50 | -7.00 | — |
| completed_by_target/.80+ | 63.50 | 67.00 | +3.50 | — |
| cpu_s | 291.02 | 305.91 | +14.89 | — |
| drops/.60–.69 | 4.50 | 3.00 | -1.50 | — |
| drops/.70–.79 | 2.00 | 5.00 | +3.00 | — |
| drops/.80+ | 1.50 | 1.00 | -0.50 | — |
| drops/<.60 | 0.00 | 0.00 | +0.00 | — |
| end/ZR-C | 1.00 | 0.50 | -0.50 | — |
| end/ZR-T | 2.00 | 0.00 | -2.00 | — |
| end/boundary | 21.00 | 31.00 | +10.00 | — |
| end/fumble | 5.50 | 5.00 | -0.50 | — |
| end/interception | 26.50 | 26.50 | +0.00 | — |
| end/nth_tackle | 9.50 | 11.00 | +1.50 | — |
| end/opponent_control | 12.00 | 11.00 | -1.00 | — |
| end/own_goal | 0.00 | 0.50 | +0.50 | — |
| end/period_end | 2.00 | 2.00 | +0.00 | — |
| end/possession_expiry | 7.00 | 6.00 | -1.00 | — |
| end/score | 23.50 | 23.50 | +0.00 | — |
| end/strip | 1.50 | 3.50 | +2.00 | — |
| end/turnover | 4.50 | 3.50 | -1.00 | — |
| end/zone_residence | 0.00 | 0.50 | +0.50 | — |
| event_faced | 46.00 | 46.50 | +0.50 | — |
| event_save_pct | 18.48 | 15.05 | -3.42 | — |
| event_saves | 8.50 | 7.00 | -1.50 | — |
| freeze_points | 16.50 | 18.00 | +1.50 | — |
| freezes | 8.50 | 10.50 | +2.00 | — |
| illegal | 0.00 | 0.00 | +0.00 | — |
| interceptions | 26.50 | 27.00 | +0.50 | — |
| play_clock | 7.00 | 6.00 | -1.00 | — |
| points | 86.00 | 90.50 | +4.50 | — |
| points/carry | 14.00 | 10.50 | -3.50 | — |
| points/own | 0.00 | 1.00 | +1.00 | — |
| points/throw_2 | 4.00 | 5.00 | +1.00 | — |
| points/throw_3 | 36.00 | 30.00 | -6.00 | — |
| points/throw_4 | 32.00 | 44.00 | +12.00 | — |
| possessions | 116.00 | 124.50 | +8.50 | — |
| stretch_goals | 0.00 | 1.00 | +1.00 | — |
| stretch_starts | 0.00 | 1.50 | +1.50 | — |
| stronger_margin | 60.00 | 57.00 | -3.00 | — |

### G3b wide DEV (0/8 paired games)

NOT RUN

### FINAL2_C6A DEV (0/12 paired games)

NOT RUN

### FINAL2_C6B DEV (0/12 paired games)

NOT RUN

### FINAL2_C6A HOLDOUT (0/6 paired games)

NOT RUN

### FINAL2_C6B HOLDOUT (0/6 paired games)

NOT RUN
