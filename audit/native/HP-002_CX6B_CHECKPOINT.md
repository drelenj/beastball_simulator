# OWNER BRIEFING

1. The compiled engine now uses individual decisions for defence, aerial and loose balls, goalkeeping and archery. The 42-play lab completed.
2. Players can coordinate from delivered signals, contest a ball and act on their own forecasts. The test harness records head-contact verdicts per play.
3. **IMPLEMENTED and TESTED with misses.** Far-player decisions exceeded the hard time limit. The lab produced no carrier run spells and no live arrow leaving the bow. Controlled tests cover takedowns and arrow release.
4. Speed remains a blocker for the performance gate. Live tackle, strip and arrow evidence needs more plays. Penalty enforcement and the match rules engine belong to CX-7.
5. I recommend independent replay of the evidence and retaining the original budgets for performance work.

## Scope and gates

Base 790caab0 on codex/cx-6q. Specification 794fedd54, part 3c v1.1 §§11–13 and 16. All evidence below is under [cx/decisions](cx/decisions/). The Python simulation, prior Python identities, carrier search, play judge and physical targets are unchanged. The C++ roster adapter adds an explicit 0.6 path with the four authored Archer ratings. It checks 712 rows including 65 Archers. The 42 matched scenes retain the lab's uniform skills.

| Gate | Evidence |
|---|---|
| Python | 1,830 passed and 23 subtests passed in 1,363.60 s. No changes under b1 or native. Standards scan passed for 286 sourced parameters. Seed regeneration check passed. |
| CX-1 through CX-6Q | Existing signatures checked by the CX workflow. Decision changes enumerated below. Old roster path and witness tests retained. |
| D2 | 32,981 hidden-world comparisons, no changes across 1,656,576 action and 43,746 signal entries. The twin rebuilds a view after changing hidden ball, athlete positions, velocities and ratings while preserving delivered evidence. Rankings, options, motor parameters, gaze, signals, conditional technique and selections compared. |
| D3 | Five sampled marginal outcomes within 2 SE. No tackle or strip sample. Controlled rows unchanged. |
| D10 | 42/42 ended, 87.621 simulated seconds, longest 3.992 s. No watchdog or expiration. |
| D11 | Conditional high hits 18 to 0. Duplicate pursuits 812 to 720. Every tested count retained chase. |
| D12 | Mirrored jump, loose ball, guard, distribution, target legality, budget, release and arrival checks. |
| D13 | Near, Keeper, Archer within hard limits. Far missed. Carrier speed deferred by lead. |
| Platforms | See the CX workflow on this commit for Release comparisons, Windows contracts, sanitizer jobs, seed reproduction, standards and parity. |

## Live results

| Call | Plays | Goal | Boundary | Decisions | Pass | Shot | Exchange | Block choices | Signals |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Verticals |14|12|2|4644|2|12|0|78|396|
| All block |14|10|4|4837|2|12|0|221|413|
| Freelance |14|9|5|4716|2|12|0|192|407|
| Total |42|31|11|14197|6|36|0|491|1216|

No tackle, change of possession or timeout ended a play. CX-6Q recorded 15,674 decisions, 1,344 block choices and 1,982 signals with the same aggregate goals and boundaries. The play layer now runs defensive and specialist brains and motor commands, so offers, sightings, opponents, contacts and subsequent offensive choices change. The old conditional physics and isolated offence fixtures remain the controls. The changed D10 trajectories affect plays, predictions, pairs, the full-menu digest and derived tables. The new defence, risk, claims, specialists, roles and heads files have no prior signature. Fast and reference agreed in all 32,983 comparisons, including all 14,197 live decisions. Maximum regret was zero. The comparison table and the D2 hash have separate denominators.

* [roles.csv](cx/decisions/roles.csv) uses the family order in engine/src/menu.cpp and the meanings in perception.hpp. Defending field choices included 1,891 aerial meets, 1,836 stays, 362 zones, 97 marks, 66 contains, 66 chases, 52 loose-ball attempts, 32 helps and 14 committed techniques. Their signals were 212 switches, 47 cover changes, 40 helps and 34 claims.
* The defending Keeper selected 214 stays, 188 guard positions, 99 meets and two loose-ball actions. The defending Archer selected 71 draws, 141 aims, 150 holds, 41 aborts, 130 stays and one proposed release. The release check vetoed it. No illegal arrow was fired. The separate D12 panel exercises actual launch and freeze.
* [heads.csv](cx/decisions/heads.csv) records 893 contact verdicts with seed, time, actor, target, team, possession, parts and force. There were 322 flagrant verdicts (137 A, 185 B) and 571 no-calls. These are segment verdicts. They are neither distinct incidents nor enforced penalties.

### D3 marginal

The D10-only [marginal table](cx/decisions/marginal.csv) uses the forecast standard error √Σp(1−p)/n. The observed first loose/drop and the later play-ending boundary are separate events. The earlier controlled D3 tests retain their own population.

| Event | n | Forecast | Observed | SE |
|---|---:|---:|---:|---:|
| Catch |6|.07286|0|.10486|
| Interception |6|.00078|0|.01138|
| Drop |6|.92636|1|.10541|
| Pass boundary |6|0|0|0|
| Shot goal |36|.82169|.86111|.05575|
| Tackle on carry |0|NO_SAMPLE|||
| Strip |0|NO_SAMPLE|||

## Defence and communication

The defender estimates a likely carrier from compatible delivered tracks. Opponent EP at the forecast point and after a stop prices pursuit, containment, secondary support and coverage. A product of believed teammate pursuit probabilities and arrival advantages discounts duplicate work. A heard claim for this player supplies a pursuit prior. There is no common sort or count limit. Zone Coverage prices the zone decision. Takedown compares approach, timing, wrap site, hit, contain, drive, drag, rip and punch before Defending compares commitment against other families. Losing possession of the target before contact and geometry at head height price minor, major and flagrant branches. The last includes three points, a restart and exclusion. Blocked defenders can fight or shed based on the threat.

The §3a channel carries claims, switches, help and the designated caller's coverage changes. The receiver can use delivered instructions in marking, help and coverage. Opponent inference uses the first delivered follow-up movement with Instinct. Direction is a proxy for meaning and does not reveal an opponent's plan.

At 1, 5 and 10 teammates on either mirror, 58 options remained available and the claim reduced duplicate pursuit value in all six comparisons. On the initial 64-seed panel at ratings .4, .7, .9 and 1.0, choices tied 162 to 162. To resolve small value changes, [claims.csv](cx/decisions/claims.csv) expands to 256 common seeds and adds .99. Across both mirrors and the three teammate counts, silent versus signalled pursuits were 192/192 at .4, 192/192 at .7, 196/192 at .9, 232/144 at .99 and 0/0 at 1.0. Totals were 812 versus 720 in 7,680 pairs. The difference concentrates at .99.

In [risk.csv](cx/decisions/risk.csv), seven approach velocities with 64 paired draws each give flagrant probabilities near zero, .1353 and .4128 at position uncertainties .01, .10 and .50 m. High hits if committed were 18/448, 0/448 and 0/448. The final parent chose zero high hits throughout. The conditional technique is recorded before parent reranking. The test demonstrates a change at that decision stage only.

## Air and specialists

* The flight forecast tests capture intervals and the closest horizontal pass, with ground contacts, arrival, readiness, leap, dive and rival reach. The options include leaving the ball, securing or redirecting. D12's paired air scenes scheduled a takeoff at 19.18 ms for contact at 441 ms and verified the hands in the stepped contest. Low balls use approach and pick-up.
* Keeper positions compare believed shot and pass threats, coverage, arrival and exposure when leaving the zone. At 10 and 25 m the mirrored guard y positions were 43.753/56.247 and 43.904/56.096 m. At 55 m both selected centre. Outside positions lose immunity. The Keeper can distribute through the carrier menu and cannot select a scoring shot.
* The Archer compares carrier and off-ball proposals with Disruption, Suppression and Archery. The hit estimate leads the believed target over preparation and 125 m/s flight using Bow Accuracy, hold fatigue and target uncertainty. Freeze value uses five seconds and involvement. The budget price uses remaining cycles and period share, a provisional proxy for future opportunities. The price with five versus one arrow was .248 versus .799 EP early, and .138 for one late. The panel uses anatomical shoulder width as a lateral proxy. The motor separately checks draw, aim, hold limit, live phase, snap hold, target and budgets. A late inert arrow remains spent, a dead-ball one is refunded. [specialists.csv](cx/decisions/specialists.csv) records the controlled fixtures.

### D13 timings

Release on Linux, single decision thread, all 42 plays with the hidden twin. [cost.csv](cx/decisions/cost.csv) uses CX_FAST_ONLY=1 and [cost-paired.csv](cx/decisions/cost-paired.csv) also runs the exact oracle outside the timed region. Both time the primary tick. There were zero tick allocations in the fast run. The shared host also ran Python tests. All times below are microseconds.

| Group | n | Median | p90 | Paired median | §15 aim | Hard limit | Result |
|---|---:|---:|---:|---:|---:|---:|---|
| Near attack |3387|39.32|61.37|43.16|30|60|Pass|
| Far attack |2524|28.77|51.01|29.43|10|20|Miss|
| Near defence |2923|30.42|47.10|32.71|30|60|Pass|
| Far defence |3136|25.62|46.48|26.76|10|20|Miss|
| Keeper |1037|44.57|77.81|47.03|30|60|Pass|
| Archer |1026|26.57|39.43|27.63|25|50|Pass|
| Carrier |164|2478.44|3771.68|2449.55|150|deferred|Report|
| Active carrier search |84|3328.32|4432.85|3372.65|150|deferred|Report|

Stage sampling on seeds 1, 2, 6, 20 and 31 before final off-ball batching found defending aerial-menu medians of 4.31 µs building the scene, 12.44 searching and 11.43 ranking and gazing. This groups by first menu family across distances. Stage medians do not sum to a population median. The final path batches fresh off-ball quality draws, merges sorted IDs and shares pairwise cone calculations while preserving accumulation order. Live menu hashes before and after agree. A local GCC profile-guided build still took 25.42/23.52 µs for far attack/defence. No menu was shortened.

### Reproduction

Use the CX workflow's Release configure and build. From the repository root with the build directory named build, run the following commands.

```sh
ctest --test-dir build -C Release --output-on-failure
python -m engine.tests.standards
python engine/tests/decision/seed.py --check
python engine/tests/decision/report.py build/decisions --gate
diff audit/native/cx/decisions/signature.txt build/decisions/signature.txt
CX_FAST_ONLY=1 build/cx_decide engine/rules/section13.txt engine/rules/epv-v1.txt build/bench plays
python -m pytest -q b1 native
```

## Proposals for review

1. Profile race, airborne and gaze work on the paired scenes in the post-CX-7 performance round. Keep all candidates and the existing budgets.
2. Add longer possession fixtures for the missing marginal outcomes and legal live launches. Preserve the current 42 scenes as controls.
3. Review the head-contact event sequences before using the raw verdict count as a penalty count.
