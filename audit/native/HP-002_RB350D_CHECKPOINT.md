# OWNER BRIEFING

1. **Accomplished.** Implemented and tested three separately switched changes on the RB-3.50c engine. All four PC8 and both EB7 games finished with invariants passed. Pinned both configurations for the lead.
2. **What Native can do now.** A READ runner can accelerate through staging. The handler can use the designer’s cues, time one extra look and compare projected arrival times. Pass consideration uses the thrower’s current capacity and accuracy.
3. **Unproven.** These six games do not measure league performance. The 37 m fresh-arm split is unmet. The historical archives cannot supply every counterfactual input. No defensive answer or Over Match work is included.
4. **Blocking.** No dispatch blocker found. The requested 37 m separation is incompatible with the current material and velocity range. Both arms have valid trajectories, including at the low arm’s half speed.
5. **Recommended action.** Review the trajectory evidence and the [designer questions](atlas50d/QUESTIONS.md) before specifying a different physical test. The lead owns evaluation.

## Gates

Built on 1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce with CPython 3.13.5. The governing answers were read from claude/hp002-audit with the block’s P1–P5 overrides. Coaching, prior v6, physical ratings, decision noise and the 22 defensive answers were left alone.

| Gate | Result | Evidence |
|---|---|---|
| a | TESTED | [Full suite](atlas50d/suite.txt), 1,517 tests and 23 subtests passed. After adding observation deletion, complementary SET scenes and trajectory tests, the [targeted run](atlas50d/targeted.txt) passed all 154. No engine edits after the full run. |
| b | TESTED | Six [legacy rows](atlas50d/legacy.txt) byte-identical. All 22 existing K10 identity records compare equal to base. 18 distinct preflights passed in [A](atlas50d/preflight-a.txt) and [B](atlas50d/preflight-b.txt), with [EB5 and EB6 repeated](atlas50d/preflight-current.txt) on the finished code. PC7 matched all four [archived games](atlas50d/probe.txt), including score, trace, state, digest and calls. |
| c | PARTIAL | Mirrored threshold, clock, missing observation, pressure, race, delay, conflict, catch and live alignment tests passed. The expected fresh 37 m split did not occur. Both trajectories are asserted in the regression test. |
| d | TESTED | 53/59 staged READ meets at or above 25% and 25 completed READ gives. |
| e | IMPLEMENTED and TESTED with data limits | [Archived replay](atlas50d/OFFLINE.md), [recovered PC7](atlas50d/RECOVERED.md), [results](atlas50d/RESULTS.md). Tables regenerated identically with the commands below. |
| f | TESTED | All six games matched one versus four lanes on every common field, including state, trace, score, steps, box score and calls. Only the one-lane PC8 observation supplement was excluded. |
| g | TESTED | All samples and replays reached final without a watchdog failure. |

FINAL3_K10_RH and FINAL4_K10 have identical settings and pins. FINAL2_K10_RB345 and FINAL2_K10_CL are preserved historical rows, not fresh passes. The latter retains 61–81 from its earlier engine while its switch tuple in the supplied base already equals FINAL3_K10, which replays 70–105. No historical pin was rewritten.

## Evidence

The [complete sample](atlas50d/RESULTS.md) lists all scores and hashes, 22 card rows per arm, SET-FREE and SET-MAN splits by mirror and restart, first and overlapping gate failures, selections, per-play Dagger and Seam observations, shot-independent pass lengths in 5 m bands and sample rating deciles. Counts use actual samples, including zero-exposure strata.

| Garvian–Ala | Seed 1 | Seed 2 | Seed 3 | Seed 4 |
|---|---|---|---|---|
| PC7 | 83–106 | 80–103 | 113–105 | 81–127 |
| PC8 | 73–106 | 88–122 | 71–153 | 75–73 |
| EB7 | 71–89 | 48–82 | — | — |

| Measure | PC7 | PC8 | PC8 minus PC7, paired mean ± SE |
|---|---:|---:|---:|
| Points per ledger possession | 0.908 ± 0.023 | 0.878 ± 0.063 | −0.031 ± 0.079 |
| First, % executed | 24.52 | 14.27 | −10.25 ± 4.09 pp |
| Counter, % executed | 15.32 | 5.67 | −9.65 ± 3.48 pp |
| Exit, % executed | 58.49 | 77.66 | +19.17 ± 2.91 pp |
| Pass length, m | 12.74 | 12.57 | −0.17 ± 0.25 |

These are equally weighted games. Both scores divided by all ledger possessions give points per possession. Branch is the last handler decision. Scans count separately, so one PC7 play formerly labelled first is now a scan. Calls are paired by game seed only. The large per-card tables use requests as denominator and a separate table shows executions.

* PC7 had 111 requested and executed cards, 683 handler decisions and 61 scans. Of 121 true first-pass predicates, 26 selected the target. First failures were 18 late, 14 pressure, 20 unseen, 31 long and 12 other. PC7 did not persist every safety gate. Unknown reasons remain in other.
* PC8 had 113 requested and 110 executed cards, 651 decisions, 61 scans, 1,256 observed conditions, 267 true and 382 feasible menu candidates including exits. Of 73 true first-pass predicates, 14 selected the target. First failures were 12 late, 8 pressure, 10 unseen, 24 clearance and 5 other. All co-failures appear in the raw gates. None of the 26 motion-card exchanges gave. These are distinct from the READ play.
* PC8 had 16 FREE fallback snaps across all calls. Six were late motion and ten lacked available slots on both sides. Among the 22 concepts, Sweep had one late motion and Wedge and Return each had one unavailable-slot fallback. Seed 4 had foul/offside ends on Seam restart 2/69 and Scissors 3/129. These are recorded outcomes, not invariant failures.
* The pass observer measures true separation to the named target at open-play release. The next direct control by another teammate counts as completion. This excludes snap and restart deliveries, so totals differ from the box. PC7 completed 557/805 and PC8 491/694. QUICK’s 22 m category excluded 984 of 2,532 distance checks after preliminary space and reach checks. This does not imply those candidates would pass the remaining gates. Observed maximum distances aggregate valued ordinary passes by passer across games, using separate within-sample Power and Accuracy ranks.
* Release and catch columns in the call tables count all attacking open-play passes through the next restart for labelled attackers. They do not imply the last selected target received the ball. A handler can select multiple options over the life of a card.
* PC8 Dagger D reached 11 m on 0/5 plays. All five scripts ended on release. Seam D crossed midfield on 0/4 plays, with two releases, one dead ball and one foul/offside. No blocking engagement involving D was recorded in either set of paths. The observer samples before each physics step through the last active script update. No route endpoints were changed.

### READ gate

| Seed | Requested | Staged and met | Relative speed % P10 / P50 / P90 | ≥25% | Give | Keep | Other | Completed READ |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| 1 | 35 | 34 | 24.93 / 29.67 / 32.61 | 30 | 16 | 2 | 16 | 16 |
| 2 | 31 | 25 | 25.10 / 29.21 / 32.14 | 23 | 9 | 1 | 15 | 9 |
| Both | 66 | 59 | 25.02 / 29.51 / 32.60 | 53 | 25 | 3 | 31 | 25 |

Seven cancelled on late motion. Other included 21 forward-direction failures and 10 passing-speed failures. All handoff completions were 25 planned, one coordinated and 30 opportunity. The launch runway uses the runner’s acceleration and the squared speed needed to reach PASSING_SHARE. At the snap the inward velocity plus own acceleration through expected secure time must reach the threshold, capped at own maximum speed. The actual read still checks the observed relative velocity and direction. No extra staging threshold was fitted.

### Recognition and range limits

The [pre-simulation replay](atlas50d/OFFLINE.md) used the 641 archived PC6 handler observations, evaluating PC7 predicates on them. PC7’s archive had handler choices without the observation tuples. Its unavailable counts are shown explicitly. A fresh hash-checked observer then recovered 683 PC7 rows. [Recovered replay](atlas50d/RECOVERED.md) includes only comparisons supported by those rows. Each compressed replay contains the before and after predicates keyed by game and time. Replay cannot predict movement following another decision. Missing catch projections, personal timing, release history and contests cannot be reconstructed reliably from one position. The offline release proxy is positive depth velocity. Live recognition also checks displacement and keeps observed releases for the handler. Per-handler state is separate from mesh keep.

The new switches are independent in the measured PC7 family. PC8 adds read_staging_stride, playbook22_designer_v1 and pass_range_by_ability. EB7 adds both adaptive coaches on prior v6. Projection, pressure, personal clocks, motion vetoes, uncertain observations, available lanes and exit order are evaluated before PRISM choice. No extra perception noise or rating-dependent thresholds. The 1 m settle check is a coaching measure, not an extra target veto. Landmark reporting covers selected observable planes and settle points. It does not reconstruct every intermediate route turn between frames. The deletion tests cover each card’s constructed positive cues and the real empty-track fallback, not exhaustive permutations of all possible observations.

Reach uses the actual material path at the launch solver’s upper pitch bracket, a conservative whole-speed cache and the exact solver at the fringe. Nominal start and target are at 1.6 m. Ordinary passes also check receiver-safe delivery speed. Actual release retains the engine’s current ball height, fatigue cap, Touch error and geometry rejection. Accuracy uses the mean overlap with the receiver’s roster reach under the linearized uniform yaw cone. For half-spread b and reach r this is 1 − b/(2r) up to r and r/(2b) above it. Utility loses its absolute magnitude times the miss probability. There is no accuracy veto. This is an estimate of lateral coverage, not observed completion probability.

The fresh minimum and maximum launch speeds of 67.05 and 134.1 m/s both reach the 37 m target at 1.6 m, in 0.5574 and 0.2785 s. Even 33.525 m/s reaches it in 1.1296 s. A synthetic reduced-capacity test demonstrates lost reach separately. No new time or range cutoff was introduced to force separation. [Designer questions and measured distributions](atlas50d/QUESTIONS.md) list unresolved interpretations, including seals, path direction, Boot rollout and clear recognition.

### Reproduction

From the repo root with the simulation dependencies on PYTHONPATH, regenerate the offline reports with the following commands. The PC7 comparison uses the archived atlas50c/one games and local probe files. The four-lane evidence is retained alongside the instrumented one-lane records.

```sh
python3.13 -m audit.native.atlas50d.replay > audit/native/atlas50d/OFFLINE.md
python3.13 -m audit.native.atlas50d.replay --recovered > audit/native/atlas50d/RECOVERED.md
python3.13 -m audit.native.atlas50d.report > audit/native/atlas50d/RESULTS.md
```

### Seed-1 pins

Engine and replay code 771f4d2. Evidence commit 2ae4ec6800b37cc426876d7f0c28444e62c4eca4. Both entries are in audit/native/soak/identities-k10.json on workbook 6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5.

```text
FINAL4_K10_PC8 73–106
trace  f40227ae98e63fe951a679365ccf87adec0238a246a0b52bfa5c23ffd0e3d037
state  0340b1ddce6147f6c6146595f50d177803114014bb451435ca630f34877945f7
config 259bea601a1dfb4648993432f840f71c62d793d49c0b68dd100b4afaee8d6daf

FINAL4_K10_ATLAS_EB7 71–89
trace  4fb3a3e30adc11037854985d3b7e91f3bdce7b836b2a1f28d240e3916c861cd3
state  6bd648f512bb48f576b3ae6a9bc958a77fd0df14ea839292c80ebe8d81151577
config 015f7da765a4ed1968362321cef1d5d82e19c0fec856c11aae03baa2581bf80e
```
