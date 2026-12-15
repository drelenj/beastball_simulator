# RB-3.50d sample evidence

| Arm | Seed | Score | Steps | Calls | Fallbacks | Trace |
|---|---|---|---|---|---|---|
| PC7 | 1 | {'A': 83, 'B': 106} | 31516 | 187 | — | 3e25b44f94b39a7923040605134e3069730b74e58ccf4daab86d89ed835c33ef |
| PC7 | 2 | {'A': 80, 'B': 103} | 32006 | 190 | — | af7cc03cedfbcb0ff3ec6c0599a0c95e396f01f08f4909fbdc3606ab7db1beb5 |
| PC7 | 3 | {'A': 113, 'B': 105} | 33536 | 199 | — | 18b1e994b7354b48794cd7fe04ab28bc7b5e07c5726645041ef18c6d2eab437b |
| PC7 | 4 | {'A': 81, 'B': 127} | 32133 | 185 | — | ea6e3159bf90d64d04fa93d413b09d02425848d14441d8bda222c2f1e0e15f7f |
| PC8 | 1 | {'A': 73, 'B': 106} | 32011 | 187 | late_motion 1 | f40227ae98e63fe951a679365ccf87adec0238a246a0b52bfa5c23ffd0e3d037 |
| PC8 | 2 | {'A': 88, 'B': 122} | 31277 | 202 | late_motion 3 | cb4ca1058cac9a06bd8e4f91980b24d6300c65d0bf59c787c07baa5e2958b306 |
| PC8 | 3 | {'A': 71, 'B': 153} | 31981 | 195 | late_motion 1 | e5610121ca39711578a04ab6436723f58a79125f179e9b04dfce81853d51f4b8 |
| PC8 | 4 | {'A': 75, 'B': 73} | 31715 | 197 | late_motion 1, unavailable_slots 20 | a9082f2e244d1cc5f4b8101d973583bb86b2b130e24765277975373cb1e18423 |
| EB7 | 1 | {'A': 71, 'B': 89} | 32358 | 206 | late_motion 1 | 4fb3a3e30adc11037854985d3b7e91f3bdce7b836b2a1f28d240e3916c861cd3 |
| EB7 | 2 | {'A': 48, 'B': 82} | 32101 | 204 | late_motion 6 | 59c65aade481084dc6c9fc3ce187e1365f14b1e53cb043eba81bcb26d9c9c17e |

PC7 points per ledger possession by game 0.900, 0.847, 0.932, 0.954 mean ± SE 0.908 ± 0.023

PC8 points per ledger possession by game 0.833, 0.977, 0.982, 0.718 mean ± SE 0.878 ± 0.063

## EB7 READ staging and resolution

| Seed | All calls | Requested | Staging | Meets | Give | Keep | Other | No decision | Started | Completed | Other reasons | True relative % P10 P50 P90 | ≥25% | All completions |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 206 | 35 | cancelled 1, staged 34 | 34 | 16 | 2 | 16 | 1 | 16 | 16 | forward 10, passing_speed 6 | 24.93 / 29.67 / 32.61 | 30 | opportunity 19, planned 16 |
| 2 | 204 | 31 | cancelled 6, staged 25 | 25 | 9 | 1 | 15 | 6 | 9 | 9 | forward 11, passing_speed 4 | 25.10 / 29.21 / 32.14 | 23 | coordinated 1, opportunity 11, planned 9 |

Other reasons across games forward 21, passing_speed 10
## PC7 card calls and handler decisions

Calls group by request. Actions exclude scans. Release and catch columns count offensive open-play passes through the next restart, including subsequent live play. Feasible counts include exits, before menu competition. PC7 lacks negatives and full clearance logs.

| Card | Requests | Executed | Decisions | Observed | True | Feasible | Actions | Scans | Released | Caught | First | Counter | Exit | No branch |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mesh | 3 | 3 | 7 | — | — | — | 3 | 4 | 4 | 4 | 2/3 (66.7%) | 0/3 (0.0%) | 1/3 (33.3%) | 0 |
| Orbit | 6 | 6 | 27 | — | — | — | 27 | 0 | 6 | 3 | 0/6 (0.0%) | 5/6 (83.3%) | 1/6 (16.7%) | 0 |
| Stick | 5 | 5 | 9 | — | — | — | 9 | 0 | 5 | 2 | 1/5 (20.0%) | 0/5 (0.0%) | 4/5 (80.0%) | 0 |
| Dagger | 6 | 6 | 15 | — | — | — | 6 | 9 | 5 | 3 | 0/6 (0.0%) | 4/6 (66.7%) | 1/6 (16.7%) | 0 |
| Flood | 3 | 3 | 27 | — | — | — | 23 | 4 | 3 | 2 | 0/3 (0.0%) | 0/3 (0.0%) | 3/3 (100.0%) | 0 |
| Return | 4 | 4 | 17 | — | — | — | 14 | 3 | 2 | 2 | 0/4 (0.0%) | 1/4 (25.0%) | 3/4 (75.0%) | 0 |
| Switch | 3 | 3 | 12 | — | — | — | 5 | 7 | 3 | 2 | 2/3 (66.7%) | 0/3 (0.0%) | 1/3 (33.3%) | 0 |
| Leak | 8 | 8 | 79 | — | — | — | 79 | 0 | 4 | 2 | 1/8 (12.5%) | 0/8 (0.0%) | 7/8 (87.5%) | 0 |
| Divide | 7 | 7 | 79 | — | — | — | 69 | 10 | 2 | 1 | 0/7 (0.0%) | 0/7 (0.0%) | 7/7 (100.0%) | 0 |
| Wheel | 7 | 7 | 29 | — | — | — | 29 | 0 | 9 | 8 | 5/7 (71.4%) | 1/7 (14.3%) | 1/7 (14.3%) | 0 |
| Wedge | 2 | 2 | 17 | — | — | — | 10 | 7 | 2 | 1 | 0/2 (0.0%) | 0/2 (0.0%) | 2/2 (100.0%) | 0 |
| Sweep | 5 | 5 | 61 | — | — | — | 61 | 0 | 2 | 0 | 1/5 (20.0%) | 1/5 (20.0%) | 3/5 (60.0%) | 0 |
| Seam | 5 | 5 | 10 | — | — | — | 10 | 0 | 7 | 5 | 0/5 (0.0%) | 0/5 (0.0%) | 5/5 (100.0%) | 0 |
| Mirror | 3 | 3 | 5 | — | — | — | 4 | 1 | 3 | 2 | 3/3 (100.0%) | 0/3 (0.0%) | 0/3 (0.0%) | 0 |
| Sail | 4 | 4 | 16 | — | — | — | 16 | 0 | 4 | 2 | 2/4 (50.0%) | 0/4 (0.0%) | 2/4 (50.0%) | 0 |
| Glance | 11 | 11 | 128 | — | — | — | 128 | 0 | 3 | 1 | 0/11 (0.0%) | 0/11 (0.0%) | 11/11 (100.0%) | 0 |
| Scissors | 5 | 5 | 20 | — | — | — | 20 | 0 | 6 | 3 | 4/5 (80.0%) | 0/5 (0.0%) | 1/5 (20.0%) | 0 |
| Screen | 4 | 4 | 49 | — | — | — | 39 | 10 | 0 | 0 | 0/4 (0.0%) | 0/4 (0.0%) | 4/4 (100.0%) | 0 |
| Power | 6 | 6 | 55 | — | — | — | 50 | 5 | 2 | 1 | 1/6 (16.7%) | 0/6 (0.0%) | 5/6 (83.3%) | 0 |
| Boot | 6 | 6 | 12 | — | — | — | 12 | 0 | 8 | 7 | 4/6 (66.7%) | 2/6 (33.3%) | 0/6 (0.0%) | 0 |
| Channel | 4 | 4 | 4 | — | — | — | 3 | 1 | 4 | 3 | 0/4 (0.0%) | 0/4 (0.0%) | 3/4 (75.0%) | 1 |
| Relay | 4 | 4 | 5 | — | — | — | 5 | 0 | 7 | 7 | 1/4 (25.0%) | 3/4 (75.0%) | 0/4 (0.0%) | 0 |
| All | 111 | 111 | 683 | — | — | — | 622 | 61 | 91 | 61 | 27/111 (24.3%) | 17/111 (15.3%) | 65/111 (58.6%) | 1 |

### First pass predicates

One count per true predicate. A target label can also be an exit. First failure follows the recorded gate order. Other includes earlier choices, contact, scoring and unlogged PC7 safety gates. Co-failures overlap.

| Card | True | Selected | First failure | All observed failures |
|---|---|---|---|---|
| Mesh | 2 | 2 | — | — |
| Orbit | 0 | 0 | — | — |
| Stick | 2 | 1 | unseen 1 | unseen 1 |
| Dagger | 0 | 0 | — | — |
| Flood | 22 | 0 | long 12, pressure 8, unseen 2 | long 19, pressure 8, unseen 3 |
| Return | 1 | 0 | long 1 | long 1 |
| Switch | 4 | 2 | other 2 | — |
| Leak | 6 | 1 | other 1, pressure 1, unseen 3 | pressure 1, unseen 4 |
| Divide | 0 | 0 | — | — |
| Wheel | 12 | 5 | other 4, pressure 2, unseen 1 | pressure 2, unseen 1 |
| Wedge | 0 | 0 | — | — |
| Sweep | 0 | 0 | — | — |
| Seam | 1 | 0 | long 1 | long 1 |
| Mirror | 4 | 3 | other 1 | — |
| Sail | 20 | 2 | long 7, other 2, pressure 3, unseen 6 | long 10, pressure 3, unseen 6 |
| Glance | 25 | 0 | late 18, long 7 | late 18, long 24, pressure 10 |
| Scissors | 12 | 4 | long 1, other 1, unseen 6 | long 1, unseen 6 |
| Screen | 4 | 0 | long 2, other 1, unseen 1 | long 2, unseen 1 |
| Power | 0 | 0 | — | — |
| Boot | 4 | 4 | — | — |
| Channel | 0 | 0 | — | — |
| Relay | 2 | 2 | — | — |
| All | 121 | 26 | late 18, long 31, other 12, pressure 14, unseen 20 | late 18, long 58, pressure 24, unseen 22 |

### Times in seconds, finite P10 · P50 · P90

| Card | TTC | Release | Pressured | Late | Channel margin | Path minimum per defender |
|---|---|---|---|---|---|---|
| Mesh | 1.00 / 4.36 / 9.44 | 0.25 / 0.25 / 0.25 | 0 | 1 | — | — |
| Orbit | 0.08 / 3.12 / 10.05 | 0.23 / 0.25 / 0.25 | 4 | 0 | — | — |
| Stick | 2.88 / 8.12 / 14.20 | 0.23 / 0.24 / 0.26 | 0 | 0 | — | — |
| Dagger | 1.24 / 10.15 / 16.24 | 0.23 / 0.24 / 0.25 | 0 | 0 | — | — |
| Flood | 0.00 / 1.07 / 4.64 | 0.23 / 0.24 / 0.24 | 8 | 0 | — | — |
| Return | 0.22 / 3.05 / 10.18 | 0.25 / 0.25 / 0.26 | 4 | 0 | — | — |
| Switch | 0.62 / 4.04 / 13.10 | 0.23 / 0.24 / 0.25 | 0 | 0 | — | — |
| Leak | 0.00 / 1.42 / 8.33 | 0.21 / 0.25 / 0.26 | 20 | 0 | — | — |
| Divide | 0.00 / 2.31 / 11.16 | 0.23 / 0.24 / 0.26 | 13 | 0 | — | — |
| Wheel | 0.20 / 1.71 / 9.25 | 0.23 / 0.25 / 0.26 | 4 | 0 | — | — |
| Wedge | 0.15 / 1.72 / 14.56 | 0.25 / 0.25 / 0.25 | 3 | 0 | — | — |
| Sweep | 0.48 / 2.28 / 10.22 | 0.21 / 0.24 / 0.26 | 4 | 0 | — | — |
| Seam | 9.06 / 9.92 / 29.01 | 0.23 / 0.24 / 0.26 | 0 | 0 | — | — |
| Mirror | 4.16 / 8.79 / 10.98 | 0.23 / 0.25 / 0.25 | 0 | 0 | — | — |
| Sail | 0.00 / 1.12 / 9.69 | 0.23 / 0.23 / 0.25 | 3 | 0 | — | — |
| Glance | 0.00 / 1.65 / 16.99 | 0.23 / 0.25 / 0.26 | 32 | 84 | — | — |
| Scissors | 3.57 / 8.80 / 13.80 | 0.23 / 0.25 / 0.25 | 0 | 0 | — | — |
| Screen | 0.00 / 0.69 / 9.47 | 0.23 / 0.25 / 0.26 | 21 | 0 | — | — |
| Power | 0.00 / 1.05 / 9.46 | 0.23 / 0.25 / 0.26 | 12 | 0 | — | — |
| Boot | 9.91 / 18.14 / 29.50 | 0.21 / 0.25 / 0.25 | 0 | 0 | — | — |
| Channel | 10.09 / 29.85 / 30.26 | 0.23 / 0.24 / 0.25 | 0 | 0 | — | — |
| Relay | 6.64 / 8.97 / 11.39 | 0.24 / 0.24 / 0.25 | 0 | 0 | — | — |
| All | 0.00 / 2.04 / 11.52 | 0.23 / 0.25 / 0.26 | 128 | 85 | — | — |

### SET strata, including empty cells

| Card | Mirror | SET | Start | Requests | Executed | Decisions | Observed | True | Feasible | Actions | Scans | Released | Caught |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mesh | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mesh | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mesh | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mesh | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mesh | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mesh | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mesh | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mesh | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Orbit | N | FREE | scrim | 1 | 1 | 2 | — | — | — | 2 | 0 | 1 | 0 |
| Orbit | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Orbit | N | MAN | scrim | 1 | 1 | 2 | — | — | — | 2 | 0 | 1 | 0 |
| Orbit | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Orbit | M | FREE | scrim | 1 | 1 | 2 | — | — | — | 2 | 0 | 1 | 0 |
| Orbit | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Orbit | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Orbit | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Stick | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Stick | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Stick | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Stick | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Stick | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Stick | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Stick | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Stick | M | MAN | snap40 | 1 | 1 | 2 | — | — | — | 2 | 0 | 1 | 1 |
| Dagger | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Dagger | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Dagger | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Dagger | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Dagger | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Dagger | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Dagger | M | MAN | scrim | 1 | 1 | 4 | — | — | — | 1 | 3 | 0 | 0 |
| Dagger | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Flood | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Flood | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Flood | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Flood | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Flood | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Flood | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Flood | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Flood | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Return | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Return | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Return | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Return | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Return | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Return | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Return | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Return | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Switch | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Switch | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Switch | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Switch | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Switch | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Switch | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Switch | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Switch | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Leak | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Leak | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Leak | N | MAN | scrim | 1 | 1 | 12 | — | — | — | 12 | 0 | 0 | 0 |
| Leak | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Leak | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Leak | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Leak | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Leak | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Divide | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Divide | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Divide | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Divide | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Divide | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Divide | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Divide | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Divide | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wheel | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wheel | N | FREE | snap40 | 1 | 1 | 2 | — | — | — | 2 | 0 | 2 | 2 |
| Wheel | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wheel | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wheel | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wheel | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wheel | M | MAN | scrim | 1 | 1 | 12 | — | — | — | 12 | 0 | 1 | 1 |
| Wheel | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wedge | N | FREE | scrim | 1 | 1 | 5 | — | — | — | 1 | 4 | 1 | 0 |
| Wedge | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wedge | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wedge | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wedge | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wedge | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wedge | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wedge | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sweep | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sweep | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sweep | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sweep | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sweep | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sweep | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sweep | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sweep | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Seam | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Seam | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Seam | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Seam | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Seam | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Seam | M | FREE | snap40 | 1 | 1 | 2 | — | — | — | 2 | 0 | 1 | 1 |
| Seam | M | MAN | scrim | 1 | 1 | 2 | — | — | — | 2 | 0 | 2 | 1 |
| Seam | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mirror | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mirror | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mirror | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mirror | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mirror | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mirror | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mirror | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mirror | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sail | N | FREE | scrim | 1 | 1 | 1 | — | — | — | 1 | 0 | 1 | 1 |
| Sail | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sail | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sail | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sail | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sail | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sail | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sail | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Glance | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Glance | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Glance | N | MAN | scrim | 2 | 2 | 21 | — | — | — | 21 | 0 | 0 | 0 |
| Glance | N | MAN | snap40 | 1 | 1 | 12 | — | — | — | 12 | 0 | 0 | 0 |
| Glance | M | FREE | scrim | 1 | 1 | 12 | — | — | — | 12 | 0 | 0 | 0 |
| Glance | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Glance | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Glance | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Scissors | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Scissors | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Scissors | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Scissors | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Scissors | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Scissors | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Scissors | M | MAN | scrim | 1 | 1 | 1 | — | — | — | 1 | 0 | 1 | 0 |
| Scissors | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Screen | N | FREE | scrim | 2 | 2 | 23 | — | — | — | 19 | 4 | 0 | 0 |
| Screen | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Screen | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Screen | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Screen | M | FREE | scrim | 1 | 1 | 13 | — | — | — | 11 | 2 | 0 | 0 |
| Screen | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Screen | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Screen | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Power | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Power | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Power | N | MAN | scrim | 1 | 1 | 12 | — | — | — | 10 | 2 | 0 | 0 |
| Power | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Power | M | FREE | scrim | 1 | 1 | 1 | — | — | — | 1 | 0 | 0 | 0 |
| Power | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Power | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Power | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Boot | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Boot | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Boot | N | MAN | scrim | 1 | 1 | 2 | — | — | — | 2 | 0 | 1 | 1 |
| Boot | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Boot | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Boot | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Boot | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Boot | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Channel | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Channel | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Channel | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Channel | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Channel | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Channel | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Channel | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Channel | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Relay | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Relay | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Relay | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Relay | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Relay | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Relay | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Relay | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Relay | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| All | N | FREE | scrim | 5 | 5 | 31 | — | — | — | 23 | 8 | 3 | 1 |
| All | N | FREE | snap40 | 1 | 1 | 2 | — | — | — | 2 | 0 | 2 | 2 |
| All | N | MAN | scrim | 6 | 6 | 49 | — | — | — | 47 | 2 | 2 | 1 |
| All | N | MAN | snap40 | 1 | 1 | 12 | — | — | — | 12 | 0 | 0 | 0 |
| All | M | FREE | scrim | 4 | 4 | 28 | — | — | — | 26 | 2 | 1 | 0 |
| All | M | FREE | snap40 | 1 | 1 | 2 | — | — | — | 2 | 0 | 1 | 1 |
| All | M | MAN | scrim | 4 | 4 | 19 | — | — | — | 16 | 3 | 4 | 2 |
| All | M | MAN | snap40 | 1 | 1 | 2 | — | — | — | 2 | 0 | 1 | 1 |

### Dagger and Seam paths

Time from snap until D first crosses +11 m and cuts inward for Dagger, or crosses midfield for Seam. Blocks count engagements involving D. Seen samples use handler belief. Depth in metres. Dash means unavailable or not reached before termination.

| Seed | Restart | Card | Break ms | Maximum depth | Blocks | D seen | Seen depth | Last sample ms | End |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1/39 | Seam | — | -1.0 | 0 | 2/2 (100.0%) | -1.71 / -1.71 / -0.94 | 947 | release |
| 1 | 1/61 | Dagger | — | 2.58 | 0 | 4/4 (100.0%) | -1.29 / -1.12 / 2.28 | 1309 | dead_ball |
| 1 | 2/113 | Seam | — | -0.79 | 0 | 2/2 (100.0%) | -1.08 / -1.08 / -0.78 | 937 | release |
| 1 | 4/212 | Seam | — | -0.8 | 0 | 2/2 (100.0%) | -1.18 / -1.18 / -1.13 | 1069 | release |
| 1 | 4/248 | Dagger | — | 1.81 | 0 | 3/3 (100.0%) | -0.92 / -0.77 / 0.14 | 1205 | dead_ball |
| 2 | 2/122 | Seam | — | -0.88 | 0 | 2/2 (100.0%) | -1.19 / -1.19 / -1.00 | 940 | release |
| 2 | 3/171 | Dagger | — | 0.5 | 0 | 2/2 (100.0%) | -0.85 / -0.85 / -0.72 | 933 | release |
| 2 | 4/224 | Dagger | — | 0.27 | 0 | 2/2 (100.0%) | -2.93 / -2.93 / 6.01 | 957 | release |
| 4 | 1/6 | Dagger | — | 0.4 | 0 | 2/2 (100.0%) | -1.26 / -1.26 / 3.00 | 938 | release |
| 4 | 2/71 | Seam | — | -0.64 | 0 | 2/2 (100.0%) | -0.93 / -0.93 / -0.86 | 955 | release |
| 4 | 2/88 | Dagger | — | -0.28 | 0 | 2/2 (100.0%) | -1.02 / -1.02 / -0.97 | 943 | release |

## PC8 card calls and handler decisions

Calls group by request. Actions exclude scans. Release and catch columns count offensive open-play passes through the next restart, including subsequent live play. Feasible counts include exits, before menu competition. PC7 lacks negatives and full clearance logs.

| Card | Requests | Executed | Decisions | Observed | True | Feasible | Actions | Scans | Released | Caught | First | Counter | Exit | No branch |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mesh | 2 | 2 | 2 | 8 | 2 | 4 | 2 | 0 | 2 | 1 | 2/2 (100.0%) | 0/2 (0.0%) | 0/2 (0.0%) | 0 |
| Orbit | 7 | 7 | 60 | 173 | 69 | 89 | 60 | 0 | 3 | 2 | 1/7 (14.3%) | 2/7 (28.6%) | 4/7 (57.1%) | 0 |
| Stick | 5 | 5 | 5 | 10 | 6 | 5 | 5 | 0 | 7 | 6 | 0/5 (0.0%) | 0/5 (0.0%) | 5/5 (100.0%) | 0 |
| Dagger | 5 | 5 | 10 | 18 | 0 | 10 | 5 | 5 | 7 | 4 | 0/5 (0.0%) | 0/5 (0.0%) | 5/5 (100.0%) | 0 |
| Flood | 5 | 5 | 10 | 22 | 0 | 9 | 5 | 5 | 5 | 0 | 0/5 (0.0%) | 0/5 (0.0%) | 5/5 (100.0%) | 0 |
| Return | 7 | 6 | 18 | 53 | 6 | 31 | 12 | 6 | 7 | 6 | 0/7 (0.0%) | 0/7 (0.0%) | 6/7 (85.7%) | 1 |
| Switch | 4 | 4 | 8 | 12 | 1 | 9 | 4 | 4 | 4 | 0 | 1/4 (25.0%) | 0/4 (0.0%) | 3/4 (75.0%) | 0 |
| Leak | 7 | 7 | 79 | 81 | 0 | 0 | 72 | 7 | 0 | 0 | 0/7 (0.0%) | 0/7 (0.0%) | 7/7 (100.0%) | 0 |
| Divide | 3 | 3 | 6 | 8 | 0 | 5 | 3 | 3 | 4 | 2 | 0/3 (0.0%) | 0/3 (0.0%) | 3/3 (100.0%) | 0 |
| Wheel | 4 | 4 | 23 | 37 | 4 | 2 | 22 | 1 | 4 | 4 | 2/4 (50.0%) | 0/4 (0.0%) | 2/4 (50.0%) | 0 |
| Wedge | 3 | 2 | 4 | 4 | 0 | 4 | 2 | 2 | 2 | 0 | 0/3 (0.0%) | 0/3 (0.0%) | 2/3 (66.7%) | 1 |
| Sweep | 4 | 3 | 38 | 100 | 48 | 44 | 38 | 0 | 3 | 3 | 1/4 (25.0%) | 0/4 (0.0%) | 2/4 (50.0%) | 1 |
| Seam | 4 | 4 | 15 | 39 | 15 | 7 | 15 | 0 | 5 | 5 | 0/4 (0.0%) | 0/4 (0.0%) | 3/4 (75.0%) | 1 |
| Mirror | 4 | 4 | 38 | 40 | 17 | 4 | 35 | 3 | 1 | 1 | 1/4 (25.0%) | 0/4 (0.0%) | 3/4 (75.0%) | 0 |
| Sail | 7 | 7 | 31 | 42 | 32 | 14 | 31 | 0 | 9 | 7 | 2/7 (28.6%) | 0/7 (0.0%) | 5/7 (71.4%) | 0 |
| Glance | 4 | 4 | 46 | 136 | 4 | 0 | 43 | 3 | 1 | 1 | 0/4 (0.0%) | 0/4 (0.0%) | 4/4 (100.0%) | 0 |
| Scissors | 8 | 8 | 76 | 96 | 3 | 64 | 69 | 7 | 2 | 1 | 1/8 (12.5%) | 0/8 (0.0%) | 6/8 (75.0%) | 1 |
| Screen | 6 | 6 | 69 | 72 | 12 | 1 | 63 | 6 | 6 | 3 | 1/6 (16.7%) | 0/6 (0.0%) | 5/6 (83.3%) | 0 |
| Power | 9 | 9 | 78 | 202 | 24 | 40 | 70 | 8 | 1 | 1 | 0/9 (0.0%) | 1/9 (11.1%) | 7/9 (77.8%) | 1 |
| Boot | 6 | 6 | 23 | 88 | 21 | 27 | 22 | 1 | 5 | 4 | 4/6 (66.7%) | 0/6 (0.0%) | 2/6 (33.3%) | 0 |
| Channel | 6 | 6 | 9 | 10 | 0 | 7 | 9 | 0 | 8 | 6 | 0/6 (0.0%) | 0/6 (0.0%) | 6/6 (100.0%) | 0 |
| Relay | 3 | 3 | 3 | 5 | 3 | 6 | 3 | 0 | 5 | 3 | 0/3 (0.0%) | 3/3 (100.0%) | 0/3 (0.0%) | 0 |
| All | 113 | 110 | 651 | 1256 | 267 | 382 | 590 | 61 | 91 | 60 | 16/113 (14.2%) | 6/113 (5.3%) | 85/113 (75.2%) | 6 |

### First pass predicates

One count per true predicate. A target label can also be an exit. First failure follows the recorded gate order. Other includes earlier choices, contact, scoring and unlogged PC7 safety gates. Co-failures overlap.

| Card | True | Selected | First failure | All observed failures |
|---|---|---|---|---|
| Mesh | 2 | 2 | — | — |
| Orbit | 0 | 0 | — | — |
| Stick | 1 | 0 | clearance 1 | clearance 1 |
| Dagger | 0 | 0 | — | — |
| Flood | 0 | 0 | — | — |
| Return | 0 | 0 | — | — |
| Switch | 1 | 1 | — | — |
| Leak | 0 | 0 | — | — |
| Divide | 0 | 0 | — | — |
| Wheel | 4 | 2 | unseen 2 | unseen 2 |
| Wedge | 0 | 0 | — | — |
| Sweep | 0 | 0 | — | — |
| Seam | 0 | 0 | — | — |
| Mirror | 17 | 1 | clearance 1, late 12, other 3 | clearance 13, late 12, pressure 7 |
| Sail | 32 | 2 | clearance 14, pressure 8, unseen 8 | clearance 19, pressure 8, unseen 11 |
| Glance | 0 | 0 | — | — |
| Scissors | 3 | 1 | clearance 2 | clearance 2 |
| Screen | 1 | 1 | — | — |
| Power | 0 | 0 | — | — |
| Boot | 12 | 4 | clearance 6, other 2 | clearance 6 |
| Channel | 0 | 0 | — | — |
| Relay | 0 | 0 | — | — |
| All | 73 | 14 | clearance 24, late 12, other 5, pressure 8, unseen 10 | clearance 41, late 12, pressure 15, unseen 13 |

### Times in seconds, finite P10 · P50 · P90

| Card | TTC | Release | Pressured | Late | Channel margin | Path minimum per defender |
|---|---|---|---|---|---|---|
| Mesh | 2.20 / 2.20 / 10.34 | 0.25 / 0.25 / 0.26 | 0 | 0 | — | — |
| Orbit | 0.00 / 3.40 / 10.24 | 0.23 / 0.24 / 0.25 | 12 | 0 | — | 1.34 / 1.55 / 2.57 |
| Stick | 6.48 / 8.89 / 29.52 | 0.23 / 0.24 / 0.25 | 0 | 0 | — | — |
| Dagger | 4.81 / 7.67 / 10.59 | 0.23 / 0.24 / 0.26 | 0 | 0 | — | — |
| Flood | 1.80 / 4.13 / 10.05 | 0.23 / 0.24 / 0.25 | 0 | 0 | — | — |
| Return | 2.96 / 7.41 / 41.79 | 0.23 / 0.25 / 0.26 | 0 | 0 | — | 1.36 / 2.44 / 3.27 |
| Switch | 5.14 / 9.06 / 15.89 | 0.23 / 0.25 / 0.26 | 0 | 0 | — | — |
| Leak | 0.00 / 0.73 / 8.83 | 0.23 / 0.25 / 0.25 | 28 | 0 | — | — |
| Divide | 2.39 / 10.84 / 13.84 | 0.24 / 0.24 / 0.25 | 0 | 0 | — | — |
| Wheel | 0.00 / 1.38 / 8.83 | 0.21 / 0.21 / 0.23 | 8 | 0 | — | — |
| Wedge | 6.00 / 8.89 / 10.77 | 0.21 / 0.26 / 0.26 | 0 | 0 | — | — |
| Sweep | 0.00 / 1.69 / 8.69 | 0.25 / 0.25 / 0.25 | 14 | 0 | — | 1.56 / 1.82 / 2.28 |
| Seam | 0.00 / 0.62 / 8.79 | 0.23 / 0.23 / 0.23 | 4 | 0 | — | — |
| Mirror | 0.00 / 1.32 / 13.18 | 0.23 / 0.23 / 0.25 | 10 | 24 | — | — |
| Sail | 0.00 / 0.96 / 9.78 | 0.21 / 0.24 / 0.25 | 8 | 0 | — | — |
| Glance | 0.01 / 2.85 / 15.67 | 0.23 / 0.24 / 0.25 | 7 | 30 | — | 1.21 / 1.39 / 2.43 |
| Scissors | 0.00 / 2.00 / 10.34 | 0.24 / 0.25 / 0.26 | 11 | 0 | — | — |
| Screen | 0.00 / 2.60 / 7.34 | 0.23 / 0.24 / 0.26 | 13 | 0 | — | — |
| Power | 0.00 / 0.83 / 10.11 | 0.24 / 0.25 / 0.26 | 22 | 0 | — | — |
| Boot | 0.50 / 6.46 / 25.54 | 0.23 / 0.24 / 0.25 | 2 | 0 | — | 1.56 / 2.53 / 3.20 |
| Channel | 6.98 / 7.71 / 10.38 | 0.23 / 0.24 / 0.24 | 0 | 0 | -2.15 / -0.98 / 0.22 | — |
| Relay | 2.33 / 9.90 / 10.56 | 0.24 / 0.24 / 0.24 | 0 | 0 | — | — |
| All | 0.00 / 2.22 / 10.76 | 0.23 / 0.25 / 0.26 | 139 | 54 | -2.15 / -0.98 / 0.22 | 1.35 / 1.92 / 2.98 |

### SET strata, including empty cells

| Card | Mirror | SET | Start | Requests | Executed | Decisions | Observed | True | Feasible | Actions | Scans | Released | Caught |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mesh | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mesh | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mesh | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mesh | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mesh | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mesh | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mesh | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mesh | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Orbit | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Orbit | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Orbit | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Orbit | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Orbit | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Orbit | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Orbit | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Orbit | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Stick | N | FREE | scrim | 1 | 1 | 1 | 2 | 1 | 1 | 1 | 0 | 1 | 1 |
| Stick | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Stick | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Stick | N | MAN | snap40 | 2 | 2 | 2 | 4 | 2 | 2 | 2 | 0 | 4 | 3 |
| Stick | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Stick | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Stick | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Stick | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Dagger | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Dagger | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Dagger | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Dagger | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Dagger | M | FREE | scrim | 1 | 1 | 2 | 6 | 0 | 2 | 1 | 1 | 1 | 0 |
| Dagger | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Dagger | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Dagger | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Flood | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Flood | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Flood | N | MAN | scrim | 2 | 2 | 4 | 9 | 0 | 4 | 2 | 2 | 2 | 0 |
| Flood | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Flood | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Flood | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Flood | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Flood | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Return | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Return | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Return | N | MAN | scrim | 1 | 1 | 3 | 8 | 1 | 4 | 2 | 1 | 1 | 1 |
| Return | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Return | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Return | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Return | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Return | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Switch | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Switch | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Switch | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Switch | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Switch | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Switch | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Switch | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Switch | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Leak | N | FREE | scrim | 1 | 1 | 6 | 0 | 0 | 0 | 5 | 1 | 0 | 0 |
| Leak | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Leak | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Leak | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Leak | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Leak | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Leak | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Leak | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Divide | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Divide | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Divide | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Divide | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Divide | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Divide | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Divide | M | MAN | scrim | 1 | 1 | 2 | 4 | 0 | 2 | 1 | 1 | 2 | 1 |
| Divide | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wheel | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wheel | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wheel | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wheel | N | MAN | snap40 | 1 | 1 | 1 | 2 | 1 | 1 | 1 | 0 | 2 | 2 |
| Wheel | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wheel | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wheel | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wheel | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wedge | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wedge | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wedge | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wedge | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wedge | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wedge | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wedge | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Wedge | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sweep | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sweep | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sweep | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sweep | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sweep | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sweep | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sweep | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sweep | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Seam | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Seam | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Seam | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Seam | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Seam | M | FREE | scrim | 1 | 1 | 11 | 33 | 11 | 5 | 11 | 0 | 0 | 0 |
| Seam | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Seam | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Seam | M | MAN | snap40 | 1 | 1 | 3 | 5 | 3 | 1 | 3 | 0 | 1 | 1 |
| Mirror | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mirror | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mirror | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mirror | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mirror | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mirror | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mirror | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Mirror | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sail | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sail | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sail | N | MAN | scrim | 2 | 2 | 13 | 16 | 13 | 5 | 13 | 0 | 1 | 1 |
| Sail | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sail | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sail | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Sail | M | MAN | scrim | 1 | 1 | 2 | 2 | 2 | 2 | 2 | 0 | 2 | 2 |
| Sail | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Glance | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Glance | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Glance | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Glance | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Glance | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Glance | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Glance | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Glance | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Scissors | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Scissors | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Scissors | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Scissors | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Scissors | M | FREE | scrim | 1 | 1 | 12 | 9 | 0 | 4 | 11 | 1 | 0 | 0 |
| Scissors | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Scissors | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Scissors | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Screen | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Screen | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Screen | N | MAN | scrim | 1 | 1 | 12 | 5 | 0 | 0 | 11 | 1 | 1 | 0 |
| Screen | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Screen | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Screen | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Screen | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Screen | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Power | N | FREE | scrim | 1 | 1 | 7 | 11 | 3 | 3 | 6 | 1 | 0 | 0 |
| Power | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Power | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Power | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Power | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Power | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Power | M | MAN | scrim | 2 | 2 | 24 | 66 | 11 | 11 | 22 | 2 | 0 | 0 |
| Power | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Boot | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Boot | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Boot | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Boot | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Boot | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Boot | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Boot | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Boot | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Channel | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Channel | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Channel | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Channel | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Channel | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Channel | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Channel | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Channel | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Relay | N | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Relay | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Relay | N | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Relay | N | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Relay | M | FREE | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Relay | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Relay | M | MAN | scrim | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| Relay | M | MAN | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| All | N | FREE | scrim | 3 | 3 | 14 | 13 | 4 | 4 | 12 | 2 | 1 | 1 |
| All | N | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| All | N | MAN | scrim | 6 | 6 | 32 | 38 | 14 | 13 | 28 | 4 | 5 | 2 |
| All | N | MAN | snap40 | 3 | 3 | 3 | 6 | 3 | 3 | 3 | 0 | 6 | 5 |
| All | M | FREE | scrim | 3 | 3 | 25 | 48 | 11 | 11 | 23 | 2 | 1 | 0 |
| All | M | FREE | snap40 | 0 | 0 | 0 | — | — | — | 0 | 0 | 0 | 0 |
| All | M | MAN | scrim | 4 | 4 | 28 | 72 | 13 | 15 | 25 | 3 | 4 | 3 |
| All | M | MAN | snap40 | 1 | 1 | 3 | 5 | 3 | 1 | 3 | 0 | 1 | 1 |

### Dagger and Seam paths

Time from snap until D first crosses +11 m and cuts inward for Dagger, or crosses midfield for Seam. Blocks count engagements involving D. Seen samples use handler belief. Depth in metres. Dash means unavailable or not reached before termination.

| Seed | Restart | Card | Break ms | Maximum depth | Blocks | D seen | Seen depth | Last sample ms | End |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1/26 | Dagger | — | 0.95 | 0 | 2/2 (100.0%) | -0.82 / -0.82 / -0.13 | 938 | release |
| 1 | 1/64 | Dagger | — | -0.09 | 0 | 2/2 (100.0%) | -0.78 / -0.78 / -0.59 | 947 | release |
| 1 | 3/130 | Seam | — | -0.31 | 0 | 3/3 (100.0%) | -1.21 / -1.12 / -0.96 | 1234 | release |
| 2 | 2/104 | Seam | — | -0.89 | 0 | 1/1 (100.0%) | -0.94 / -0.94 / -0.94 | 660 | release |
| 2 | 4/240 | Dagger | — | -0.05 | 0 | 2/2 (100.0%) | -1.21 / -1.21 / -1.08 | 943 | release |
| 4 | 1/8 | Dagger | — | 0.68 | 0 | 2/2 (100.0%) | -0.99 / -0.99 / -0.73 | 934 | release |
| 4 | 1/55 | Seam | 3302 | -1.0 | 0 | 11/11 (100.0%) | -16.80 / -5.72 / -1.21 | 3602 | dead_ball |
| 4 | 2/69 | Seam | — | — | — | — | — | — | foul/offside |
| 4 | 2/90 | Dagger | — | 0.57 | 0 | 2/2 (100.0%) | -1.33 / -1.33 / -0.57 | 963 | release |

## Paired sample

Pairs are seeds. SE is the sample SD of game deltas divided by two. Rates are in percent, differences in percentage points. Different policies need not call the same cards.

| Measure | PC7 | PC8 | PC8 − PC7 |
|---|---|---|---|
| Total points per possession | 0.908 ± 0.023 | 0.878 ± 0.063 | -0.031 ± 0.079 |
| Pass length, m | 12.742 ± 0.210 | 12.570 ± 0.072 | -0.172 ± 0.254 |
| Last recorded branch first, % of executions | 24.523 ± 2.484 | 14.273 ± 2.730 | -10.250 ± 4.090 |
| Last recorded branch counter, % of executions | 15.322 ± 3.464 | 5.670 ± 1.302 | -9.651 ± 3.483 |
| Last recorded branch exit, % of executions | 58.488 ± 1.854 | 77.660 ± 2.082 | 19.172 ± 2.906 |

### Script choices, by card

Last branch per executed play. Scans separate. A card can finish with no branch. Per-call points use the snapping team’s play points through the next restart.

| Arm | Card | Executed | First | Counter | Exit | Scan | None | Points | Handler selections |
|---|---|---|---|---|---|---|---|---|---|
| PC7 | Mesh | 3 | 2 | 0 | 1 | 0 | 0 | 0 | play:CARD:A 1, play:CARD:F 1, play:CARD:S 1, play:CARD:scan 4 |
| PC7 | Orbit | 6 | 0 | 5 | 1 | 0 | 0 | 3 | carry_mouth 1, play:CARD:5 17, play:CARD:A 5, play:CARD:protect 4 |
| PC7 | Stick | 5 | 1 | 0 | 4 | 0 | 0 | 0 | play:CARD:5 4, play:CARD:B 1, play:CARD:S 4 |
| PC7 | Dagger | 6 | 0 | 4 | 1 | 1 | 0 | 7 | play:CARD:21 2, play:CARD:B 4, play:CARD:scan 9 |
| PC7 | Flood | 3 | 0 | 0 | 3 | 0 | 0 | 0 | play:CARD:0 10, play:CARD:S 3, play:CARD:protect 10, play:CARD:scan 4 |
| PC7 | Return | 4 | 0 | 1 | 3 | 0 | 0 | 8 | carry_mouth 6, play:CARD:5 3, play:CARD:H 2, play:CARD:protect 2, play:CARD:scan 3, shoot: 1 |
| PC7 | Switch | 3 | 2 | 0 | 1 | 0 | 0 | 0 | evade 1, play:CARD:D 2, play:CARD:S 1, play:CARD:protect 1, play:CARD:scan 7 |
| PC7 | Leak | 8 | 1 | 0 | 7 | 0 | 0 | 0 | evade 1, play:CARD:15 50, play:CARD:H 1, play:CARD:protect 26, shoot: 1 |
| PC7 | Divide | 7 | 0 | 0 | 7 | 0 | 0 | 0 | contact:run_through 1, evade 1, play:CARD:12 8, play:CARD:8 40, play:CARD:G 1, play:CARD:protect 18, play:CARD:scan 10 |
| PC7 | Wheel | 7 | 5 | 1 | 1 | 0 | 0 | 6 | evade 2, play:CARD:5 14, play:CARD:F 5, play:CARD:protect 8 |
| PC7 | Wedge | 2 | 0 | 0 | 2 | 0 | 0 | 0 | evade 1, play:CARD:5 2, play:CARD:7 1, play:CARD:S 1, play:CARD:protect 5, play:CARD:scan 7 |
| PC7 | Sweep | 5 | 1 | 1 | 3 | 0 | 0 | 0 | evade 1, play:CARD:5 49, play:CARD:E 1, play:CARD:protect 10 |
| PC7 | Seam | 5 | 0 | 0 | 5 | 0 | 0 | 0 | play:CARD:5 5, play:CARD:G 5 |
| PC7 | Mirror | 3 | 3 | 0 | 0 | 0 | 0 | 4 | play:CARD:5 1, play:CARD:B 1, play:CARD:H 2, play:CARD:scan 1 |
| PC7 | Sail | 4 | 2 | 0 | 2 | 0 | 0 | 0 | play:CARD:0 5, play:CARD:C 1, play:CARD:D 1, play:CARD:S 2, play:CARD:protect 7 |
| PC7 | Glance | 11 | 0 | 0 | 11 | 0 | 0 | 0 | evade 1, play:CARD:5 84, play:CARD:protect 43 |
| PC7 | Scissors | 5 | 4 | 0 | 1 | 0 | 0 | 0 | play:CARD:20 16, play:CARD:D 3, play:CARD:F 1 |
| PC7 | Screen | 4 | 0 | 0 | 4 | 0 | 0 | 0 | carry_mouth 11, play:CARD:14 11, play:CARD:protect 17, play:CARD:scan 10 |
| PC7 | Power | 6 | 1 | 0 | 5 | 0 | 0 | 4 | evade 2, play:CARD:0 2, play:CARD:18 23, play:CARD:20 1, play:CARD:protect 21, play:CARD:scan 5, shoot: 1 |
| PC7 | Boot | 6 | 4 | 2 | 0 | 0 | 0 | 0 | play:CARD:14 6, play:CARD:B 4, play:CARD:C 2 |
| PC7 | Channel | 4 | 0 | 0 | 3 | 0 | 1 | 0 | play:CARD:B 3, play:CARD:scan 1 |
| PC7 | Relay | 4 | 1 | 3 | 0 | 0 | 0 | 2 | play:CARD:A 3, play:CARD:B 1, play:CARD:E 1 |
| PC8 | Mesh | 2 | 2 | 0 | 0 | 0 | 0 | 0 | play:CARD:A 2 |
| PC8 | Orbit | 7 | 1 | 2 | 4 | 0 | 0 | 0 | play:CARD:5 44, play:CARD:A 2, play:CARD:S 1, play:CARD:protect 12, shoot: 1 |
| PC8 | Stick | 5 | 0 | 0 | 5 | 0 | 0 | 3 | play:CARD:S 5 |
| PC8 | Dagger | 5 | 0 | 0 | 5 | 0 | 0 | 0 | play:CARD:B 5, play:CARD:scan 5 |
| PC8 | Flood | 5 | 0 | 0 | 5 | 0 | 0 | 4 | play:CARD:S 5, play:CARD:scan 5 |
| PC8 | Return | 6 | 0 | 0 | 6 | 0 | 0 | 0 | play:CARD:5 6, play:CARD:H 6, play:CARD:scan 6 |
| PC8 | Switch | 4 | 1 | 0 | 3 | 0 | 0 | 3 | play:CARD:D 1, play:CARD:S 3, play:CARD:scan 4 |
| PC8 | Leak | 7 | 0 | 0 | 7 | 0 | 0 | 0 | evade 1, play:CARD:protect 71, play:CARD:scan 7 |
| PC8 | Divide | 3 | 0 | 0 | 3 | 0 | 0 | 0 | play:CARD:G 3, play:CARD:scan 3 |
| PC8 | Wheel | 4 | 2 | 0 | 2 | 0 | 0 | 7 | carry_mouth 14, play:CARD:G 2, play:CARD:protect 6, play:CARD:scan 1 |
| PC8 | Wedge | 2 | 0 | 0 | 2 | 0 | 0 | 3 | play:CARD:S 2, play:CARD:scan 2 |
| PC8 | Sweep | 3 | 1 | 0 | 2 | 0 | 0 | 0 | play:CARD:5 22, play:CARD:protect 16 |
| PC8 | Seam | 4 | 0 | 0 | 3 | 0 | 1 | 7 | carry_mouth 11, play:CARD:G 2, play:CARD:protect 2 |
| PC8 | Mirror | 4 | 1 | 0 | 3 | 0 | 0 | 10 | carry_mouth 13, play:CARD:B 1, play:CARD:protect 21, play:CARD:scan 3 |
| PC8 | Sail | 7 | 2 | 0 | 5 | 0 | 0 | 4 | play:CARD:0 5, play:CARD:E 1, play:CARD:J 1, play:CARD:S 5, play:CARD:protect 18, shoot: 1 |
| PC8 | Glance | 4 | 0 | 0 | 4 | 0 | 0 | 0 | evade 2, play:CARD:protect 41, play:CARD:scan 3 |
| PC8 | Scissors | 8 | 1 | 0 | 6 | 0 | 1 | 0 | play:CARD:20 55, play:CARD:D 1, play:CARD:protect 12, play:CARD:scan 7, shoot: 1 |
| PC8 | Screen | 6 | 1 | 0 | 5 | 0 | 0 | 0 | evade 1, play:CARD:F 1, play:CARD:protect 61, play:CARD:scan 6 |
| PC8 | Power | 9 | 0 | 1 | 7 | 0 | 1 | 6 | evade 4, play:CARD:0 27, play:CARD:G 1, play:CARD:protect 37, play:CARD:scan 8, shoot: 1 |
| PC8 | Boot | 6 | 4 | 0 | 2 | 0 | 0 | 7 | carry_mouth 11, play:CARD:14 6, play:CARD:B 4, play:CARD:S 1, play:CARD:scan 1 |
| PC8 | Channel | 6 | 0 | 0 | 6 | 0 | 0 | 4 | carry_mouth 1, play:CARD:B 6, play:CARD:protect 2 |
| PC8 | Relay | 3 | 0 | 3 | 0 | 0 | 0 | 4 | play:CARD:A 3 |

### Designer recognition in PC8

Repeated labels have distinct cue indices in evaluation order. Recognized cues can subsequently fail execution gates. The first missing input is listed.

| Card | Handler | Index | Branch | Action | True | False | Unknown | Inputs |
|---|---|---|---|---|---|---|---|---|
| Boot | R | 1 | first | give | 0 | 23 | 0 | — |
| Boot | R | 2 | first | 14 | 6 | 17 | 0 | — |
| Boot | R | 3 | counter | C | 3 | 18 | 2 | 4 2 |
| Boot | R | 4 | first | B | 12 | 9 | 2 | 4 2 |
| Channel | R | 1 | first | E | 0 | 3 | 6 | 6 6 |
| Channel | R | 2 | first | 19 | 0 | 7 | 2 | 5 1, C 1 |
| Dagger | R | 1 | first | D | 0 | 6 | 4 | 5 4 |
| Dagger | R | 2 | counter | B | 0 | 6 | 4 | 6 4 |
| Dagger | R | 3 | counter | 21 | 0 | 6 | 4 | 6 4 |
| Divide | R | 1 | first | 8 | 0 | 4 | 2 | 3 2 |
| Divide | R | 2 | first | 12 | 0 | 4 | 2 | 4 2 |
| Flood | R | 1 | first | D | 0 | 6 | 4 | 6 3, E 1 |
| Flood | R | 2 | first | E | 0 | 7 | 3 | 6 3 |
| Flood | R | 3 | first | C | 0 | 9 | 1 | C 1 |
| Glance | R | 1 | first | give | 0 | 46 | 0 | — |
| Glance | R | 2 | first | 5 | 4 | 42 | 0 | — |
| Glance | R | 3 | first | J | 0 | 44 | 2 | J 2 |
| Leak | R | 1 | first | H | 0 | 39 | 40 | 11 37, J 3 |
| Leak | R | 2 | first | J | 0 | 42 | 37 | 10 10, H 7, released_J 20 |
| Mesh | R | 1 | counter | 0 | 0 | 2 | 0 | — |
| Mesh | R | 2 | first | A | 1 | 1 | 0 | — |
| Mesh | R | 3 | first | F | 0 | 2 | 0 | — |
| Mesh | R | 4 | first | A | 1 | 1 | 0 | — |
| Mirror | R | 1 | first | H | 16 | 4 | 18 | 10 10, H 8 |
| Mirror | R | 2 | first | B | 1 | 19 | 18 | 10 13, H 5 |
| Orbit | R | 1 | first | give | 0 | 57 | 3 | 8 3 |
| Orbit | R | 2 | counter | A | 9 | 47 | 4 | 3 4 |
| Orbit | R | 3 | first | 5 | 60 | 0 | 0 | — |
| Power | R | 1 | first | 18 | 17 | 55 | 6 | 4 6 |
| Power | R | 2 | first | 20 | 0 | 52 | 26 | 6 18, outside_D 8 |
| Power | R | 3 | counter | G | 7 | 71 | 0 | — |
| Relay | R | 1 | first | B | 0 | 2 | 1 | 4 1 |
| Relay | R | 2 | counter | A | 3 | 0 | 0 | — |
| Return | R | 1 | first | give | 0 | 14 | 4 | 4 4 |
| Return | R | 2 | first | 5 | 6 | 12 | 0 | — |
| Return | R | 3 | counter | H | 0 | 9 | 9 | 11 6, J 3 |
| Return | R | 4 | first | J | 0 | 12 | 6 | J 6 |
| Sail | R | 1 | first | C | 1 | 5 | 1 | 6 1 |
| Sail | R | 2 | first | D | 0 | 5 | 2 | 6 1, D 1 |
| Sail | R | 3 | first | E | 7 | 0 | 0 | — |
| Sail | S | 1 | first | J | 24 | 0 | 0 | — |
| Scissors | R | 1 | first | D | 3 | 42 | 31 | 5 16, 6 4, released_D 11 |
| Scissors | R | 2 | first | F | 0 | 51 | 25 | 5 2, 6 3, released_F 20 |
| Screen | R | 1 | first | 14 | 11 | 22 | 36 | 8 30, F 6 |
| Screen | R | 2 | first | F | 1 | 38 | 30 | 8 12, E 18 |
| Seam | R | 1 | first | E | 0 | 13 | 2 | 6 2 |
| Seam | R | 2 | first | D | 0 | 11 | 4 | 6 2, clear marks 2 |
| Seam | R | 3 | counter | 5 | 15 | 0 | 0 | — |
| Stick | R | 1 | first | B | 0 | 2 | 3 | 4 2, 5 1 |
| Stick | R | 2 | first | C | 1 | 2 | 2 | 5 2 |
| Stick | R | 3 | counter | 5 | 5 | 0 | 0 | — |
| Sweep | R | 1 | first | give | 0 | 35 | 3 | 8 2, 9 1 |
| Sweep | R | 2 | first | 5 | 38 | 0 | 0 | — |
| Sweep | R | 3 | counter | E | 10 | 17 | 11 | E 11 |
| Switch | R | 1 | first | D | 1 | 3 | 4 | 5 2, released_D 2 |
| Switch | R | 2 | counter | 5 | 0 | 4 | 4 | 5 2, released_D 2 |
| Switch | R | 3 | first | C | 0 | 4 | 4 | 5 2, released_D 2 |
| Wedge | R | 1 | first | 5 | 0 | 4 | 0 | — |
| Wedge | R | 2 | first | 7 | 0 | 0 | 4 | 1 4 |
| Wheel | R | 1 | first | G | 4 | 18 | 1 | 8 1 |
| Wheel | R | 2 | first | F | 0 | 15 | 8 | 8 1, G 7 |

### Perceived route landmarks

First observed crossing counts once per play. The settle test uses the observed position within one metre of the stated spot. These are perceived cuts and settles, separate from observer distances to actual motor targets. No additional route requirements are imposed.

| Arm | Card | Role | Test | Seen plays | Reached | First seen ms P10 P50 P90 |
|---|---|---|---|---|---|---|
| PC7 | Dagger | D | 11 m depth | 6 | 0 | — |
| PC8 | Dagger | D | 11 m depth | 5 | 0 | — |
| PC7 | Flood | C | 9 m depth | 3 | 1 | 2803.00 / 2803.00 / 2803.00 |
| PC8 | Flood | C | 9 m depth | 5 | 0 | — |
| PC7 | Sail | D | 9 m depth | 3 | 1 | 2700.00 / 2700.00 / 2700.00 |
| PC8 | Sail | D | 9 m depth | 6 | 2 | 3216.00 / 3216.00 / 3814.00 |
| PC7 | Screen | E | 0.5 m advance | 4 | 3 | 1005.00 / 1104.00 / 1310.00 |
| PC8 | Screen | E | 0.5 m advance | 6 | 6 | 409.00 / 1006.00 / 1303.00 |
| PC7 | Stick | B | settled at +5, +13 | 5 | 0 | — |
| PC8 | Stick | B | settled at +5, +13 | 4 | 0 | — |
| PC7 | Seam | D | crossed midfield | 5 | 0 | — |
| PC8 | Seam | D | crossed midfield | 3 | 0 | — |

## Pass lengths

Distance at pass release to the named receiver in metres. Completion is next direct control by a different teammate. Excludes restart deliveries and handoffs.

| Distance | PC7 completed | PC8 completed |
|---|---|---|
| 0–5 | 46/85 (54.1%) | 50/87 (57.5%) |
| 5–10 | 172/247 (69.6%) | 178/243 (73.3%) |
| 10–15 | 172/222 (77.5%) | 115/173 (66.5%) |
| 15–20 | 70/107 (65.4%) | 64/82 (78.0%) |
| 20–25 | 58/85 (68.2%) | 34/42 (81.0%) |
| 25–30 | 35/50 (70.0%) | 22/27 (81.5%) |
| 30–35 | 3/7 (42.9%) | 17/24 (70.8%) |
| 35–40 | 1/2 (50.0%) | 6/9 (66.7%) |
| 40–45 | — | 2/3 (66.7%) |
| 45–50 | — | 1/2 (50.0%) |
| 50–55 | — | 2/2 (100.0%) |

### PC8 observed range by sample rating decile

Players ranked once across both teams, ties ordered by source ID. Maximum believed distance among ordinary non-handoff pass values surviving range, lane and exit checks. This is not the physical ceiling.

| Rating | Decile | Players | Range | Player maxima P10 P50 P90 | Max |
|---|---|---|---|---|---|
| power | 1 | 3 | 0.700–0.720 | 52.75 / 99.31 / 103.55 | 103.55 |
| power | 2 | 4 | 0.730–0.750 | 49.83 / 100.02 / 103.12 | 103.12 |
| power | 3 | 4 | 0.760–0.770 | 91.38 / 103.58 / 104.03 | 104.03 |
| power | 4 | 4 | 0.780–0.810 | 100.84 / 103.62 / 103.98 | 103.98 |
| power | 5 | 4 | 0.820–0.840 | 103.99 / 106.40 / 107.45 | 107.45 |
| power | 6 | 3 | 0.840–0.850 | 97.41 / 103.50 / 105.33 | 105.33 |
| power | 7 | 4 | 0.850–0.870 | 82.73 / 101.00 / 101.84 | 101.84 |
| power | 8 | 4 | 0.870–0.880 | 84.98 / 103.46 / 105.02 | 105.02 |
| power | 9 | 4 | 0.880–0.900 | 82.73 / 99.77 / 100.66 | 100.66 |
| power | 10 | 4 | 0.910–1.000 | 103.76 / 104.32 / 104.68 | 104.68 |
| accuracy | 1 | 3 | 0.610–0.630 | 84.98 / 103.99 / 104.03 | 104.03 |
| accuracy | 2 | 4 | 0.630–0.670 | 101.00 / 103.62 / 106.40 | 106.4 |
| accuracy | 3 | 4 | 0.670–0.710 | 96.35 / 100.84 / 103.98 | 103.98 |
| accuracy | 4 | 4 | 0.710–0.730 | 82.73 / 103.76 / 104.83 | 104.83 |
| accuracy | 5 | 4 | 0.730–0.760 | 49.83 / 100.02 / 103.46 | 103.46 |
| accuracy | 6 | 3 | 0.760–0.770 | 99.31 / 100.66 / 105.33 | 105.33 |
| accuracy | 7 | 4 | 0.770–0.790 | 82.73 / 101.84 / 103.55 | 103.55 |
| accuracy | 8 | 4 | 0.790–0.820 | 52.75 / 103.16 / 103.58 | 103.58 |
| accuracy | 9 | 4 | 0.830–0.860 | 91.38 / 105.02 / 107.45 | 107.45 |
| accuracy | 10 | 4 | 0.890–0.920 | 102.28 / 104.32 / 104.68 | 104.68 |

Quick candidates over 22 m among physically reachable distance checks 984/2532 (38.9%)
