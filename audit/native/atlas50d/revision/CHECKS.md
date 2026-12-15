## Motor envelope check
Equal release and catch heights of 1.6 m. Maximum refers to an unbounded test lane and the motor pitch bracket. No game uses off-field targets.
| Throw power | Reserve | Speed cap | 37 m | Bracket extent m | Beyond diagonal |
|---|---|---|---|---|---|
| 0.4 | 1.0 | 67.05 | True | 310.0 | True |
| 0.4 | 0.0 | 40.23 | True | 155.1 | True |
| 0.7 | 1.0 | 100.575 | True | 428.9 | True |
| 0.7 | 0.0 | 60.345 | True | 283.9 | True |
| 1.0 | 1.0 | 134.1 | True | 531.8 | True |
| 1.0 | 0.0 | 80.46 | True | 359.8 | True |

## Decision diagnostics
Duplicates count repeated (family, receiver) pairs in a carrier menu. The final column counts legacy screens independently on delivered capture tracks before projection. A dash denotes unavailable. Times are in seconds. Percentiles are P10, P50 and P90.

| Config | Seed | Duplicates | Search trials | Nonconvergent | Pass speed share | Ordinary wins | Preferences | Premium | TTC minus release | Raw comparison flags |
|---|---|---|---|---|---|---|---|---|---|---|
| PC7 | 1 | 10 | 0 | 0 | 0.48 / 0.50 / 0.50 | 0 | 0 | — | — | commit 5105, lane 35122, long 15502, miss_line 27532, short 1941, zone 3461 |
| PC7 | 2 | 19 | 0 | 0 | 0.49 / 0.50 / 0.50 | 0 | 0 | — | — | commit 5399, lane 34762, long 15199, miss_line 27431, rejected_jet_stride:pass 10, short 1902, zone 3113 |
| PC7 | 3 | 14 | 0 | 0 | 0.49 / 0.50 / 0.50 | 0 | 0 | — | — | commit 5815, lane 32412, long 12873, miss_line 27971, rejected_jet_stride:pass 15, short 1758, zone 2420 |
| PC7 | 4 | 15 | 0 | 0 | 0.47 / 0.50 / 0.50 | 0 | 0 | — | — | commit 5503, lane 34751, long 15315, miss_line 28144, rejected_geometry:pass 9, rejected_jet_stride:pass 37, short 1751, zone 3019 |
| PC8 | 1 | 0 | 82995 | 9 | 0.27 / 0.51 / 0.89 | 48 | 49 | 0.11 / 0.15 / 0.51 | 2.08 / 6.30 / 15.21 | commit 6376, lane 19709, long 12520, miss_line 24842, rejected_geometry:pass 6, short 776, zone 2309 |
| PC8 | 2 | 0 | 81595 | 2 | 0.25 / 0.49 / 0.93 | 38 | 42 | 0.12 / 0.17 / 0.51 | 1.48 / 6.18 / 14.93 | commit 6668, lane 20060, long 13848, miss_line 24584, rejected_geometry:pass 40, short 802, zone 2481 |
| PC8 | 3 | 0 | 86173 | 18 | 0.26 / 0.49 / 0.85 | 79 | 86 | 0.11 / 0.15 / 0.49 | 0.80 / 3.59 / 26.86 | commit 6736, interrupted:pass 16, lane 21047, long 13438, miss_line 26136, rejected_geometry:pass 26, short 954, zone 2378 |
| PC8 | 4 | 0 | 83784 | 5 | 0.25 / 0.49 / 0.91 | 59 | 60 | 0.11 / 0.15 / 0.43 | 1.37 / 6.30 / 27.17 | commit 6598, lane 19829, long 12813, miss_line 24844, rejected_geometry:pass 15, short 746, zone 2399 |
| EB7 | 1 | 0 | 74856 | 8 | 0.25 / 0.50 / 0.88 | 0 | 0 | — | — | commit 5996, lane 20118, long 12110, miss_line 21702, rejected_geometry:pass 8, short 917, zone 2375 |
| EB7 | 2 | 0 | 80543 | 5 | 0.23 / 0.48 / 0.86 | 0 | 0 | — | — | commit 7033, interrupted:pass 10, lane 20679, long 11817, miss_line 23891, rejected_geometry:pass 43, short 869, zone 2377 |
