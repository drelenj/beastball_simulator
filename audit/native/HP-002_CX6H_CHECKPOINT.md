# OWNER BRIEFING

1. CX-6H changes how players see a ball they are watching, where they throw and reach, and how they avoid hitting nearby heads.
2. On the owner’s passing test, the receiver secured four of seven catchable balls. Across 42 live plays, opponent flagrants fell from 112 to seven and teammate head incidents from 309 to 35.
3. **All three owner floors were missed.** The controlled hand replay is much better than the live catches. Five of the seven opponent flagrants occurred in one play.
4. Six plays start a defender and his own Keeper at the same point. Those six teammate incidents occur before anyone can move. No severity threshold has been applied.
5. Review the missed catches and the starting alignment with Claude. Keep the raw record for DreLen’s ruling.

## Evidence

Branch `codex/cx-6h` from `46b2aea1`. Sources are part 3a v1.2, part 3d v1.1 at `915b5d157` and part 3b §9.1 at `861d88eaf`. The owner’s two addenda govern the gates. Implementation and tests are in the C++ track. Python simulation code and references are unchanged.

| Gate | Evidence |
|---|---|
| P1 secured among catchable ≥90% | **MISS** 4/7 (57.14%). Catchable share 7/12 (58.33%). Overall 4/12. |
| D10 opponent flagrant ≤0.01 per play | **MISS** 7/42 (0.167). |
| D10 teammate head contact ≤0.02 per play | **MISS** 35/42 (0.833). |
| Fixation | TESTED. 7.0002 cm at Clarity 0.7. |
| Python | TESTED. 1,830 passed and 23 subtests. One pytest deprecation warning. |
| Earlier signatures | [Change ledger](cx/decisions/cx6h/signature_changes.csv). Moving fixture contact witnesses, contact signatures and tackle reference preserved. |
| Linux | TESTED. CTest 8/8. Standards scan 299 sourced parameters. EPV generation check passed. |
| M1–M7 | TESTED. P1 perfect-information, top-technique control 1,669/1,677 in-window (99.52%). Live arm a has no eligible sample. [Forms](cx/decisions/cx6h/forms.csv), [motor](cx/decisions/cx6h/motor.csv), [technique](cx/decisions/cx6h/precision.csv). |
| D2 | TESTED. Hidden-world twins, including servo targets and guard state. [Search comparison](cx/decisions/cx6h/comparison.csv). |
| D3 marginal | TESTED. [Seven sampled outcomes](cx/decisions/cx6h/marginal.csv) within two standard errors. Counts range from 7 to 37. |
| Windows, sanitizers, CI | See the [workflow for this branch](https://github.com/drelenj/beastball_simulator/actions/workflows/cx.yml?query=branch%3Acodex%2Fcx-6h). Platform results follow the push. |

[Data dictionary and commands](cx/decisions/cx6h/README.md) · [Owner gates](cx/decisions/cx6h/gates.csv) · [Full P1 grid](cx/decisions/cx6h/P1_full.csv.gz) · [Four-arm replay](cx/decisions/cx6h/P1_arms.csv.gz)

## How the passing test changed

A pass now aims in the space between the receiver's palms and his chest at shoulder height, half the available two-hand depth toward the passer. The projection uses the passer’s estimate of the receiver’s build and travel through the throw’s delay and flight. On a surface-edge violation it falls back to the legal projected position. The windup preserves that aim. Receiver timing, throw uncertainty at both sides of the workspace and vertical dispersion are priced. A defender adjusting to the ball uses the fixation precision in both the packed and scalar calculations.

The receiver starts the set on choosing the catch. Once ready he pays the existing running cost. The hand solver searches the inbound arc from the delivered track before a later rebound. It checks both shoulder frames, palm travel and the Reflex deadline, refines the crossing on the movement clock, and considers a grazing window if a centre interception is unreachable. Feet brake behind the hands, the torso faces the incoming path, and an obsolete meeting no longer prevents tracking the next one. The max hand speed, skill scatter, v50, catch windows and body collision law are unchanged.

### Fixation

The calibration uses a stepped low flight at 30 m/s between equal heights 15 m apart. The gaze axis follows the horizontal bearing, as in the existing camera. All 63 arrival phases have 64 trials per setting. Sixteen bisections use common draws. The objective is the square root of the trace of the positional covariance about the sample mean at crossing. Only frames delivered by then enter the forecast. **k_fix = 0.4001922607421875** is fixed for everyone. The central 5 degrees change visual noise, including build, and observation covariance. Radar has no gain. The gaze choice now prices central versus peripheral precision.

| Clarity | Unscaled σ, cm | Fixed σ, cm | Fixed bias norm, cm |
|---|---:|---:|---:|
| 0.4 | 25.62 | 10.26 | 0.275 |
| 0.7 | 17.52 | 7.0002 | 0.251 |
| 1.0 | 8.75 | 3.50 | 0.102 |

### P1

Across all distances, routes, initial facings, warnings and ratings, the baseline secured 89/4,704. The optical-only control secured 113/4,704. CX-6H secured 504/4,704. Body-first contacts numbered 1,236, 1,150 and 1,178 respectively. These are separate playbacks. Different decisions change subsequent trajectories.

| Catching | Reachable of 12 | Secured of reachable | Overall |
|---|---:|---:|---:|
| 0.4 | 6 | 2/6 | 16.7% |
| 0.5 | 6 | 4/6 | 33.3% |
| 0.6 | 7 | 5/7 | 41.7% |
| 0.7 | 7 | 4/7 | 33.3% |
| 0.8 | 7 | 4/7 | 33.3% |
| 0.9 | 4 | 3/4 | 25.0% |
| 1.0 | 5 | 5/5 | 41.7% |

The 0.7 gate uses the same optimistic two-palm reach oracle as CX-6G on each recorded path. Baseline 0/2, fixation alone 1/2, final 4/7. At 0.7 all seven reachable passes were heard. All three residual misses hit a forearm before the palms jointly entered the 20 cm window. Each was a stationary-route trial. No secure roll was reached. The replay with delivered beliefs and real technique but an imposed meeting time (arm d) places both palms inside the window on all three. Changing the catch probability would not help those misses.

| Seed | Distance | Set margin | Worse palm gap | Arm d gap | Arm d belief error |
|---|---:|---:|---:|---:|---:|
| 319 | 10 m | 780 ms | 24.1 cm | 19.2 cm | 6.5 cm |
| 613 | 15 m | 429 ms | 33.9 cm | 14.1 cm | 10.1 cm |
| 907 | 20 m | 1,083 ms | 23.7 cm | 14.0 cm | 5.1 cm |

### Longer throws

No warning was heard in the 25–40 m rows. This is beyond the 24.7 m audible range at admission. The old median includes inactive hands. On active catches the hand-set margin was already positive at the median. The set had also been scheduled against a later opportunity when the ball could reach the athlete earlier. Starting at commitment corrects that case. Active late attempts still occur. The table gives baseline → CX-6H. Each distance has 588 trials.

| m | Body first | Active | Late among active | All-row median ms | Active median ms |
|---:|---:|---:|---:|---:|---:|
| 5 | 279 → 264 | 382 → 423 | 65 → 109 | 85.5 → 105 | 612.5 → 468 |
| 10 | 218 → 194 | 430 → 456 | 46 → 57 | 497.5 → 800 | 1106 → 1022 |
| 15 | 152 → 139 | 380 → 403 | 25 → 47 | 227.5 → 556.5 | 1216.5 → 1109 |
| 20 | 151 → 161 | 383 → 372 | 49 → 52 | 145.5 → 377 | 935 → 887 |
| 25 | 124 → 116 | 266 → 272 | 48 → 72 | −46 → −51 | 141 → 590.5 |
| 30 | 106 → 102 | 262 → 266 | 38 → 42 | −42.5 → −36.5 | 149 → 707 |
| 35 | 100 → 90 | 240 → 258 | 22 → 40 | −42 → −42.5 | 146 → 712 |
| 40 | 106 → 112 | 252 → 238 | 28 → 24 | −46 → −52 | 145 → 737 |

## Head contact and live controls

All detection, rewind and verdict logic remains intact. Every witnessed strike now carries its own impulse and Δv from the struck head's effective mass. No threshold enters the engine. See [raw curves](cx/decisions/cx6h/curves.csv), [episodes](cx/decisions/cx6h/incidents.csv) and [initial contacts](cx/decisions/cx6h/initial.csv).

* A moving player now considers commanded acceleration, delivered track age and cross-path uncertainty. Steering can use braking. A contested ball does not by itself authorise contact with a teammate.
* Launch checks cover the swept reach including an extended or low body and anonymous radar. A fractional-ms launch must still be checked on the tick that actually executes it.
* Idle arms come down toward the hips. Strikes start within a slew of reach and use the ordinary hand actuator. A screened strike is held low. The original endpoint test assumed instant extension. M1 now verifies each step's hand speed and the same endpoint. M6 isolates each independently sampled endpoint after sufficient travel. No earlier hit rate is used as a target.
* In the pre-guard replay, both opponent flagrants were forearms against tracked, standing players while steering away (seeds 18 and 39). The final catch and swat controller also checks the arm’s path and folds threatened hands toward the body under the same speed limit.
* Before correcting the goal forecast, the intermediate 42 plays gave 15.53 expected goals and six actual on 38 shots. Multiplying independent probabilities for clearing the floor and staying inside the arch double-counted part of the dispersion. The revised estimator uses the joint lateral and vertical error at the goal plane, integrating polar rays through the actual semicircle. The centred isotropic case is checked against the analytic half-disk probability. Launch, ball, scoring and Keeper rules are unchanged. This changes choices, so the resulting plays are not a fixed-shot sample.

See [development stages](cx/decisions/cx6h/steps.csv). The stages are cumulative engineering probes. They include changed decisions and opponents' responses. The order is baseline, initial approach and catch changes (h1), swept launch checks and approach refinements (h3), arm actuator and screened strikes (finalfast), semicircle forecast (round), then the forearm guard (decisions). Their rate differences do not isolate a causal effect on identical contacts.

### Severity thresholds

| D10 (42 plays) | Count | Zero peak | Per play | Strict cut in N·s | Equivalent cut in m/s |
|---|---:|---:|---:|---:|---:|
| CX-6G flagrant | 112 | 32 | 2.667 | 1176.770550 | 73.548159 |
| CX-6H flagrant | 7 | 4 | 0.167 | 797.034908 | 49.814682 |
| CX-6G teammate | 309 | 65 | 7.357 | 1143.481624 | 71.467601 |
| CX-6H teammate | 35 | 5 | 0.833 | 744.367063 | 46.522941 |

The cuts are rounded here. Use [full precision](cx/decisions/cx6h/thresholds.csv) with a strict greater-than test. Both limits require zero events over 42 plays. Each cut is therefore the largest qualifying witness. Removing only zero-impulse episodes would leave three flagrants and 30 teammate incidents. For both longer samples the curves are flat at zero for all thresholds.

Of the seven opponent flagrants, all struck prone athletes. Four involved avoidance, two a dive and one a run. Five had a tracked identity, one only a nearby anonymous radar return, one neither. The highest impulse occurred on the last of those (seed 40 at 10,509 ms). The other two positive peaks were 134.98 and 13.48 N·s. [All movement and posture counts](cx/decisions/cx6h/heads.csv) include non-flagrant contacts as well. No lunge or servo-only episode occurred in the final sample.

On seeds 37–42 the spot is x=90. The fixture places B:01 at 90 + 6 + 3 = 99, y=50 and B:11 at 99, y=50. At tick zero they overlap. This accounts for six teammate episodes (0.143 per play). The other 29 alone still exceed the floor. Neither the placement nor the contact verdict has been edited to remove them.

### Live results

| 42 plays | Passes completed | Carry spells | Tackles | Shots | Goals | Hand / body saves | Saves per shot | Dives / lunges per play |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CX-6G | 0/6 | 8 | 1 | 35 | 12 | 2 / 12 | 40.0% | 8.45 / 0.45 |
| CX-6H | 1/7 | 20 | 0 | 37 | 13 | 9 / 12 | 56.8% | 2.50 / 0.05 |

Direct / high / bounce releases were 28 / 6 / 1 and 34 / 0 / 3 respectively. [All plays](cx/decisions/cx6h/plays.csv). Both [long sets](cx/decisions/cx6h/long.csv) had 16 possessions comprising 40 imposed carrier runs, 32 tackles, eight strips, eight turnovers and two arrow releases. Neither set includes pass or shot decisions. [K1 saves](cx/decisions/cx6h/K1_by_family.csv) were 171 → 277 of 350 hard, 62 → 76 of 147 lobs and 183 → 260 of 413 bounce shots. The [full map](cx/decisions/cx6h/K1_save_map.csv) separates the placement and rating cells.

### Receiver paths

[Receiver evidence](cx/decisions/cx6h/receivers.csv) includes route, signal lead, decision samples, XY separation and hand feasibility. The path-based oracle went from 1/6 to **0/7** for the intended player. The completion on seed 3 went to A:03 instead of A:04. All seven chose Meet during flight. That choice did not put the receiver on the right path.

* On the four snap-40 releases the warning arrived 197–313 ms before release. At the sample all had ready hands. Release-time distances from the intended receiver to the announced point were 2.47–4.41 m, and the oracle’s hand miss lower bounds were 0.39–3.57 m. The called route on seed 1 projected a player ahead of where he ran. He was already moving away at release. His last usable flight error was 1.04 m. Seeds 2, 3 and 5 had no unexpired scripted route and forecast errors of 0.21, 0.15 and 0.11 m.
* The other three catches were unready at the sample. Seed 18 had no delivered warning and 4.86 m minimum miss. Seed 38 was warned but late by 10 ms. Seed 40 had no usable pre-contact flight observation. The launch observer has no recorded decision projection on 18 and 40. Blank fields mean unavailable.
* Across the full P1 sample the four arms put 1,669 / 1,648 / 823 / 757 of 1,677 in-window. Actual security was 504. No imposed arrival or other observer information enters the controller.

### Timing

[Decision costs](cx/decisions/cx6h/cost.csv) include all groups. The extra [single-core replay](cx/decisions/cx6h/cost_replay.csv) uses Release fast mode pinned to one logical CPU with a concurrent test process. Its play rows and predictions match the first fast run byte for byte.

| Non-carrier group | Median µs | P90 µs | Earlier hard limit µs |
|---|---:|---:|---:|
| Near offence | 66.17 | 106.72 | 60 |
| Far offence | 62.24 | 99.86 | 20 |
| Keeper | 61.03 | 100.93 | 60 |
| Archer | 26.88 | 38.78 | 50 |
| Near defence | 51.23 | 102.72 | 60 |
| Far defence | 49.48 | 91.66 | 20 |

Near offence, both far groups and Keeper exceeded earlier budgets. Timing is report-only here.

## Proposals for review

1. Have the lead define a non-overlapping short-field starting arrangement. Keep this exact fixture for regression. The largest-observed thresholds in this small sample do not support a severity recommendation.
2. Replay chosen versus imposed meeting times on identical feet and torso paths. The three gate misses reached the hands in arm d without any new physical ability. Isolate the early forearm contact before considering changes to a window or accuracy parameter.
3. Pair the same throws and routes across receiver ratings. Record the planned and actual path through windup, including follow-up releases where the current trace has no decision projection. The present grid changes seed with rating and does not establish a skill curve.
