# OWNER BRIEFING — CX-H2
1. IMPLEMENTED seven stages on CX-H 2e6cbe24. TESTED locally on Linux Release. Python simulation and references unchanged.
2. All four in-air catch anchors passed. The first speed fixture and the flight accuracy test passed.
3. Live passing and tackling missed their targets. Bounce coverage, four evasion ratings and the second speed fixture missed too.
4. The remaining sport gates prevent full certification. No gate was loosened to improve outcomes.
5. Review the matched live throws and approach misses before carrying these results into team play.

## Evidence

D2 exercised 2,937 PL1, 12,580 TL1 and 12,626 supplemental mirrored evaluations. 13/13 CTests passed in 264.27 s. Rules and standards scans passed (310 sourced parameters). Replay validation covered 103 action clips plus 12 PL1 and 12 TL1 clips in the two replays.zip archives. The JSON retains gaze, facing and decision logs. CTest validates engineering contracts separately from sport outcomes.

### S1–S2 — anatomy and capture

Segment radii use mass divided by density and cylindrical length. Self geometry uses the segment model. Where cognition lacks exact dimensions it uses part-specific league radius proportions scaled by perceived height. The standing ankle fixture now targets the shin within actual reach (39/39). At 188 mm ball diameter the two-hand and swat windows are 162 mm and the one-hand window 104 mm. The refit retained k_fix = 0.248031616210938. Only the tackle fit changed on disk.

| Distance m | Catchable | Secured / catchable | Uncatchable / launches |
|---|---|---|---|
| 5 | 10552 | 10376/10552 (98.33%) | 248/10800 (2.30%) |
| 10 | 9768 | 9314/9768 (95.35%) | 1591/11359 (14.01%) |
| 15 | 9072 | 8468/9072 (93.34%) | 5666/14738 (38.44%) |
| 20 | 9000 | 8267/9000 (91.86%) | 12578/21578 (58.29%) |
| all | 38392 | 36425/38392 (94.88%) | 20083/58475 (34.34%) |

### S3 — seconds per simulated minute

| Build | Original | Ten visible | Startup CPU seconds |
|---|---|---|---|
| CX-6R | 3.061 | 8.411 | 1.828 |
| CX-H | 159.151 | 452.629 | 4.086 |
| S2 slow control | 138.103 | 400.00 | 3.884 / 3.855 |
| CX-H2 at S3 | 2.858 PASS | 25.509 FAIL | 3.990 / 3.978 |

The first two original numbers are inherited 60 s wall runs. The others are projections from two 2 s scenes, using process CPU to exclude contention, with startup excluded. Startup for older builds was measured on the visible layout. See raw wall times in the timing CSVs. Decisions/player/s were 5.5 for CX-6R and 3.5 for human builds. This isolates S3 before the larger S4 search and S6 changes. It does not measure final live throughput.

Slow S2 vs fast S3 matched 308/308 on each fixture, comparing actor, tick, family, partner, arc, technique and displayed target coordinates. Max position error against 1 ms flight was 6.828 mm over 1.8 s including 293 one-bounce samples. World stepping remains 1 ms. The visible cost ratio was 3.03× vs 2× allowed. The startup-inclusive [profile](profile.txt) attributes 35.93% self time to acceleration, 16.64% to resistance, 14.16% to table construction, 12.74% to free flight and 7.08% to the fourth-order step.

### S4 — search coverage

Moving targets and passers, seed 231. Denominator is the union of menu solutions and independent feasibility witnesses. Flight::aim supplies direct seeds. High and bounce use separate fixed-time inverse solves with stepped verification, since a direct plane solution alone does not witness those arcs. This is a lower bound on possible throws. Searches use different release preparations. Counts indicate an arc available for the target, not equality of the chosen launch.

| Initial m | Direct | Lob | Bounce |
|---|---|---|---|
| 5–10 | 381/381 (100.00%) | 337/339 (99.41%) | 267/337 (79.23%) |
| 10–15 | 411/411 (100.00%) | 402/407 (98.77%) | 285/408 (69.85%) |
| 15–20 | 393/393 (100.00%) | 382/393 (97.20%) | 341/391 (87.21%) |
| 20–25 | 402/402 (100.00%) | 401/402 (99.75%) | 401/401 (100.00%) |
| 25–30 | 413/413 (100.00%) | 411/413 (99.52%) | 413/413 (100.00%) |
| All | 2000/2000 (100.00%) | 1933/1954 (98.93%) | 1707/1950 (87.54%) |

### S5 — escapes in 36 attempts per rating

Juke traction scales with rating. The delayed reaction to the sell is applied in the scripted duel. A separate live opponent cue for that delay remains unverified. Hurdles flex the lower limbs. The planted stiff arm opposes closure and the truck check considers loss of balance before grip acquisition. Rates below are measured, without adjustment.

| Skill | .4 | .7 | 1 | Strict rise and positive middle |
|---|---|---|---|---|
| juke | 24/36 (66.67%) | 24/36 (66.67%) | 24/36 (66.67%) | FAIL |
| spin | 24/36 (66.67%) | 24/36 (66.67%) | 24/36 (66.67%) | FAIL |
| hurdle | 0/36 (0.00%) | 2/36 (5.56%) | 6/36 (16.67%) | PASS |
| stiff_arm | 30/36 (83.33%) | 30/36 (83.33%) | 30/36 (83.33%) | FAIL |
| truck | 0/36 (0.00%) | 0/36 (0.00%) | 0/36 (0.00%) | FAIL |

### S6–S7 — receiver and tackler

Live servo calls use receive_path and pursuit_path on delivered evidence. The passer uses a nominal moving receiver and receive_path, per-frame inverse variance accumulation, watched-ball precision, hand travel, run recovery and inferred Catching. The passer approximates receiver corrections analytically and does not run the entire observation and motor loop per candidate. Calibration is measured against target control.

PL1 has 72 starts, 6 drive-clock endings without a throw, 20 completions, 46 loose outcomes. Direct 20, lob 0, bounce 46. Reachable means the recorded receiver path allowed a palm interception in the oracle arm. The throw table uses starting separation for comparison with the scripted distances. Target completions and reachable throws are also cross-tabulated below.

| m | Arc | Completed / thrown | Secured / reachable | Believed | N secured / reachable |
|---|---|---|---|---|---|
| 5 | direct | 1/4 (25.00%) | 1/2 (50.00%) | 75.74% | 5337/5400 (98.83%) |
| 5 | bounce | 6/14 (42.86%) | 6/10 (60.00%) | 79.32% | — |
| 5 | all | 7/18 (38.89%) | 7/12 (58.33%) | 78.53% | — |
| 10 | direct | 2/13 (15.38%) | 2/3 (66.67%) | 68.15% | 4973/5136 (96.83%) |
| 10 | bounce | 3/5 (60.00%) | 3/3 (100.00%) | 80.40% | — |
| 10 | all | 5/18 (27.78%) | 5/6 (83.33%) | 71.55% | — |
| 15 | direct | 1/1 (100.00%) | 1/1 (100.00%) | 39.09% | 4256/4572 (93.09%) |
| 15 | bounce | 5/17 (29.41%) | 5/11 (45.45%) | 78.62% | — |
| 15 | all | 6/18 (33.33%) | 6/12 (50.00%) | 76.43% | — |
| 20 | direct | 0/2 (0.00%) | — | 30.37% | 4125/4500 (91.67%) |
| 20 | bounce | 2/10 (20.00%) | 2/6 (33.33%) | 74.11% | — |
| 20 | all | 2/12 (16.67%) | 2/6 (33.33%) | 66.82% | — |
| All | direct | 4/20 (20.00%) | 4/6 (66.67%) | 64.44% | 18691/19608 (95.32%) |
| All | bounce | 16/46 (34.78%) | 16/30 (53.33%) | 78.05% | — |
| All | all | 20/66 (30.30%) | 20/36 (55.56%) | 73.92% | — |

The direct comparison misses the five-point gate. No matched N bounce cell or live lob observations. A dash denotes absent data.

#### Additional calibration

480 stationary starts using distinct seeds, alternating 10 and 15 m with the full menu. These are separate from PL1. Only cells of at least 200 throws are gated. Actual throw length is also reported by 5 m band.

| Distance | m | Arc | n | Believed | Actual | Gap pp | Gate |
|---|---|---|---|---|---|---|---|
| initial | 10 | direct | 168 | 75.94% | 51.19% | +24.74 | small n |
| initial | 10 | bounce | 72 | 82.85% | 41.67% | +41.19 | small n |
| initial | 15 | direct | 30 | 70.52% | 53.33% | +17.18 | small n |
| initial | 15 | bounce | 210 | 81.63% | 44.76% | +36.86 | FAIL |
| throw | 0–5 | direct | 20 | 78.68% | 25.00% | +53.68 | small n |
| throw | 5–10 | direct | 111 | 81.69% | 62.16% | +19.53 | small n |
| throw | 5–10 | bounce | 40 | 83.08% | 62.50% | +20.58 | small n |
| throw | 10–15 | direct | 41 | 72.27% | 48.78% | +23.49 | small n |
| throw | 10–15 | bounce | 162 | 81.62% | 41.98% | +39.65 | small n |
| throw | 15–20 | direct | 5 | 66.52% | 60.00% | +6.52 | small n |
| throw | 15–20 | bounce | 60 | 82.06% | 48.33% | +33.72 | small n |
| throw | 20–25 | direct | 8 | 50.38% | 25.00% | +25.38 | small n |
| throw | 20–25 | bounce | 11 | 81.51% | 0.00% | +81.51 | small n |
| throw | 25–30 | direct | 13 | 40.99% | 23.08% | +17.91 | small n |
| throw | 25–30 | bounce | 9 | 82.32% | 22.22% | +60.10 | small n |

#### TL1 at even 0.7

| m | Starts | No commitment | Tackles / commits | Approach | Wrap | Evasion |
|---|---|---|---|---|---|---|
| 10 | 12 | 4 | 2/8 (25.00%) | 4 | 1 | 1 |
| 15 | 12 | 6 | 0/6 (0.00%) | 5 | 1 | 0 |
| 20 | 12 | 4 | 1/8 (12.50%) | 6 | 0 | 1 |
| 25 | 12 | 7 | 2/5 (40.00%) | 2 | 1 | 0 |
| 30 | 12 | 5 | 1/7 (14.29%) | 5 | 1 | 0 |
| 35 | 12 | 5 | 1/7 (14.29%) | 5 | 0 | 1 |
| 40 | 12 | 10 | 1/2 (50.00%) | 0 | 0 | 1 |
| All | 84 | 41 | 8/43 (18.60%) | 27 | 4 | 4 |

### Keeper saves

562 shots per cell. Headers show m/s and rating. Only radius 3 is the rule. See keeper.csv for first hand and body contacts.

| Radius m | Shot m | 20 / .7 | 23.5 / .4 | 23.5 / .7 | 23.5 / 1 | 27 / .7 |
|---|---|---|---|---|---|---|
| 3 | 5 | 9.25% | 10.32% | 10.32% | 9.96% | 9.96% |
| 3 | 10 | 19.75% | 9.61% | 11.92% | 12.46% | 10.14% |
| 3 | 15 | 57.65% | 20.64% | 48.75% | 51.07% | 29.18% |
| 3 | 20 | 80.43% | 43.06% | 68.51% | 71.35% | 55.52% |
| 2.5 | 5 | 14.75% | 15.47% | 15.47% | 14.75% | 15.11% |
| 2.5 | 10 | 30.22% | 15.65% | 17.81% | 19.06% | 16.19% |
| 2.5 | 15 | 67.99% | 33.81% | 55.76% | 62.95% | 36.69% |
| 2.5 | 20 | 88.13% | 60.61% | 75.18% | 82.19% | 65.29% |
| 2 | 5 | 23.43% | 23.25% | 23.06% | 22.88% | 22.88% |
| 2 | 10 | 39.67% | 26.94% | 26.57% | 30.44% | 24.54% |
| 2 | 15 | 71.40% | 46.68% | 59.96% | 66.24% | 46.49% |
| 2 | 20 | 88.75% | 64.94% | 76.01% | 82.66% | 66.79% |

### Physical file changes

~~~diff
-foot_length limb_radius = 0.15 0.045 # RW2, CX-6R
+foot_length = 0.15 # RW2, CX-6R
+body_density = 1050 # CX-H2 S1 kg per cubic metre
-two_window one_window = 0.146 0.088 # RW3,6-8
+two_clearance one_clearance = 0.068 0.010 # CX-H2 S2 palm margins
-simultaneous_ms swat_window hand_mass swat = 15.8478605388 0.146 1.2 0.5 # RW3,6-8
+simultaneous_ms hand_mass swat = 15.8478605388 1.2 0.5 # RW3,6-8
-refine_steps correction_steps = 2 3 # RW2, CX-6R
+refine_steps correction_steps = 2 8 # CX-H2 S4 maximum corrections
+forecast_s = 0.040 # CX-H2 S3 decision integration
+juke_side juke_gain sell_s = 0.6 0.4 0.20 # CX-H2 S5 traction and sell
+knee_base knee_gain truck_absorb stiff_s = 0.1 0.3 0.6 0.50 # CX-H2 S5
~~~

### Full certification

CX-H → CX-H2. Outcome tests include every reachable interception, a stricter condition than the percentage anchors. Acceleration crossover withdrawn. Approach differences within 1 ms count as ties.

| Group | Action | 1 Outcome | 2 Optimum | 3 Error | 4 Monotone | 5 Anchor | Evidence and failing stage |
|---|---|---|---|---|---|---|---|
| ball | air direct | FAIL -> FAIL | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | FAIL -> PASS | 18691/19608 secured. 18908 in window. See air.csv |
| ball | air loft | FAIL -> FAIL | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | FAIL -> PASS | 17734/18784 secured. 17784 in window. See air.csv |
| ball | air both | FAIL -> FAIL | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | FAIL -> PASS | 36425/38392 secured. 36692 in window. See air.csv |
| tackling | straight | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | PASS -> PASS | p50 48 attempts, 48/48 tackles |
| tackling | curve | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | FAIL -> PASS | PASS -> PASS | p50 48 attempts, 48/48 tackles |
| tackling | cut | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | FAIL -> PASS | PASS -> PASS | p50 48 attempts, 48/48 tackles |
| tackling | diving_ankle | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 33/33 commands |
| locomotion | sprint | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | 57/57 commands |
| locomotion | accelerate | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | FAIL -> NOT POSSIBLE | 57/57 commands |
| locomotion | brake | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | 57/57 commands |
| locomotion | cut | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | 57/57 commands |
| locomotion | turn | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | 57/57 commands |
| locomotion | backpedal | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 57/57 commands |
| locomotion | shuffle | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 57/57 commands |
| locomotion | open_hip | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 57/57 commands |
| locomotion | torso | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 57/57 commands |
| locomotion | gaze | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 57/57 commands |
| keeper | step | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 57/57 commands |
| keeper | set | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 57/57 commands |
| airborne | standing_jump | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | 33/33 commands |
| airborne | running_jump | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | 33/33 commands |
| airborne | lunge | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 33/33 commands |
| airborne | dive | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 33/33 commands |
| airborne | landing | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 33/33 commands |
| airborne | get_up | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | 33/33 commands |
| keeper | keeper_jump | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | 33/33 commands |
| keeper | keeper_dive | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 33/33 commands |
| ball | two_set | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | p50 1018/1024 at contact |
| ball | one_set | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | p50 925/1024 at contact |
| ball | two_unset | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | p50 925/1024 at contact |
| ball | one_unset | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | p50 29/1024 at contact |
| ball | moving | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | p50 1018/1024 at contact |
| ball | trap | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | p50 663/1024 at contact |
| ball | swat | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | p50 1024/1024 at contact |
| ball | tip | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | p50 1024/1024 at contact |
| ball | pickup | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | p50 1024/1024 at contact from prone |
| keeper | keeper_catch | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | p50 1018/1024 at contact |
| keeper | reach | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | p50 1018/1024 at contact |
| keeper | parry | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | p50 1024/1024 at contact |
| carrying | load_exposed | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 21/21 commands |
| carrying | load_tucked | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 21/21 commands |
| carrying | load_braced | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 21/21 commands |
| carrying | security | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 21/21 commands |
| carrying | planned | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | PASS -> PASS | 2048/2048 reachable and 2048 compatible |
| carrying | signalled | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | PASS -> PASS | 2048/2048 reachable and 2048 compatible |
| carrying | opportunity | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | PASS -> PASS | 2048/2048 reachable and 2048 compatible. Willing transfers include separating velocity |
| throwing | over_standing | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | Motor command and clipped delivery tested separately. 18 m full-power T2. Additional .7 power and Touch trials follow. Target hits 422 / 892 of 1024 |
| throwing | over_planted | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | over_running | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | side_standing | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | side_planted | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | side_running | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | touch_standing | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | touch_planted | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | touch_running | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | pitch_standing | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | pitch_planted | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | pitch_running | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | spin | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | Motor command and clipped delivery tested separately |
| throwing | bounce_pass | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | Motor command and clipped delivery tested separately. Second flight measured, no destination oracle |
| throwing | bounce_shot | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | Motor command and clipped delivery tested separately. Second flight measured, no destination oracle |
| throwing | lob | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | Motor command and clipped delivery tested separately |
| keeper | distribute | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | Motor command and clipped delivery tested separately |
| tackling | upper | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 39/39 commands |
| tackling | lower | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 39/39 commands |
| tackling | hip | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 39/39 commands at requested site, lowered |
| tackling | arm | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 39/39 commands at requested site, upright |
| tackling | wrist | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 39/39 commands at requested site, upright |
| tackling | thigh | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 39/39 commands at requested site, lowered |
| tackling | ankle | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 39/39 commands at requested site, lowered |
| tackling | jersey | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 39/39 commands |
| tackling | hit | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 39/39 commands |
| tackling | drag | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 39/39 commands |
| tackling | contain | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 39/39 commands |
| tackling | drive | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 39/39 commands |
| tackling | retention | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 39/39 commands matched tear verdict |
| strips | punch | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 39/39 commands obeyed security threshold, p50 loose 1/1 |
| strips | rip_strip | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 39/39 commands obeyed security threshold, p50 loose 1/1 |
| evasion | escape | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 39/39 commands matched overload verdict |
| evasion | descent | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 39/39 commands |
| blocking | engage | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 336/336 commands |
| blocking | sustain | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | PASS -> PASS | 514/1024 retained past 2500 ms |
| blocking | steer | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 336/336 commands |
| blocking | rip | FAIL -> FAIL | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 186/336 commands cleared against a resisting set |
| blocking | swim | FAIL -> FAIL | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 187/336 commands cleared against a resisting set |
| blocking | refit | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 336/336 commands |
| evasion | juke | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | FAIL -> PASS | FAIL -> FAIL | Escapes of 36 by technique 24 24 24 |
| evasion | spin | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | PASS -> FAIL | Escapes of 36 by technique 24 24 24 |
| evasion | hurdle | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | FAIL -> PASS | Escapes of 36 by technique 0 2 6 |
| evasion | stiff_arm | PASS -> PASS | PASS -> PASS | PASS -> PASS | PASS -> PASS | FAIL -> FAIL | Escapes of 36 by technique 30 30 30 |
| evasion | truck | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | FAIL -> FAIL | Escapes of 36 by technique 0 0 0 |
| physics | collision | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 45/45 commands |
| physics | fall | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 45/45 commands |
| physics | avoidance | PASS -> PASS | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | PASS -> PASS | NOT POSSIBLE -> NOT POSSIBLE | 45/45 commands cleared stationary obstacle |

## Proposals for review

Replay the missed live throws with paired nominal and observed receiver paths. Separate approach divergence from grip outcomes on the 27 approach misses. Profile the visible fixture after initialization separately before changing the search.
