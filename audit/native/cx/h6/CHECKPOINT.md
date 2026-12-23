# OWNER BRIEFING

1. **Accomplished.** Reviewed the four CX-H5 follow-ups, traced 40 two-defender losses, implemented a second defender covering the escape, and ran paired starts.
2. **What works.** The second defender can take over using his own observations. Adding him significantly increased tackles against the light dodger and in staggered live play. All four single-defender or unopposed regression tables reproduced the base.
3. **Unproven.** The medium dodger's interval includes zero. The hard dodger faced fewer tackles and gained more ground against two than against one.
4. **Blocking.** Two paired tackle gates, one distance gate and the no-expiry gate failed. The new staggered defence also made ten fewer tackles than the H5 pair on the same starts.
5. **Recommended action.** Keep H5 as the comparison build. Review the outside escape and the timing of the second defender's first contact before advancing H6.

## Evidence

**IMPLEMENTED and TESTED.** Sport gates failed. No acceptance claimed. Engine 04b27c8926bd3a88f494e3bf70234204017d29ea, final C++ observer 0d8abb1befb701ef891907a0ca86761f3d49b0b4. [H5 final CI](https://github.com/drelenj/beastball_simulator/actions/runs/51200131542) · [engine CI](https://github.com/drelenj/beastball_simulator/actions/runs/51203174450) · [observer CI](https://github.com/drelenj/beastball_simulator/actions/runs/51203640203). [Review, 40-loss counts, methods, grip episodes and reproduction](METHOD.md). No parameter changes. No Python simulator changes.

| Paired drill | Starts | H5 one tackles | H5 two tackles | H6 one tackles | H6 two tackles | H6 gained / lost tackles | H6 two minus one, pp (95% CI) | H6 one / two gain, m | Tackle / distance |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Dodge 0.5 |200|138|165|138|173|51 / 16|+17.50 [9.83, 25.17]|35.47 / 24.96|PASS / PASS|
| Dodge 1 |200|98|107|98|106|47 / 39|+4.00 [−5.09, 13.09]|48.25 / 46.84|FAIL / PASS|
| Dodge 2 |200|68|32|68|32|23 / 59|−18.00 [−26.54, −9.46]|58.25 / 62.59|FAIL / FAIL|
| TL1 / TL2S |336|156|219|156|209|112 / 59|+15.77 [8.32, 23.22]|48.23 / 39.04|PASS / PASS|

Withdrawn independent-duel references only, 178 / 151 / 96 and 239.57 of 336 using this TL1 rate. [Paired results](paired.csv) include both builds. At w = 2 D1 got credit on 40 fewer plays when D2 was present. D2 had seven credits including three shared. On 156 of the 200 two-defender starts neither defender touched the runner. Outside escapes accounted for 127 of 152 H6 goals versus 104 of 134 H5 goals.

### H6 runner and defender effects

D1 and D2 denote starting identities. D2 credits are split by a prior observable D1 miss and all other cases. The time column averages first contact over the contacted starts in parentheses. Back or out counts a play once. Collision rates count plays with a positive mutual impulse per 100. Overlap is concurrent Finish at any instant. The last column uses the half-second first-commit test.

| Drill / defenders | D1 tackles % | D2 tackles % (after / other counts) | Forward m/s | First touch s (n) | Back or out % | Tackles with both holding | Collision plays / 100 | Overlap % | Within 0.5 s % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.5 / one |69|—|6.29|2.31 (143)|5.5|—|—|—|—|
| 0.5 / two |73|18 (27 / 9)|5.81|2.48 (175)|11|0|1|73|13.5|
| 1 / one |49|—|6.60|2.43 (105)|9.5|—|—|—|—|
| 1 / two |40|16 (26 / 6)|6.29|2.78 (114)|18|0|4|68|9|
| 2 / one |34|—|6.56|2.66 (72)|22.5|—|—|—|—|
| 2 / two |14|3.5 (4 / 3)|5.14|4.17 (44)|50.5|0|5|61.5|3|
| TL1 |46.43|—|5.92|2.63 (263)|16.67|—|—|—|—|
| TL2S |50.60|11.90 (34 / 6)|5.58|2.60 (305)|23.21|0|3.57|73.81|13.10|
| TL2 level |37.80|38.10 (17 / 111)|5.52|2.48 (313)|38.69|4|26.49|93.15|38.10|

[Full metrics](cells.csv) · [Per-play observer rows](trials.csv.gz) · [TL1 holds](holds.csv). D1's credit rate rose by 4.0 and 4.17 points in light dodge and TL2S. It fell by 9 and 20 points in medium and hard dodge. TL2 retained its level geometry and has no paired gate.

### Endings and regressions

| H6 drill | n | Tackles | Goals | Side | End line | Ground without tackle | Clock |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dodge 0.5 one |200|138|62|0|0|0|0|
| Dodge 0.5 two |200|173|27|0|0|0|0|
| Dodge 1 one |200|98|101|0|0|1|0|
| Dodge 1 two |200|106|94|0|0|0|0|
| Dodge 2 one |200|68|132|0|0|0|0|
| Dodge 2 two |200|32|152|8|7|0|1|
| TL1 |336|156|167|0|4|9|0|
| TL2 level |336|194|139|0|2|1|0|
| TL2S |336|209|123|0|0|4|0|
| T2 |360|324|20|14|2|0|0|
| Solo |400|0|400|0|0|0|0|

Zero strip endings. PL1 had 728 target, 211 loose and 21 other endings in 960 starts. The one clock expiry was 90084. [Replays of dodge](dodge.zip), [level TL2](TL2.zip) and [staggered TL2S](TL2S.zip) include losses, gaze and decision logs. Twelve clips each.

| Check | H5 final | H6 | Verdict |
|---|---:|---:|---|
| TL1 tackle |156/336|156/336|PASS|
| T2 tackle |324/360|324/360|PASS|
| Pass secured |728/960|728/960|PASS|
| Solo goal |400/400|400/400|PASS|
| TL2 level tackles |210/336|194/336|report|
| CPU first fixture, median seconds |1.488|1.417|PASS, 0.952×|
| CPU front, median seconds |3.364|3.204|report, 0.952×|
| Rung N verdicts reproduced |94 actions|94 actions|PASS|

[Regression rows](regression.csv) · [CPU trials](cpu.csv). No changed plays.csv rows on the four gated regression drills. The seven H6 runs checked 167,387 decisions against hidden-state twins. Physical scan passed. No change to either numerical standards file.

## Proposal for review

Replay the hard-dodger losses using identical runner paths as a diagnostic control. Compare which far-side cut each defender could reach at the first commitment and after the first miss. Keep the live reactive runner for the performance gate.
