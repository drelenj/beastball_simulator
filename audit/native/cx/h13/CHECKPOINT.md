# OWNER BRIEFING

1. **Accomplished.** IMPLEMENTED and TESTED rounded cuts, opening-time reads, one-on-one cover, a private defensive call and a pooled reception forecast. The paired tests include 960 starts for each real-card condition.
2. **What works now.** Defenders protect the deep path far more often. The isolated breaking routes made all 840 windows. The curl nearly stops while the slant, post and crosses carry speed.
3. **Unproven or failed.** The call allowed 265 goals after a catch against 253 without it. The share converting after a catch fell, but the defence allowed 61 more starts with a catch. Windows and reads lost value against routes alone. Forecast bands and defended route timing missed.
4. **Blocking.** Staying between a runner and the goal frequently leaves him outside arm reach. The call changed what defenders did, but did not establish that they prevent more scores.
5. **Recommended action.** Review the first separation at the catch and the eyes and footwork immediately after it before changing any valuations. Keep the paired controls and the frozen H11 build.

## Evidence and verdicts

Base `6900b3f6b`. Evaluation engine `8e0a5f8a`. Additional mirrored responsibility tests at `d7558725`. The score here follows both runs and catches to the whistle. Arm a supplies routes only. Arm c supplies routes, windows and ordered reads. “Called” always refers to the defence.

| Check | Verdict | Evidence |
|---|---|---|
| Clock within 10% of best plus margin | PASS | All eight card windows use that clock exactly. |
| Breaking routes within 1 m and 0.3 s on at least 90% | FAIL against active defence | 1,428/1,680 with the call and 1,303/1,680 without. Isolated 840/840. |
| Half entry speed on slant, both crosses, post | PASS | Minimum retained 88.8% across these routes. |
| CV1 go and post, 3 and 6 m, 95% lower bound positive | PASS pooled across the rating sweep | Lowest lower bound +49.1 pp. No claim that every individual rating cleared it. |
| Goals after a catch decline, interval below zero | FAIL | Arm c +12 in 960. Conditional rate difference −5.63 pp, interval −12.14 to +0.87. |
| First read thrown to | PASS | All four cards. Only 1/235 on cross-over. |
| Forecast within 10 pp overall and in every eligible decile | FAIL | Both real arms within 10 overall, multiple decile failures. Jogging also failed overall. |
| Passing regressions explained | FAIL on team catches | Intended catches within 3 pp throughout. The control does not attribute both larger team changes to better cover. |
| TL1, TL2S, T2 within 5 pp and solo 400 | PASS | −1.49, +2.98, −2.50 pp and 400/400. |
| CPU at most 1.25× H12 | PASS | Base 1.024×, front 1.011×. |
| Evidence boundary | PASS | 1,406,852 mirrored evaluations across the [test bank](twins.csv). |
| Local tests | PASS | 12/12 Release CTests, standards scan 327 sourced entries. |

### PL3 outcomes

**Drill caveat.** The inherited sack log counts credited tackles when the original handler ends behind the line, including plays after a completed pass. “Before pass” below requires zero pass releases as well. The held-ball controls deliberately end at five seconds or an earlier whistle and are excluded from scoring. Each score row has 960 starts. Catch counts include subsequent passes. “Caught plays” counts starts with any team reception once.

| Build and arm | EP/start | Throws | Intended | Team | Caught plays | Goals after catch | Runs | Sack log | Before pass | All goals |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Frozen H11 a | 2.954 | 1,017 | 726 | 743 | 714 | 548 | 26 | 8 | 0 | 553 |
| H13 a, no call | 1.213 | 968 | 491 | 535 | 524 | 296 | 29 | 27 | 0 | 297 |
| H13 c, no call | 0.927 | 944 | 392 | 409 | 404 | 253 | 32 | 23 | 0 | 264 |
| H13 a, called | 1.391 | 973 | 581 | 619 | 611 | 307 | 8 | 52 | 0 | 307 |
| H13 c, called | 1.043 | 951 | 454 | 470 | 465 | 265 | 16 | 43 | 3 | 271 |

Against no call, arm c gained 1.25 pp in goals after a catch per start (95% interval −2.29 to +4.79). Arm a gained 1.15 pp (−2.85 to +5.14). Conditional on a caught play, c fell from 62.62% to 56.99% and a from 56.49% to 50.25% (a difference −6.24 pp, −12.07 to −0.42). [Conditional ratios](conversion.csv) use paired influence functions and different sets of caught plays. They cannot isolate what happens after the same catch.

| H13 c comparison | EP/start difference [95%] | Intended catches/start difference [95%] |
|---|---:|---:|
| Called against called H13 a | −0.348 [−0.616, −0.081] | −0.132 [−0.174, −0.091] |
| Called against frozen H11 a | −1.911 [−2.235, −1.588] | −0.283 [−0.331, −0.236] |
| No call against no-call H13 a | −0.287 [−0.567, −0.006] | −0.103 [−0.144, −0.062] |
| No call against frozen H11 a | −2.028 [−2.343, −1.712] | −0.348 [−0.393, −0.303] |

The older build differs in offence, defence and schedule. The same-build pairs isolate the combined windows and reads. No score or catch target was fitted.

### Assignments and reads

The rush follows the believed snap carrier. The two marks use the same depth solver as CV1. The deep defender protects the deepest projected route and shades toward its lane. He can help when he believes a man has cleared the other defenders. Delivered flight cues and possession evidence release the assignments. The offence sees the movements. With c, the deep player was stationary or moving toward his own goal on 949/951 throws with the call and 504/944 without. The rusher's recorded partner was the passer on 941/951 against 41/944. These are partner and velocity measurements, not counts of sacks or saves.

| Card, H13 c called | Concept | First by time | To first / initial throws | Median release s | Later higher EP / both available |
|---|---|---|---:|---:|---:|
| Slant-go | Slant | Slant | 38/239 | 1.174 | 199/239 |
| Out-dig | Out | Out | 126/228 | 1.399 | 93/226 |
| Curl-post | Curl | Post | 231/234 | 1.220 | 3/234 |
| Cross-over | Short cross | Short cross | 1/235 | 1.144 | 234/235 |

The longer cross led by a median 0.709 EP at the last logged pre-release decision. Only three initial throws on curl-post targeted the curl. Of 936 initial throws, 922 left before the first window opened. A release before opening can still arrive during the window. No timing or read preference was added to change that distribution.

### Held-ball timing

The gate counts a hit at any step within ±0.3 s of opening with centre gap at most 1 m, including obstructed routes. A whistle before opening is a failure. The diagnostic clean subset also requires no observed obstruction or avoidance. With the call 1,134/1,145 clean breaks hit. Without the call 901/917 hit. The long cross made 136/240 against the call, 66/240 without and 120/120 with the defenders parked away. The post made 152/240, 167/240 and 120/120. The go is straight and excluded from the break gate. It made just 105/240 with the call. Full counts including early stops appear in [windows.csv](windows.csv).

### Forecast and regression limits

| Evaluation | Throws | Believed % | Intended caught % | Deciles outside 10 pp with n ≥ 40 |
|---|---:|---:|---:|---|
| Called a | 973 | 58.08 | 59.71 | 0, 1, 3 |
| Called c | 951 | 50.79 | 47.74 | 0, 3, 4, 5 |
| No call a | 968 | 60.61 | 50.72 | 0, 5, 6, 7 |
| No call c | 944 | 51.34 | 41.53 | 0, 3, 5, 6 |
| Jogging c | 481 | 80.12 | 93.76 | 7 |
| Open 3v2 | 821 | 58.70 | 51.04 | 6 |

Decile 0 means below 10%. On called a it contained 84 passes at a mean 1.65% forecast but 37 catches. On called c it contained 112 at 1.73% with 34 catches. These are outcomes outside the fit.

| Starts with a team catch | H12 | H13 fit, H12 marks | H13 | H13 change pp |
|---|---:|---:|---:|---:|
| Jogging /480 | 452 | 453 | 451 | −0.21 |
| Open 3v2 /960 | 435 | 450 | 467 | +3.33 |
| PL2 /288 | 238 | 233 | 229 | −3.13 |

Open play added 15 team-catch starts before the marking change and another 17 with it. PL2 lost five before the marking change and four more with it. The full PL2 loss cannot be credited to cover. PL1 stayed 264/288, standing stayed 927/960. The three CPU trials used 20 simulated seconds and 1,540 decisions each. Median process seconds went from 7.122 to 7.293 on base and 16.222 to 16.397 on front.
## Test design and reproduction

- The [bank workflow](../../../../.github/workflows/cxh13.yml) runs [h13.sh](../../../../engine/tests/human/h13.sh). Training starts are 55,000,000 + 100,000 × i + 1…24 for i from 0 to 19. The separate paired bank uses 60,000,000 + 100,000 × i with 1…24 and 10,001…10,024. Each real card has 240 starts split equally by side. Both PL3 controls carry runs and catches to the whistle with `CX_PLAY_ON=1`.
- The [frozen bank](https://github.com/drelenj/beastball_simulator/actions/runs/51788244412) runs 5cc887062 for H11 routes only. Only the lead's play-through judge and logs from 6900b3f6b were applied. H12 regression baselines use 6900b3f6b. Frozen H11 was built before the H13 engine edits.
- [Training](https://github.com/drelenj/beastball_simulator/actions/runs/51790140067) uses b7c368c8, [evaluation](https://github.com/drelenj/beastball_simulator/actions/runs/51791201457) uses 8e0a5f8a, and the [mark control](https://github.com/drelenj/beastball_simulator/actions/runs/51791566081) replaces only the H13 lane target and mark servo in a temporary build. It retains the new forecast. The matched live 3v2 regression keeps the existing PL2 stop on first resolution. No PL3 whistle rule was applied to PL2.
- The engine changes are in the cut planner and route motor, man coverage, private assignments and the reception forecast. The Python simulator, physical standards, voice, throwing, ball and grip laws are unchanged. No receiver or defender reads the other side's plan. The offence twin swaps out the defence's private jobs while rebuilding its view. The defence twin reverses the passer's private progression. The two decisions and menus must agree.
- [By start](by_start.csv), [counts](scores.csv), [paired differences](paired.csv), [read order](reads.csv), [positions](coverage.csv), [timing](windows.csv), [forecast](forecast.csv), [regressions](regression.csv), [CPU](cpu.csv). Paired differences are current minus reference. Intervals are mean ± 1.96 sample SE of the per-seed differences, except CV1 where the two discordant proportions use simultaneous 97.5% Wilson bounds. Percentages with plus or minus differences use percentage points.
- Unpack the sample artifacts together. Run `python engine/tests/human/h13_fit.py ROOT/fit ROOT/train.csv training.csv >model.txt` with one BLAS thread. Run `python engine/tests/human/h13_report.py ROOT audit/native/cx/h13` after putting timing trials in ROOT/speed. CV1 uses the 21e1ab1f executable and the H13 executable with `CX_CARDS=real cx_decide engine/rules/section13.txt engine/rules/epv-v2.txt OUT CV1`, with CX_GRID set to audit/native/cx/human/grid.csv. Use ROOT/before and ROOT/after for OUT, then `python engine/tests/human/h13_cv.py ROOT audit/native/cx/h13`.

## Cuts and isolated cover

A single motor search minimizes the time to enter the half-metre window disk after passing within half a metre of the vertex. The 1 ms steps use that runner's acceleration, traction, braking, turn and gait limits. The search samples turn-in and entry speed on a 12-division grid, then refines around the best feasible pair three times. The card and the runner use the same solution. Best means the best sampled feasible path. The clock adds the runner's reaction and sensing delay, 270 ms here. The route motor can still depart for a real obstruction or a play on the ball.

| Route | H13 solver s | Window s | Peak in m/s | Minimum m/s | Retained |
|---|---:|---:|---:|---:|---:|
| Slant | 1.985 | 2.255 | 5.84 | 5.84 | 100% |
| Go | 2.468 | 2.738 | — | — | Straight |
| Out | 2.107 | 2.377 | 5.46 | 3.58 | 66% |
| Dig | 3.061 | 3.331 | 7.02 | 3.57 | 51% |
| Post | 2.700 | 2.970 | 7.27 | 7.27 | 100% |
| Curl | 2.771 | 3.041 | 6.86 | 0.006 | 0.09% |
| Long cross | 2.934 | 3.204 | 7.26 | 6.44 | 89% |
| Short cross | 2.045 | 2.315 | 5.25 | 5.25 | 100% |

Both sides in [cuts.csv](cuts.csv). The minimum starts at first braking or turn-in and extends through the opening. All eight clocks equal solver time plus the margin. The moving long cross came within 0.50006 m at the vertex, 0.06 mm outside the planner disk in execution. Reads follow opening times. The curl remains the concept on curl-post even though the post opens 71 ms earlier.

CV1 uses the same rounded route commands on both sides of each pairing. It isolates marking without tackling, route knowledge, ball pursuit or physical interference. The compulsory match ball is parked and stripped from the sensory queue. Only the defender's ratings change. The H12 servo can close past its man before he accelerates. H13 estimates how much depth the marked runner could gain against a reaction, turn and acceleration from the defender's current gait. Both the depth and velocity of that boundary feed the motor. The runner's head turn depends on when he passes his man. Paired window gaps differed by at most 1.86 mm. Corner distance, entry speed and minimum speed were identical.

| Route | Start m | H12 goal side /144 | H13 goal side /144 | Gain 95% interval pp | H12 mean gap m | H13 mean gap m | H13 in reach |
|---|---:|---:|---:|---:|---:|---:|---:|
| Go | 3 | 0 | 89 | +49.1 to +70.3 | 15.07 | 1.07 | 42 |
| Go | 6 | 0 | 144 | +93.3 to +100 | 15.74 | 1.85 | 5 |
| Post | 3 | 0 | 91 | +50.5 to +71.7 | 15.13 | 2.32 | 4 |
| Post | 6 | 0 | 142 | +90.9 to +99.7 | 16.18 | 2.71 | 0 |

A depth win means the defender's centre is at least as far downfield at the opening. A reach win requires centre separation within his standing reach above shoulder height. Neither measures a catch. [All ratings, routes and cushions](cv1.csv) and [2,592 matched pairs](cv1_pairs.csv) show both outcomes. Out, dig, slant and curl produced zero reach wins. The deep edge protects against a straight run and leaves room underneath.

## Forecast fit

The [pooled training table](training.csv) covers 2,759 throws on 2,880 starts. The only labels are pursuit or presenting a hand, then first hand contact. A dropped ball touching the intended hand still counts. Keys are seed and release time within an arm. All variants of a seed stay in the same fold. The fit adds a known-route indicator, flight time in seconds and its interaction with window alignment to H12's predictors. It uses the same coefficients for both sides, both controls and all cards. There is no label for the drill or for completion.

Five-fold first-hand Brier error was 0.2238 without the time terms and 0.2180 with them. The no-call routes-only arm got worse, from 0.2833 to 0.2934. The pooled attempt rate was 97.83% against 97.85% predicted. First hand was 56.87% against 56.54%. These aggregate training results cannot establish calibration on unseen starts.

## Verification and proposals

[Linux and Windows CI](https://github.com/drelenj/beastball_simulator/actions/runs/51791831799) passed on d7558725, including the mirrored assignment probes. [Evaluation CI](https://github.com/drelenj/beastball_simulator/actions/runs/51791201430) passed separately. The final executable reproduced the CV1 raw table byte for byte. The checkpoint adds evidence and Python report tooling only.

**Proposals for review**

1. Replay identical launches with and without the two marks to separate space conceded by defending depth from the passer changing his choice. Keep the defensive call and marking law as separate controls.
2. For the low forecast decile, compare first touch against the survival and reach terms on the same flight. The training fit observes first hands. It cannot correct a hard upper bound that incorrectly rules out those hands.
3. Inspect the long cross at the first obstruction and the post at its plant. Use the parked-defender paths as the motor reference. Do not infer a new timetable from caught passes.
