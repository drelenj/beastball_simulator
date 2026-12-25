# OWNER BRIEFING

1. **Accomplished.** The drill counted nine H14 and thirteen H15 tackles after intended catches as sacks. Corrected sacks are zero on both sides. I fixed that log and preserved the original flags. The paired CV1 and live trials are complete.
2. **What works.** IMPLEMENTED and TESTED five defensive foot choices with H14 motion limits. Underneath space fell by 14 cm on average and deep goal-side share rose 2.08 percentage points. The short-route rating effect grew.
3. **Unproven.** Live offence value and calibration failed their gates. Curl space increased. The comeback remains poorly defended. Shoulders added little predictive information for receivers looking ahead.
4. **Blocking.** Fewer first throws were caught, but more of those plays ended in goals. The results do not establish improved live defence.
5. **Recommended action.** Review isolated cover separately. Keep the live and forecast failures open for review. No tackling, ball or physical changes were made.

## Results

| Gate | H14 lead final | H15 | Verdict |
|---|---:|---:|---|
| Short separation, 1,728 pairs | 5.483 m | 5.344 m | PASS, change −.139 [−.183, −.096] |
| Go/post goal side | 584/864 | 602/864 | PASS, +2.08 pp |
| Short gap at .5 minus gap at .9 | .213 m | .460 m | PASS, growth .247 [.143, .352] |
| Real PL3 offence EP/start | 1.045 | 1.127 | FAIL, +.082 [−.373, .538] |
| Forecast per card and qualifying band | [H14 rows](calibration.csv) | Three real cards and one qualifying band miss | FAIL |
| Hidden route, call and hidden body twins | Base tested | Mark and deep tested | PASS |
| Standing | 924/960 | 924/960 | PASS |
| PL1 | 65/72 | 65/72 | PASS |
| PL2 | 116/144 | 119/144 | PASS |
| Jogging cards | 273/288 | 275/288 | PASS |
| TL1 | 169/336 | 170/336 | PASS |
| TL2S | 217/336 | 216/336 | PASS |
| T2 | 314/360 | 314/360 | PASS |
| Solo | 400/400 | 400/400 | PASS |
| Base CPU | 4.735 s | 4.685 s | PASS, 0.989× |
| Front CPU | 10.667 s | 10.241 s | PASS, 0.960× |

CPU is median process time for three alternating pairs of six 2 s scenes, 924 decisions each, startup excluded. The existing CPU fixtures move bodies on rails and time decisions, not full free-running motor execution. [CPU trials](cpu.csv) · [Regression endings](regressions.csv)

## Out-dig diagnosis

The original 72 starts were replayed from the 91 and 92 million banks. I discarded an initial comparison with H12 because it predates the call. The corrected frozen build is H13 final f2ed8e77c. Results below are first releases and intended first catches.

| Variant | Throws | Catches |
|---|---:|---:|
| H13 final | 71 | 67 |
| H14 earlier flight look | 71 | 67 |
| H14 straight-route reserve | 71 | 67 |
| H14 lead final | 65 | 57 |
| Same timetable, continuous movement throughout | 71 | 63 |
| Defence steps only | 66 | 62 |
| Offence steps only, no chest reading | 66 | 56 |
| Disable only passer steps | 67 | 57 |
| Disable only route runners' steps | 65 | 58 |
| Disable offensive steps during Meet | 65 | 58 |

The out opened at 2.377 s in H13 and 2.543 or 2.583 s in H14. Dig moved from 3.331 to 3.544 or 3.601 s. H14 targeted the dig 21 times against 32. There were six fewer first throws and four additional misses. Of the 14 H13 catches lost on H14, six became runs, four struck the intended body first, two touched intended hands, one touched another hand and one was untouched. Four starts went the other way. Three of H14's seven runs scored.

The loss starts with the stepped timetable and movement, before the catch attempt. Keeping the H14 schedule but removing live steps recovered six throws and six catches. That comparison still includes the other H14 changes and does not isolate the remaining four losses to the timetable alone. The single-role controls show interaction between offensive feet and cover. Neither removing steps on the passer alone nor during Meet reproduced H13. No catch change was made. [Controls](controls.csv) · [Per-start first touches](outdig.csv)

## Cover in isolation

Each route has 432 starts at cushions of 1, 3 and 6 m, both mirrors, with 24 repetitions per rating and mirror. The held-out CV1 offset was 68,000,000 (seeds starting at 121 million). Development used 63,000,000. Intervals use the mean paired difference ±1.96 sample standard errors. For the rating effect I paired .5 and .9 by route, mirror, cushion and repetition. The drill assigns different random streams to the ratings.

| Route | H14 gap m | H15 gap m | Change m |
|---|---:|---:|---:|
| Slant | 3.693 | 3.457 | −.236 |
| Out | 5.375 | 5.198 | −.177 |
| Dig | 6.006 | 5.759 | −.247 |
| Curl | 6.858 | 6.962 | +.104 |
| Go | 1.663 | 1.611 | −.052 |
| Post | 2.743 | 2.721 | −.022 |

At .5, .7 and .9 the short gaps went from 5.508, 5.646 and 5.295 m to 5.502, 5.489 and 5.042 m. Most benefit went to the .9 defender. Curl regressed by .104 m (95% interval .021 to .186). [All intervals and ratings](cv.csv).

The mark uses the delivered track and believed speed, braking and lateral capacity. The deep job picks the deepest observed man, keeps the lateral assignment and never asks to close towards the line. Momentum can still carry him that way. Assignments select the job. No private route, opponent call, starting cushion or hidden body enters the foot comparison.

The deep answer starts at the old reachable edge. The underneath answer follows observed movement and closes the gap. Redirecting lateral and negative downfield motion consumes part of the deep horizon. The two weights include the offence's live possession swing at each projected point. The deep job prioritises the back edge. Each gait is compared by squared position and velocity errors expressed in metres, allowing for support time, hip rotation, redirection and lost sight. This is an approximate motion forecast. It grants no extra acceleration.

An early version evaluated each gait at the time it reached its own speed. Standing still could win at time zero. That version gave up the deep side in 558 of 864 development starts even after correcting throttle persistence. Comparing all gaits at the same horizon reduced that to 253. The cache holds a velocity request and hip choice until a new observation, step, job or target. Drive and pace are recalculated every tick.

[CV1 requests](gaits.csv) by time tracking were hold 0.005%, pedal 35.63%, shuffle 1.16%, open 22.49% and run 40.72%. Holding almost never won. Requests include time awaiting the next support. Logging these modes reproduced the CV1 results byte for byte.

### Reversals

The .85 runner follows the supplied scripts in both mirrors. Recovery means the first matching velocity reversal. Overshoot compares peak positions along the outgoing axis, longitudinal on the return and lateral on the bend. Means exclude censored recoveries. [Reversal counts and final gaps](reversals.csv).

| Drill | Rating | H14 / H15 overrun m | H14 / H15 reversed of 48 | H14 / H15 lag ms among recoveries |
|---|---:|---:|---:|---:|
| Comeback | .5 | 6.74 / 6.59 | 1 / 4 | 1002 / 1030 |
| Comeback | .7 | 6.20 / 6.37 | 32 / 32 | 990 / 936 |
| Comeback | .9 | 5.56 / 5.53 | 48 / 48 | 822 / 773 |
| Two bends | .5 | 0 / 0 | 3 / 1 | 466 / 0 |
| Two bends | .7 | 0 / .002 | 9 / 9 | 482 / 429 |
| Two bends | .9 | .107 / .151 | 9 / 12 | 491 / 495 |

The single .5 recovery at zero lag was already moving that way. A defender may never reach the bend, so zero overshoot alone does not indicate success. The second turn at 2.103 s leaves only 527 ms of observation.

## Shoulders

I paired consecutive running plants within 1 ms of expected support duration. The first six H14 groups train and the last six test. Looking means gaze was closer to ball bearing than travel, a proxy for attention. The receiver subset requires both steps before release. [Measurements](shoulders.csv).

| Sample | Train / test | Inverse variance weight | Fitted slope | Test RMS degrees, velocity / torso / blend |
|---|---:|---:|---:|---:|
| All, gaze elsewhere | 7743 / 8987 | 11.0% | 12.1% | 8.53 / 22.45 / 7.83 |
| All, towards ball | 18890 / 20067 | 8.0% | 8.8% | 9.42 / 32.01 / 8.86 |
| Receivers, elsewhere | 786 / 772 | 6.1% | 7.7% | 4.69 / 17.21 / 4.47 |
| Receivers, towards ball | 383 / 304 | 8.4% | 12.8% | 8.95 / 21.16 / 7.34 |

The independent weight divides velocity heading MSE by the sum of both MSEs. The slope regresses next turn on shoulder offset through the origin. Both precede observer noise and ratings. The difference on receivers looking ahead was only 0.22°. Shoulder trust, learning and fake choice are unchanged.

## Live PL3

Same starts, call and reads, both sides followed to the whistle. Each pair of columns below is H14 then H15. Catches are intended on the first throw, with other team catches separate. Sacks require a credited tackle behind the line before any throw. The prior drill used the ending handler's position even after a release. The correction only affects reporting. [Original and corrected flags](plays.csv)

| Card | Starts | Throws | Intended | Other | Goals | Sacks | EP/start |
|---|---:|---:|---:|---:|---:|---:|---:|
| Slant-go | 72 | 72 / 72 | 36 / 33 | 0 / 2 | 12 / 14 | 0 / 0 | .357 / .561 |
| Out-dig | 72 | 67 / 68 | 61 / 60 | 0 / 0 | 38 / 40 | 0 / 0 | 2.965 / 2.962 |
| Curl-post | 72 | 72 / 72 | 32 / 28 | 0 / 0 | 15 / 18 | 0 / 0 | .632 / .851 |
| Cross-over | 72 | 72 / 71 | 37 / 29 | 1 / 4 | 12 / 13 | 0 / 0 | .224 / .134 |
| Total | 288 | 283 / 283 | 166 / 150 | 1 / 6 | 77 / 85 | 0 / 0 | 1.045 / 1.127 |

Goals after an intended first catch rose from 74/166 to 79/150. After other catches they rose from zero to two, and on runs from three to four. These are different surviving catches, so the split cannot by itself identify a tackle defect. The paired interval overlaps zero but the gate was on the sign. [Card totals](cards.csv) · [Paired values](value.csv)

### Forecast

The existing presentation fitter used 1,690 training throws across six conditions, labelling attempts and first hand contact only. It uses neither completion nor score. Out-of-fold mean predicted hand contact was 60.5% against 60.8% observed. [Training diagnostics](fit.csv)

All releases count here, including follow-ups. Real cards averaged 54.3% believed versus 52.2% caught on 289 throws. Errors in percentage points were +12.8 slant-go, −21.1 out-dig, −1.5 curl-post and +17.7 cross-over. The 50–60% band missed by +20.0 points (51 throws), and 60–70% by +3.6 (130). Jogging plays averaged 79.9% versus 95.5%. The 70–80% and 80–90% bands missed by −18.1 and −10.5. [Every card and band](calibration.csv)

### Verification and reproduction

Base a00dfcf25. [Base Linux and Windows](https://github.com/drelenj/beastball_simulator/actions/runs/51841489496). Local Release CTest passed 13/13 on the refitted engine. The later changes add test logs and correct the sack column. No Python simulator, references, physical standards, throw error, ball, grip or voice changes.

The H15 workflow used [before](https://github.com/drelenj/beastball_simulator/actions/runs/51841686046), [training](https://github.com/drelenj/beastball_simulator/actions/runs/51843016261), [after](https://github.com/drelenj/beastball_simulator/actions/runs/51843758489) and [corrected historical controls](https://github.com/drelenj/beastball_simulator/actions/runs/51844229497). Use the bridge controls for frozen, flight, reserve, passer and routes. Training offsets are 100,000,000 plus 100,000 per shard, evaluation offsets 105,000,000 plus 100,000 per shard. The runner script fixes each bank. Fit using engine/tests/human/h13_fit.py on train. Use h15_review.py on before and h15_tables.py on the parent with paired holdold/holdnew CV1 results, basecv for the reversal baseline, q for gait counts, and cost-{old,new}-{base,front}-{1,2,3}.csv. Reversal seeds are independent of the CV1 offset. Old reversals use the same fixture linked to the unchanged H14 engine.

## Proposals

In H16 pair the same catches from identical player states to isolate support and tackling. For the forecast, compare predicted hand arrival with observed first touch separately on each break before changing the model. Do not use aggregate completion to set the rates.
