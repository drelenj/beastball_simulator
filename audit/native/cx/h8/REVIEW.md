# OWNER BRIEFING

1. I reproduced the passing repair, then reviewed six decisions on the lead base 5d365ae33.
2. A receiver can keep an attainable drop appointment as new sightings arrive. A passer can value that first touch at its own place and time.
3. The standing and free-route forecasts still understate the catch rate.
4. The simulator has no confirmation of warning receipt at release. A passer must estimate it.
5. Keep the measured gates separate from changes to grip and ball flight. No such changes were made.

## Drill findings first

I searched the test tree for assignments to velocity, gaze, torso, drive and gait, including commands in tick loops. I checked where the motor can replace them.

| Drill or source under engine/tests | What is imposed | Interpretation |
|---|---|---|
| decision/ladder.hpp, plays.cpp, PL1 and PL2 | Moving receivers start with downfield hips and half-speed reference velocity. Gaze initially points 180° back before the normal 150° clamp. Until the warning or pursuit, the exercise can impose zero drive along +x. PL2 also imposes a passing exercise on the handler. | The old sustained backwards trunk is gone. The initial gaze exceeds the dynamic limit and the course is artificial. These comparisons keep the base starts. The open 3v2 arm releases both exercise overrides. |
| decision/passing.cpp, P1 including body-grid work | Facing runner starts at positive x velocity with torso and gaze reversed. The waiting command requests Back with no drive. The stride comparison can adjust hips. The synthetic warning uses the endpoint. | A moving, facing P1 control can still backpedal. Do not treat this as a live PL1 receiver or the warning as a live drop call. |
| human/minute.cpp | Resets velocity along x each tick, fixes the ball carrier and advances bodies on rails. | CPU workload only. |
| decision/plays.cpp T2 and dodge, decision/ladder.hpp solo | Prescribed line, cut or flee algorithm. Solo includes sideways starts. | These scripts control the runner, not the defenders. Solo is an initial condition. |
| decision/keeper.cpp K1, air/saves.cpp, decision/fixation.hpp | Initial field-facing Keeper or fixed optical axis. K1 uses zero drive until response. | Positioning and sight controls. |
| decision/drives.cpp, decision/motor_lab.hpp, decision/surface.hpp, decision/optima.hpp, decision/probes.cpp, decision/fixture.hpp | Prescribed carrier tracks, coasting, fixed headings, motor and belief probes. | Controlled comparisons. |
| nulla/catalog.hpp, contact.hpp, first.hpp, inflight.hpp | Deliberate backpedal, shuffle, open hips, fixed paths, vacuum hand and contact setups. | Skill isolation. |
| contact/moving.cpp, contact/laws.cpp, contact/head.cpp, perception/optical.cpp, perception/mesh.cpp, air/handling.cpp, contracts.cpp, human/anchors.cpp | Scripted motion and sightlines, prescribed approach or stationary poses. | Physics, latency, geometry and scale controls. |

The audit concerns drill commands. It does not establish natural play in all scenes. An additional harness defect appeared when an open-play throw was pinned after entering release. PathAudit tried to recreate the earlier legal launch with the later pin. It now clears only that arm on its private thrower copy. The player and the actual release are untouched.

## Six checks and changes

| Lead repair | Independent check | Result |
|---|---|---|
| FlightRead::expect | AthleteView supplies the heard word, own anatomy and delivered tracks. Compare mirrored first sightings, repeated frame, discontinuity, incompatible height. | A filter restart could spend the same word twice. A height contradiction could use the horizontal-only rebound fallback even before impact. 2454789e records the consumed arrival, guards a still-held ball and requires predicted ground contact for that fallback. Large innovations still reject a call. A genuine bounce still uses horizontal consistency because the height mapping folds. |
| Motor::stride | Run and Mark from reversed hips over a long run in both directions, gaze range, then paired defender drills. | Both jobs open the hips. No extra speed or role constants. Matching, planted or committed actions retain their motors. |
| Option::intercept | Compare the exclusive drop and rebound masses, the point and time passed to the warning and the two reception values. | The call already picked the more likely leg. Readiness at the drop had a negative sight interval when a later impact existed. 858367be gives it the elapsed first leg. c95e6e43 keeps the first touch at the drop for EP too. The downstream opponent and boundary risks still approximate both legs together. |
| Early arrival, hips and Motor::accept | Check the last half-second with a sighted palm contact and with that contact removed. | The in-hand guard kept the first meeting and released when palm contact ceased. Early share 0.75, reserve 0.5 s and normal hip limits unchanged. The earlier policy stage could abandon the drop before this guard applied. |
| Search::onward | Compare the point and settlement clock of an open carrier with those of a successful reception and a Meet. | The pass had future running time while a carry with a passing alternative stopped at its search point. c95e6e43 uses the same continuation to the 4 s route horizon, capped by the clock and nearest opponent. A carry still has a separate breakaway calculation. The isolated carrier with no teammate keeps the base valuation. |
| receive_path | Check first edge, centred fallback and sign of vertical velocity at impact, then paired outcomes on identical launches. | An edge is saved until a centred contact on the same leg or the first downward-to-upward transition. The later centred rebound cannot displace it. No physical window or odds changed. |

The menu still offers the base launches. No H7 candidate expansion, lead limit, distance or arc bonus was introduced. The changes concern sight time, a common EP clock, delivery probability, retention of a reachable meeting and one fitted expectation. No change to physical standards, throw error or grip.

## Traces before changing the receiver

See appointments.csv for the full decision sequence. Times below are milliseconds on the play clock from the start, heights in metres. A warning time of -1 means no delivery.

| Seed | H7 warning / release | H7 evidence | H7 result | H8 result |
|---|---|---|---|---|
| 320012 | – / 700 | At 926 chose 0.14 m, at 1397 chose 1.72, at 1697 moved to the rebound | shin | caught |
| 320060 | – / 662 | At 992 chose 0.18 m, at 1242 chose 1.85, at 1842 moved to the rebound | hip | forearm, loose |
| 320072 | – / 613 | Moved from 1.57 m to 0.24 and back to 1.73, then to the rebound | shin | caught |
| 330009 | 300 / 603 | Had the call, moved from the drop to the rebound at 1671 | shin | caught |

The 100 ms candidate grid could miss the descending shoulder crossing. At some decisions the slower ball near the floor had a higher estimated grip probability, and the former Meet did not have an absolute time that survived a policy update. A motor with palms on the line only committed inside 0.5 s. In the paired 96, 25 base plays chose at least one Meet at or below 0.30 m. Only two of those had a sampled earlier shoulder option in the same menu at that decision. The height cutoff here is diagnostic only.

629c1b9f also samples the descending shoulder crossing and re-evaluates the previous time on the latest belief. During a reception choice, keep it if the new point is within arm workspace of the old point and the movement solver still gives nonnegative margin. The hands track the flight independently. A different live action remains possible. On paired long starts, low meetings fell from 25 to 0. Plays with a change of predicted leg before actual impact fell from 85 to 3. A crossing of the predicted floor time can reflect a revised estimate even if the athlete barely moved. It is not a count of physical reversals.

## Calls and direct chest misses

All 288 paired starts sent a warning in each build. The message arrived before release on 182 in H7 and 180 in H8. For long runners only 29/96 heard it in each. At 20 m none heard it, consistent with the 18 m hearing radius. b773baae estimates range at the end of speech using own motion, believed receiver motion, queued speech and the existing audibility curve. Silence, speech too late or a predicted out-of-range runner get no warning credit. This is a probability of hearing, never an oracle receipt. The signal menu's leakage estimate still uses current distance. Of 67 long passes without receipt H7 caught 31 and H8 caught 61.

The meaning of distance matters. At **starts** of 10 and 15 m, direct running passes went from 42/56 to 25/32. The one H7 upper-chest loss, 820017, became a pre-impact hand catch on a different throw. At **actual throw distances** of 10–15 m, two upper-chest losses persisted in both banks (27 H7, 30 H8 direct running passes). Both were 5 m starts with sight and set hands.

| Seed | H7 left / right palm gap m | H8 left / right palm gap m | H8 set margin ms | H8 sight to resolution ms |
|---|---|---|---:|---:|
| 820051 | 0.242 / 0.254 | 0.232 / 0.271 | 621 | 656 |
| 830027 | 0.290 / 0.220 | 0.290 / 0.220 | 597 | 234 |

The recorded gaps exceeded the 0.162 m window. Both receivers chose Meet. A missed placement with time to set is still possible. I found no basis to award either catch or change the trap.
