# BLITZ-1 decision log

## Before observing trial results

Parent `939606cc4ad44326e3be5a5cf0e5c6d48ed5143c`. CPython 3.13.5. The workspace exposes three affinity cores with a two-CPU quota and 8 GiB of RAM. Two single-game processes are the simulation ceiling. Each game runs in a fresh process to release the diagnostic observers' memory.

The fixed draw is in `schedule.json`. Seed 20261128 samples six pairs per band without replacement from lexicographically sorted unordered pairs. The first four are DEV and the last two HOLDOUT. Gaps use unrounded starter means and closed intervals [0,2], [3,5], [6,10]. The two exactly tied matchups have no favourite. Orientation is the same in every arm. Starter strength is for selection. Margin slopes use minutes-weighted OVR during the game.

The control is E1. Keeper, clock and stretch evidence will distinguish recorded observations from fields absent in historical files. The workbook SHA-256 is `47b48af7a19035428d517582370fa1782b542980c783edf3dfb20619cf437fba`.

| Candidate | Rationale and primary DEV endpoint | Initial decision |
|---|---|---|
| C1 | Diameter-based turn reversal can fire across midfield. Restrict to one turning radius and 12 m. Measure boundary turnovers. | PENDING |
| C2 | The desired target and the inertial stopping point describe alternatives from the same origin. Test both segments from the observer. Measure boundary turnovers. | PENDING |
| C3 | A pre-release ball course is obsolete after the holder releases it. Remove pursuit of that stale point. Measure interceptions conceded and record stale chases. | PENDING |
| C4 | Requires a demonstrated execution defect in the stretch history. Measure conversion per start. | PENDING DIAGNOSIS |
| C5 | Requires a demonstrated stall. Measure play-clock turnovers. | PENDING DIAGNOSIS |
| C6 | Requires the four-wide-pair talent decomposition. Measure stronger-team margin on medium and wide pairs. | PENDING DIAGNOSIS |

Keep only after the full 12 paired games, primary improvement >2 paired SE and no gated regression >2 paired SE. Lower interceptions, boundary turnovers and clock turnovers are improvements; higher attempt share is an improvement. Possessions are assessed against 80–110. Parity uses signed stronger-team margin on medium and wide pairs. One game is the independent unit. Score, close games, SD and slope are descriptive. Final verification is separate. No coefficient fitting to a result.

## Implementation checkpoint, 21:40 UTC

D1 is running on the two available simulation lanes. Snapshot the six measured gate metrics and signed margin before looking at candidate results. No candidate has met the keep rule. C1–C3 have independently selectable implementations and isolated geometry or stale-observation tests. C4–C6 remain contingent on measured causes.

The historical E1 evidence contains 895 possession intervals ending on expiry, 902 ledger clock-turnover credits, 1,451 stretch starts and 95 stretch goals. Individual event motion is missing in the saved league files. A true-state observer records motion for fresh replays only. The per-rating catch curve is steep, but that curve alone cannot attribute a match margin to Catching.

The Archer menu now prices remaining points against time and the observed mean duration of an opposing possession. The 11-second prior contributes one observation. At release the holder costs two and an off-ball target costs one. At impact, a receiver already intended at release costs two even if still off ball. A one-point legal release can consequently produce an inert hit. These are separate enforcement sites. The new hierarchy uses the same target values as the previous build and seeds all three decisions from the existing Disruption rating. A separate shooting-accuracy field was unnecessary because both workbook headers feed the same technique.

The symmetric menu lab held the shooting and carrier shares fixed across all nine cells. A separate paired best-choice lab measures discrimination. The 25-possession lab uses evenly spaced opportunities during a 600-second period; the 11 seconds of defensive possession in each 24-second cycle keeps the running mean at its prior. Locked lab inputs and outputs are in labs.py and labs.json. Match spending remains to be tested.

At 21:44, review of the new menu found that a lone carrier gave Disruption no meaningful comparison. The child now compares its single nomination to the existing zero value of abstaining. Abstaining removes the nomination; Archery still receives exactly one physical hold. Both the symmetric fixture and the unequal-value fixture now exercise the production hierarchy. The full suite was interrupted before this correction and will run again on the completed source. No DEV results informed the change.

At 21:46 the fresh E1 Garvian–Ala replay matched all four identity fields. Nineteen of its 21 stretch starts had a held ball already wholly beyond the plane within the chord. Seventeen starts ended as replaced, and exactly one scored. Only one had a recent edge intervention. An acquisition/flight/held-ball trace of the first 40 live seconds will distinguish a missed crossing from a player simply moving sideways behind the line. A position behind the plane alone cannot establish a legal earlier crossing. No score or valuation has been changed.

The same E1 replay had 14 expiries: six at count zero, one at count one and seven at count two. Only one had carrier edge braking and none had turn-away in the previous five seconds. Three had no held-ball sample in those five seconds. Further replay witnesses separately retain the motion of a loose ball and the nearest eligible player's actual aim. Changing the 30-second clock or the tackle limit is outside this experiment.

At 21:52 the 40-live-second E1 replay established the crossing history for the repeated cluster. The held ball moved from (-0.0137, 53.7183, 1.5872) to (-0.1348, 52.8795, 1.5872). At the whole-ball plane x = -0.1075 the centre was about 3.07 m wide and 1.59 m high, outside the allowed chord. The ball then moved sideways behind the plane. The referee correctly awarded no goal. The carrier repeatedly selected a forward stretch after his hand had already crossed; increasing the extension could never produce a new outward crossing. C4 now removes that infeasible nomination using only the player's own hand offset, direction, arm reach and goal. It changes no score, clock, route value or physics. Test both ends and a reachable extension starting on the field side. Report actual goals separately from the reduced opportunity denominator. It remains OFF pending the DEV decision.

Candidate order fixed before any candidate DEV game: C4 first, then C1, C2, C3. C4 has a reproduced geometric feasibility defect on the independent Garvian–Ala witness. The primary endpoint remains goals per stretch start, pooled over the 12 DEV games with paired delete-one-game jackknife SE. Report goals and starts as counts as well. This prioritisation uses no candidate match outcome. Subsequent candidates compare to the then-current best. Unrun candidates stay OFF.

At 22:02 the clock replay confirmed a count-zero stall at 310.947 live seconds. The grounded ball remained at (0.4501, 50.3850) for all five preceding seconds. The stationary Keeper requested (1.0, 50.6136), within his 1.0683 m ground scoop range of the ball, and was held at (2.0, 50.6623), 1.5745 m away. A field pursuit also requested x = 1 and received x = 2. C5 now lets an existing aim within ground-scoop reach of a fresh, low, privately delivered ball observation use the existing body-plus-buffer stopping margin. It applies to all athletes, uses each athlete's braking, and changes no speed, clock, scoop or contact threshold. An identical-state fork at 305.9 live seconds is the causal check. C5 remains OFF until the separate 12-pair decision.

C4 short lab: 19 starts and zero goals in the first 40 live seconds on E1; one start and one actual goal in the C4 replay. This is a demonstration of reachability in one starting state. DEV tests conversion, actual goals and all six protected measures independently.

The stronger-side G2 replay of dev-wide-1 changed the score from 112–59 to 84–47, a margin change of −16. One game cannot distinguish the relative contributions of G1–G5, their interactions or G2's individual components. All 24 roster perturbations have passed input and weak-team-identity checks. The 77-game E1 archive supplies a separate catch curve and measured release-speed comparison.

At 22:07 the same-state C5 fork began at 305.975 live seconds. The same Keeper secured the loose ball at 306.501 s, 526 ms later. In the unchanged replay the same ball remained loose until the 310.947 s count-zero clock turnover. The earlier count-two expiry at 106.186 s was preserved by the fork. C5 addresses this reproduced stall; ordinary clock expiries still require separate attribution. New isolated tests cover the field and Keeper, a poisoned underlying ball, stale and high sightings, unrelated aims, and the unchanged stopping distance.

The Archer-only integration finished Garvian Guardians–Ala Apex seed 1 at 57–127, with invariants passing and every restart completed. Garvian used 17 of 20 regulation freeze points and Ala used 15. They made 18 and 30 releases, nine freezes each, zero illegal releases. Neither spent points in minutes one or two of any period. The 70-point margin from this one game has no standing in the KEEP rule.

At the owner's revised ten-minute stop, both queued DEV lanes were cancelled. The final B4/R3 matched games were allowed to finish within the window. The R3 lane finished too late to start a complete C4 game before closeout; its remaining slot went to the shorter CORE identity check. No engine code or trial setting changed after the 879-test suite. Unfinished match cells never count toward a KEEP.

## Timebox closeout

- C4 against E1: 0/12 complete pairs, NOT RUN. The complete comparison required by the decision rule was unavailable. The switch stays off.
- C1 against E1: 0/12 complete pairs, NOT RUN. The complete comparison required by the decision rule was unavailable. The switch stays off.
- C2 against E1: 0/12 complete pairs, NOT RUN. The complete comparison required by the decision rule was unavailable. The switch stays off.
- C3 against E1: 0/12 complete pairs, NOT RUN. The complete comparison required by the decision rule was unavailable. The switch stays off.
- C5 against E1: 0/12 complete pairs, NOT RUN. The complete comparison required by the decision rule was unavailable. The switch stays off.
- C6: NOT RUN. The rating-group match matrix could not establish which source amplified margin.
