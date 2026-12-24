# OWNER BRIEFING

1. **IMPLEMENTED and TESTED** a shared schedule for receivers, a private progression for the passer, and PL3 with mirrored starts. The main drill limitation is that the preferred target is nearly fixed by the start. A second look before commitment is rare.
2. On 960 fresh starts the intended man caught 756 with routes alone, 912 with receiver windows and 910 with the full play. The full gain was **16.04 percentage points per start**, with a paired 95% interval of **13.23 to 18.85**.
3. The windows explain the observed gain. The added reads and forecast changed which throws succeeded but showed no further net improvement. At the last window, live runners were often already playing the ball.
4. The live last-read timing gate does not clear on a literal count including those redirected runs. The no-release control passes. The old open-play forecast still has a band miss. No acceptance claimed.
5. I recommend lead review of the receiver work and a separate progression test in which the defence changes the available read after the snap. DreLen decides acceptance.

## Evidence and scope

Base `d3e2a2595`, branch `codex/cxh-11`. The [lead assessment](https://github.com/drelenj/beastball_simulator/blob/249a9817c13a4896344a7a8382853e284ee7edc3/audit/native/cx/CXH10_LEAD_REVIEW.md) preceded the work. No Python simulator or reference edits. No changes to movement limits, grip, throw error, the ball, physical standards, signal cost, range, timing or hearing. No arm reading. The two extra rates in [windows-v1](../../../../engine/rules/windows-v1.txt) are estimated from PL3 training actions and contacts.

| Test | H10 or control | H11 | Result |
|---|---:|---:|---|
| PL3 intended per 960 | 756 routes only | 910 | PASS, 184 gains and 30 losses |
| PL3 team per 960 | 756 | 910 | PASS |
| PL3 confidence, mean and bands ≥40 | 53.64% forecast vs 79.00% caught per throw | 94.60% vs 94.79% | PASS in populated bands |
| Timing within 300 ms, clear runs through the unthrown window | — | 380/380 | PASS |
| Same clear-run sight of passer at opening | — | 354/380, 93.16% | PASS, first vs last difference 3.5 points |
| Live clear timing including passes already in motion | — | 96.08% first, 76.83% last | FAIL, 19.25 points apart |
| Live clear passer in view | — | 95.69% first, 91.87% last | PASS, 3.82 points apart |
| Historical open 3v2, intended / team per 480 | 193 / 219 | 193 / 219 | PASS on catches, forecast details below |
| Broken play, no assignments, intended / team per 240 | 82 / 98 | 82 / 98 | PASS on catches |
| PL1 intended per 288 | 268 | 268 | PASS |
| Standing intended per 960 | 930 | 930 | PASS |
| PL2 intended / team per 288 | 237 / 239 | 237 / 239 | PASS |
| TL1, TL2S and T2 tackles | 175/336, 240/336, 331/360 | identical | PASS |
| Solo goals | 400/400 | 400/400 | PASS |
| Base CPU seconds | 6.680 | 6.740 | PASS, 1.009× |
| Front CPU seconds | 14.847 | 14.654 | PASS, 0.987× |

[Pairs](pairs.csv) are differences in binary outcomes on identical seeds. Intervals use ±1.96 sample standard errors of the differences. [All endings](outcomes.csv), [individual starts](paired_starts.csv), [CPU](cpu.csv). Control a runs H10's route policy on the new fixture. H10 has no PL3 command. The other drills run against the actual H10 build. For broken plays the same test-driver line clears the script on both builds. Solo keeps the existing 400-start grid. Three runs per CPU fixture, medians of process CPU seconds excluding startup, 20 simulated seconds each, 1,540 decisions, 22 players, 3.5 decisions per player-second.

### What is shared

The [plan](../../../../engine/include/cx/perception.hpp) names route knots and one or more ordered, non-overlapping intervals per runner. Each opens on a route knot. The read names the runner, window index and centre and radius of the space expected to be clear. The exit is open, run or protect. The ordered wire form uses quoted IDs, sorted job keys and round-trippable doubles, with a SHA-256 digest. The test exercises two windows, reordering, invalid references and installation at the snap. Only snap-relative jobs are shifted. The live read cursor is private to one policy. A separate two-world test reverses only the offensive read order and compares both teams' other views and the defenders' decisions. D2 also reverses the hidden order while comparing live defender menus. Full PL3 alone checked 59,105 decision pairs.

Each runner tracks the time and distance left to his next knot through his normal motor. He looks back, without starting a catch on the schedule alone. An observed obstacle, pass call or sighted flight can supersede the run. The timetable runs through the close plus one decision interval, then ordinary support takes over. Every throw, including one to an outlet outside the progression, stays in competition. The passer uses the existing track-corrected route projection, compares running reach by window close and belief about empty space, and looks between that space and the tracked man. The actuator, cone, occlusion, ratings, noise and decision clocks remain live. An uninspected sector gets half the estimated clearance probability until the gaze and sensory delay permit inspection. This is an engineering assumption. Waiting prices retaining control, the clock cost and the chance to withhold a pass on a bad picture. An exit is a live alternative, without a priority premium.

### PL3 design and results

Start at x=20 m. Two runners already moving downfield start 6 m either side of the centre. Opponents start 7 and 10 m ahead, 3 m either side. Mirror all lateral offsets. Control a has timed routes. Control b adds runner schedules with the H10 passer policy. Control c adds the reads and window-based forecast. There is no pass-only instruction. Each card has 120 starts per mirror. Each table entry for a receiver gives initial depth in metres, running speed in m/s and opening second. The point is the start plus that speed times the opening time. Each window lasts one second. All paths are straight, including the card labelled short-cross. The drill checks the assigned runner's available gait speed including the hip angle for looking back.

| Card | A:00 depth / speed / opens | A:02 depth / speed / opens | First read | Throws to first / second | Caught |
|---|---|---|---|---|---:|
| Short first | 6 / 3 / 1.25 | 11 / 4 / 2 | A:00 | 0 / 240 | 232 |
| Deep right | 9 / 4 / 2.25 | 12 / 4.5 / 1.75 | A:02 | 240 / 0 | 226 |
| Level left | 10 / 4 / 1.75 | 7 / 3.5 / 2 | A:00 | 240 / 0 | 225 |
| Check right | 13 / 4.5 / 2.5 | 6 / 3 / 1.5 | A:02 | 1 / 239 | 227 |

Control b gained 16.25 points over a (13.54 to 18.96). Control c gained 22 and lost 24 against b, −0.21 points (−1.59 to +1.18). All team catches here went to the intended man. The two c mirrors caught 456 and 454. No PL3 interception. The full-play result does not demonstrate broad effectiveness against different starting coverages.

[Reads](reads.csv), [decisions](looks.csv) and [cards](cards.csv). Target split 481/960 first (50.10%), 479/960 second (49.90%). The current look and the target are distinct. Time from the first recorded lookup to the decision issuing the throw averaged 253 ms on read one, median 300 ms. Just 24 starts recorded a second look by the issuing decision, all on that decision itself, so pre-commit dwell there was zero. 458 second-target throws used existing evidence without first logging a second look. No exhausted progression in this sample. In one of 481 first-target choices the later receiver had a better unperturbed best pass EP at the same decision, seed 25280024, −0.859 vs −0.949. That throw ended loose. This comparison uses the menu, never future outcomes.

### Arrival, sight and decoys

[Windows](windows.csv) counts arrival at closest approach within half an arm span of the knot and ±300 ms of opening. View is an instantaneous cone and segment visibility check at opening. A clear path excludes a defender within combined half-spans through opening or a steering override. A separate uninterrupted row also excludes a release or personal warning before opening. The last distinction matters. Of 960 live last windows, 241 plays ended before opening. All 492 clear last windows that opened already had a flight or warning. Counting them anyway, 378 met timing and 452 saw the passer, against 735 and 732 of 765 first windows. With all obstructions included the live sight shares were 921/960 and 642/719.

For a clean measurement the passer withholds release for up to 3 s in a separate diagnostic pair. Its test cutoff is recorded as drive_clock by the harness and is not a competitive play expiry. Of 240 starts with routes, 33 ended before the second window. On the remaining clear paths timing was 200/200 first and 180/180 last. Sight was 183/200 and 171/180. This isolates schedule execution. It does not erase the live timing gap.

[Decoys](decoys.csv) use the same receiver, body, start, defence and seed, removing just the last receiver's route and associated read in the second arm. Neither receiver can be thrown to in this control. For the 186 pairs still live in both arms at 3 s, the two defenders averaged 14.43 m of travel each with the route and 14.54 m without. Their positions differed by 1.84 m on average. The mean separation by card was 1.38, 2.76, 3.43 and 0.62 m on 60, 8, 58 and 60 pairs respectively. Early endings are retained in the CSV but excluded from this matched horizon.

### Leaving the ball

The [historical ablation](leaving.csv) and [paired launches](leaving_pairs.csv) show that yielding helped on both builds. Switching it off disables the teammate continuation and yielding decision while retaining the other receiver repairs. Each comparison preserved all launch positions, velocities and spins.

| Bank | H9 off → on | H10 off → on | H10 only heard calls |
|---|---:|---:|---:|
| H10, 960 starts | 405 → 432 | 386 → 414 | 415 |
| Lead, 240 starts | 100 → 105 | 90 → 97 | 97 |

On the larger bank H10 launched 764 instead of 803 and caught 54.19% instead of 53.80% as a team. On the lead bank both volume and efficiency fell, 198 to 194 throws and 53.03% to 50.00%. With yielding off the declines remain 19 and 10 catches. The evidence does not attribute either decline to yielding.

### Training and forecast checks

The [fit](../../../../engine/tests/human/h11_fit.py) uses [384 training throws](fit.csv), starting at 24000001 and separate from all evaluation starts. Attempt means recorded pursuit or first hand on the ball. There were 384 attempts and 369 first-hand events, including unsuccessful receptions. No completion or play-ending label enters the fit. The passer estimates alignment with the timetable from the track, velocity uncertainty and reachable distance. The chance of timely voice receipt covers the remaining weight. These weights split observations between the two states. Both attempt estimates reached 1.0, so training provides no evidence about a receiver who declines to go. First-hand odds use the existing opportunity as a logit offset. The fitted probabilities at an even offset were 0.82407 and 0.83995. The fit is specific to the shared-play context with another outlet. Ordinary broken plays retain their own forecast.

| Full PL3 forecast band | Throws | Forecast | Intended catch rate | Verdict |
|---|---:|---:|---:|---|
| 20–30% | 0 | — | — | No evidence in PL3 |
| 70–80% | 8 | 78.16% | 87.50% | Below 40 |
| 80–90% | 99 | 86.68% | 91.92% | PASS |
| 90–100% | 853 | 95.67% | 95.19% | PASS |

[Primary bands](bands.csv) also show the historical open drill contains an inherited miss. On 79 throws in the 50–60% band the forecast was 54.24% and the observed rate was 68.35% on both builds. Its 20–30% band had only 27 throws, with 3 catches against 26.64% forecast. The historical CX_LIVE fixture can still supply route assignments. The separate broken-play control explicitly clears the play for both builds. Among its 184 throws, 82 were caught by the intended man against 48.12% believed. Only four were in the 20–30% band.

To resolve the small 20–30% samples I ran another 1,152 historical starts and 3,840 no-plan starts without changing the policies or fit. [Extended bands](extension.csv), [outcomes by seed](extra_starts.csv) and [paired changes](extended_pairs.csv) keep the supplemental set separate and give the pooled result for each drill. The two drills share some seeds and are never pooled with one another. H10 and H11 agree on every paired intended and team catch.

| Pooled drill | Starts | Intended / team | Forecast vs caught per throw | 20–30% band | Largest gap with at least 40 throws |
|---|---:|---:|---:|---|---|
| Historical open | 1,632 | 652 / 725 | 47.82% vs 50.39% | 26.70% vs 16/92, gap 9.31 pp | **FAIL** 50–60%, 54.03% vs 170/265, gap 10.12 pp |
| No play | 4,080 | 1,424 / 1,689 | 48.07% vs 44.65% | 26.83% vs 27/119, gap 4.14 pp | PASS 0–10%, 4.45% vs 13/90, gap 9.993 pp |

[By runner](by_runner.csv) also separates the two jobs. Without a release both met all clear windows and saw the passer on 173/182 and 181/198 respectively. The first and last pooled sight shares mask variation within roles. For example the second runner on the first read saw the passer on 88/105 clear control openings. In live play the first runner on the last read met only 90 of 161 clear windows, and saw the passer in 143.

### Verification and reproduction

Local C++ Release passed 12/12 CTests without the optional Python binding. The [engine CI](https://github.com/drelenj/beastball_simulator/actions/runs/51668330268) includes the binding, rules, physical standards and human references. The two-platform engine revision is `3c94d4966a83b4ed58a309ae68765870d6190ab7`. The [primary experiment](https://github.com/drelenj/beastball_simulator/actions/runs/51667573461) ran at `66a7e499`. The subsequent engine diff was formatting only, plus an additional independent test and reporting tooling.

The [workflow](../../../../.github/workflows/cxh11.yml) and [seed script](../../../../engine/tests/human/h11.sh) specify the paired builds, switches and starts. Merge sample artifacts by folder under a common root as follows.

| Folder | Evidence | Starts |
|---|---|---|
| leaving | [Historical runs](https://github.com/drelenj/beastball_simulator/actions/runs/51665943128) | 15.5M and 21M series |
| training | [Receiver fit](https://github.com/drelenj/beastball_simulator/actions/runs/51667002799) | 24M series before the estimates were installed |
| gate | [Paired trials](https://github.com/drelenj/beastball_simulator/actions/runs/51667573461) | 25M and 26M series plus solo |
| extra | [Forecast extension](https://github.com/drelenj/beastball_simulator/actions/runs/51668330307) | 27M through 28.59M series |
| cpu | [Individual local CPU runs](trials.csv) | cx_minute with base and front, 10 repeats per trial |

For CPU, file names are BUILD-FIXTURE-N.csv with base for H10, front for H11 and N from 1 to 3. Run these from the repository root with ROOT set to the artifact directory.

```sh
python engine/tests/human/h11_fit.py "$ROOT/training" | diff - engine/rules/windows-v1.txt
python engine/tests/human/h11_report.py "$ROOT"
```

## Proposals for review

1. Vary the starting coverages and rotate the same defence after the snap. Track how often an initially preferred option becomes covered before release. The current bank has only 24 second looks by commitment, too few to establish independent progression value.
2. Keep live redirections in the report and distinguish a missed appointment from a legitimate attempt on an already launched ball. Test delayed releases with both outlets still live. The current control suppresses all throws.
3. Review the historical open 50–60% band separately. The no-plan sample and PL3 give different evidence about different situations. No recalibration on evaluation outcomes.
