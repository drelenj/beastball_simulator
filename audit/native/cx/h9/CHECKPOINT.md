# CX-H9 · Match ball and pass forecasts

## Owner briefing

1. **Accomplished.** The match ball, new reference files, movement estimates and decision repairs are IMPLEMENTED and TESTED. The passing drill had two faults. It could erase every action, and it could count the release itself as a bounce.
2. **What works now.** All 1,152 fresh PL1 starts produced throws. Called runners at 5 m secured 89/96, up from 64/96. All three route averages met the forecast tolerance.
3. **Unproven.** Fewer open passes went untouched, but the evidence for a reduction from behaviour alone falls just short of 95% confidence. Forecasts remain too high in open play and on the free 5 m run.
4. **Blocking.** The open target caught 152 of 397 throws (38.3%). The forecast was 84.9%. Even counting the other teammate's 71 catches gives only 56.2%.
5. **Recommendation.** Review competing routes and first contact on the same launches before using the open-play forecasts. Leave the throw and catch laws fixed.

## Controls and gates

The comparison is against **f1ed3946**, the isolated match-ball build. The engine tested was **937be661**. Both use the same ball. The earlier H8 ball is used only for the requested reproduction. The paired rows count outcomes per start, including non-throws. Forecast calibration uses target catches per throw. All intervals are paired mean differences ± 1.96 sample standard errors, one difference per seed. Positive means more events in H9.

| Fresh test | Ball only | H9 | Change in percentage points [95% interval] | Verdict |
|---|---:|---:|---:|---|
| Open untouched / 480 |126|103|−4.79 [−8.88, −0.71]|PASS|
| Open untouched, release judge corrected / 480 |122|103|−3.96 [−7.97, +0.05]|Inconclusive sensitivity check|
| Open forecast / target caught |61.4 / 39.5%|84.9 / 38.3%|H9 gap +46.6|FAIL|
| Called 5 m / 96 |64|89|+26.04 [+15.89, +36.20]|PASS|
| Remaining PL1 / 1,056 |893|975|+7.77 [+5.22, +10.31]|PASS|
| Standing bank / 960 |916|935|+1.98 [+0.47, +3.49]|PASS|
| TL1 tackles / 336 |172|231|+17.56 [+11.64, +23.48]|PASS|
| T2 tackles / 360 |342|342|0|PASS|
| TL2S tackles / 336 |226|252|+7.74 [+1.50, +13.98]|PASS|
| Solo goals / 400 |400|400|0|PASS|
| CPU base, median seconds / 20 simulated |6.642|6.484|0.976×|PASS|
| CPU front, median seconds / 20 simulated |14.989|15.101|1.007×|PASS|

See [paired starts](paired.csv), [all endings](endings.csv), [CPU trials](cpu.csv) and [counts, probabilities and expiries](sample.csv). In PL1 the control secured 957/1,089 throws with 63 clock expiries. H9 secured 1,064/1,152. Only 88 ended loose. In the remaining PL1 cells the thrown-only comparison is 893/993 against 975/1,056.

[Linux and Windows](https://github.com/drelenj/beastball_simulator/actions/runs/51512755930) passed 13/13 CTests each, including the bindings. Local Release without bindings passed 12/12. [Paired trials](https://github.com/drelenj/beastball_simulator/actions/runs/51512755941) passed after a retry of one artifact download. The standards scan and reference checks passed. No Python simulator or Python reference changed.

## Part 0 · Ball first

The diameter changed from .188 m to .200 m (limits .197–.203 m). Mass remains .450 kg (.425–.475 kg). The larger area and spin radius feed the existing laws. No cover credit, grip, error, drag coefficient, bounce, friction, roll or physical standards changed. A search for .188, .094 and .162 found no copied dimension requiring a runtime edit outside section 13. The old .162 m catch window is a derived value, retained in historical evidence. The new two-hand window in the traces is .168 m. Rulebook 2.1 and standard 1.2 are archived with the references in the same commit.

| Physical check | H8 | Match ball |
|---|---:|---:|
| 20 m at 23.5 m/s, seconds / arrival m/s / curve m |0.95144 / 19.810 / 0.974|0.96434 / 19.353 / 1.185|
| 20 m at 30 m/s, same units |0.73638 / 25.119 / 0.750|0.74594 / 24.523 / 0.911|
| Standing carry, 0.70 power, m |31.00|29.95|
| Air direct, secured / reachable |18700/19608|18680/19621|
| Air loft, secured / reachable |17828/18784|17823/18811|
| Both, window / secured / reachable |36881 / 36528 / 38392|36832 / 36503 / 38432|
| Keeper saves / attempts, pooled grid |13211/33200|13653/33040|

[Flight](ball/flights.csv), [air](ball/air.csv), [Keeper](ball/keeper.csv), [certification](ball/certification.csv). Keeper totals use the respective feasible grids. Four evidence rows changed, the three air rows and standing overhand (422 / 892 to 422 / 889 of 1,024). All 94 action verdict rows retained their previous statuses, including prior failures.

| Reproduction | H8 | Ball only | H9 |
|---|---:|---:|---:|
| PL1, 920000–950000 blocks, targets / 288 |249|235|267|
| TL1 tackles / 336 |177|179|230|
| PL2 targets / 288 |211|208|210|
| Solo goals / 400 |400|400|400|

All [14 expiries](expired.csv) started at 20 m, 13 called and one free. The runner's projection displaced shorter targets and the four leads exceeded available range. The exercise then deleted non-passes. The control logged zero options through 100–101 reads, so there was no choice to wait. When no lead survives, the search now tries the runner's braking point after his visual response. The exercise restores ground options if still empty. No throw is forced. H9 ended those starts with 12 catches and two loose balls.

## Part 1 · Forecast

[Separate response bank](fit.csv) with 576 PL1 and 192 open starts. We counted an active Meet after release with velocity toward the meeting or palms presented, sampled every 20 ms. No catch label enters the fit. Of 702 launches, unassigned movement was 244/250 (97.6%, previously 74.4%) and assigned movement 437/452 (96.7%, previously 83.3%). Route assignment here includes the stationary job. With no competing outlet all 547 moved or presented. With another outlet, heard calls gave 38/38 unassigned and 53/53 assigned, unheard calls 14/20 and 29/44. These are sample frequencies, including small perfect cells. At decision time the athlete mixes them using predicted audibility, without a receipt.

The [perpendicular displacement fit](displacement.csv) estimates position and velocity spread and covariance at release among responders. Single and competing outlets had position SD 0.239 and 1.398 m and velocity SD 0.235 and 1.522 m/s. The forecast propagates those errors to response, avoiding double counting the track prior. Braking distance no longer counts as sideways recovery.

A steep flight shifts the crossing along the ground. The new height test projects the displacement the runner can cover after sight onto the flight normal, separately for either error direction. It also checks the race after the warning or visual response. No arc bonus. In the full-power diagnostic, selected lobs changed from 25.6% forecast and 141/183 caught (77.0%) to 90.4% and 70/80 (87.5%). Selection changed, so this is not a fixed-launch comparison.

[Other columns](prior_check.csv) retain the old fit. In the separate open bank, commitment was 527/2927 (18.0%, stored 4.0% in this start band), strips 0/527 commitments (stored 25.9%). Deep carry tackle and strip counts were 18 and 0 of 116 (stored 7.2% and 4.0%), near 0 and 0 of 35 (13.1% and 6.0%). Those priors are stale for this exercise. It supplies neither a near-start commitment estimate nor a shot sample for save rates. It cannot replace a league-wide fit for these columns.

### Fresh calibration by route and distance

Each entry is forecast % / caught %, 96 starts per distance per route, all released. Each route is within ten points.

| Route |5 m|10 m|15 m|20 m|All|
|---|---:|---:|---:|---:|---:|
| Standing |96.6 / 97.9|97.0 / 96.9|92.1 / 100|90.9 / 97.9|94.2 / 98.2|
| Free |97.4 / 75.0|93.8 / 83.3|90.2 / 92.7|88.0 / 95.8|92.4 / 86.7|
| Called |98.2 / 92.7|93.9 / 95.8|89.8 / 90.6|85.0 / 89.6|91.7 / 92.2|

The free 5 m cell regressed from 88 to 72 catches. All [24 misses](free5.csv) were warned before release and had a feasible point in the path audit. Fourteen went untouched, eight struck the body first and two touched hands. Six first sightings came at least 300 ms after launch and one never arrived. The forecast credited reachable space and movement without adequately allowing for failure to present hands there. This is the only final PL1 cell over 15 points out.

## Part 2 · Short called passes

[Four requested traces](short.csv). The H8 receiver heard every warning. At issue was the path from warning to hand placement. The runner treated the announced palm point as a body destination before sight, then tried to get there early even if his current stride sufficed. A late observation could also clear a stroke after the revision deadline. The motor offsets the shoulders using the believed bearing, preserves the pace of an already reachable arrival and keeps the last usable stroke. A stationary athlete already in reach stays set.

| Seed | H8 nearest palm gap, m | H8 first outcome | Ball only | H9 |
|---|---:|---|---|---|
|920003|0.238|untouched|caught|caught|
|920027|0.422|untouched|untouched|body first|
|920039|0.027|hand deflection|deflection|deflection|
|850003|0.425|untouched|caught|caught|

These examples do not establish a repair by themselves. Two improved with the ball alone and two still miss. On the original two H8 banks, calls at zero were caught 3/15 versus 22/33 later. On the fresh controls the split was 31/51 versus 33/45. H9 reached 52/56 versus 37/40. [Call times](calls.csv) can change with the decision, so the paired test uses all starts.

## Part 3 · Open 3v2

The first measurement fault was in the drill. A downward velocity while carrying and a rising launch could satisfy the bounce test across a change of possession state. The judge now saves vertical speed just after release. For the sensitivity check only, we replayed zero-duration launches on the unchanged ball build with just this judge repair. The analysis asserts matching time, distance, arc, position, velocity and spin and uses the original forecast. Of nine such starts on the fresh bank, eight were counted untouched. Correcting the judge removes four untouched outcomes overall.

[Every untouched pass](untouched.csv) and [counts by receipt](causes.csv). The diagnostic reproduces 81 target catches of 189 H8 throws, 96 loose, 60 untouched. Rows below are mutually exclusive. No sight or warning means unaware. A changed steering command on removing opponent tracks indicates an opponent affected the path, without proving he caused the miss. A negative best time margin indicates a physical shortfall. For a feasible meeting we distinguish a different decision from an attempted meeting the receiver did not reach. Choice is sampled at the last 20 ms record before planned arrival or end of flight, whichever comes first.

| Untouched reason | Original H8 240 | Ball 480 | Judge corrected 480 | H9 480 |
|---|---:|---:|---:|---:|
| Spurious release tick |5|8|0|0|
| Unaware |0|0|0|0|
| Knew, other choice |20|44|44|21|
| Could not reach, no feasible point |17|36|39|28|
| Could not get there despite Meet |17|34|35|45|
| Opponent affected steering |1|4|4|9|
| Total |60|126|122|103|

The largest original behavioural class was another choice. In 17/20 there was no heard call. Uncalled support still valued a second hypothetical pass from a player who had already released. It now compares with leaving the airborne ball. The scorer releases a retained meeting if a perceived opponent is more likely than not to beat it on an earlier sample. The motor respects that release. A mirrored probe checks the same booking with and without the intervening opponent. A carry now earns its running continuation with or without support. That last change applies in TL1 and TL2S too.

| Fresh starts | Throws | Target | Other teammate | Loose | Goals | Tackles | Grounded |
|---|---:|---:|---:|---:|---:|---:|---:|
| Ball only |382|151|29|202|41|56|1|
| Judge corrected |382|153|30|199|41|56|1|
| H9 |397|152|71|174|30|48|5|

The [pursuit overlap](pursuit.csv) rose from 125/382 to 242/397 throws with both receivers executing Meet at a common sample. In those 242, the target secured 93 and the teammate 63. In 119 with just the intended receiver pursuing, 59 reached the target. The model overstates target success even there. A movement probability does not describe whether the player beats the other hands or gets his own hands set. The historical 240-start diagnostic also remains weak on H9 at 76/206 target catches and 63 untouched.

## Reproduction and first trial

* Use Release builds. The [trial workflow](../../../../.github/workflows/cxh9.yml) builds the frozen control and the candidate and runs [h9_bank.sh](../../../../engine/tests/human/h9_bank.sh). Bank offsets are added to seeds, not directory names. The second trial uses +3,000,000 for fresh cells. PL1 blocks start at 4,100,000 through 4,250,000, open at 4,400,000 through 4,590,000 in 10,000 steps. Tackling starts at 4,700,000 and standing at 4,790,000. Solo is the fixed 400. The full-power diagnostic and old leader banks are separate from the gates.
* [First paired run](first/paired.csv) used offset zero. The initial engine at 3ee5ec6a lost 35/960 on standing, beyond the tolerance, and forecast 85.0% against 39.1% open. Keeping the stationary stance and replacing the lateral recovery estimate preceded the disjoint second trial. No trial outcome was used to fit the movement or displacement coefficients.
* To collect the remaining inputs, run the bank script as `bash engine/tests/human/h9_bank.sh EXE TAG TASK ROOT/old/results-0/TAG` with absolute EXE and ROOT, in each control checkout with its rules. Use aaf2b3a8 for H8 and f1ed3946 for H9. Run reproduce, short, lead, old0, old1 for both, plus lob, fit0 and fit1 for H9. The model bank is PL1 2,100,000–2,170,000 and open 2,400,000–2,470,000, eight blocks each. Merge workflow artifacts under ROOT/{old,new}/results-I/H9/TASK. Keep only one copy per task and seed.
* For ROOT/repair use f1ed3946 with the plays.cpp change from 2422c51f alone. For every open flight of zero duration in old, live and fit, repeat the exact seed under the bank environment with CX_LIVE=1, CX_H8_TRACE=1 and CX_FRESH equal to its ten-thousand block. Append the within-block index to `ladder PL2`. Write under ROOT/repair/results-1/H9/TASK/STEMSEED with stem open or training. Retain full commitment and spell logs from the 192 release-corrected training starts under ROOT/prior/BLOCK.
* Run `python engine/tests/human/h9.py ROOT` to verify the fit and write the tables. The optional local CPU trials read retest-{log0,rerun}-{base,front}-{1,2,3}.csv beside ROOT, from cx_minute with each build's rules, fixture name and 10 repeats. The medians use three runs on one machine. No Python game code enters this pipeline.

## Proposal for independent review

Replay the same open launches with the two receivers' believed meetings recorded at each sighting. Measure loss to a competing teammate separately from missing the catch window on a viable path. Check the free 5 m passes with the same procedure before another refit. No further physical change is proposed.
