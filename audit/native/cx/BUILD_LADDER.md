# Beastball compiled engine: the build ladder

Lead: Claude · 20 Dec 2026 · status: DESIGN COMPLETE. Owner direction (20 Dec): "It's about every mechanic working. Players are able to perform every appropriate Beastball action in a vacuum with varying degrees of physical capability and technique as determined by ratings. Then their perception of the game state from their point of view and the decisions they make from the information they obtain and process determine how effective they are in live play with teammates, opponents and coaches. PRISM NULLA is integral."

**21 Dec 2026, real-world reset.** Beastball is now played by human athletes under Earth physics, without the Archer (`REAL_WORLD_STANDARD.md`). Every certificate earned at the old scale is lapsed until its lab is rerun at human scale. The method, labs and gates below stay; scaled anchors in the tables are read in human units; physical ratings are swept at 0.65, 0.80 and 1.00.

**CX-H (21 Dec):** rung N rerun at human scale: 327 PASS, 16 FAIL. Catching fell to 81.2% of catchable passes; the lead traced it to limb thickness and hand windows (standard v1.1), prototype 94.9%. Withdrawn: the acceleration crossover-lead anchor (it was derived from the old proportional rating maps). Orderings that differ by 1 ms or less count as equal.

**CX-H2 (21 Dec):** rung N 333 PASS, 9 FAIL; catching passes at every distance. Rung D fails: PL1 20/66 completed, TL1 8/43. Cause of the 1v1 failure is the value layer (3c v1.8), then the tackle approach. New rule: every ladder report states how each play ended (goal, tackle, out, stall, loose), not only the success rate.

**CX-H3 (21 Dec):** solo scoring 200/200 (all from y = 35), TL1 stalls 0, commitment 82/84, tackles 11/84, 29 end-line exits. Next: 3b v1.6. Solo starts must cover the width.

**CX-H4 (22 Dec):** solo 400/400, tackles 8/84.

**CX-H5 (22 Dec):** built by the lead, reviewed and repaired by Codex, finished by the lead on `claude/cxh5-final`. Untouched starts: tackles 44 / 51 / 57% by Tackling rating, passes 77%, no stuck plays. Next: CX-H6, two defenders. Then second arm and direct-pass belief.

**CX-H6 (22 Dec):** two defenders beat one everywhere once the dodging drill was made fair (live: 69% against 51% of 1,008). The cover rule lowered tackles and was withdrawn. Engine unchanged from CX-H5. Next: CX-H7, throwing to a running receiver (38% caught, standing 64%).

**CX-H7 (23 Dec):** Codex's build missed its gates and is not taken, but it found the drill's false start. The lead then found receivers scripted to run backwards and six catching faults. On the same corrected drill and unused starts, 148 to 204 of 288 (71%); standing passes 94%. Long throws to runners remain 43 of 96. Next: CX-H8, Codex reviews the repair, then the long throw.

**Owner rulings, 23 Dec 2026:** CX-H through CX-H8 ACCEPTED. The Beastball match ball (20 cm, 450 g) replaces the handball; it enters the engine as Part 0 of CX-H9.

**CX-H8 (24 Dec UTC):** Verified and accepted. Running receivers keep a meeting they can reach: unused starts 208 to 249 of 288 (86%). Forecasts fail on a response factor fitted before the repairs. Open 3v2 completes 43% of throws. Next: CX-H9, forecasts and open 3v2.

**CX-H9 (24 Dec UTC):** Match ball in the engine. Standing, free and called passes 261 of 288 on unused starts. Lead final removes a carry price that made runners easier to tackle and stops two receivers chasing one ball: open 3v2 intended catches 167 to 199 of 403. Open forecast still 84 against 49. Next: CX-H10, open play.

## The rule
Each rung is certified before the next is trusted. A failure found on a higher rung is traced down to the lowest rung where it appears, and fixed and re-certified there. Live 11-a-side play is the last place a fault should be found, not the first.

| Rung | Layer | What is fixed | What is measured |
|---|---|---|---|
| N | PRISM NULLA (motor) | intent is scripted; information is perfect (truth) | can the body do the action, how well, and does it scale with physical and technique ratings |
| C | PRISM I CORE perception | intent scripted; information from the athlete's own perception and memory | how much his perception costs each action, scaled by perception ratings |
| D | PRISM I CORE decisions | small-sided scenes (1v0, 1v1, 2v1, 3v2, 5v5), own choices | does he choose actions that make sense from what he knows, scaled by decision ratings |
| M | PRISM II MESH | team scenes with play calls and signals | coordination: routes, warnings, claims, switches |
| A | PRISM III ATLAS and the rules engine | full matches, coaches, clocks (CX-7) | the sport: scores, possessions, parity, then calibration (part 4) |

## Rung N: every action certified in a vacuum
For each action: a scripted intent, perfect information, sweeps of the governing ratings 0.4–1.0 (others at 0.7), roster body sizes p5/p50/p95. Pass conditions for every action: (1) **does what is asked** (the outcome the intent names happens when it is physically possible); (2) **equals the oracle optimum** at technique 1.0 (PRISM NULLA M1); (3) **error matches its technique law** and is unbiased (M2); (4) **monotone** in each governing rating; (5) **plausible numbers** against the anchor where one exists (human × scale, or real-sport rates). Replays for each action.

| Group | Actions | Governing ratings | Anchor or gate (lead defaults where no anchor) |
|---|---|---|---|
| Locomotion | sprint, accelerate, brake, cut, turn, backpedal, shuffle, open-hip run with gaze back | Speed, Acceleration, Deceleration, Agility | part 1 T90/stop/turn-radius targets |
| Airborne | standing and running jump, lunge, dive, landing, get-up | Jumping, Balance | 3.0 m leap at 1.0; get-up 0.38 s |
| Ball skills | catch (two- and one-handed, set and unset, moving), body trap, swat, tip, pick-up of a loose ball | Catching, Ball Handling, Reflex | floating hands and body grid; catchable-pass secure ≥ 90% at p50, 0.7, on passes that arrive **in the air**; passes taken after a bounce are a separate cell, reported (21 Dec) |
| Throwing | four techniques × standing, planted, on the run; spin; bounce passes and shots; lob | Throw Power, Throw Accuracy, Touch, Ball Handling | part 2 speeds and σ laws; part 2 §2.2 target shares at 25 m (within 0.7 m: ≥ 95% at 1.0, 40–50% at 0.7, 15–25% at 0.4). The earlier "1 m target at 20 m ≥ 90% at 0.7" is withdrawn (21 Dec): the lead set it without checking it against the accuracy law, which it contradicts |
| Carrying | pose changes, ball security under contact, handoff exchange (all three kinds as mechanics) | Ball Handling, Strength | part 2/3b; handoff exchange success ≥ 95% when the meeting is physically clean |
| Tackling | approach, wraps by location, hit stick, ankle, drag, contain vs drive, grip retention | Tackling, Strength, Speed, mass | scripted carrier path, no evasion: committed tackle ≥ 90% at even 0.7; forced loose balls counted separately |
| Strips | punch, rip | Tackling, Strength vs Ball Handling | 3b laws |
| Evasion | juke, spin, hurdle, stiff arm, truck; escape; controlled descent | each move's rating, Strength, Balance | scripted tackler on an intercept approach from 10 m who sees the move only after his perception delay and reaction time (part 1). Success by move: juke, spin and hurdle get past without being held or grounded; stiff arm keeps the tackler from a hold for 0.32 s; truck leaves the carrier up and moving. Each rate rises with its rating |
| Blocking | engage, sustain, steer, shed (rip, swim), re-fit | Blocking, Strength, mass | even matchup holds past 1.58 s about half the time (3b §5) |
| Keeper | set, step, reach, jump, dive, catch, parry, distribute | Goalkeeping (choice is scripted here), Catching, Jumping | K1 save map; owner band 20–40% is a rung A calibration |
| Contact physics | collisions, falls, avoidance of a scripted body | Strength, Balance, mass | 3b labs C1–C11 |

## Rungs C to A
- **Wiring rule (21 Dec):** a skill certified on rung N counts only when live play runs the same code. Rung C reruns each certified lab through the live path (the athlete's own beliefs, the live motor). A lab-only copy is a failure. Reason: after CX-6R the certified hand placement (`receive_path`) and cut-off run (`pursuit_path`) were called only from tests, so PL1 did not move at all (54/107 before and after).
- **C:** the same catalog with the athlete's own perception; report each action's loss from N to C by perception ratings (the floating-hands real-belief arm is the model).
- **D:** small-sided ladders: passing (1v0 → 2v1 → 3v2), tackling (1v1 → 2v1; success is measured on committed tackles, and starts with no commitment are reported), Keeper vs shooter; replays with decision logs.
- **M:** 5v5 and 11v11 scrimmages with play calls (the D10 fixtures).
- **A:** CX-7 rules engine, full matches, part 4 calibration, performance block.

## Status
CX-1 to CX-6L built most of rungs N to M at once and certified parts of N (labs) and C (catch arms); live D10 work (rung M) found faults that belong lower. CX-6M starts the D-rung ladders for passing and tackling; CX-6N and CX-6R certified most of rung N (348 pass, 15 fail; passing and tackling pass). PL1's flat 90% completion gate is replaced (21 Dec): thrower error alone makes about a quarter of 20 m throws uncatchable, so PL1 must reach at least the rung N rate for the distances it throws, less 5 points, and secure ≥ 90% of catchable passes.

**CX-H10 (24 Dec):** Open-play forecast now honest, 48 against 47% on unused starts (was 83 against 47). One belief band fails. Catches level. The largest cause found for misses is receivers who never hear the call: 25% caught against 63%, and +17 points per start when every call is heard. Next: CX-H11, a play as a shared expectation: windows for receivers, reads for the passer (owner direction, 24 Dec). Reading the passer's arm comes after.

**CX-H11 (24 Dec):** Plays now carry windows and reads. On jogging straight routes catches rise 191 to 228 of 240. On real routes with a rusher there is no gain. The passer has no idea where an unseen receiver should be. Next: CX-H12, real routes and the man he cannot see.

**CX-H12 (25 Dec):** Receivers hit their windows and the passer keeps unseen men in mind. Against the previous engine with routes only, catches are level (177 of 240 each) and value is +0.54 ± 0.55. Defenders are run past, and every cut stops dead. Next: CX-H13, cover the route and cut like an athlete.

**CX-H13 (25 Dec):** Defenders now stay goal side and goals about halve against the old marking (98 to 52 of 192). The defensive call adds nothing measurable. Lead fix: deep balls no longer run on past the receiver, +5 catches per 100 unused starts. Timed plays match plain routes on three cards of four; slant-go is the exception. Next: CX-H14, the go ball first and then footwork; tackling after a catch follows.

**Queue (25 Dec):** CX-H14 footwork, then CX-H15 defensive feet, CX-H16 after the catch, CX-H17 finishing. See LOCOMOTION_QUEUE.md.

**CX-H14 (25 Dec):** Running steps are in for every athlete. As delivered they cost 7 to 13 points of catches; two faults in how a request became a step are fixed in the lead final and catching is level with or above CX-H13. Slant-go 18 to 41 of 72, out-dig 67 to 57. Shoulder fakes work mechanically but win nothing, because defenders barely weigh shoulders. Next: CX-H15, defensive feet.

**CX-H15 (25 Dec):** Defensive feet are in. Short routes 15 cm tighter, deep side kept. Lead fix: after a catch defenders now go to the ball (nobody going 58 of 122 to 13 of 125). Many still arrive and miss. Next: CX-H16, after the catch, with the live ground ball.

**CX-H16 (25 Dec):** Pursuit lanes, support runs and live ground balls are in. Lead fix: defenders lost track of who had the ball; now they can see a man carrying it (offence value 1.23 to .73 per start). Found: no player can bend down, so loose balls are only taken by diving. Next: CX-H16B, the stoop, then CX-H17 finishing.

**Phase note (25 Dec, owner):** abilities and locomotion first, with their ratings calibrated. The decision is given to the player; everything after it is built up. Strategy later. CX-H16B is reissued as an ability lab, with an addendum.

**CX-H16B (25 Dec):** Ability lab in. Players bend, pick up on the run and take it off a bounce. Lead fixes: a ball on the turf is now tracked from look to look, and he bends only as low as the ball asks, so waist-high catches work. Next: CX-H17, catching with feet and jump, throws from the air, throwing to the spot, Keeper saves. Then CX-H18, contact.

**CX-H17 (26 Dec):** Given catches with the feet and the jump, shots and passes from the air, throws to the spot and Keeper saves are in. Lead fix: hands no longer flinch at every look, so picking up at a walk went from 81% to 95%. Next: CX-H18, contact, then CX-H19, joining the actions.

**CX-H18 (26 Dec):** The contact lab is in. It exposed collisions about 100 times too hard: a hand could stop a whole man. Lead fix limits a limb to its own strength. Blocks now last, but solo tackles drop from 45% to 33% because the old rate was partly false. Next: CX-H19, the plant and the wrap. Joining the actions moves to CX-H20.
