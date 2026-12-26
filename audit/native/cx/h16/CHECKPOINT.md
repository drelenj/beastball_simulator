# OWNER BRIEFING

1. **Accomplished.** CX-H16 implements pursuit by escape lane, support ahead and behind, and live play after an in-bounds miss. Tested on 288 real-card starts and paired controls.
2. **What works.** The drill now follows loose balls to a whistle. The two possession changes followed 500 ms of uninterrupted control. The isolated defence reached one-step range on six additional starts.
3. **Unproven.** A reduction in goals was not established. Support alone lost 0.022 EP per catch in the sample. No carrier selected a backward pass. Running a play to the clock does not establish effective recovery.
4. **Blocking.** Both outcome gates miss. On 63 goals in the defence-only arm the first defender entered range 57 times but made contact only 13 times. The clock expired on 19 of 90 unclaimed landings.
5. **Recommendation.** Review the transition from marking to finishing and the last metre of a loose-ball pickup before using these results to judge tactics.

## Evidence

Engine 8cd0b961296590fbd749d2844815e0a19b15fbf4 on codex/cxh-16. Lead base 75ef11d475eba3106583f99dcad2cdb7ede5a54e. IMPLEMENTED and TESTED at the drill level. No acceptance claim.

[Base CI](https://github.com/drelenj/beastball_simulator/actions/runs/51866359523) · [Engine CI](https://github.com/drelenj/beastball_simulator/actions/runs/51869568161) · [Paired bank](https://github.com/drelenj/beastball_simulator/actions/runs/51869568150) · [Reproduction, definitions and caveats](METHOD.md)

**Drill limitation.** The instrumented frozen build and the final executable with changes disabled did not give exactly the same prefix. Of 151 and 149 team-catch starts respectively, 149 seeds were common and 143 matched the full first-catch record (time, card, holder, outcome and ball coordinates). The source of the remaining cross-build drift is unresolved. I used the frozen build for external comparisons and the in-binary control for both causal tests. In those tests all 149 catch frames matched player by player. The controls start from a deterministic replay of the shared prefix. They do not splice in a carrier alone.

| Gate | Control | Treatment | Result |
|---|---:|---:|---|
| Goals after catch, defence alone | 65/149 | 63/149 | FAIL, −1.34 pp, 95% interval −10.09 to +7.41 |
| End EP per catch, support alone | 2.3645 | 2.3427 | FAIL, −0.0217, interval −0.510 to +0.466 |
| Unclaimed in-bounds landings followed to a result | stopped on landing | 90/90 | PASS for termination, 19 clock expiries |
| Hidden information | opposing plan and bodies changed in twin | 426,883 mirrored evaluations across final banks | PASS |
| Standing, PL1, PL2, jogging intended catches | 925/960, 69/72, 106/144, 275/288 | same totals | PASS |
| TL1, TL2S, T2 tackles | 163/336, 229/336, 341/360 | 162/336, 228/336, 339/360 | PASS |
| Solo goals | 400/400 | 400/400 | PASS |
| CPU median, 12 simulated seconds, base | 4.150 s | 3.999 s | PASS, 0.964× |
| CPU median, front | 10.112 s | 9.603 s | PASS, 0.950× |
| Local Release CTest | | 13/13 | PASS, unchanged Keeper file |

All earlier frozen comparisons use the same starts. See regression.csv, stages.csv, cpu.csv, controls.csv and returns.csv. The first rolling-ball revision moved T2 from 341 to 323. Treating an uncertain low observation as reliable enough to displace a carrier belief was unsafe. Requiring the upper one-SD height estimate to clear the same low-ball test restored 339 tackles. CPU figures are three alternating pairs of six two-second segments per fixture, 924 decisions per run.

## Arrival and support

The defence-only change stopped 23 former goals while 21 former stops became goals. Of the 23, 18 became tackles. Of the 21, 16 had been tackles. Opposite-side entries rose from 18 of 47 multiple arrivals to 21 of 44. These entries were not necessarily simultaneous. The median gap between the first two closest approaches rose from 584 to 629 ms.

On defence-only goals, six first defenders never entered one-step range. Of the 57 who did, seven were targeting someone else, 19 marked the carrier, seven played zone against him, 13 were finishing and 11 were closing. Just 31 came within geometric arm reach. The remaining misses cannot all be attributed to overspeed. See first.csv, paired.csv, entry.csv, approaches.csv and angles.csv.

| Real-card arm | Starts with catch | Goals on these | Multiple pass releases | Mean final EP on these |
|---|---:|---:|---:|---:|
| Frozen H15 | 151 | 67 | 3 | 2.415 |
| In-binary control | 149 | 65 | 3 | 2.364 |
| Defence only | 149 | 63 | 3 | 2.251 |
| Support only | 149 | 64 | 4 | 2.343 |
| All changes, live misses | 149 | 68 | 5 | 2.391 |

| Carrier choice | Support only choices | Mean ending EP | All changes choices | Mean ending EP |
|---|---:|---:|---:|---:|
| Keep or residual | 1,835 | 5.06 | 1,756 | 5.09 |
| Cut or duel | 1,123 | 4.07 | 1,169 | 3.87 |
| Pass ahead | 14 | 1.90 | 17 | 1.59 |
| Pass behind | 0 | — | 0 | — |

On the full build a rear pass was priced in 1,697 decisions across 129 starts. Its mean best price when offered was −1.00 EP. Forward bids averaged −0.49 when available. A selection need not reach release. These returns count repeated decisions and are not causal estimates. See options.csv, available.csv, bids.csv and post.csv.

## Loose play and forecast

Of 90 unclaimed landings on real cards, A recovered 60, B recovered two, nine went out without recovery and 19 ran to the clock. Time to first pickup among the 62 recoveries averaged 7.72 s, median 6.67 s. After A recovered there were nine goals, 12 tackles and 39 other groundings. B had one grounding and one change of possession. The equal split at landing averaged −1.026 EP versus +0.668 EP at the whistle. The original assumption materially undervalued these outcomes in this fixture. It is not a league estimate.

Including hand and body deflections and strips, 128 episodes yielded 74 A pickups, five B pickups, 17 unclaimed exits and 32 unclaimed expiries. Three B pickups ended on grounding before direct possession. The two official changes were seeds 133500001 and 133900023. Jogging had 14 episodes, 11 pickups, one unclaimed exit and two clocks. No judge stopped solely for a loose ball. The high expiry count and asymmetric pickups remain concerns. See loose.csv and recovery.csv.

| Card | Throws | Believed | Team caught | Goals on all starts |
|---|---:|---:|---:|---:|
| Slant-go | 72 | 61.1% | 26 (36.1%) | 14 |
| Out-dig | 64 | 61.6% | 56 (87.5%) | 27 |
| Curl-post | 71 | 34.1% | 30 (42.3%) | 21 |
| Cross-over | 74 | 55.6% | 41 (55.4%) | 21 |
| All | 281 | 52.9% | 153 (54.4%) | 83 |

The pooled result conceals opposite errors. In the two deciles with at least 40 attempts, 50–60% was 55.2% believed versus 50.6% secured (79) and 60–70% was 64.6% versus 71.6% (95). The lowest decile was 1.0% versus 50.0% (22). All occupied bands and arms are in forecast.csv and every end category is in cards.csv.
## What changed

**Arrival.** The snap-run control produced seven tackles and four goals in the eleven released runs in both arms. It changed the post-line price, leaving the called assignment in place. This is a small sample and did not demonstrate the same problem. I left the snap price alone.

In the first 192-start bank I held the first 101 catches fixed. Removing the running-step constraints changed 54 goals to 52. The closing-speed brake changed 54 to 54. Bypassing avoidance changed 54 to 46 (paired −7.9 percentage points, 95% interval −18.5 to +2.6). None established an improvement. The first approach on goals had median relative speed 5.42 m/s versus 3.76 on stops among men entering reach plus one step. The median closing components were much closer, 3.49 versus 3.03 m/s. Braking alone did not address the difference.

There were three inconsistencies in the decisions. The race ignored a heard claim that was already being used in the estimate of uncovered space. The motor collapsed distinct pursuit lines onto the same moving centre. Avoidance could steer away from the very opponent the defender chose to close on. The new race uses the same pursuit probability in both places, compares the two attainable lateral cuts and the straight run, and minimizes the worst remaining offensive value. Chase compares centre and both sides, with displacement bounded by the runner's lateral acceleration and the tackler's reach. It retains a single bid. Contain retains its race intercept. The approach offset disappears within arm plus step. Closing is intentional against the chosen upright carrier only. Other bodies and low postures retain avoidance. There is no side assignment.

**Support.** The open-field source contributes the wing and return alternatives. A runner offers reachable positions on both sides of the projected carrier. From a release one cadence ahead he probes an early and a softer meeting from his own reachable time and the decision horizon. Three trajectory corrections use the existing flight table. The estimate includes relative arm speed against the believed arm distribution, lane competition at arrival, relative catch speed and the option of declining the pass. Only the carrier can actually order the release. His delivery search still solves speed, arc, lead and flight. A secure outlet after a catch receives the same progress and breakaway continuation as a carry. Nothing increases the value of a rear pass merely to induce one.

**Live ball.** The earlier PL3 judge could end both at the resolution of the pass and on the presence of a loose record. CX_PLAY_ON now preserves the drop observation but follows the ball. A B pickup starts a provisional control interval. The judge uses section13 direct_ms and resets on contact, loss or a different player. The clock test interrupts control at the threshold and checks a second player's first eligible tick. The official possession stays with A until the interval completes or a different whistle ends the fixture.

The first play-through reached the drive clock on 37 of 129 real loose episodes. A local trace (133300001) showed all four defenders spending most decisions marking, including 176 mark decisions from 6 to 18.5 seconds. A runner could also see only unreachable points before the planning horizon. The revised race can sample the roll at run plus existing dive time. A ball with enough evidence of being at foot height no longer implies an upright carrier. Cover of a hypothetical next receiver cannot earn more than leaving the rolling ball. A closing teammate can earn recovery credit. The first revision priced an absent opponent in the isolated Keeper lab, changing one save in 560 at 20 m, rating .7, radius 3 m and speed 27 m/s. The competitive race now checks public on-field opposition. The original reference stays in place.

No changes to movement limits, ball or throw physics, grip, voice, standards, the Python simulator or historical reference files. No target rates or fitted coefficients were added.

## Proposals for review

- Replay the first step with identical delivered observations. Separate loss of carrier identification from a late switch to Finish, a missed step and a grip that failed after contact.
- Inspect rolling contests with a close camera and the current arm and dive limits. Separate a failure to start a reach from physical denial by another body. Do not fit a recovery rate to the drill.
- Compare the best rear outlet against the run on identical states under pressure. Inspect failure probability, reachable space and the release delay before considering any pricing change.
