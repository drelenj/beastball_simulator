# OWNER BRIEFING

1. **Accomplished.** RB-3.50d revised implements the open-menu experiment and records the original PC7 comparison. The engine keeps the existing play geometry, physical limits and officiating.
2. **What Native can do now.** A ball handler can take a live option during a scripted read. Native can compare launches using the handler's power and accuracy, stage READ with an individual runway and consider an exchange below the stride benchmark.
3. **Unimplemented or unproven.** The samples cover Garvian–Ala. They do not measure league effects. The reference search measures target availability in a finite sample. The original observer lacks some candidate-level details listed below. The remaining audit rounds and defensive answers are deferred.
4. **Blocking.** The historical FINAL2_K10_CL alias fails its own saved preflight. The base already maps it to FINAL3 with a different archived identity. Neither the historical row nor its alias was changed.
5. **Recommended action.** Lead review of the gates, sampled decisions and unresolved owner questions before any league comparison. No keep decision is made here.

## Scope and status

**IMPLEMENTED** behind five switches. **TESTED** for the cases in the gate table. The instrumentation coverage is partial. This checkpoint supersedes the earlier 50d results at 866c6c5. The comparison uses the K10 roster, CPython 3.13, PC7 seeds 1–4 before revised play, PC8 seeds 1–4 and EB7 seeds 1–2. EB7 adds both adaptive coaches on prior v6. No league soak was started.

| Gate | Evidence | Result |
|---|---|---|
| a. Full suite | [pytest b1 native](atlas50d/revision/suite.txt) | 1,777 passed and 23 subtests passed |
| b. History | [Six legacy rows](atlas50d/revision/legacy.txt) and [K10 register](atlas50d/revision/HISTORY.md) | Six match. Saved K10 rows unchanged. CL alias exception above. |
| c. Discontinuities, cards, launch physics and information boundary | [Focused tests](atlas50d/revision/focused.txt), [checks](atlas50d/revision/CHECKS.md) and [dense search](atlas50d/revision/dense.log) | 213 passed. Sampled false exclusions 0. |
| d. Baseline and comparison | [Results](atlas50d/revision/RESULTS.md), [decision joins](atlas50d/revision/LINKS.md) and [observer contract](atlas50d/revision/README.md) | All games final with invariants passed. See coverage limits. |
| e. READ staging | 32 staged of 33 requested. Relative speed as percent of runner top speed P10/P50/P90 24.68/29.94/31.79 | 27/32 at least 25%. 17 gives, 15 keeps, one cancelled start. 17 completed READ gives. |
| f. Changed tests | native/test_v3.py test_v3_cognition_module_is_pure | No frozen exclusion expectation changed. First suite run failed on the new solver import. The test now also checks the shared solver's imports and hidden-state access. |
| g. Replay | [Observed versus serial](atlas50d/revision/replays.txt) | See per-game checks for score, trace, state, digest, play calls and box score. Four PC8 workers and two nonempty EB7 workers compared with one lane. |
| h. Completion | [Game rows](atlas50d/revision/RESULTS.md) | All sample games and replays completed. |

## Four paired games

| Match-wide measure | PC7 | PC8 | Change ± paired SE |
|---|---:|---:|---:|
| Wall seconds | 922.95 | 1,128.55 | +205.60 ± 11.60 |
| Decisions/s | 279.57 | 248.08 | −31.48 ± 5.56 |
| Possessions | 219.50 | 344.00 | +124.50 ± 9.82 |
| Points/possession | 0.9082 | 0.8558 | −0.0524 ± 0.0119 |
| Completed passes | 378.50 | 502.75 | +124.25 ± 11.52 |
| Interceptions thrown | 47.75 | 114.25 | +66.50 ± 9.87 |
| Boundary turnovers | 59.50 | 160.75 | +101.25 ± 6.26 |
| Play-clock turnovers | 14.00 | 0.50 | −13.50 ± 2.72 |
| Minor fouls | 0.25 | 0.25 | 0 ± 0 |

The wall-time ratio was 1.22. Times include concurrent tests, two shared CPU cores and more detailed recording on PC8. The sample covers 1,031,530 PC7 decisions over 761 calls and 1,119,072 PC8 decisions over 390 calls. Each game had 40 distinct deciding players. PC7 recorded 111 attack cards, PC8 58. PC8 marked a preference on 237 handler decisions. An ordinary option won 224 of those. PC8 recorded 2 first, 1 counter, 0 exit and 55 ordinary final card branches. PC7 recorded 27 first, 17 counter, 65 exit, 1 scan and 1 without a branch. The detailed tables separate scans, individual predicates, final branches, distance bands, SET matchups, mirrors and restart types.

| Sample | Planned starts/completions | Coordinated | Opportunity |
|---|---:|---:|---:|
| PC7 | 1/0 | 10/9 | 97/82 |
| PC8 | 17/17 | 11/11 | 602/530 |
| EB7 | 17/17 | 6/5 | 296/264 |

## Design choices and limits

See the [source register](atlas50d/revision/exclusions.md) for changed and retained filters. The existing designer cue interpreter and [offline replay](atlas50d/OFFLINE.md) are carried over. A replay cannot predict movement after a different choice.

* **open_menu** takes the union before the unchanged PRISM error draw. A preference reuses the live motor option for a matching pass or exchange. One priority premium starts at 0.75 value units and divides by 1 + elapsed ms / 1,500 and by rank 1/2/3/4 for first/counter/exit/look. READ adds 0.75 to its pair. These are builder defaults. Cue truth selects priority, elapsed time and order grade its size. There is no extra observation noise. A missed cue does not remove the receiver. No duplicated carrier pass or handoff target was observed in PC8.
* **reach_by_ability** uses the current arm, catch height and material. A cached conservative bracket accelerates ordinary launches. The motor's low-root solver checks the fringe. A4 expected loss is positive possession value above zero times estimated lateral miss probability, discounted by 1 + seconds beyond the receiver / 1 s. The estimate uses the motor's angular error and believed reach. A prior failed identical target, aim and speed costs 0.75. This is own feedback retained for the next decision.
* **throw_speed_search** compares the existing 0.4 s rhythm, receiver security speed at 90% and full capacity, limited by current power. Security uses catch capacity and kinetic energy. Lateral coverage averages triangular credit across the uniform lateral error interval at hand reach. Deficit in arrival margin discounts security by 1 / (1 + deficit / reach). Search ranks by this probability divided by 1 + nominal flight seconds. The winning launch discounts the option value for failure risk. Shots compare half and full capacity across the finishing grid using lane and Keeper margins, flight time and aperture coverage. Timing and catch risk are forecasts. Motor and official results remain independent.
* **read_staging_stride** derives the runway from (0.25 × own top speed)² / (2 × available acceleration). Lane approach speed projected through snap security must reach that pace. **stride_as_value** keeps the immediate read open and adds 0.75 times the difference between stride quality and the fraction of combined reach used. Quality is the lower of relative passing speed and forward speed, divided by the stride pace and clipped to [0,1].
* **Feasibility.** The initial capture-position audit flagged two receivers. Both projected into the restricted own zone. The final audit evaluates all receivers from those same 500 sampled decisions using the passer's own Instinct. Of 3,765 checks, 226 were zone exclusions. Independent search verified all 3,539 remaining receivers and 498 field-player finishes. Two decisions belonged to Keepers. The denser search evaluated 15 launches per eligible receiver and 25 per field shot. The method and intermediate files are in the observer contract.
* **Coverage limits.** The PC7 log has ranked choices and legacy comparison flags. It lacks exhaustive negative cue data and the full list of every untried speed or aperture. Non-carrier menus use compact labels and scores. The revised log records speed alternatives for passes and the winning shot plan, without a per-aperture rejection stream. Admission-only decisions without a resolved command remain unlinked, including three PC8 and one EB7 carrier transfer or shot decisions. No hidden state was added to the athlete view to fill gaps.

## Questions for the designer and owner

* Should coordination priority decay by branch and time as implemented? [CHECKS.md](atlas50d/revision/CHECKS.md) gives premium and time-to-contact distributions by seed. PC8 had 21 pressure flags and 30 late flags in 350 card decisions. Median finite time to contact was 3.20 s and median release time 0.25 s.
* Should the QUICK rhythm penalty and transfer premium use these units? 565 of 1,475 measured quick checks were over 22 m. See the per-kind speed distributions in [RESULTS.md](atlas50d/revision/RESULTS.md). The owner questions on Keeper actions, handback status and dribble remain open.
* Both tested arms reached 37 m at full and depleted reserve. The unbounded equal-height pitch bracket at power 0.40 went from 310.0 to 155.1 m and at 1.00 from 531.8 to 359.8 m. Should range reporting separate the motor envelope from the distribution of actual attempts?

## Seed-1 references

**FINAL4_K10_PC8** Garvian Guardians 132–146 Ala Apex

* trace_hash `e4136574ac8125f1ef1ad6ed5aa6352dbbb70be2118b9573c018feac9197b216`
* state_hash `cb2672bfdef77bba88044894c2979c6b544733824020d09ac5977f29decc271c`
* config_digest `ab9dfa68726326a19bbfc103c94217ce4e560e0e3455d56b448c3a155fd5c01a`

**FINAL4_K10_ATLAS_EB7** Garvian Guardians 124–154 Ala Apex

* trace_hash `b38e656c814843e69941dfe0c5a14e1a584b39454f261007623fe93e8699f113`
* state_hash `763f829988a81aa07ff418f6dcc9184216fcc7fd2816d392cf29564e43da32a7`
* config_digest `4c7f8881138e762481cb99fb025cc5495e6dd98548f28f0519b05184971e7cb4`
