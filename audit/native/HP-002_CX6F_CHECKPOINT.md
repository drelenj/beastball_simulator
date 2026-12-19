# OWNER BRIEFING

1. **Accomplished.** CX-6F implements timed catch preparation, moving palms, hand-before-body resolution and dive pricing on top of CX-6E at `2802a40c`.
2. **What works now.** A receiver can start setting his hands between decisions, hold the set while running, and correct his reach on a new sighting. The labs distinguish hand arrival from securing a ball already in the hands.
3. **Unproven.** Five of 4,704 P1 throws were secured. None of five D10 passes was secured. The controlled catch model passed in aggregate and for each movement state. Five individual cells missed the two-standard-error interval.
4. **Blocking.** There is no evidence here of reliable catches on the move. These are controlled scenes and short plays. The sample does not establish match rates.
5. **Recommended action.** Have the lead review the working-palm collision order, the five cell misses and the measured gaps. DreLen retains acceptance.

## Status and gates

**DESIGN COMPLETE** for the v2.6 catch motor. **IMPLEMENTED** in the compiled engine and decision fixtures. **TESTED** on the scenarios below. No outcome targets were adjusted.

| Gate | Evidence |
|---|---|
| CX-1 through CX-6E | Release CTest 8/8. Local contact and perception signatures unchanged. Decision changes detailed below |
| Python and previous references | No simulation or Python reference files changed. Full suite result in delivery |
| D2 | Hidden twins matched. The checks include the hand request, last admissible Reflex correction and first inadmissible tick |
| C-catch | Pooled and both movement groups within 2 SE. Individual cells 107/112 and movement-by-speed groups 15/16 within 2 SE |
| D3 | All seven live outcomes inside 2 SE. [Marginal table](cx/decisions/marginal.csv) |
| Search comparison | 65,191 of 65,216 choices identical. No missing options. Median and p99 regret 0. Maximum 4.92e−9 EP rounded up |
| Non-carrier timing | See timing table below |
| Standards and rules | 291 sourced parameters, literal scan clean, 36 rulebook rows and 86 numeric entries |
| Linux, Windows and sanitizers | Post-push [CX foundation checks](https://github.com/drelenj/beastball_simulator/actions/workflows/cx.yml?query=branch%3Acodex%2Fcx-6f) and run ID in delivery |

## Observations

| D10, 42 starts | 6E | Unpriced | Rigid | 6F |
|---|---:|---:|---:|---:|
| Direct / high / bounce shots | 24 / 0 / 13 | 24 / 0 / 13 | 24 / 0 / 13 | 24 / 0 / 13 |
| Goals / shots | 20/37 | 23/37 | 23/37 | 23/37 |
| Hand / body saves | 1 / 8 | 0 / 9 | 0 / 9 | 0 / 9 |
| Total save rate | 24.32% | 24.32% | 24.32% | 24.32% |
| Completed / released passes | 0/5 | 0/5 | 0/5 | 0/5 |
| Carries / tackles | 3 / 0 | 3 / 0 | 3 / 0 | 4 / 1 |
| Dive launches | 913 | 277 | 380 | 262 |
| Dives per start | 21.74 | 6.60 | 9.05 | 6.24 |
| Live seconds | 347.971 | 232.512 | 266.488 | 188.499 |
| Clock endings | 8 | 4 | 6 | 2 |
| Teammate / opponent head incidents | 858 / 251 | 126 / 132 | 173 / 106 | 98 / 89 |
| Opponent flagrant incidents | 169 | 85 | 72 | 65 |

[Matched starts](cx/decisions/cx6f/matched.csv) · [Shots](cx/decisions/cx6f/shot_audit.csv) · [Pass paths](cx/decisions/cx6f/pass_audit.csv) · [Longer possessions](cx/decisions/drives.csv)

The 16 controlled possessions had 40 scrimmages, 40 carrier spells, 32 tackles, eight strips and eight recorded changes. Two arrows were released and no freeze recorded. No throws, dives, shots or head incidents occurred in those fixtures. Their save rate is undefined.

| Struck state | Teammates 6E → 6F | Opponents 6E → 6F | Flagrants 6E → 6F |
|---|---:|---:|---:|
| Standing | 174 → 45 | 125 → 56 | 90 → 43 |
| Airborne | 0 → 0 | 0 → 0 | 0 → 0 |
| Diving | 335 → 21 | 67 → 15 | 27 → 7 |
| Prone | 332 → 27 | 54 → 15 | 52 → 14 |
| Falling | 17 → 5 | 5 → 3 | 0 → 1 |

Field players launched 216 dives and Keepers 46. There were 123 Meet dives and 139 Loose dives. The first person contacted was a teammate on 89 launches and an opponent on 43. The other 130 had no person hit recorded before landing or play end. Mean get-up debit was 0.0090 EP and mean collision debit was 0.0291 EP, including 0.0215 fall and 0.0048 head-foul exposure. The unpriced and rigid controls isolate adding the dive costs. The difference between 6E and 6F also includes changes to hand geometry and subsequent play. [Role and action](cx/decisions/cx6f/dives_role_action_contest.csv) · [Player](cx/decisions/cx6f/dives_id.csv) · [Head incidents](cx/decisions/cx6f/head_states.csv)

### Catching

| P1 control, 4,704 each | Active set | Set and sighted | First hand | First body | Secured |
|---|---:|---:|---:|---:|---:|
| 6E | 1,505 | 1,392 | 25 | untested | 23 |
| Schedule | 1,541 | 1,428 | 60 | untested | 57 |
| Palms | 1,542 | 1,429 | 54 | untested | 49 |
| Rigid | 1,465 | 1,296 | 0 | 969 | 0 |
| 6F | 1,464 | 1,295 | 6 | 962 | 5 |

All five completions came from warned stationary starts, three at 5 m and two at 10 m. Led and timed routes each had zero completions in 1,568 trials. Of 2,352 warnings sent, 1,030 were heard. The unannounced group had 319 set and sighted attempts at sampling, the announced group 976. See [distance, route, facing, warning and Catching together](cx/decisions/cx6f/P1_m_route_away_warn_catching.csv) and [control summaries](cx/decisions/cx6f/P1_stages.csv).

All five live receivers were set at closest approach. Four were sighted. The larger of the two palm gaps was 0.987, 0.531, 0.254, 2.846 and 1.340 m respectively against a 0.20 m window. Three first touches were body contacts, two flights reached ground without a touch.

| C-catch | Trials | Expected | Observed | Standardised residual |
|---|---:|---:|---:|---:|
| Stationary | 229,376 | 86.582% | 86.506% | −1.45 |
| Moving | 229,376 | 86.582% | 86.673% | +1.74 |
| Both | 458,752 | 86.582% | 86.589% | +0.20 |

C-catch imposes sighted, set, two-hand contact and controls relative speed from 15 through 50 m/s at 5 m/s intervals. Moving receivers travel at half their own rated speed. Each of seven Catching levels and two movement states has 4,096 contests per speed. SE is the square root of summed Bernoulli variances divided by trial count. [All cells](cx/decisions/cx6f/ccatch.csv) · [By speed and state](cx/decisions/cx6f/conditional.csv). Individual misses by Catching rating and speed were stationary 0.4/40, 0.5/30, 0.6/45 and moving 0.9/35, 1.0/30. Pooling ratings, moving at 35 m/s gave +2.63 SE. No resampling.

### Keeper

| Measure | 6E | 6F |
|---|---:|---:|
| Chosen meetings | 185 | 181 |
| Median raw forecast error | 2.067 m | 1.904 m |
| Median fused forecast error | 1.828 m | 1.738 m |
| K1 hand touches / saves | 30 / 22 | 13 / 11 |
| K1 body touches / saves | 228 / 187 | 275 / 192 |
| K1 total saved | 209/910 | 203/910 |

K1 saved 103/350 hard, 18/147 lob and 82/413 bounce shots. The 230 other requests had no bracketed trajectory. [Meeting errors](cx/decisions/cx6f/errors.csv) · [K1 map](cx/decisions/cx6f/save_map.csv) · [Keeper replay controls](cx/decisions/cx6f/replay_totals.csv). The estimator is unchanged. The selected meetings, physical posture and resulting observations differ.

## Evidence and scope

The Python simulator, its references and rulebook are unchanged. The archived part 2 §3 is v2.6 from the lead's ea3f39095. Run `bash engine/tests/decision/catch_replay.sh /tmp/cx6f` at this checkpoint in a full clone for all controls. The tournament and management layers are outside the scope of these decision fixtures.

The raw menu, decision and contact signatures are under [decisions](cx/decisions/). All tables linked below are under [cx6f](cx/decisions/cx6f/). The instrumented 6E control reproduces the delivered 6E plays.csv and P1.csv byte for byte. Controls are paired by seed and start. Decisions after a different motor outcome can diverge, so a matched start does not imply the same subsequent choices.

| Replay | Difference from previous row |
|---|---|
| 6E, 875bf7c7 | Observation only. New tables include attempted hand position, readiness, real dive launches and first person hit |
| schedule, ec112b88 | P1 scheduling and early announced commitment with the set running cost |
| palms, e77fa337 | P1 adds rate-limited moving joints. These first three P1 runs keep the old hand-only fixture |
| unpriced | D10 with the 6F tracking and physical palms at c3644412, using 6E path prices and no recovery debit |
| rigid, c3644412 | Dive costs applied. Includes swept body collisions in P1 as well as live plays |
| 6F | Active palms can receive an approaching ball on a common capture path. All other segments and missed hands remain solid |

### Commitment and hand placement

A Meet sets its start at the forecast meeting minus the 190 ms set and one perception frame (63 ms), clamped to now. A receiver preparing for an announced pass can begin immediately. Reissuing an active reach preserves the earlier preparation. Leaving the attempt ends the set. A heard signal supplies no optical sighting. Holding a completed set multiplies the running cap by 0.9, with normal acceleration and braking. All positions and timing use the athlete's own view. D2 compares messages, options, selection, aim and deadlines with hidden state changed.

Hands used to materialise at the requested point in the catch test. The body obstacle used different joints. Each palm now moves by at most 11 mm per millisecond relative to the shoulder. The same wrist and fingertip endpoints feed the capture windows and the segment geometry. Both palms contribute to two-handed relative speed. The controller retargets on fresh delivered frames, bounded by the existing Reflex deadline. It projects the believed ball to the selected time, then uses the inbound intersection of the shoulder reach envelopes within one sensor interval when available. This changes neither takeoff timing nor the ball's path. A bent elbow does not shorten anatomical reach on the next throw or exchange.

The rigid control exposed a geometry conflict. The hand capsule radius plus the ball radius can exceed the centre-to-centre catch window. For an active receiving hand only, `Pocket::approach` intersects the time intervals in which the ball centre and each required palm would meet under their current relative velocities. If they overlap ahead, that working palm yields to the catch check. This is recomputed each millisecond. Only actual stepped contact can secure or deflect the ball. Pinned hands, inactive hands, misses, forearms, torsos and all other segments retain the collision law. A miss can therefore hit the body first. This local contact ordering uses no future samples and sends no collision information to a decision.

In [P1 breakdown](cx/decisions/cx6f/P1_breakdown.csv) a sample is the first hand or body event, otherwise closest approach to the intended target before the flight ends. Live rows in [live catch](cx/decisions/cx6f/live_catch.csv) sample closest approach to the required palms. Left and right distances are from the ball centre. The raw margin is sample time minus scheduled start minus set time. It is meaningful for an active attempt. The v50 column is sighted, set, two-handed capacity on the ground. Capacity applies the actual hand, readiness, sight and air modifiers. Conditional probability is the logistic given a catch contact, hypothetical for a miss, a swat or an inactive athlete. The original P1 summary margin convention also marks an unseen or abandoned attempt unready. Code 0/1/2 for route means stationary, led, timed. For action it means leave, catch, swat. For hold it means two, one, trap. Warning denotes a signal sent. Heard records delivery.

### Dive and Keeper accounting

The earlier path exemption for intentional contests could also exclude people near the ball from a dive's accidental collision price. The path comparison also reused prices across different launches. Dives now price the run-up and launch using the motor's travel and speed envelope, including overlapping bodies and zero-run launches. A planned landing costs 0.38 seconds of gross baseline EP per Drive Clock second. Incidental falls are priced from collision speed loss versus capture-step reach. Only opponents can incur the head foul term. [Dive choices](cx/decisions/cx6f/dive_choices.csv) shows net EP, perceived EP after decision error, the best non-dive alternative in perceived EP, recovery and collision costs. Fall and foul are components of collision, so they must not be subtracted again. Blanks mean a component was not separately observed. A dive is counted once at motor launch. A dive grounding is a later event. The first athlete hit before grounding is logged independently of the deduplicated head incidents. The target height and distance are reported alongside the true ball height and range at launch. Contest 1 is catch and 2 is swat.

Keeper observations compare the raw sighting, fused estimate and observer truth advanced to the selected meeting time. The controller uses the fused estimate only. The K1 loop now carries elapsed preparation between decisions like D10. K1 is a separate isolated grid. Unbracketed launch requests are listed and excluded from its denominator. A save in D10 counts a Keeper touch without a goal on that shot, grouped by first Keeper contact. The longer possessions remain the existing controlled wrap and strip scenarios. They impose the contact and do not issue shots, passes or dive commands.

## Timing and signatures

Host Release used GCC with `-DCMAKE_CXX_FLAGS=-march=native -DCMAKE_INTERPROCEDURAL_OPTIMIZATION=ON` and `CX_FAST_ONLY=1 taskset -c 2 build/cx_decide engine/rules/section13.txt engine/rules/epv-v1.txt build/fast plays`. These paired runs shared the machine with the Python suite. Median µs per decision follow. The [cost file](cx/decisions/cost.csv) uses the longer-term aims in its target column.

| Group | Initial | Shared paths | Hard limit |
|---|---:|---:|---:|
| Near | 65.66 | 57.34 | 60 |
| Defender near | 49.33 | 47.31 | 60 |
| Keeper | 57.81 | 53.83 | 60 |
| Archer | 26.67 | 25.30 | 50 |
| Far | 57.20 | 53.85 | reported |
| Defender far | 48.81 | 46.15 | reported |
| Carrier with active search | 12,218.06 | 11,487.14 | deferred |

Different block techniques can change strike height without altering the horizontal movement. Reuse the path price while retaining each separate foul price. Launches beyond the avoidance horizon also share their identical approach. The D10-only digest across 31,042 menus, 1,054,373 options and 37,337 signals remained `260751e9c7f56e5d4e1b3f877a68afbfd62827a29c6b7bea1744c4783250e7c2`. Identical plays.csv, no counted policy allocations. The full fixture [value witness](cx/decisions/values.csv) includes 136,150 menus and the new preparation and loss terms.

### Signature register against 2802a40c

- `specialists` changes the two mirrored Loose rows by −0.0089971957082063 EP for recovery. The D12 stepped jump test now drives the palms every millisecond.
- `P1` and `K1` change with hand motion, preparation, movement and collision ordering. P1 also gains a body test. `P1_catch`, `live_catch`, `ccatch`, `dives` and `landings` are new.
- `plays`, `predictions`, `pairs` and `roles` include the changed D10 choices, rebounds and durations. `shots`, `passes`, `responses`, `tracking`, `launches`, `leads`, `oracle`, `controls` and `errors` follow those paths, with the observer retaining ideal instantaneous aim only as a counterfactual.
- `heads`, `incidents`, `strike_context`, `grounds`, both impulse logs and both impulse distributions change as the joints, opponents encountered, dives and play durations change. No head-verdict or impulse law changed.
- The other 22 original decision signatures, including controlled lanes, contact calibration and the 16 longer possessions, are unchanged.

## Questions for review

1. Should the catch window be defined on a rigid hand surface or on the centre trajectory entering the hands? At the same 4,704 starts, the rigid model had zero hand contacts and 969 body contacts. The common approach test had six and 962.
2. Should the next review isolate tracking and meeting-time uncertainty from hand motion on moving routes? None of 3,136 moving passes completed. Controlled moving catches at the palms secured 86.67% against 86.58% forecast. These populations have different conditions.
3. Which level should govern the conditional gate in later labs? Both movement populations pass. The moving 35 m/s group and five of the 112 finer cells exceed 2 SE. All are retained in the evidence.
