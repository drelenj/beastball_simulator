# OWNER BRIEFING

1. **Implemented and tested** CX-H10 on codex/cxh-10. Reproduced the lead's passing and lone-carrier results, tested who yields to a called pass, separated getting hands to the ball from securing it, and repaired short running throws.
2. The passer now distinguishes good from poor opportunities much better overall. On fresh open starts he expected 48.1% and completed 48.8% to his intended man. Free 5 m catches increased from 70 to 81 of 96.
3. **One gate failed.** The 20–30% band expected 27.5% and completed 12.5%. Total team catches fell from 432 to 414 on 960 starts, with 39 fewer throws. Neither the small change in intended catches nor a benefit to possession is established.
4. The unresolved issue is getting the receiver into the path of an unwarned direct pass. In the failed band, 47 receivers chose Catch at least once, but only six made first hand contact.
5. I recommend a matched replay of those 48 launches with warning delivery and steering separated. Keep the calibration gate open for lead review. Only DreLen accepts.

## Evidence

Engine bb288006684d7e161eb6aae476453568a83cc618 from e1dda6a37. The later comparison workflow and evidence do not change the engine. [Base CI](https://github.com/drelenj/beastball_simulator/actions/runs/51610080665), [engine CI](https://github.com/drelenj/beastball_simulator/actions/runs/51617892070) and [paired trials](https://github.com/drelenj/beastball_simulator/actions/runs/51617892043) passed. Linux and Windows run the 13-test configuration including the Python roster binding. Local Linux Release passed 12/12 without that binding. The physical scan passed, 327 sourced parameters. No Python simulator, reference, physical standard, ball, grip or throw-error change.

[Base review, attribution and training](REVIEW.md) records the 403-flight audit, individual H9 reversals and two failed versions. The [first](first/pairs.csv) and [second](second/pairs.csv) trials remain separate. The last change fits multi-outlet hand presentation using training opportunities in the forecast's own units. No completion labels in that fit. Only open 3v2 and PL2 have multiple receiving options here. Fresh offsets for both were reserved for the last evaluation. Single-outlet, non-passing and solo controls were rerun unchanged.

| Gate, same starts | Lead base | CX-H10 | Result |
|---|---:|---:|---|
| Open predicted vs intended |84.30% vs 46.20%|48.11% vs 48.82%|PASS overall|
| Belief bands with at least 40 throws |0/4 within 10 points|5/6 within 10 points|FAIL|
| Open intended catches / 960 starts |371|373|PASS, +0.21 points|
| Free 5 m / 96 |70|81|PASS, +11.46 points, 95% interval +1.89 to +21.03|
| Other PL1 / 1,056 |956|985|PASS|
| Standing / 960 |931|937|PASS|
| PL2 / 288 |225|239|PASS|
| TL1 tackles / 336 |178|178|PASS|
| TL2S tackles / 336 |223|223|PASS|
| T2 tackles / 360 |327|327|PASS|
| Solo goals / 400 |400|400|PASS|
| Base fixture CPU seconds |7.139|6.972|PASS 0.977×|
| Front fixture CPU seconds |16.058|16.571|PASS 1.032×|

[Matched results](pairs.csv) use 100 times the mean of paired binary differences, plus or minus 1.96 sample standard errors. Free 5 m gained 17 and lost six. Open intended catches gained 87 and lost 85, interval −2.47 to +2.89 points per start. All TL and T2 outcomes counted by the gates were identical by seed. [Timing](cpu.csv) uses median process CPU seconds from three alternating Release runs of cx_minute, 20 simulated seconds each, startup excluded. Both fixtures had 1,540 decisions in 22 player slots, 3.5 per player-second.

## Open 3v2

| Outcome | Lead base | CX-H10 |
|---|---:|---:|
| Starts |960|960|
| Throws |803|764|
| Target catches |371|373|
| Other offensive catches |61|41|
| Team catches |432 (53.80% of throws)|414 (54.19%)|
| Loose |371|350|
| Untouched loose |219|212|
| Intercepted |0|0|
| Tackle before throw |102|122|
| Goal |52|69|
| Boundary |0|2|
| Ground |3|3|
| Travel at least 20 m |630 (78.46%)|612 (80.10%)|

**Final forecast alone.** On the original 480 diagnostic starts, [with the lead receiver restored](https://github.com/drelenj/beastball_simulator/actions/runs/51618732718), attempts fell from 403 to 378. Throws travelling at least 20 m went from 320/403 (79.4%) to 309/378 (81.7%). Intended catches were 199/403 against 186/378, team catches 232 against 210, loose balls 171 against 168, interceptions zero in both. Forecast-only expected 48.21% and caught 49.21%. This includes the final height and presentation estimates. See [all 378 choices](price_only.csv). Improving the forecast did not cause a shift to shorter throws.

The open denominator matters. A smaller raw count of long throws came with a slightly larger share of launches. No arc or distance reward was introduced. [Every decision compared](alternatives.csv) gives the chosen throw and the highest-value strictly shorter menu alternative, where available. [Outcomes](open.csv) also include the diagnostic builds.

| CX-H10 predicted band | Throws | Mean believed | Intended catches | Observed | Believed minus caught, points |
|---|---:|---:|---:|---:|---:|
| 0–10 |25|5.97%|5|20.00%|−14.03|
| 10–20 |21|15.00%|7|33.33%|−18.33|
| **20–30** |**48**|**27.48%**|**6**|**12.50%**|**+14.98**|
| 30–40 |139|33.29%|36|25.90%|+7.39|
| 40–50 |171|47.37%|86|50.29%|−2.92|
| 50–60 |163|54.26%|93|57.06%|−2.80|
| 60–70 |109|64.73%|74|67.89%|−3.16|
| 70–80 |88|72.15%|66|75.00%|−2.85|

[Full deciles](bands.csv) use the intended receiver, left-inclusive, with 1 in the final band. Empty bands omitted. The first two rows have insufficient volume to gate. All [48 residual misses and successes](outliers.csv) were direct. Forty-three receivers had no warning by release. The path probe found 45 physically feasible, 44 had hands set, 36 balls were untouched and the median nearer-palm gap at the sampled workspace was 2.24 m. No measured opponent contact or opponent-induced steering change for these targets. The six intended first hand touches were all secured. The evidence points upstream of grip.

## PL2 attribution

The one-defender cell moved 126 to 128 of 144. The two-defender cell went 99 to 111 (+8.33 points), so I checked the [changed outcomes](pl2.csv). Matching target, release instant, positions, velocity and spin gives 15 gains and no losses on identical throws, 12 formerly loose and three formerly taken by the other man. Changed releases or targets gained 12 and lost 15. The rise comes from the response after the same throw. There is no evidence of improved tackling. The separate free-runner increases and the two withdrawn regressions are traced in the [review](REVIEW.md).

## Proposal

Replay the 48 low-belief direct passes with delivered call timing varied on fixed launches and with the receiver's selected meeting retained in a separate arm. Record first usable sight, body displacement from that meeting and palm gap. Measure whether early recognition or abandoning the path explains the lost hands. Do not change grip or add a direct-pass penalty on these data.
