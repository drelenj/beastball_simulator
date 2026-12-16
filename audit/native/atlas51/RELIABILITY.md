# Selected-action reliability, PC9

Predictions come from the chosen menu option before motor admission. Match throws by command resolution, millisecond, player and family. Match exchanges by command ID. Do not score cancelled throws as misses. Resolve pass flights at the first control or stoppage. Target touches without control count as drops first, then opponent control as interception, boundary as out and residual outcomes including other teammates as loose. A catch includes an immediate tackle. Opponent Keeper control is a secured save, including same-tick control preceding the contact log. Post-menu position overrides are excluded. Other Keeper contacts without a goal count as rebounds. Use the handler’s reaction interval for contact and immediate tackles. A continuing hold or new wrap without grounding is escape. A forced loose release is grouped with strip.

Ten equal-width bins, left closed, last includes 1. Worst absolute error includes singletons. The check flags mean residuals whose two-sided 95% Student interval across four game means excludes zero (3 df). This diagnostic is reported separately from pooled means. No owner tolerance was specified. Sparse conditional outcomes with fewer than four games are untested.

All final option values in points P10/P50/P90 -0.94 / 0.43 / 1.53

| Seed | Choices | Pass | Shot | Carry | Hold | Exchange | Selected points P10 P50 P90 |
|---|---|---|---|---|---|---|---|
| 1 | 2931 | 204 | 727 | 692 | 1185 | 65 | 0.43 / 0.81 / 2.11 |
| 2 | 2611 | 198 | 714 | 565 | 1029 | 64 | 0.44 / 0.78 / 2.15 |
| 3 | 2661 | 203 | 694 | 554 | 1093 | 67 | 0.43 / 0.71 / 2.05 |
| 4 | 2676 | 175 | 749 | 566 | 1087 | 51 | 0.43 / 0.74 / 2.05 |

Unscored commands by reason

| Resolution | n |
|---|---|
| handoff interrupted | 1 |
| handoff rejected_ineligible_hands | 1 |
| pass interrupted | 2 |
| pass no motor | 3 |
| pass rejected_geometry | 1 |
| shoot interrupted | 10 |
| shoot no motor | 2 |
| superseded position | 177 |

| Family | n | Believed | Observed | O−B | Brier | Game residual ± SE | Zero in CI | Worst bin | n | O−B |
|---|---|---|---|---|---|---|---|---|---|---|
| carry.clear | 2377 | 0.48676 | 0.54985 | 0.0631 | 0.15915 | 0.064 ± 0.010 | outside | 3 | 1 | 0.66952 |
| carry.contact | 2377 | 0.51324 | 0.45015 | -0.0631 | 0.15915 | -0.064 ± 0.010 | outside | 6 | 1 | -0.66952 |
| carry.escape | 2377 | 0.11429 | 0.41228 | 0.29799 | 0.3189 | 0.297 ± 0.024 | outside | 1 | 98 | 0.37661 |
| carry.escape_given_contact | 1070 | 0.19259 | 0.91589 | 0.7233 | 0.66004 | 0.719 ± 0.032 | outside | 0 | 615 | 0.90068 |
| carry.recovery_given_loose | 20 | 0.55162 | 0.4 | -0.15162 | 0.46784 | -0.162 ± 0.097 | inside | 9 | 8 | -0.74006 |
| carry.strip | 2377 | 0.00555 | 0.00883 | 0.00329 | 0.00876 | 0.003 ± 0.001 | inside | 0 | 2377 | 0.00329 |
| carry.strip_given_contact | 1070 | 0.00974 | 0.01963 | 0.00989 | 0.0194 | 0.010 ± 0.003 | outside | 0 | 1070 | 0.00989 |
| carry.survive_given_clean_contact | 1049 | 0.19686 | 0.93422 | 0.73736 | 0.67009 | 0.733 ± 0.032 | outside | 0 | 601 | 0.92168 |
| carry.tackle | 2377 | 0.3934 | 0.02903 | -0.36437 | 0.30879 | -0.364 ± 0.033 | outside | 9 | 581 | -0.91726 |
| carry.tackle_given_contact | 1070 | 0.70982 | 0.06449 | -0.64533 | 0.57492 | -0.640 ± 0.044 | outside | 9 | 515 | -0.90787 |
| handoff.catch | 247 | 0.99276 | 0.88259 | -0.11017 | 0.11431 | -0.109 ± 0.032 | outside | 6 | 1 | -0.64608 |
| handoff.complete | 247 | 0.60415 | 0.88259 | 0.27844 | 0.3897 | 0.272 ± 0.069 | outside | 0 | 96 | 0.85303 |
| handoff.drop | 247 | 0.0 | 0 | -0.0 | 0.0 | -0.000 ± 0.000 | inside | 0 | 247 | -0.0 |
| handoff.drop_given_reach | 218 | 0.0 | 0 | -0.0 | 0.0 | -0.000 ± 0.000 | inside | 0 | 218 | -0.0 |
| handoff.immediate_tackle | 247 | 0.38861 | 0 | -0.38861 | 0.38407 | -0.381 ± 0.058 | outside | 9 | 92 | -0.99845 |
| handoff.rejected | 247 | 0.00724 | 0.11741 | 0.11017 | 0.11431 | 0.109 ± 0.032 | outside | 3 | 1 | 0.64608 |
| handoff.tackle_given_catch | 218 | 0.37919 | 0 | -0.37919 | 0.37672 | -0.370 ± 0.054 | outside | 9 | 82 | -0.99892 |
| hold.clear | 4394 | 0.95417 | 0.97952 | 0.02535 | 0.03056 | 0.025 ± 0.006 | outside | 1 | 2 | 0.84893 |
| hold.contact | 4394 | 0.04583 | 0.02048 | -0.02535 | 0.03056 | -0.025 ± 0.006 | outside | 8 | 2 | -0.84893 |
| hold.escape | 4394 | 0.01576 | 0.01866 | 0.0029 | 0.01559 | 0.003 ± 0.003 | inside | 5 | 16 | -0.5373 |
| hold.escape_given_contact | 90 | 0.25308 | 0.91111 | 0.65803 | 0.50887 | 0.652 ± 0.019 | outside | 2 | 30 | 0.74527 |
| hold.recovery_given_loose | 1 | 1.0 | 1 | 0.0 | 0.0 | — | untested | 9 | 1 | 0.0 |
| hold.strip | 4394 | 0.00064 | 0.00023 | -0.00041 | 0.00024 | -0.000 ± 0.000 | inside | 0 | 4394 | -0.00041 |
| hold.strip_given_contact | 90 | 0.01292 | 0.01111 | -0.00181 | 0.01101 | -0.005 ± 0.008 | inside | 0 | 90 | -0.00181 |
| hold.survive_given_clean_contact | 89 | 0.25551 | 0.92135 | 0.66583 | 0.50854 | 0.657 ± 0.026 | outside | 2 | 30 | 0.74167 |
| hold.tackle | 4394 | 0.02944 | 0.00159 | -0.02785 | 0.01806 | -0.028 ± 0.004 | outside | 7 | 39 | -0.73874 |
| hold.tackle_given_contact | 90 | 0.65623 | 0.07778 | -0.57845 | 0.41797 | -0.574 ± 0.032 | outside | 7 | 29 | -0.73981 |
| pass.catch | 780 | 0.53232 | 0.28846 | -0.24386 | 0.30303 | -0.244 ± 0.009 | outside | 8 | 98 | -0.51918 |
| pass.coverage_given_clear | 661 | 0.61851 | 0.50983 | -0.10868 | 0.30886 | -0.107 ± 0.016 | outside | 8 | 112 | -0.40557 |
| pass.drop | 780 | 0.07169 | 0.14359 | 0.0719 | 0.12006 | 0.072 ± 0.010 | outside | 9 | 6 | -0.25822 |
| pass.immediate_tackle | 780 | 0.02428 | 0 | -0.02428 | 0.01611 | -0.024 ± 0.005 | outside | 9 | 5 | -0.96569 |
| pass.interception | 780 | 0.0065 | 0.15256 | 0.14606 | 0.15062 | 0.147 ± 0.016 | outside | 1 | 7 | 0.14943 |
| pass.loose | 780 | 0.38455 | 0.22949 | -0.15506 | 0.27274 | -0.155 ± 0.008 | outside | 8 | 13 | -0.67414 |
| pass.out | 780 | 0.00493 | 0.1859 | 0.18096 | 0.182 | 0.180 ± 0.022 | outside | 4 | 1 | 0.56861 |
| pass.out_given_miss | 324 | 0.01931 | 0.44753 | 0.42822 | 0.43282 | 0.424 ± 0.032 | outside | 2 | 1 | 0.7227 |
| pass.recovery_given_loose | 289 | 0.92132 | 0.76125 | -0.16007 | 0.2055 | -0.160 ± 0.010 | outside | 9 | 180 | -0.18642 |
| pass.secure_given_coverage | 337 | 0.84623 | 0.66766 | -0.17858 | 0.24486 | -0.179 ± 0.013 | outside | 3 | 2 | 0.65432 |
| pass.tackle_given_catch | 225 | 0.04589 | 0 | -0.04589 | 0.0427 | -0.044 ± 0.024 | inside | 9 | 9 | -0.99971 |
| pass.target | 780 | 0.50805 | 0.28846 | -0.21958 | 0.30416 | -0.220 ± 0.012 | outside | 8 | 94 | -0.53622 |
| shoot.block | 2884 | 0.26782 | 0.35437 | 0.08655 | 0.30481 | 0.086 ± 0.008 | outside | 8 | 63 | -0.44084 |
| shoot.control | 2884 | 0.01142 | 0.22365 | 0.21223 | 0.21909 | 0.213 ± 0.008 | outside | 0 | 2766 | 0.21649 |
| shoot.control_given_save | 925 | 0.2528 | 0.6973 | 0.4445 | 0.65708 | 0.445 ± 0.034 | outside | 7 | 7 | -0.7645 |
| shoot.goal | 2884 | 0.47615 | 0.30964 | -0.16651 | 0.28638 | -0.167 ± 0.014 | outside | 9 | 154 | -0.56952 |
| shoot.miss | 2884 | 0.24407 | 0.01526 | -0.22881 | 0.08686 | -0.229 ± 0.006 | outside | 6 | 41 | -0.5365 |
| shoot.on_given_clear | 1862 | 0.65537 | 0.97637 | 0.321 | 0.149 | 0.321 ± 0.005 | outside | 4 | 245 | 0.54234 |
| shoot.rebound | 2884 | 0.00054 | 0.09709 | 0.09654 | 0.0969 | 0.097 ± 0.007 | outside | 0 | 2884 | 0.09654 |
| shoot.recovery_given_loose | 1298 | 0.48583 | 0.61094 | 0.12511 | 0.27791 | 0.127 ± 0.017 | outside | 0 | 5 | 0.73369 |
| shoot.save | 2884 | 0.01196 | 0.32074 | 0.30878 | 0.31256 | 0.309 ± 0.007 | outside | 0 | 2761 | 0.31239 |
| shoot.save_given_on | 1818 | 0.02769 | 0.5088 | 0.48111 | 0.48716 | 0.482 ± 0.017 | outside | 5 | 1 | -0.50439 |

## Prediction by shot distance

Use the athlete’s position at decision time here. The game tables use the ball at release.

| Metres | n | Believed | Observed | O−B | Brier |
|---|---|---|---|---|---|
| 0–5 | 2 | 0.96411 | 0 | -0.96411 | 0.92975 |
| 5–10 | 17 | 0.85913 | 0.82353 | -0.0356 | 0.10571 |
| 10–15 | 93 | 0.82601 | 0.47312 | -0.35289 | 0.40344 |
| 15–20 | 204 | 0.85429 | 0.31863 | -0.53566 | 0.52859 |
| 20–25 | 111 | 0.74976 | 0.53153 | -0.21823 | 0.30814 |
| 25–30 | 90 | 0.70174 | 0.52222 | -0.17952 | 0.28368 |
| 30–35 | 59 | 0.58254 | 0.44068 | -0.14186 | 0.30437 |
| 35–40 | 51 | 0.48743 | 0.31373 | -0.17371 | 0.28423 |
| 40–45 | 75 | 0.44804 | 0.32 | -0.12804 | 0.24131 |
| 45–50 | 98 | 0.38476 | 0.31633 | -0.06843 | 0.20847 |
| 50–55 | 143 | 0.33609 | 0.30769 | -0.0284 | 0.24967 |
| 55–60 | 257 | 0.31957 | 0.28016 | -0.03941 | 0.24152 |
| 60–65 | 218 | 0.3931 | 0.33028 | -0.06283 | 0.27736 |
| 65–70 | 169 | 0.42277 | 0.27811 | -0.14466 | 0.28799 |
| 70–75 | 906 | 0.4674 | 0.22517 | -0.24223 | 0.27246 |
| 75–80 | 89 | 0.34369 | 0.37079 | 0.0271 | 0.23747 |
| 80–85 | 77 | 0.29459 | 0.37662 | 0.08203 | 0.26905 |
| 85–90 | 50 | 0.33962 | 0.34 | 0.00038 | 0.25524 |
| 90–95 | 80 | 0.27483 | 0.2875 | 0.01267 | 0.20281 |
| 95–100 | 67 | 0.282 | 0.28358 | 0.00158 | 0.22814 |
| 100–105 | 23 | 0.24104 | 0.30435 | 0.0633 | 0.25607 |
| 105–110 | 5 | 0.24068 | 0 | -0.24068 | 0.08788 |

## Reliability bins

| Family | Bin × 0.1 | n | Believed | Observed | O−B | Brier |
|---|---|---|---|---|---|---|
| carry.clear | 0 | 1145 | 0.00017 | 0.20262 | 0.20245 | 0.20237 |
| carry.clear | 1 | 3 | 0.14753 | 0.66667 | 0.51914 | 0.52221 |
| carry.clear | 2 | 2 | 0.25374 | 0.5 | 0.24626 | 0.30818 |
| carry.clear | 3 | 1 | 0.33048 | 1 | 0.66952 | 0.44826 |
| carry.clear | 4 | 2 | 0.43461 | 1 | 0.56539 | 0.31977 |
| carry.clear | 5 | 134 | 0.5 | 0.66418 | 0.16418 | 0.25 |
| carry.clear | 6 | 2 | 0.65438 | 1 | 0.34562 | 0.11961 |
| carry.clear | 7 | 3 | 0.73261 | 0.66667 | -0.06594 | 0.21936 |
| carry.clear | 8 | 3 | 0.87368 | 1 | 0.12632 | 0.01619 |
| carry.clear | 9 | 1082 | 0.99958 | 0.89926 | -0.10032 | 0.10061 |
| carry.contact | 0 | 1082 | 0.00042 | 0.10074 | 0.10032 | 0.10061 |
| carry.contact | 1 | 3 | 0.12632 | 0 | -0.12632 | 0.01619 |
| carry.contact | 2 | 3 | 0.26739 | 0.33333 | 0.06594 | 0.21936 |
| carry.contact | 3 | 2 | 0.34562 | 0 | -0.34562 | 0.11961 |
| carry.contact | 5 | 136 | 0.50096 | 0.33088 | -0.17008 | 0.25103 |
| carry.contact | 6 | 1 | 0.66952 | 0 | -0.66952 | 0.44826 |
| carry.contact | 7 | 2 | 0.74626 | 0.5 | -0.24626 | 0.30818 |
| carry.contact | 8 | 3 | 0.85247 | 0.33333 | -0.51914 | 0.52221 |
| carry.contact | 9 | 1145 | 0.99983 | 0.79738 | -0.20245 | 0.20237 |
| carry.escape | 0 | 1750 | 0.00205 | 0.32914 | 0.3271 | 0.32784 |
| carry.escape | 1 | 98 | 0.154 | 0.53061 | 0.37661 | 0.3885 |
| carry.escape | 2 | 115 | 0.2523 | 0.5913 | 0.339 | 0.35599 |
| carry.escape | 3 | 124 | 0.35062 | 0.65323 | 0.30261 | 0.32067 |
| carry.escape | 4 | 81 | 0.44625 | 0.60494 | 0.15869 | 0.26349 |
| carry.escape | 5 | 44 | 0.54455 | 0.72727 | 0.18272 | 0.22817 |
| carry.escape | 6 | 70 | 0.65597 | 0.8 | 0.14403 | 0.1831 |
| carry.escape | 7 | 64 | 0.74537 | 0.73438 | -0.01099 | 0.18899 |
| carry.escape | 8 | 26 | 0.84302 | 0.57692 | -0.26609 | 0.31893 |
| carry.escape | 9 | 5 | 0.97337 | 0.8 | -0.17337 | 0.19027 |
| carry.escape_given_contact | 0 | 615 | 0.00339 | 0.90407 | 0.90068 | 0.90164 |
| carry.escape_given_contact | 1 | 53 | 0.15704 | 0.83019 | 0.67314 | 0.58668 |
| carry.escape_given_contact | 2 | 79 | 0.25575 | 0.91139 | 0.65564 | 0.5133 |
| carry.escape_given_contact | 3 | 99 | 0.34955 | 0.9596 | 0.61005 | 0.41169 |
| carry.escape_given_contact | 4 | 55 | 0.44757 | 1 | 0.55243 | 0.30604 |
| carry.escape_given_contact | 5 | 34 | 0.54624 | 0.97059 | 0.42435 | 0.20953 |
| carry.escape_given_contact | 6 | 60 | 0.65462 | 0.95 | 0.29538 | 0.13621 |
| carry.escape_given_contact | 7 | 56 | 0.74807 | 0.875 | 0.12693 | 0.12162 |
| carry.escape_given_contact | 8 | 15 | 0.84023 | 1 | 0.15977 | 0.0262 |
| carry.escape_given_contact | 9 | 4 | 0.97323 | 1 | 0.02677 | 0.00072 |
| carry.recovery_given_loose | 0 | 5 | 0.0 | 0.4 | 0.4 | 0.4 |
| carry.recovery_given_loose | 1 | 1 | 0.11185 | 0 | -0.11185 | 0.01251 |
| carry.recovery_given_loose | 5 | 6 | 0.5 | 0.66667 | 0.16667 | 0.25 |
| carry.recovery_given_loose | 9 | 8 | 0.99006 | 0.25 | -0.74006 | 0.73053 |
| carry.strip | 0 | 2377 | 0.00555 | 0.00883 | 0.00329 | 0.00876 |
| carry.strip_given_contact | 0 | 1070 | 0.00974 | 0.01963 | 0.00989 | 0.0194 |
| carry.survive_given_clean_contact | 0 | 601 | 0.00344 | 0.92512 | 0.92168 | 0.92261 |
| carry.survive_given_clean_contact | 1 | 51 | 0.15764 | 0.84314 | 0.6855 | 0.59316 |
| carry.survive_given_clean_contact | 2 | 72 | 0.25447 | 0.94444 | 0.68998 | 0.52952 |
| carry.survive_given_clean_contact | 3 | 100 | 0.35134 | 0.98 | 0.62866 | 0.41637 |
| carry.survive_given_clean_contact | 4 | 52 | 0.44728 | 1 | 0.55272 | 0.30627 |
| carry.survive_given_clean_contact | 5 | 36 | 0.54271 | 0.97222 | 0.42951 | 0.21309 |
| carry.survive_given_clean_contact | 6 | 53 | 0.6527 | 0.96226 | 0.30957 | 0.13283 |
| carry.survive_given_clean_contact | 7 | 61 | 0.74758 | 0.88525 | 0.13767 | 0.11955 |
| carry.survive_given_clean_contact | 8 | 19 | 0.84204 | 1 | 0.15796 | 0.02582 |
| carry.survive_given_clean_contact | 9 | 4 | 0.98743 | 1 | 0.01257 | 0.00016 |
| carry.tackle | 0 | 1092 | 0.00067 | 0 | -0.00067 | 4e-05 |
| carry.tackle | 1 | 31 | 0.15462 | 0 | -0.15462 | 0.02467 |
| carry.tackle | 2 | 98 | 0.25685 | 0.07143 | -0.18542 | 0.10156 |
| carry.tackle | 3 | 108 | 0.34493 | 0.01852 | -0.32642 | 0.12555 |
| carry.tackle | 4 | 120 | 0.47473 | 0.00833 | -0.46639 | 0.22731 |
| carry.tackle | 5 | 84 | 0.5556 | 0 | -0.5556 | 0.30949 |
| carry.tackle | 6 | 130 | 0.64971 | 0.02308 | -0.62663 | 0.41616 |
| carry.tackle | 7 | 83 | 0.74482 | 0.03614 | -0.70868 | 0.53781 |
| carry.tackle | 8 | 50 | 0.84641 | 0.22 | -0.62641 | 0.55434 |
| carry.tackle | 9 | 581 | 0.98955 | 0.07229 | -0.91726 | 0.91212 |
| carry.tackle_given_contact | 0 | 98 | 0.00051 | 0 | -0.00051 | 1e-05 |
| carry.tackle_given_contact | 1 | 19 | 0.15586 | 0 | -0.15586 | 0.02514 |
| carry.tackle_given_contact | 2 | 66 | 0.25245 | 0.10606 | -0.14639 | 0.11621 |
| carry.tackle_given_contact | 3 | 49 | 0.34608 | 0.04082 | -0.30527 | 0.13316 |
| carry.tackle_given_contact | 4 | 40 | 0.45558 | 0.025 | -0.43058 | 0.21165 |
| carry.tackle_given_contact | 5 | 58 | 0.55719 | 0 | -0.55719 | 0.31129 |
| carry.tackle_given_contact | 6 | 104 | 0.6499 | 0.02885 | -0.62105 | 0.41472 |
| carry.tackle_given_contact | 7 | 73 | 0.74789 | 0.0411 | -0.70679 | 0.53999 |
| carry.tackle_given_contact | 8 | 48 | 0.84584 | 0.22917 | -0.61667 | 0.5467 |
| carry.tackle_given_contact | 9 | 515 | 0.98942 | 0.08155 | -0.90787 | 0.90326 |
| handoff.catch | 6 | 1 | 0.64608 | 0 | -0.64608 | 0.41742 |
| handoff.catch | 7 | 2 | 0.74738 | 1 | 0.25262 | 0.06545 |
| handoff.catch | 8 | 5 | 0.87045 | 0.8 | -0.07045 | 0.16784 |
| handoff.catch | 9 | 239 | 0.99882 | 0.88703 | -0.11179 | 0.11233 |
| handoff.complete | 0 | 96 | 0.00114 | 0.85417 | 0.85303 | 0.85238 |
| handoff.complete | 4 | 1 | 0.48667 | 1 | 0.51333 | 0.26351 |
| handoff.complete | 6 | 1 | 0.62937 | 0 | -0.62937 | 0.39611 |
| handoff.complete | 7 | 1 | 0.78771 | 1 | 0.21229 | 0.04507 |
| handoff.complete | 8 | 3 | 0.84087 | 0.66667 | -0.17421 | 0.2766 |
| handoff.complete | 9 | 145 | 0.99786 | 0.91034 | -0.08751 | 0.08892 |
| handoff.drop | 0 | 247 | 0.0 | 0 | -0.0 | 0.0 |
| handoff.drop_given_reach | 0 | 218 | 0.0 | 0 | -0.0 | 0.0 |
| handoff.immediate_tackle | 0 | 149 | 0.00053 | 0 | -0.00053 | 3e-05 |
| handoff.immediate_tackle | 1 | 1 | 0.17584 | 0 | -0.17584 | 0.03092 |
| handoff.immediate_tackle | 5 | 1 | 0.51212 | 0 | -0.51212 | 0.26227 |
| handoff.immediate_tackle | 7 | 1 | 0.70704 | 0 | -0.70704 | 0.49991 |
| handoff.immediate_tackle | 8 | 3 | 0.8846 | 0 | -0.8846 | 0.78265 |
| handoff.immediate_tackle | 9 | 92 | 0.99845 | 0 | -0.99845 | 0.99697 |
| handoff.rejected | 0 | 239 | 0.00118 | 0.11297 | 0.11179 | 0.11233 |
| handoff.rejected | 1 | 5 | 0.12955 | 0.2 | 0.07045 | 0.16784 |
| handoff.rejected | 2 | 2 | 0.25262 | 0 | -0.25262 | 0.06545 |
| handoff.rejected | 3 | 1 | 0.35392 | 1 | 0.64608 | 0.41742 |
| handoff.tackle_given_catch | 0 | 134 | 0.00047 | 0 | -0.00047 | 3e-05 |
| handoff.tackle_given_catch | 1 | 1 | 0.17584 | 0 | -0.17584 | 0.03092 |
| handoff.tackle_given_catch | 5 | 1 | 0.51274 | 0 | -0.51274 | 0.26291 |
| handoff.tackle_given_catch | 9 | 82 | 0.99892 | 0 | -0.99892 | 0.99789 |
| hold.clear | 0 | 195 | 0.00199 | 0.60513 | 0.60314 | 0.60126 |
| hold.clear | 1 | 2 | 0.15107 | 1 | 0.84893 | 0.72122 |
| hold.clear | 2 | 1 | 0.21679 | 1 | 0.78321 | 0.61342 |
| hold.clear | 3 | 3 | 0.31274 | 1 | 0.68726 | 0.47234 |
| hold.clear | 4 | 1 | 0.45402 | 1 | 0.54598 | 0.29809 |
| hold.clear | 7 | 4 | 0.76221 | 1 | 0.23779 | 0.05733 |
| hold.clear | 8 | 2 | 0.87342 | 1 | 0.12658 | 0.01616 |
| hold.clear | 9 | 4186 | 0.99988 | 0.99689 | -0.00299 | 0.00311 |
| hold.contact | 0 | 4186 | 0.00012 | 0.00311 | 0.00299 | 0.00311 |
| hold.contact | 1 | 2 | 0.12658 | 0 | -0.12658 | 0.01616 |
| hold.contact | 2 | 4 | 0.23779 | 0 | -0.23779 | 0.05733 |
| hold.contact | 5 | 1 | 0.54598 | 0 | -0.54598 | 0.29809 |
| hold.contact | 6 | 3 | 0.68726 | 0 | -0.68726 | 0.47234 |
| hold.contact | 7 | 1 | 0.78321 | 0 | -0.78321 | 0.61342 |
| hold.contact | 8 | 2 | 0.84893 | 0 | -0.84893 | 0.72122 |
| hold.contact | 9 | 195 | 0.99801 | 0.39487 | -0.60314 | 0.60126 |
| hold.escape | 0 | 4196 | 0.00022 | 0.00357 | 0.00336 | 0.00346 |
| hold.escape | 1 | 16 | 0.14129 | 0.5625 | 0.42121 | 0.41475 |
| hold.escape | 2 | 51 | 0.25853 | 0.58824 | 0.3297 | 0.35623 |
| hold.escape | 3 | 68 | 0.34358 | 0.29412 | -0.04946 | 0.20995 |
| hold.escape | 4 | 47 | 0.44531 | 0.17021 | -0.2751 | 0.21829 |
| hold.escape | 5 | 16 | 0.5373 | 0 | -0.5373 | 0.2895 |
| hold.escape_given_contact | 0 | 13 | 0.0347 | 0.76923 | 0.73453 | 0.73237 |
| hold.escape_given_contact | 1 | 13 | 0.14356 | 0.69231 | 0.54874 | 0.50626 |
| hold.escape_given_contact | 2 | 30 | 0.25473 | 1 | 0.74527 | 0.55625 |
| hold.escape_given_contact | 3 | 24 | 0.34572 | 0.95833 | 0.61261 | 0.41657 |
| hold.escape_given_contact | 4 | 10 | 0.45204 | 1 | 0.54796 | 0.3011 |
| hold.recovery_given_loose | 9 | 1 | 1.0 | 1 | 0.0 | 0.0 |
| hold.strip | 0 | 4394 | 0.00064 | 0.00023 | -0.00041 | 0.00024 |
| hold.strip_given_contact | 0 | 90 | 0.01292 | 0.01111 | -0.00181 | 0.01101 |
| hold.survive_given_clean_contact | 0 | 13 | 0.03525 | 0.76923 | 0.73398 | 0.73182 |
| hold.survive_given_clean_contact | 1 | 13 | 0.14555 | 0.69231 | 0.54676 | 0.50401 |
| hold.survive_given_clean_contact | 2 | 30 | 0.25833 | 1 | 0.74167 | 0.55093 |
| hold.survive_given_clean_contact | 3 | 23 | 0.35047 | 1 | 0.64953 | 0.4226 |
| hold.survive_given_clean_contact | 4 | 10 | 0.45798 | 1 | 0.54202 | 0.29461 |
| hold.tackle | 0 | 4188 | 0.0001 | 0 | -0.0001 | 0.0 |
| hold.tackle | 1 | 4 | 0.14113 | 0 | -0.14113 | 0.02036 |
| hold.tackle | 2 | 2 | 0.29263 | 0 | -0.29263 | 0.08568 |
| hold.tackle | 3 | 2 | 0.36375 | 0 | -0.36375 | 0.13334 |
| hold.tackle | 4 | 22 | 0.45551 | 0 | -0.45551 | 0.2083 |
| hold.tackle | 5 | 47 | 0.54369 | 0 | -0.54369 | 0.29627 |
| hold.tackle | 6 | 72 | 0.65303 | 0 | -0.65303 | 0.42728 |
| hold.tackle | 7 | 39 | 0.73874 | 0 | -0.73874 | 0.54658 |
| hold.tackle | 8 | 15 | 0.85749 | 0.33333 | -0.52415 | 0.49355 |
| hold.tackle | 9 | 3 | 0.92531 | 0.66667 | -0.25865 | 0.27643 |
| hold.tackle_given_contact | 0 | 7 | 0.0 | 0 | 0.0 | 0.0 |
| hold.tackle_given_contact | 4 | 2 | 0.49928 | 0 | -0.49928 | 0.24928 |
| hold.tackle_given_contact | 5 | 9 | 0.55008 | 0 | -0.55008 | 0.30341 |
| hold.tackle_given_contact | 6 | 26 | 0.64744 | 0 | -0.64744 | 0.42 |
| hold.tackle_given_contact | 7 | 29 | 0.73981 | 0 | -0.73981 | 0.54825 |
| hold.tackle_given_contact | 8 | 14 | 0.86053 | 0.35714 | -0.50339 | 0.48137 |
| hold.tackle_given_contact | 9 | 3 | 0.92531 | 0.66667 | -0.25865 | 0.27643 |
| pass.catch | 0 | 61 | 0.01672 | 0.16393 | 0.14721 | 0.1526 |
| pass.catch | 1 | 46 | 0.16491 | 0.28261 | 0.1177 | 0.21355 |
| pass.catch | 2 | 75 | 0.25534 | 0.16 | -0.09534 | 0.1463 |
| pass.catch | 3 | 78 | 0.35165 | 0.32051 | -0.03114 | 0.21996 |
| pass.catch | 4 | 89 | 0.45184 | 0.2809 | -0.17094 | 0.23732 |
| pass.catch | 5 | 76 | 0.55306 | 0.23684 | -0.31622 | 0.28449 |
| pass.catch | 6 | 104 | 0.65193 | 0.29808 | -0.35385 | 0.3381 |
| pass.catch | 7 | 90 | 0.75303 | 0.26667 | -0.48636 | 0.43095 |
| pass.catch | 8 | 98 | 0.84571 | 0.32653 | -0.51918 | 0.48717 |
| pass.catch | 9 | 63 | 0.94173 | 0.55556 | -0.38618 | 0.39153 |
| pass.coverage_given_clear | 0 | 9 | 0.03994 | 0.33333 | 0.2934 | 0.29528 |
| pass.coverage_given_clear | 1 | 15 | 0.17615 | 0.4 | 0.22385 | 0.29362 |
| pass.coverage_given_clear | 2 | 66 | 0.25086 | 0.39394 | 0.14308 | 0.25712 |
| pass.coverage_given_clear | 3 | 68 | 0.3439 | 0.48529 | 0.14139 | 0.26765 |
| pass.coverage_given_clear | 4 | 70 | 0.44935 | 0.58571 | 0.13636 | 0.26754 |
| pass.coverage_given_clear | 5 | 77 | 0.54894 | 0.53247 | -0.01647 | 0.25361 |
| pass.coverage_given_clear | 6 | 67 | 0.65823 | 0.52239 | -0.13584 | 0.26155 |
| pass.coverage_given_clear | 7 | 72 | 0.75352 | 0.63889 | -0.11463 | 0.24214 |
| pass.coverage_given_clear | 8 | 112 | 0.852 | 0.44643 | -0.40557 | 0.41204 |
| pass.coverage_given_clear | 9 | 105 | 0.93705 | 0.53333 | -0.40372 | 0.40534 |
| pass.drop | 0 | 709 | 0.03546 | 0.11707 | 0.08161 | 0.10867 |
| pass.drop | 1 | 10 | 0.152 | 0.4 | 0.248 | 0.3042 |
| pass.drop | 2 | 19 | 0.24872 | 0.21053 | -0.0382 | 0.16715 |
| pass.drop | 3 | 9 | 0.33686 | 0.33333 | -0.00353 | 0.21442 |
| pass.drop | 4 | 5 | 0.44252 | 0.4 | -0.04252 | 0.26486 |
| pass.drop | 5 | 13 | 0.54768 | 0.46154 | -0.08614 | 0.26079 |
| pass.drop | 6 | 4 | 0.63522 | 0.75 | 0.11478 | 0.20059 |
| pass.drop | 7 | 2 | 0.74236 | 0.5 | -0.24236 | 0.27026 |
| pass.drop | 8 | 3 | 0.86548 | 0.66667 | -0.19881 | 0.23751 |
| pass.drop | 9 | 6 | 0.92489 | 0.66667 | -0.25822 | 0.28035 |
| pass.immediate_tackle | 0 | 744 | 0.00101 | 0 | -0.00101 | 5e-05 |
| pass.immediate_tackle | 1 | 9 | 0.16356 | 0 | -0.16356 | 0.02712 |
| pass.immediate_tackle | 2 | 6 | 0.24577 | 0 | -0.24577 | 0.06095 |
| pass.immediate_tackle | 3 | 2 | 0.3056 | 0 | -0.3056 | 0.09339 |
| pass.immediate_tackle | 4 | 1 | 0.45831 | 0 | -0.45831 | 0.21005 |
| pass.immediate_tackle | 5 | 2 | 0.54218 | 0 | -0.54218 | 0.29507 |
| pass.immediate_tackle | 6 | 4 | 0.66618 | 0 | -0.66618 | 0.44392 |
| pass.immediate_tackle | 7 | 4 | 0.74298 | 0 | -0.74298 | 0.55243 |
| pass.immediate_tackle | 8 | 3 | 0.87297 | 0 | -0.87297 | 0.76211 |
| pass.immediate_tackle | 9 | 5 | 0.96569 | 0 | -0.96569 | 0.93271 |
| pass.interception | 0 | 768 | 0.00398 | 0.15104 | 0.14706 | 0.14992 |
| pass.interception | 1 | 7 | 0.13628 | 0.28571 | 0.14943 | 0.22476 |
| pass.interception | 2 | 5 | 0.21135 | 0.2 | -0.01135 | 0.15405 |
| pass.loose | 0 | 114 | 0.05831 | 0.2807 | 0.22239 | 0.24701 |
| pass.loose | 1 | 128 | 0.14733 | 0.30469 | 0.15736 | 0.23718 |
| pass.loose | 2 | 85 | 0.24567 | 0.14118 | -0.10449 | 0.13017 |
| pass.loose | 3 | 85 | 0.34504 | 0.27059 | -0.07445 | 0.1986 |
| pass.loose | 4 | 90 | 0.45372 | 0.26667 | -0.18705 | 0.2341 |
| pass.loose | 5 | 95 | 0.55078 | 0.13684 | -0.41394 | 0.29244 |
| pass.loose | 6 | 93 | 0.65274 | 0.17204 | -0.48069 | 0.37135 |
| pass.loose | 7 | 66 | 0.7419 | 0.18182 | -0.56008 | 0.46488 |
| pass.loose | 8 | 13 | 0.82799 | 0.15385 | -0.67414 | 0.58051 |
| pass.loose | 9 | 11 | 0.96722 | 0.54545 | -0.42177 | 0.4232 |
| pass.out | 0 | 765 | 0.00156 | 0.18039 | 0.17883 | 0.17896 |
| pass.out | 1 | 11 | 0.13412 | 0.45455 | 0.32042 | 0.35811 |
| pass.out | 2 | 2 | 0.20804 | 0.5 | 0.29196 | 0.34251 |
| pass.out | 3 | 1 | 0.33169 | 0 | -0.33169 | 0.11002 |
| pass.out | 4 | 1 | 0.43139 | 1 | 0.56861 | 0.32331 |
| pass.out_given_miss | 0 | 312 | 0.00224 | 0.4359 | 0.43365 | 0.43199 |
| pass.out_given_miss | 1 | 6 | 0.1469 | 0.83333 | 0.68643 | 0.626 |
| pass.out_given_miss | 2 | 1 | 0.2773 | 1 | 0.7227 | 0.5223 |
| pass.out_given_miss | 4 | 1 | 0.4162 | 0 | -0.4162 | 0.17322 |
| pass.out_given_miss | 9 | 4 | 0.99569 | 0.75 | -0.24569 | 0.25007 |
| pass.recovery_given_loose | 7 | 42 | 0.75844 | 0.59524 | -0.1632 | 0.27132 |
| pass.recovery_given_loose | 8 | 67 | 0.84852 | 0.76119 | -0.08733 | 0.19138 |
| pass.recovery_given_loose | 9 | 180 | 0.98642 | 0.8 | -0.18642 | 0.19539 |
| pass.secure_given_coverage | 0 | 26 | 0.01529 | 0.23077 | 0.21548 | 0.21415 |
| pass.secure_given_coverage | 1 | 2 | 0.15821 | 0.5 | 0.34179 | 0.35345 |
| pass.secure_given_coverage | 2 | 3 | 0.27211 | 0.33333 | 0.06123 | 0.22757 |
| pass.secure_given_coverage | 3 | 2 | 0.34568 | 1 | 0.65432 | 0.42972 |
| pass.secure_given_coverage | 4 | 4 | 0.42689 | 0.5 | 0.07311 | 0.23316 |
| pass.secure_given_coverage | 5 | 3 | 0.569 | 0 | -0.569 | 0.325 |
| pass.secure_given_coverage | 6 | 1 | 0.60976 | 1 | 0.39024 | 0.15229 |
| pass.secure_given_coverage | 7 | 3 | 0.73713 | 0.66667 | -0.07046 | 0.269 |
| pass.secure_given_coverage | 8 | 25 | 0.89754 | 0.6 | -0.29754 | 0.33064 |
| pass.secure_given_coverage | 9 | 268 | 0.94882 | 0.72761 | -0.22121 | 0.2372 |
| pass.tackle_given_catch | 0 | 213 | 0.00053 | 0 | -0.00053 | 3e-05 |
| pass.tackle_given_catch | 2 | 1 | 0.21854 | 0 | -0.21854 | 0.04776 |
| pass.tackle_given_catch | 3 | 1 | 0.32354 | 0 | -0.32354 | 0.10468 |
| pass.tackle_given_catch | 6 | 1 | 0.67385 | 0 | -0.67385 | 0.45407 |
| pass.tackle_given_catch | 9 | 9 | 0.99971 | 0 | -0.99971 | 0.99943 |
| pass.target | 0 | 93 | 0.01388 | 0.21505 | 0.20118 | 0.2065 |
| pass.target | 1 | 42 | 0.16073 | 0.2619 | 0.10118 | 0.19968 |
| pass.target | 2 | 70 | 0.25375 | 0.17143 | -0.08232 | 0.1512 |
| pass.target | 3 | 78 | 0.35199 | 0.32051 | -0.03148 | 0.22011 |
| pass.target | 4 | 85 | 0.45111 | 0.28235 | -0.16876 | 0.23846 |
| pass.target | 5 | 75 | 0.55387 | 0.24 | -0.31387 | 0.28509 |
| pass.target | 6 | 99 | 0.65077 | 0.32323 | -0.32754 | 0.3288 |
| pass.target | 7 | 86 | 0.75349 | 0.26744 | -0.48605 | 0.43103 |
| pass.target | 8 | 94 | 0.84473 | 0.30851 | -0.53622 | 0.49907 |
| pass.target | 9 | 58 | 0.93967 | 0.53448 | -0.40518 | 0.40891 |
| shoot.block | 0 | 1265 | 0.01275 | 0.35099 | 0.33824 | 0.34378 |
| shoot.block | 1 | 217 | 0.14631 | 0.34562 | 0.19932 | 0.26693 |
| shoot.block | 2 | 207 | 0.25045 | 0.32367 | 0.07322 | 0.22731 |
| shoot.block | 3 | 182 | 0.35027 | 0.30769 | -0.04257 | 0.21521 |
| shoot.block | 4 | 261 | 0.45024 | 0.38697 | -0.06326 | 0.24214 |
| shoot.block | 5 | 270 | 0.55054 | 0.32963 | -0.22091 | 0.26825 |
| shoot.block | 6 | 239 | 0.65001 | 0.38912 | -0.26089 | 0.30202 |
| shoot.block | 7 | 177 | 0.74484 | 0.39548 | -0.34936 | 0.36247 |
| shoot.block | 8 | 63 | 0.83767 | 0.39683 | -0.44084 | 0.4328 |
| shoot.block | 9 | 3 | 0.93797 | 0.66667 | -0.27131 | 0.27493 |
| shoot.control | 0 | 2766 | 0.00477 | 0.22126 | 0.21649 | 0.21947 |
| shoot.control | 1 | 90 | 0.14481 | 0.25556 | 0.11075 | 0.19897 |
| shoot.control | 2 | 25 | 0.23056 | 0.36 | 0.12944 | 0.24839 |
| shoot.control | 3 | 3 | 0.31572 | 0.33333 | 0.01761 | 0.22733 |
| shoot.control_given_save | 0 | 681 | 0.0 | 0.7489 | 0.7489 | 0.7489 |
| shoot.control_given_save | 6 | 1 | 0.68419 | 1 | 0.31581 | 0.09973 |
| shoot.control_given_save | 7 | 7 | 0.7645 | 0 | -0.7645 | 0.58485 |
| shoot.control_given_save | 8 | 16 | 0.86945 | 0.4375 | -0.43195 | 0.42767 |
| shoot.control_given_save | 9 | 220 | 0.97224 | 0.57727 | -0.39497 | 0.39438 |
| shoot.goal | 0 | 31 | 0.08384 | 0.32258 | 0.23874 | 0.27499 |
| shoot.goal | 1 | 375 | 0.15602 | 0.31467 | 0.15865 | 0.24147 |
| shoot.goal | 2 | 482 | 0.25057 | 0.25934 | 0.00877 | 0.19407 |
| shoot.goal | 3 | 439 | 0.34963 | 0.2779 | -0.07173 | 0.20667 |
| shoot.goal | 4 | 313 | 0.44626 | 0.2524 | -0.19386 | 0.22744 |
| shoot.goal | 5 | 316 | 0.54978 | 0.33544 | -0.21434 | 0.26904 |
| shoot.goal | 6 | 252 | 0.64675 | 0.33333 | -0.31342 | 0.32192 |
| shoot.goal | 7 | 275 | 0.755 | 0.35636 | -0.39864 | 0.39087 |
| shoot.goal | 8 | 247 | 0.85073 | 0.38462 | -0.46611 | 0.45505 |
| shoot.goal | 9 | 154 | 0.93315 | 0.36364 | -0.56952 | 0.55436 |
| shoot.miss | 0 | 469 | 0.06963 | 0.01066 | -0.05897 | 0.01411 |
| shoot.miss | 1 | 874 | 0.14843 | 0.01144 | -0.13699 | 0.03076 |
| shoot.miss | 2 | 657 | 0.24465 | 0.0137 | -0.23095 | 0.06778 |
| shoot.miss | 3 | 394 | 0.34906 | 0.01777 | -0.3313 | 0.12817 |
| shoot.miss | 4 | 293 | 0.44567 | 0.01706 | -0.4286 | 0.20084 |
| shoot.miss | 5 | 152 | 0.55136 | 0.01974 | -0.53163 | 0.30324 |
| shoot.miss | 6 | 41 | 0.63406 | 0.09756 | -0.5365 | 0.37691 |
| shoot.miss | 7 | 4 | 0.71496 | 0.25 | -0.46496 | 0.3944 |
| shoot.on_given_clear | 2 | 11 | 0.28685 | 0.63636 | 0.34952 | 0.35244 |
| shoot.on_given_clear | 3 | 115 | 0.36235 | 0.90435 | 0.542 | 0.37855 |
| shoot.on_given_clear | 4 | 245 | 0.44541 | 0.98776 | 0.54234 | 0.30691 |
| shoot.on_given_clear | 5 | 306 | 0.54914 | 0.9902 | 0.44106 | 0.20525 |
| shoot.on_given_clear | 6 | 398 | 0.64968 | 0.97739 | 0.3277 | 0.12956 |
| shoot.on_given_clear | 7 | 399 | 0.75154 | 0.98246 | 0.23092 | 0.07112 |
| shoot.on_given_clear | 8 | 257 | 0.84759 | 0.98054 | 0.13296 | 0.03791 |
| shoot.on_given_clear | 9 | 131 | 0.93168 | 0.98473 | 0.05305 | 0.01792 |
| shoot.rebound | 0 | 2884 | 0.00054 | 0.09709 | 0.09654 | 0.0969 |
| shoot.recovery_given_loose | 0 | 5 | 0.06631 | 0.8 | 0.73369 | 0.71077 |
| shoot.recovery_given_loose | 1 | 26 | 0.17218 | 0.57692 | 0.40474 | 0.40485 |
| shoot.recovery_given_loose | 2 | 102 | 0.25687 | 0.55882 | 0.30195 | 0.33567 |
| shoot.recovery_given_loose | 3 | 147 | 0.35243 | 0.70748 | 0.35506 | 0.33279 |
| shoot.recovery_given_loose | 4 | 516 | 0.45788 | 0.61434 | 0.15646 | 0.26487 |
| shoot.recovery_given_loose | 5 | 374 | 0.54237 | 0.56417 | 0.0218 | 0.24695 |
| shoot.recovery_given_loose | 6 | 50 | 0.62854 | 0.58 | -0.04854 | 0.24539 |
| shoot.recovery_given_loose | 7 | 3 | 0.74922 | 1 | 0.25078 | 0.06382 |
| shoot.recovery_given_loose | 9 | 75 | 1.0 | 0.70667 | -0.29333 | 0.29333 |
| shoot.save | 0 | 2761 | 0.00488 | 0.31728 | 0.31239 | 0.31372 |
| shoot.save | 1 | 94 | 0.14787 | 0.37234 | 0.22447 | 0.27939 |
| shoot.save | 2 | 26 | 0.23567 | 0.5 | 0.26433 | 0.3185 |
| shoot.save | 3 | 3 | 0.32622 | 0.33333 | 0.00712 | 0.22945 |
| shoot.save_given_on | 0 | 1643 | 0.00497 | 0.507 | 0.50203 | 0.50329 |
| shoot.save_given_on | 1 | 74 | 0.1466 | 0.48649 | 0.33988 | 0.36989 |
| shoot.save_given_on | 2 | 53 | 0.24233 | 0.50943 | 0.2671 | 0.32384 |
| shoot.save_given_on | 3 | 28 | 0.34727 | 0.60714 | 0.25988 | 0.31025 |
| shoot.save_given_on | 4 | 19 | 0.43468 | 0.63158 | 0.1969 | 0.27775 |
| shoot.save_given_on | 5 | 1 | 0.50439 | 0 | -0.50439 | 0.25441 |

## Calibration gate

All six requested outcomes require four games with a mean residual interval containing zero. Other conditional forecasts are reported separately.

FAIL — pass.catch, pass.interception, pass.drop, pass.out, shoot.goal, carry.tackle
