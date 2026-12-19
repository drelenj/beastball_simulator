# OWNER BRIEFING

1. **Accomplished.** IMPLEMENTED fitted league expectations, changes to defensive commitment, articulated catching hands, joint avoidance, warning steering, skill checks and replay export on codex/cx-6j from bfd34cef.
2. **What works now.** TESTED on 420 validation plays. The engine records what defenders considered, compares two responses to the same pass warning, and exports watchable play data. Twelve [replay files](decisions/cx6j/replays) reproduce the recorded results.
3. **Unproven.** The fitted values stabilised in pooled training. A fixed point trained entirely on the final motor remains unproven. No viewer playback test was run.
4. **Blocking.** The median body caught 67.68% of reachable passes. Opponent and teammate head incidents both increased. The tackle forecast missed by 2.02 standard errors.
5. **Recommended action.** Keep this as a diagnostic checkpoint. Review the incident clips and the catch breakdown before changing any threshold.

## Gates

| Check | Result | Evidence |
|---|---|---|
| Median passer and receiver ≥90% | MISS | 578/854 reachable on 1,800 attempts |
| Floating hands at 0.7 | Report only | 1,627/1,800, 90.39% |
| Opponent flagrant ≤0.01/play | MISS | 54/420, 0.129 |
| Teammate head ≤0.02/play | MISS | 215/420, 0.512 |
| Expanded D3 | MISS | Six of seven within two SE. All seven passed on the smaller proof run. |
| D2 and M1–M7 | PASS | 169,273 paired decisions and 7,023,656 actions on the proof. M1 perfect catch arm 1,701/1,710 in window. |
| Linux C++ | PASS | Seven non-decision CTests plus standalone cx_decide and report.py --gate |
| Python and seed | PASS | 1,830 tests plus 23 subtests, one warning. Seed check passed. No simulator Python or Python reference changes. |
| Standards | PASS | 300 sourced, 20 pending cases |
| Platform signatures and sanitizers | [Actions](https://github.com/drelenj/beastball_simulator/actions/runs/50532981656) | Engine commit 54aa9629. [Changed decision signatures](decisions/cx6j/signature_changes.csv) include mechanism, both hashes and row counts. |

## Evidence

[Methods, fit reproduction, limitations and viewer instructions](decisions/cx6j/METHOD.md) accompany the [tables](decisions/cx6j). No threshold for severity, shot selection, save rate or dive quota was applied. The reported threshold curves use strict greater-than comparisons. The incident gate includes zero-impulse verdicts.

### League estimates and D3

Six 42-play training batches, seeds 421–672, produced respectively 0, 16, 15, 17, 17 and 18 of 18 estimates within one standard error of their previous values, counting initialization as zero. All six fits reproduced byte for byte from saved observations. The first two batches used development motors. The estimates pool across batches and use coarse situation proxies. EP updates are six position corrections to the existing state table. See [final fit](decisions/cx6j/g15/fit.csv). The stopping test measures movement of pooled estimates, which can shrink as the sample grows.

[Validation](decisions/cx6j/D3.csv) uses seeds 1–420. Figures are percentages.

| Outcome | n | Forecast | Observed | 2 SE |
|---|---:|---:|---:|---:|
| Catch |69|7.10|8.70|6.08|
| Interception |69|0.49|0|1.67|
| Drop |69|92.30|91.30|6.30|
| Boundary |69|0.10|0|0.77|
| Goal |314|30.62|30.25|4.84|
| Tackle |249|2.21|4.02|1.79|
| Strip |249|5.19|5.62|2.78|

Ten forecast spells ended in a tackle. The eleventh credit was a dive grounding after shot recovery by A:08 at 25.312 s in seed 166 before a carry forecast. Separate auxiliary lane and wrap marginal checks missed on the proof run.

### D10

| Measure | [6I](decisions/cx6i/summary.csv) | [6J](decisions/cx6j/summary.csv) |
|---|---:|---:|
| Pass completions |4/53|6/69|
| Reachable on live path |10/53|12/69|
| Carries |194|249|
| Tackles |2|11|
| Goals |93/360|95/314|
| Saves by hand / body |86 / 137|85 / 99|
| Save rate |61.94%|58.60%|
| Direct / high / bounce |320 / 11 / 29|263 / 0 / 51|
| Dives / lunges per play |2.702 / 0.131|2.712 / 0.102|
| Opponent flagrant / teammate |38 / 184|54 / 215|

* **Defence.** Positioning now discounts the stop benefit as contact approaches. Defenders selected Finish on 290 of 4,085 decisions offering it, including strip choices. There were 14 strips. At least one selection occurred in 78 of 249 [spell intervals](decisions/cx6j/spells_by_end.csv). Ten tackle credits followed falls and one followed a dive. None had an active hold at grounding. The transition to sustained grip remains unresolved. See [groundings](decisions/cx6j/groundings.csv) and [choices](decisions/cx6j/commit.csv.gz).
* **Receiver.** For 58 [matched warnings](decisions/cx6j/steering.csv), median lead time was 193 ms. The passer estimated a 0.392 m median horizontal gap versus 3.343 m measured at release. On identical throws and starts, holding the old motor instruction gave a median minimum ball-to-shoulder-centre gap of 3.399 m, steering toward the warning 1.429 m, and live motion 1.702 m. The two copies omit later contacts and updates. The live reachable fraction fell from 18.9% to 17.4%.
* **Joint avoidance.** The motor scores all perceived tracks together and forecasts low bodies. [Movement and struck state](decisions/cx6j/states.csv) show that 31 opponent flagrants and 149 teammate incidents still occurred during avoidance, including 12 and 22 respectively against prone athletes. The limited steering search does not guarantee prone clearance. See [incidents](decisions/cx6j/severity.csv) and [threshold curves](decisions/cx6j/curves.csv).
* **Skills.** On [1,139 executed dives](decisions/cx6j/dive_check.csv), zero had a cheaper run or lunge reaching the same target at the same time under the launch test. This does not rule out cheaper meetings elsewhere on the path. There were 43 lunges.
* **Other fixtures.** [16 controlled possessions](decisions/cx6j/drives.csv) covered 40 plays and 32 tackles. [K1](decisions/cx6j/by_family.csv) recorded hard 281/350, lob 76/147 and bounce 260/413 saves. [Decision costs](decisions/cx6j/cost.csv) are loaded Linux measurements. Median microseconds were 6,266 carrier, 88 near, 79 far, 76 Keeper, 31 Archer, 75 near defender and 70 far defender.

### Arms and hands

[Sequential changes](decisions/cx6j/arm_stages.csv) moved the median pair from 633/935 secured to 642/925 with facing, 655/943 with elbow geometry and 578/854 on the final build. Forearm first went from 186 to 150 of 1,800. The 60° palm rule produced 583 capture windows and 124 solid hand hits, including 24 back or edge classifications. The palm-side count was 683 including the 100 remaining solid hits. The two-hand test requires both palms to face the incoming ball. Unconditional FH minus body completion was 58.28 percentage points. The difference comparing the two conditional percentages was 22.71 points with different denominators. See [81 body pairs](decisions/cx6j/builds.csv), [FH](decisions/cx6j/FH.csv) and [P1](decisions/cx6j/P1.csv.gz).

### Replay coverage

Three contacts, three passes, three shots and three additional plays. The files carry 26 players, facing, pose, ball and events every 33 ms plus the final sample. Standalone fixtures use synthetic clocks and teams, no fatigue progression and no arrow tracks. The check compared the exported runs with recorded outcomes.

## Proposals for review

1. Separate failure to acquire a grip from losing it before grounding, and compare defender contact timing on the same live carrier trajectories.
2. Test avoidance against swept head paths over multiple motor steps. Keep every verdict during that test.
3. Compare alternative meeting times for the same ball before committing to a dive. Refit from a clean final-motor sample after those decisions settle.
