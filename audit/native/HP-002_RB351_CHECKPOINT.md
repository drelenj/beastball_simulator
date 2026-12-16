# OWNER BRIEFING

1. **Accomplished.** Replayed all 210 league games used to learn field position, measured the five switch removals separately and tested the READ staging change on its own. Built the expected-points trial for the carrier.
2. **What Native can do now.** PC9 compares runs, passes, finishes, exchanges and holding the ball in points. EB8 uses the same player choices with two adaptive coaches. The records keep each option’s forecast separate from what happened.
3. **Unproven.** The probabilities failed calibration. In four Garvian–Ala games, PC9 predicted goals on 47.6% of its shots and scored on 31.0%. It predicted a tackle on 39.3% of carry decisions and recorded one within the decision interval on 2.9%. This sample does not measure typical coaches or league-wide scoring.
4. **Blocking.** All six requested outcome families missed the statistical check below. There is also a pre-existing mismatch between one historical name and its current switch set.
5. **Recommended action.** Have the lead review the calibration records and outcome definitions with the designer before using the probabilities for the C++ rebuild. The owner questions are at the end.

## RB-3.51 evidence

**IMPLEMENTED** in Python on `codex/rb-3-51`, based on `22a4a2af5e0f5da7266a1593985a23b00cb54c3d`. **TESTED** within the scope below. Probability calibration remains incomplete. The default is unchanged. No defensive answers, Over Match or C++ changes.

### Gates

| Gate | Result | Evidence |
|---|---|---|
| a. Full suite | Pass, 1,815 tests and 23 subtests on both hosts | [Local run](atlas51/suite.txt) · [hosted run](atlas51/suite/output.txt) |
| b. Historical identities | Unchanged with one inherited mismatch | [Six legacy rows](atlas51/legacy.txt) · [K10 register and fit](atlas51/IDENTITIES.md). All 24 older rows retained. The 21 distinct active configurations reproduced their references, including FINAL4, PC7, PC8, EB6 and EB7. FINAL2_K10_CL already resolves to FINAL3_K10 (70–105) but retains a historical 61–81 pin. FINAL2_K10_RB345 is archival. |
| c. Outcome, information and boundary tests | Pass | [Tests](../../native/rulebook/test_ep_currency.py) · [numerical sweep](atlas51/SWEEP.md). Both mirrors, old range and clock cuts, stride and miss-to-line thresholds. The official shot award steps are shown separately. |
| d. Attribution | Complete | [Switch removals and PC7R](atlas51/ATTRIBUTION.md), 10 single omissions plus four staging-only games. |
| e. Sample and calibration | Tables complete, **calibration failed** | [Game and call tables](atlas51/RESULTS.md) · [reliability, conditional forecasts and counts](atlas51/RELIABILITY.md). No outcomes from these games were fitted. |
| f. Determinism | Pass, four PC9 pairs and two EB8 pairs | [Comparisons](atlas51/replays.txt) · [second host](atlas51/recheck.txt) |
| g. Completion | Pass | Every sample and ablation game reached final with passed invariants. No hang. A snap violation is an adjudicated event. |
| h. Wall time | Measured | Seconds per game ± SE with four workers, PC7 449.2 ± 2.0, PC8 525.8 ± 1.1, PC9 849.2 ± 4.2. EB8 used two workers and averaged 289.9 ± 2.7. Hardware and contention can differ across hosted runners. |

### Stage-only trial and switch attribution

Garvian Guardians vs Ala Apex. Points and possessions are per team-game. Live passes show completions over releases across both sides and all listed seeds. A completion here is the next control by a different teammate, including an unintended teammate. Exchanges count starts. Boundary and interception columns are possession-end counts per game across both sides. The box also counts throws intercepted without that end label.

| Configuration | Seeds | Points | Possessions | Live passes | Starts | Boundary | Interception |
|---|---|---:|---:|---:|---:|---:|---:|
| PC7 | 1–4 | 99.75 | 109.75 | 557/805 | 108 | 59.50 | 41.75 |
| PC7R | 1–4 | 97.38 | 111.75 | 522/765 | 121 | 54.50 | 44.00 |
| PC8 | 1–2 | 143.00 | 176.25 | 517/905 | 319 | 165.00 | 64.00 |
| PC8 minus open_menu | 1–2 | 155.00 | 176.50 | 537/926 | 340 | 158.50 | 66.50 |
| PC8 minus reach_by_ability | 1–2 | 116.75 | 100.25 | 130/177 | 502 | 42.00 | 22.00 |
| PC8 minus throw_speed_search | 1–2 | 160.50 | 167.75 | 574/957 | 312 | 136.50 | 68.00 |
| PC8 minus read_staging_stride | 1–2 | 166.75 | 167.00 | 526/874 | 309 | 156.50 | 59.00 |
| PC8 minus stride_as_value | 1–2 | 171.75 | 170.25 | 554/945 | 52 | 155.50 | 61.00 |

PC7R adds only `read_staging_stride`. Its four scores were 75–107, 109–158, 60–113 and 47–110. Planned exchanges completed 18/18 vs 0/1 in PC7. PC7R minus PC7 points per team were −2.375 ± 15.573 paired SE. The single-switch comparisons are conditional on the other four switches remaining on. [Attribution](atlas51/ATTRIBUTION.md) gives the same-seed comparisons with SE, all end reasons, 5 m pass bands and exchange speed bands.

### Expected-point sample

Four games each, seeds 1–4. Rates use the whole game as the sampling unit. Difference columns give paired mean ± SE. The [full results](atlas51/RESULTS.md) include each score, pass and shot bands, card funnel, receiver range, turnover counts, game-loop throughput and both adaptive games.

| Measure | PC7 | PC8 | PC9 | PC9 minus PC7 | PC9 minus PC8 |
|---|---:|---:|---:|---:|---:|
| Points per team | 99.750 | 147.000 | 427.125 | +327.375 ± 25.282 | +280.125 ± 22.724 |
| Possessions per team | 109.750 | 172.000 | 237.625 | +127.875 ± 8.081 | +65.625 ± 3.268 |
| Scrimmages per possession, excluding snap40 | 0.607 | 0.063 | 0.154 | −0.453 ± 0.017 | +0.091 ± 0.009 |
| Live passes per possession | 0.917 | 1.296 | 0.411 | −0.506 ± 0.031 | −0.885 ± 0.031 |
| Control spells per team | 255.25 | 414.25 | 505.00 | +249.75 ± 12.574 | +90.75 ± 10.352 |
| Signed metres per measured spell | 12.752 | 8.723 | 0.617 | −12.135 ± 0.435 | −8.107 ± 0.124 |
| Completed handoffs per team | 11.375 | 69.750 | 27.250 | +15.875 ± 1.612 | −42.500 ± 1.671 |

A carry here starts with control and ends at the first release, stoppage or change of control. The table omits spells with only a respotted restart as the endpoint. The separate box carry statistic counts scoring attempts. Box turnovers include score restarts.

* PC9 scores were 409–470, 429–529, 319–438 and 324–499. Six snap violations and two box minor fouls were recorded. There were 444 completions on 780 live passes under the team-control measure.
* PC9 scripted preferences won 5 of 144 decisions. Ordinary options won 139, compared with 224 of 237 in PC8. PC9 completed one planned handoff, zero coordinated and 217 of 248 opportunities. Of those 248 starts, 27 had negative relative speed, 204 were from zero to below 25% and 17 from 25 to below 50%.
* EB8 used prior v6 and two adaptive coaches. Scores were 337–488 and 351–494, or 417.5 points per team-game. The two games had 298 and 297 calls respectively. READ was requested 155 times, staged 150 times, and reached 149 recorded meets. Of these, 128 reached 25% relative speed. One planned give completed. There were 128 completed opportunity handoffs and no coordinated completions. See the [EB8 section](atlas51/RESULTS.md#eb8) for individual call shares and relative speeds.

### Outcome check

Each forecast uses the athlete’s delivered evidence before motor resolution. The observer matches the issued action to a realised outcome. A target catch requires the named receiver to secure the ball. A target touch without control is classified as a drop before looking at later recovery. These definitions differ from the team-control completion count above. Carry tackles require grounding within the current decision interval. The reliability file lists all unmatched commands, including 177 position overrides, and reports conditional outcomes separately. It covers actions taken only.

No owner tolerance was supplied. I used a two-sided 95% Student interval for the average observed-minus-predicted residual across the four games, with three degrees of freedom. The check requires that zero lie in each of the six intervals. All six excluded zero. This is a small-sample diagnostic on one pairing. It does not certify calibration within bins. Means below pool events. Residuals and SE weight the four games equally. The worst bin is the occupied probability decile with the largest absolute error, including singletons.

| Outcome | n | Believed | Observed | Residual ± SE, pp | Worst bin | n | Bin error, pp |
|---|---:|---:|---:|---:|---|---:|---:|
| Pass caught by target | 780 | 53.23% | 28.85% | −24.4 ± 0.9 | 80–90% | 98 | −51.92 |
| Pass intercepted | 780 | 0.65% | 15.26% | +14.7 ± 1.6 | 10–20% | 7 | +14.94 |
| Pass out | 780 | 0.49% | 18.59% | +18.0 ± 2.2 | 40–50% | 1 | +56.86 |
| Pass dropped | 780 | 7.17% | 14.36% | +7.2 ± 1.0 | 90–100% | 6 | −25.82 |
| Shot goal | 2,884 | 47.62% | 30.96% | −16.7 ± 1.4 | 90–100% | 154 | −56.95 |
| Tackle on carry | 2,377 | 39.34% | 2.90% | −36.4 ± 3.3 | 90–100% | 581 | −91.73 |

### Public possession table and choice scale

The [fit](atlas51/fit.py) uses the FINAL4-equivalent FINAL3_K10_RH soak 49062315384. The archive lacks the event coordinates, so a read-only replay recovered them and required all 210 original scores, traces, final states and configuration digests to match. [Source manifest](atlas51/source.json) · [raw states](atlas51/states) · [public table](atlas51/epv.json). SHA-256 `8d8acae60eab1946eec538d1a287f1ad7276a11062b225787b59a2a7079e0ee9`.

There are 193,035 distinct possession-bucket visits across 1,440 possible cells. Of those cells 697 were observed and 655 had an estimable SE. The grid crosses twenty 5 m attack bands, three lateral bands, three tackle counts, two clock bands and four states of play. Sparse estimates borrow from the eight neighbouring locations and a restart-specific parent. Within-cell variance divided by excess between-cell dispersion sets the prior weight. Reverse possession reflects the x coordinate, applies the restart and reverses the sign. [Counts and standard errors](atlas51/IDENTITIES.md) · [complete formula and weight replacement register](atlas51/METHODS.md).

The final carrier expectation sums outcome probability times signed points. Pass gain and carry progress enter through destination value. Space and lane margins enter through the chance of control, interception and an immediate tackle. A miss out gives the opponent a restart. Transfer, protection and retry values use time, reach and risk. A called route removes one component of positional uncertainty. It gets no additive premium. All PC9 menu values had P10/P50/P90 of −0.94 / 0.43 / 1.53 points. The PRISM draw remains ±0.75 × (1 − rating), or ±0.225 points at 0.70 and zero at 1.00. Both mirrored test scenes valued certain out at −0.467 against holding at +0.625 and an open 10 m pass at +0.583 against a contested 25 m pass at −0.998.

### Pinned seed 1, Garvian Guardians vs Ala Apex

[Soak preflight identities](soak/identities-k10.json) on K10 workbook SHA-256 `6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5`.

| Configuration | Score | Trace | Final state | Configuration digest |
|---|---|---|---|---|
| FINAL4_K10_PC7R | 75–107 | `0b8f3a1e7e8f3fadd32903d5a03c0f81f8b9f3ebf45b45b4a79f41e2481453d5` | `3f4a809911c2f4ef3e850374749be40f8b0bba4a67aa8d6a57e569957c151c10` | `9b6cfa700b4ce642e028b955df97b7471b12ac5f96d5577f5243b870493f32c4` |
| FINAL4_K10_PC9 | 409–470 | `7da2ab3b1a555de637608c89f17f2d5e2d55788ad4cd531c79be744e02cd4282` | `adbde180ccca4491c9b78b31775ff7c108d2834c0e152ddcec9ee6873e8d2711` | `570e38b7d8e29ffdd49f21b92bb9bdb9af1e6c262e3d415b11c79483e6588cf7` |
| FINAL4_K10_ATLAS_EB8 | 337–488 | `62a5c7a9a16fb5183d1fed02a2598d457ef7edc66393d142b9a31d63a0c75039` | `0070d8063370c47b2c5043314b775e90ce95fd4e3cdc6a566bd9ba5993bd5de4` | `af49ba96e2073730d2feee9d5b0b476787d1865bca0b9c24bfc6948560de5eb0` |

### Reproduction

Local interpreter CPython 3.13.5. Hosted games used CPython 3.13, NumPy 2.5.3 and openpyxl 3.1.5. Use a checkout containing the base and the two commits used by the historical tests, 2abe497 and 81f92e3. The suite also uses SciPy. From the repository root, the first command validates the published game comparisons and writes the same three identities. The second re-fits the table in memory, verifies its digest and compares all five reports byte for byte. The last command intentionally exits with status 1 on this sample.

```sh
python3.13 -m audit.native.atlas51.pin
python3.13 -m audit.native.atlas51.report --check
python3.13 -m audit.native.atlas51.calibration --check
```

* League replay 49666532672, state collection 49669303421, historical rows 49667689726, switch removals 49666668722. Runs 49673539538 and 49679712357 produced the timings and decision samples. The first hosted suite exposed a purity import and missing historical dependencies. The next lacked the B0 object for the Git inventory test. The pricing code now passes the expectation through the existing model argument, and the verification checkout fetches both historical objects. Run 49682407621 repeats the suite and the switch samples with the full observer. The ablation runner requires equal scores, identities, steps, box scores, play calls, measured passes and exchanges before accepting added telemetry.
* The two initial seed-1 hosts recorded a difference below 3 × 10⁻¹⁶ points in the public give or keep value. Only these two diagnostic fields are now rounded to ten decimal places when recorded. The full-precision menu and private probabilities are unchanged. Both games now match across hosts. All six PC9 and EB8 replays retain the original official events, box scores, issued command outcomes and calls once these diagnostic fields are normalised. The public call log participates in hashing.
* Each PC9 seed ran both in the four-worker sample and with a one-lane engine. EB8 used two workers and separate one-lane repeats. The original PC7R four-worker sample was also compared with a local repeat. Instrumented and plain engine replays match. Task 0 changes only switch selection and observation. The sole edit to an existing test adds the three configuration names to the explicit registry list.
* The raw exposure data live in [states](atlas51/states). The [PC9](atlas51/PC9) and [EB8](atlas51/EB8) records contain full menu expectations and separate command and official outcome streams. PC7 and PC8 timing repeats are checked against the RB-3.50d records. The pre-existing PC7 per-card observer has no graded preference field, so a zero preferred-decision count in its table is structural. League knowledge is fixed by a source-code SHA check and a public versioned file.

### Questions for the designer and owner

* Which receiving outcome should be the common calibration reference for a pass redirected to another teammate? The team-control ledger recorded 444/780 completions. The mutually exclusive target branch recorded 225/780.
* Should a new hold that persists beyond the next decision be measured separately from escape? There were 1,070 carry contacts under this convention, with 69 tackles within the interval. The model assigned 581 carries at least 90% tackle probability.
* How should the rebuild represent uncertainty on long finishes and the ensuing restart? Of 906 shot decisions from 70–75 m, the predicted goal rate was 46.74% and the observed rate was 22.52%. Release position is recorded separately.
* Which independent sample and tolerance should govern a subsequent calibration gate? The current sample contains four games of one pairing, with 1 to 581 observations in the six worst bins.
