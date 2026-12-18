# OWNER BRIEFING

1. **IMPLEMENTED** changes to interception, pass forecasts and signalling, and avoidance of grounded and diving players. **TESTED** in the compiled fixtures. No change to rules or ratings.
2. Keepers touched 11 of 36 shots and saved eight in the combined run, compared with two touches and one save on 37 shots before. A legal hand path was found for 30 of 36. Only one shot actually met a Keeper's hand, and it scored.
3. All six snap-40 passes still failed. Four receivers heard a call. One chose to meet the ball. Head incidents still include 20 opponent episodes against prone players. These samples cannot establish league rates.
4. No rule decision is required to replay this work. Reachability outside the demonstrated paths remains unresolved.
5. Claude should replay the five comparisons, especially the remaining gap between forecast and hand arrival. DreLen decides adoption. Save percentage and shot mix were measured without tuning.

## Gates

| Check | Result |
|---|---|
| Python | 1,830 passed, 23 subtests passed in 1,632.16 s. No Python match source or reference change. |
| Linux | 8/8 Release CTest before the final pricing correction. Reran the complete decision executable after it, including the exact comparison, and passed `report.py --gate`. The other seven executables do not use delivery pricing. Contact and perception signatures, EPV seed, rule map and 289-parameter standards scan passed. |
| D2 | [95,497 paired view checks](cx/decisions/values.csv), 3,398,553 actions, 96,785 signals. Includes K1 hidden ball and rating changes, commands and hand targets. |
| D3 | All seven [live outcomes](cx/decisions/marginal.csv) within two SE. Only six passes and five carries. [Conditional gates](cx/decisions/controlled.csv) passed, including the [24,576 body trials](cx/decisions/body_summary.csv) at 0.85 SE aggregate. Separate uncontrolled wrap and lane comparisons remain diagnostic. |
| D10 | [42/42 ended](cx/decisions/outcomes.csv), 23 goals, ten boundaries, nine Drive Clock expirations. [16/16 controlled drives](cx/decisions/drives.csv) ended. No watchdog expiration. |
| K1 | 910 trials with bracketed trajectories. Every untouched trial crossed in the mouth. |
| Search | [88,488 of 88,531 identical selections](cx/decisions/comparison.csv), all 116 carrier searches. No missing choices. Eight D8 differences and 35 D10 differences. Median and p99 regret zero, maximum 0.00484 EP. |
| D13 | [Fast replay medians](cx/decisions/cost.csv) in µs. Near 47.36, defender near 13.16, Keeper 59.64, Archer 29.54 against 60, 60, 60 and 50. Far 64.96 and defender far 51.91 reported. Active carrier 17.31 ms, deferred. Other jobs shared the machine. Zero counted allocations on 54,359 decisions. |
| Cross-platform and sanitizer | [CX foundation on this branch](https://github.com/drelenj/beastball_simulator/actions/workflows/cx.yml?query=branch%3Acodex%2Fcx-6d) runs Linux, Windows, cross-host hash comparison and sanitizer checks after push. |

### Signature accounting

The arrival and trunk projections change boundary, replay, conditional and distribution prices, including the selected trajectory in some controlled cells. The two mirrored jump rows in specialists differ in the last digit of their continuation, with the same choices. The distribution row there also changes in value. Matched search pairs and the value witness include the new decisions. Changed choices and flight corrections propagate through plays, predictions, roles, shots, passes, heads, incidents and contact impulses and their distribution. Head impulse tables replace head force tables. Drive head records, K1, responses, tracking, strike context, launches and oracle are new. The drive outcomes, A1, B1, controlled body verdicts and other retained decision rows have unchanged signatures.
## What the replay established

Base `codex/cx-6c` at 87374957. [Lead review](cx/CX6C_LEAD_REVIEW.md) at bfa04aecb. No change to canon, ratings, the Python game or its pins. No save-rate or shot-mix target entered search or scoring.

### The goal line and the hand window

* On 27 of the 37 original releases the Keeper's centre had already crossed his own plane by response time. The guard motor drove at an aim without reserving braking distance. Guarding now brakes for the point and the plane. The interception replay has zero such overshoots.
* Stay and Meet had different costs for the same missed ball. The comparison now includes the same missed-flight continuation, including the value of a goal against. The interception search advances the delivered ball by its observation age, refines the closest approach to a reachable palm and considers takeoff against that arrival. The motor corrects a committed track from fresh deliveries inside the existing revision window and aims the available hand at the ball. The catch window, setting time, movement limits and collision law are unchanged.
* In the original six witnessed opportunities there was no active hand attempt at the last sampled passage. In the interception-only replay, of 29 witnessed opportunities, 27 had an aim or forecast miss, one missed the hand window and one produced a hand touch. These diagnostics cannot establish whether correcting one forecast would yield a save.
* [Shot rows](cx/decisions/cx6d/shot_audit.csv) include the best direct and high-arc alternatives from the menu that ordered the release, measured before decision noise. NA means no such alternative was present. On the 31 original menus offering both, mean P(goal) and EP were 0.6674 and 2.093 for direct, 0.4395 and 1.153 for high. After the interception changes alone they were 0.6589 and 2.070, 0.4336 and 1.137 respectively. The original 37 selected arcs were 9 direct, 0 high and 28 bounce. A high apex does not identify which trajectory the search requested.
* [Decision records](cx/decisions/cx6d/responses.csv) give delivered position, velocity, age, Guard, Stay and Meet values, selected target, jump and dive. [Failure stages](cx/decisions/cx6d/stages.csv) use the nearest sampled trajectory to the predicted meeting time and distinguish missing intent, target error beyond the two-hand window, body gap beyond half span, and remaining hand misses. Paths are sampled every 10 ms. A body save can still be a hand miss.

**Reach oracle.** From the first delivered post-release observation plus the athlete's reaction, retain the actual motor state. Work backwards over the undisturbed path before first contact or adjudication in 2 ms increments. Simulate seven braking, running, jumping and diving strategies at 1 ms, including apex and rising interception, with part 1 traction and legal field-centre bounds. Try the part 2 two-hand and either one-hand contact tests. The second start puts the same Keeper at rest one metre in front of goal with the same response time. This found 31 contacts on the original 37 paths. These are constructive lower bounds for isolated motion. The search cannot prove impossibility, does not replay intervening collisions and never supplies the actual path to an athlete. Unresolved includes already out-of-bounds starts. See [per-shot witness and times](cx/decisions/cx6d/shot_audit.csv).

### Receiver timing

The original five passes had one heard call, no delivered ball track at any of 19 receiver decisions, no Meet, and 5.1–8.4 m between receiver centre and aim at forecast arrival. The ball itself missed the forecast point by 0.3–1.7 m at that sample. [Pass rows](cx/decisions/cx6d/pass_audit.csv) include the target and arrival, message, decisions, time of closest approach minus forecast, hand gap, setting margin and first touch. [Routes](cx/decisions/cx6d/routes.csv) give the player and ball paths. Gaps at forecast arrival use the nearest available sample.

The passer previously priced a call against the raw menu leader, which could even be the goal. The call now uses the actual selected throw. A teammate who hears it can run toward the intended point on the intended clock before seeing the flight. This adds no automatic call, sighting or catch. A receiver without a ball track can look toward the believed source or public restart. The passer accounts for preparation and travel together when forecasting the receiver, and corrects the lead without applying body momentum twice. The motor can brake at the signalled point. Tests cover both mirrors, opponent messages and expiration.

### Grounded players and contact

* The 106/166 in the review reproduces for opponent **no-call** rows including forearms. Of 297 opponent verdicts, 131 were flagrant and 59 of those involved thigh, shin or foot, including 39 against prone players. [Raw verdicts by state and site](cx/decisions/cx6d/opponent_verdicts.csv) and [all strike records](cx/decisions/cx6d/strike_context.csv) keep both directions. The [episode table](cx/decisions/cx6d/episodes.csv) counts a pair once per uninterrupted incident, assigning state and intent to its first initiating strike, otherwise first record. Ground contact takes precedence over falling, then voluntary dive, airborne and standing, measured at tick start. A fall can reuse the dive transform.
* A visible trunk can now carry a low silhouette cue. The forecast covers the prone or diving body's longer ground footprint using believed build. It no longer exempts a low body at a contested ball. Anonymous radar returns carry proximity only. Path choice prices lost speed, time and falling, with the head foul cost only against an opponent. Steering still requires delivered evidence. The observer logs identified tracks and nearby radar separately. A track can be old. A nearby return does not prove identification.
* Head records now report actual impulse in N·s. No change to the rewind test or injury rules. A player falling before release cannot execute a pending throw. Grounding with no credited tackler is recorded separately, including the uncredited fall observed in replay 37. The tackle test is unchanged.
## Matched play results

All rows start from the same 42 seeds. Choices can change subsequent states, releases and elapsed time. “Receivers” includes the interception changes. Comparing it with “Combined” isolates avoidance. “Preprice” includes avoidance but still extrapolates the defenders' trunks at constant velocity. [Play rows](cx/decisions/cx6d/matched.csv) · [Totals](cx/decisions/cx6d/summary.csv) · [Distance bands](cx/decisions/cx6d/distances.csv).

| Run | Shots, direct / high / bounce | Mean m | Goals | Reach witnesses | Hand / body | Touch | Saves | Pass completions | Carries / tackles | Live s |
|---|---|---:|---:|---:|---:|---:|---|---|---|---:|
| CX-6C | 9 / 0 / 28 | 40.51 | 30 | 6/37 | 0 / 2 | 5.4% | 1/37, 2.7% | 0/5 | 1 / 0 | 172.22 |
| Interception | 9 / 0 / 28 | 40.51 | 23 | 29/37 | 1 / 9 | 27.0% | 8/37, 21.6% | 0/5 | 1 / 0 | 328.17 |
| Receivers | 20 / 0 / 14 | 40.97 | 23 | 26/34 | 0 / 10 | 29.4% | 7/34, 20.6% | 0/6 | 4 / 0 | 308.79 |
| Preprice | 8 / 0 / 27 | 40.44 | 18 | 28/35 | 0 / 14 | 40.0% | 13/35, 37.1% | 0/6 | 2 / 0 | 395.94 |
| Combined | 20 / 1 / 15 | 39.59 | 23 | 30/36 | 1 / 10 | 30.6% | 8/36, 22.2% | 0/6 | 5 / 0 | 338.65 |

Save means Keeper contact and no goal. Touch classes use the first Keeper contact. The original six witnesses include four goals. The final 30 include 20 goals. Among those 30, 26 had forecast or aim misses, two lacked an attempt at last passage, one missed the hand window and one touched the ball. In the combined sample the direct and high alternatives coexisted on 30 menus, averaging 0.6456 and 0.4539 goal probability, 2.028 and 1.210 EP.

The [original combined forecast](cx/decisions/cx6d/preprice_predictions.csv) summed to 25.82 goals against 18 realised, outside two SE. It allowed opponents to bring hands to the lane while their bodies coasted through the same meeting time. Delivery now also evaluates the trunk at the reachable lane crossing after sensing and response. It combines the existing arrival probability with the silhouette conditional on arrival, projecting launch errors transverse to the flight. It keeps the larger of this hazard and the coasting hazard per rival, without counting both. This applies to shots and passes. With the change, [the new forecasts](cx/decisions/marginal.csv) sum to 22.99 goals against 23 realised on a changed set of shots. This is an in-sample check.

### Passes in the combined replay

| Seed | Heard | Decisions with track | Action sequence | Receiver gap at ETA, m | Ball error at ETA, m | Closest minus ETA, ms | Hand gap, m | Set margin, ms |
|---|---|---:|---|---:|---:|---:|---:|---:|
| 1 | No | 0 | Run ×4 | 8.31 | 0.10 | −55 | 9.14 | −173 |
| 2 | Yes | 2 | Run, Block, Meet ×2 | 1.52 | 0.53 | +17 | 0.77 | −139 |
| 3 | Yes | 1 | Block ×3, Stay | 2.76 | 2.03 | +13 | 2.12 | −170 |
| 4 | No | 0 | Run ×5 | 7.55 | 0.35 | +90 | 8.04 | −58 |
| 5 | Yes | 1 | Run ×2, Stay | 8.62 | 1.45 | +171 | 3.06 | −10 |
| 6 | Yes | 0 | Run, Block | 2.34 | 0.24 | +37 | 2.99 | −50 |

The closest hand remained outside the 0.20 m window even in seed 2. On seed 6 another teammate's body touched first. No pass underwent a successful catch. A heard call does not compel a player to choose it. No new readiness or play-priority rule was introduced.

### Head incidents by struck state

Each cell is teammate / opponent / opponent flagrant. The final column counts identified targets across both teams. [Full counts](cx/decisions/cx6d/head_states.csv).

| State | CX-6C | Before avoidance, same other fixes | Combined | Identified in combined |
|---|---|---|---|---:|
| Standing | 17 / 23 / 15 | 35 / 22 / 16 | 33 / 11 / 8 | 26 |
| Airborne | 12 / 16 / 12 | 5 / 7 / 5 | 6 / 2 / 2 | 2 |
| Diving | 8 / 5 / 4 | 11 / 13 / 7 | 15 / 9 / 2 | 13 |
| Prone | 10 / 20 / 19 | 63 / 25 / 25 | 51 / 20 / 20 | 44 |
| Falling | 2 / 9 / 0 | 5 / 7 / 0 | 6 / 4 / 1 | 8 |
| Total | 49 / 73 / 50 | 119 / 74 / 53 | 111 / 46 / 33 | 93 |

The [753 raw contacts](cx/decisions/head_impulses.csv.distribution.csv) in the combined run have median, P90, P99 and maximum impulses of 5.92, 152.79, 536.11 and 730.12 N·s. There were 129 opponent flagrant verdicts, 48 with leg or foot contact. One incident can generate many verdicts.

## K1 and the longer fixtures

K1 uses one 10 ft Keeper starting centrally 1 m in front of goal. It sweeps uniform ratings 0.4 through 1.0 by 0.1. Each launch uses the same seed across ratings. The Keeper senses, chooses, moves and contests, with a second evaluation against changed hidden truth. The shot solver starts 2.5 m above the ground, scanning elevations from −10° to 75° in 0.5° brackets and refining crossings. It takes the low, high and single-bounce roots separately. It brackets 130 of 360 requested combinations at 15, 25, 35, 45, 55 and 65 m, speeds 21, 25, 38 and 51 m/s and five placements. Unbracketed requests have no trial and no denominator. Save means a touch followed by control, reversal or a non-scoring exit on that flight. A touched ball that scores is a goal.

| Launch | Trials | Hand | Body | Touch rate | Saves | Save rate |
|---|---:|---:|---:|---:|---:|---:|
| Hard | 350 | 12 | 90 | 29.1% | 86 | 24.6% |
| Lob | 147 | 2 | 7 | 6.1% | 8 | 5.4% |
| Bounce | 413 | 7 | 92 | 24.0% | 81 | 19.6% |

[Distance × speed × placement](cx/decisions/cx6d/save_map.csv) · [Rating and branch](cx/decisions/cx6d/by_rating.csv) · [Each launch](cx/decisions/K1.csv). These are different feasible grids and single draws per cell and rating.

[Longer fixtures](cx/decisions/drives.csv) retain all 16 controlled possessions and 40 carry scrimmages. There were 32 tackles, eight third-tackle turnovers, eight strips, two live arrows and zero head incidents. There were no passes or shots, so no save denominator. These fixtures prescribe running and contact.

## Reproduction

Run from a full clone with the three intermediate CX-6D commits available. The paired policy script uses the latest observer for each stage. Run the decision comparison from an ordinary Release build without CX_FAST_ONLY.

```sh
cmake -S engine -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel 2
ctest --test-dir build --output-on-failure
python3 engine/tests/decision/report.py build/decisions --gate
diff audit/native/cx/decisions/signature.txt build/decisions/signature.txt
bash engine/tests/decision/paired.sh /tmp/cx6d-matched
```

The [signature](cx/decisions/signature.txt) includes the raw oracle, responses, tracking, launch offers, strikes, drives and K1. The raw paths remain in the generated build output. The earlier matched tables and historical force records are under [CX-6C](cx/decisions/cx6c).

## Proposals for lead review

1. Replay the remaining 17 witnessed goals with aim errors under separate delivered-flight and perfect-flight observer controls. Separate forecasting error from motor and capture timing without giving the match player access to truth.
2. On the six snap-40 starts, compare the same arrival paths with and without a timely acknowledged pass assignment. A commitment after acknowledgement would need a design ruling. It has not been added.
