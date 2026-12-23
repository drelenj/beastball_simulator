# CX-H6 measurement notes

## Scope

The base is the lead's CX-H5 final at 1b9d546600c8fc4a2bc35bd28e019a167366e6f8. Review of the four commits following 1aef7b1b2 found no blocking defect. In 85186844 a fall ends the evasion before another hurdle takeoff. In e94cde13 an approach draws the tackler's own placement error. In c286eb41 the high-confidence plain goal paths share a judgement draw. In 1b9d5466 the regression requires a fresh step error and the checkpoint records the evidence. [Base CI](https://github.com/drelenj/beastball_simulator/actions/runs/51200131542) passed on both platforms.

## Why divide the work

The two 65-start H5 traces in diagnosis.csv match the lead's dodge records for ending and duration. losses.csv contains the first 20 outright goals in each trace. Positive y is toward increasing field y. The measurement instant is D1's closest approach to the runner. D1 and D2 always denote starting identities B:00 and B:01, even after their responsibilities change. The bearing angle is measured at the runner. Between means opposite signs of the two defenders' relative y coordinates. The escape label describes the runner at that instant.

| H5 goals sampled | w = 1 | w = 2 |
|---|---:|---:|
| Starts |20|20|
| Median separation at D1 closest, m |5.783|3.745|
| Median angle, degrees |63.517|29.562|
| Median minimum separation over the play, m |1.865|1.285|
| D1 committed first |13|14|
| D2 committed first |7|6|
| Both committed at some point |20|20|
| First commitments within 500 ms |7|5|
| Defender collision plays |1|3|
| Engaged teammate block |0|0|
| Neither touched runner |16|18|
| Between / outside toward +y / outside toward −y |10 / 3 / 7|2 / 8 / 10|

Both defenders frequently pursued the same threat without closing its escape. In H5 the carrier-target price suppressed the duplicate-pursuit adjustment, and Chase, Contain and Finish all used the same closing servo. Direct collisions account for few of the traced losses. The narrow approach and outside escapes were most apparent at w = 2. This is a loss sample, so its proportions do not estimate frequencies among all starts.

## Implemented decision

* Each field defender races himself and his own delivered active field teammate tracks to the believed carrier. Project forward under the existing run law while retaining the current cut for the look-ahead. Bracket the first encounter up to the defender's depth, refine to a motor tick and account for any uncovered distance at that passage. A whole-run binary search was unsafe because the runner can leave reach again. Intermediate replay 90002 showed a cover target at x = 100 while the runner was near x = 25. A crossing regression now checks the near encounter.
* Compare local estimates in motor ticks. In a tie the nearer man to the defending goal covers, with stable ID for coincident estimates. Only a defender with exactly one eligible earlier teammate gets the second job. The first man and the rest retain their H5 menus. Different observations can produce two first men.
* For the second man, the carrier-directed option is Help. From the projected meeting, take the side opposite the first man's approach. Price escape outside his reach plus the runner's lateral travel during sensing and response. Compare two goal-side points allowing response alone or response plus one cadence. Both use the existing breakaway race with the first man's stopping chance, the other perceived defenders and the second man's reachable position. The motor budgets stopping distance and looks at the runner. No tackle, grip, catch, runner, race or quality parameters changed.
* An observed low posture, passage goal-side or separation after apparent reach wakes cover immediately. The view has no authoritative teammate grip event. The defender infers a lost grip from opening separation after a within-reach observation. An unseen loss can delay the change. No shared assignment or hidden input. Tests cover silence, mirrors, fall, separation, passage, third defender and swapped hidden truth.

## Paired trials

Each dodge cell uses 200 seeds 90001–90200, with identical geometry draws restarted for each condition. TL1, TL2 and TL2S use seeds 80001–80336. TL2 retains its level geometry. TL2S adds 8 m beyond TL1's D1, with 168 central and 84 starts toward each side at 10 m. TL1 and TL2S share the seven first-defender gaps 10–40 m, 48 repeats each. All live ladder ratings are 0.70. Dodge uses 0.80. T2 uses 81001–81360, passes 83001–83960, solo the existing 400-start grid. Scripted runner decisions record the drill command, with no invented alternatives.

* Paired difference is the mean of each seed's tackle indicator with two minus with one. The two-sided 95% interval uses 1.96 times the sample standard error of those signed differences. Plus and minus count discordant pairs. Only TL2S pairs with TL1. Level TL2 has different first-defender geometry.
* Gains are final runner x minus start x. Forward speed is mean play-level signed gain per elapsed second. First contact averages first runner–defender touches over contacted plays only. Back means any negative forward velocity. Out counts all line exits and cannot establish intent. Back or out is the union.
* Overlap counts plays with both defenders in Finish at the same time, even after an earlier attempt. Together measures their first Finish choices within 500 ms. A collision play has positive defender–defender impulse. Impulse runs count consecutive runs of nonzero impulse samples. Both measures exclude unforced proximity. Credit uses tackle-event IDs. After miss means D1 had already been passed without an active hold before D2's first contact and D1 did not share credit. The other D2 credits include jointly credited stops. Shared hold means both had active grips simultaneously on a play ending in a tackle.
* holds.csv separates uninterrupted TL1 holds. For a one-handed episode classify a trunk turned away throughout first, then inadequate shoulder-to-legal-capsule reach throughout, then a lateral miss if dropping only the torso-frame lateral component would close the gap. Late is the residual where possible reach never became hand contact before release. This gives a geometric diagnosis. It cannot prove a different command would succeed. Gaps in two-handed episodes refer to any preceding one-arm phase, zero when absent. In trials.csv.gz, −1 marks absent timestamps, ±1e6 unmeasured extrema and pair-only geometry is inapplicable for single defenders.
* The CPU comparison is three alternating pairs of 4 simulated seconds per fixture on one thread. Use process CPU excluding startup. Concurrent work makes wall time unsuitable. Regressions compare the same seed rows against CX-H5 final. The withdrawn independence figures have no role in scoring.

## Reproduction

Use Release builds. Build the baseline with the H6 test observers at a5a59673 and unchanged H5 engine sources. Run from the repository root, with fresh output directories.

```sh
bash engine/tests/human/h6_run.sh "$BASE_BIN" "$OUT/base" TL1 TL2 TL2S dodge T2 solo PL1
CLIPS=1 bash engine/tests/human/h6_run.sh "$H6_BIN" "$OUT/paired" TL1 TL2 TL2S dodge T2 solo PL1
python engine/tests/human/h6_report.py "$OUT/base" "$OUT/paired" "$OUT/report"
python engine/tests/human/h6_clips.py "$OUT/paired" "$OUT/report"
```

For the initial trace use CX_TRACE_H5=1, CX_FRESH=0 and the baseline cx_decide ladder dodge command. The fresh observer ignores the historical gap placeholder in TL1 and TL2 and uses cases.csv. To include CPU rows, run cx_minute with section13.txt, epv-v2.txt, output path, base or front, and 2 repeats. Put the CSVs in OUT/perf with names {v0,b}-{base,front}-{1,2,3}.csv for H5 and H6 respectively.

The logs include scripted Carry directions at the dodger's actual 100 ms command times. To include the expiry outside the first 30 replay seeds, set CX_FRESH=90000 and CX_REPLAY to the same dodge clip folder and call the decision binary with ladder dodge 1084. The single-play replay reproduced the original outcome row exactly.

## TL1 spare arm, diagnostic only

The fresh 336 starts produced 145 plays with at least one hold. Of those, 44 reached two hands (30.3%). Counting each acquisition separately gives 44 of 159 holds (27.7%). No grip parameters or motor paths changed.

| Episode class | Episodes | Median duration, ms | Median smallest unclosed second-hand gap, cm |
|---|---:|---:|---:|
| Both hands |44|432|closed|
| Lateral offset |100|98.5|4.95|
| Late or unresolved placement |14|94|5.59|
| Insufficient reach |1|94|15.03|
| Trunk turned away throughout |0|—|—|

## Expiry

On w = 2 seed 90084 the runner reversed and circled. D1 got a hold at 8.194 s. D2 never touched the runner. At the 25 s drill expiry the runner had gained 39.66 m, still moving near 9 m/s with both defenders behind him. This fails the no-expiry gate. The replay is in dodge.zip. There was no suspended fall or stationary runner on that play.
