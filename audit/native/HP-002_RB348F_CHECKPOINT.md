# RB-3.48f checkpoint

## OWNER BRIEFING

1. Added the late-read eligibility check, delayed secure-control reconciliation and per-mesh read witnesses under `read_handoff`.
2. Native only offers a scheduled mesh when the Reflex-limited read fits before or at the meet. A runner can keep his commitment when a delivered custody cue supersedes a coarse flight or loose status.
3. A catch still in transit to the runner's perception remains unknown to him. The evidence covers controlled scenarios and two full games.
4. No open CANON questions. The lead resolved the eight prior unmatched gains by checking the next holder.
5. Review the release decisions against their delivered signals and compare each scheduled-read forecast with the belief and physical witnesses.

Base `e70975a9d0190378436ec16acb88bbda8e5f7598`. Engine commit `18739bc6be6ef9ea94f7cce99f058f091c257bf7`. CPython 3.13.5. Sample configuration `FINAL3_K10_RH` on the 10 ft Keeper workbook.

| Scope | Status |
| --- | --- |
| Feasible mesh timing and custody reconciliation | DESIGN COMPLETE / IMPLEMENTED / TESTED |
| Release and scheduled-read evidence | DESIGN COMPLETE / IMPLEMENTED / TESTED |

## Implementation

- Mesh eligibility uses the exact rounded scheduler with the existing Reflex floor. If the read falls after the forecast meet, the offer fails with `read_after_meet`. The ordinary in-window read remains available under its existing conditions.
- The coarse possession status can still report flight or loose after the intended carrier secures the ball. The runner now compares that status with the latest delivered custody observation. The normal perception frame records custody at capture. Timestamped public ball events can supply a newer cue between frames. Both paths use the existing perception latency. A delivered cue that identifies the intended carrier as holding the ball supersedes the coarse status for the run-cancellation check. A later delivered release again permits cancellation. This change does not alter the possession tracker, broaden who can be read, or override the other reasons to end a run.
- The release witness records the coarse signal and its capture, delivery-due and view times, with the custody cue the runner received. The independent audit also records the physical ball mode, true holder, secure time and last ball event. Physics records the exact release event when it ends the measured run. Decision witnesses may later refer to the same run ID as a physics witness. A catch newer than the latency cutoff cannot rescue the decision without violating the belief boundary.
- The forecast witness stores the selection-time projection at the scheduled read. It interpolates position over the called path and uses the shared run-up model for speed along that distance. The read-side belief uses the then-current perceived runner track. The physical witness measures the two actual athlete velocities and hand separation at that instant. The comparison includes scheduled turns where the target was ineligible and therefore absent from the read menu. The projection does not enter the eligibility check at the read.

## Reproduction

```sh
python3.13 -m pytest -q b1 native
python3.13 -m native.rulebook.scoring_audit --legacy --six-only
python3.13 -m audit.native.soak.run preflight FINAL3_K10
python3.13 -m audit.native.soak.run --game ga-s01 --game ga-s02 play FINAL3_K10_RH one 0 1
for lane in 0 1 2 3
do
    python3.13 -m audit.native.soak.run --game ga-s01 --game ga-s02 play FINAL3_K10_RH four "$lane" 4
done
python3.13 -m audit.native.rh48.evidence one four
```

## Gates

| Gate | Result | Evidence |
| --- | --- | --- |
| a) Full suite `pytest b1 native` | PASS | 1040 passed, 23 subtests passed in 1568.83s (0:26:08) |
| b) Legacy hashes and `FINAL3_K10` | PASS | All six legacy rows matched byte for byte. Switch-off seed 1 reproduced 70–105, trace `9c58d15de4642bb45413dbd120f3541b25f071d38eb1ed9554724e0e804cd268` and state `8fef91420802c731655d2f4c59dcedac3accde07cefdec046f5252390a2004e5`. |
| c) Controlled mesh and custody scenarios | PASS | 30 focused tests. A late scheduled read produces no offer. A catch cue continues the run only after delivery, including during the direct-possession threshold. A later release cue ends the run. |
| d) Garvian–Ala seeds 1 and 2 | TESTED | Both reached final with invariants passed. All observed mesh schedules met the deadline constraint. |
| e) One versus four lanes | PASS | Both game records matched byte for byte, including the ball-cue and scheduled-read witnesses. |
| f) Screen legality | PASS | No screen-attributed illegal-contact fouls across 2 engagements. |

[Full suite](rh48f/pytest.txt) · [Legacy rows](rh48f/legacy.txt) · [FINAL3_K10 preflight](rh48f/final3-preflight.txt) · [Focused tests](rh48f/scenarios.txt) · [Compact state resume](rh48f/compact-snapshot.txt) · [View round trip](rh48f/view-roundtrip.txt)

The four-lane wrapper reported exit 1 while each lane logged exit 0. Both completed game records matched their one-lane copies byte for byte.

The two-game sample had 61 decision-time overrides while the intended carrier physically held the ball. In 58, he held it at the coarse frame's capture time. In three, he caught it after that frame and the event-timed cue had arrived. Three run cancellations occurred after a catch that was still within the 200 ms delivery delay. Two overrides occurred while a subsequent physical release was still within that delay, by 164 ms and 64 ms at the decision. In both cases the delivered frame reported a former pass while the same frame's custody cue showed a catch. The later physical release had yet to reach the runner. The fix uses the available evidence at the decision time.

## Two-game sample

| Seed | Score A–B | Starts planned / coordinated / opportunity | Completions planned / coordinated / opportunity | Called offers / choices / reads / give / keep | Shot-clock turnovers A / B | Screen engagements / fouls |
| --- | ---: | --- | --- | --- | --- | --- |
| 1 | 68–141 | 0 / 3 / 15 | 0 / 2 / 12 | 21 / 16 / 5 / 3 / 2 | 5 / 4 | 1 / 0 |
| 2 | 85–92 | 0 / 0 / 20 | 0 / 0 / 17 | 21 / 17 / 2 / 0 / 2 | 8 / 5 | 1 / 0 |

| Handoff kind | Starts per team-game | Completions per team-game |
| --- | ---: | ---: |
| planned | 0.00 | 0.00 |
| coordinated | 0.75 | 0.50 |
| opportunity | 8.75 | 7.25 |
| Total | **9.50** | **7.75** |

Called mesh outcomes were **3 / 4 / 0 / 26** give / keep / other / no read. **7/33 (21.2%)** choices reached a read. The sample had **10.50** offers, **8.25** choices and **5.50** shot-clock turnovers per team-game. **31/31 (100.0%)** admitted mesh answers were delivered before the read time. Immediate reads recorded **36 / 35 / 36** give / keep / other. The engine emitted **31** completion events with **zero untagged**. Every completion matched a tagged start by command ID.

### Called-run forecast

| First failed condition | Seed 1 | Seed 2 | Total |
| --- | ---: | ---: | ---: |
| `called_time_passed` | 14 | 17 | 31 |
| `carrier_caught` | 1 | 5 | 6 |
| `forward` | 13 | 14 | 27 |
| `inside_window` | 5 | 6 | 11 |
| `none` | 27 | 25 | 52 |
| `passing_speed` | 130 | 115 | 245 |
| `reach_in_window` | 66 | 77 | 143 |
| `read_after_meet` | 6 | 12 | 18 |
| `unobserved` | 1 | 0 | 1 |

Across **534** carrier-decision × call records, arrival forecast P10 / P50 / P90 was **23.1% / 36.6% / 53.2%** of believed top speed, **2.25 / 9.00 / 18.31 m/s** relative speed and **1.29 / 3.56 / 7.80 m** hand gap. Percentiles omit unavailable samples.

### Receiver speed through the exchange

| Stage | Witness | n | Share of top speed P10 / P50 / P90 | Relative speed m/s P10 / P50 / P90 |
| --- | --- | ---: | --- | --- |
| read | believed | 38 | 17.0% / 23.8% / 41.4% | 9.37 / 10.82 / 14.77 |
| read | true | 38 | 12.8% / 23.4% / 41.6% | 5.64 / 10.31 / 15.10 |
| start | believed | 38 | 17.0% / 23.8% / 41.4% | 9.37 / 10.82 / 14.77 |
| start | true | 38 | 12.8% / 23.4% / 41.6% | 5.64 / 10.31 / 15.10 |
| complete | believed | 31 | 15.2% / 23.5% / 39.7% | 7.43 / 10.58 / 13.89 |
| complete | true | 31 | 12.9% / 21.9% / 47.1% | 6.12 / 9.51 / 15.67 |

At admission **23/38 (60.5%)** starts met the physical stride definition. At transfer **18/31 (58.1%)** read completions met it.

### Mesh end reasons

| Reason | Seed 1 | Seed 2 | Total |
| --- | ---: | ---: | ---: |
| `not_admitted` | 2 | 0 | 2 |
| `read_due` | 5 | 2 | 7 |
| `read_unavailable` | 6 | 11 | 17 |
| `run_call_ended` | 3 | 4 | 7 |

### Ball-release witnesses

| Source / action / true custody timing | Seed 1 | Seed 2 | Total |
| --- | ---: | ---: | ---: |
| `decision/ball_released/catch_within_latency` | 0 | 3 | 3 |
| `decision/ball_released/genuine_flight_or_loose` | 18 | 35 | 53 |
| `decision/ball_released/other_ball_state` | 52 | 49 | 101 |
| `decision/superseded/already_held_at_frame` | 20 | 38 | 58 |
| `decision/superseded/catch_after_frame` | 1 | 2 | 3 |
| `decision/superseded/genuine_flight_or_loose` | 2 | 0 | 2 |
| `physics/ball_released/genuine_flight_or_loose` | 26 | 30 | 56 |

`superseded` records a run preserved after the delivered custody cue displaced the coarse release status. `catch_within_latency` records a physical catch that was too recent to have reached the runner. The raw records carry exact timestamps and event IDs.

### Called-mesh forecast at scheduled read

| Witness | n | Speed share P10 / P50 / P90 | Relative speed m/s P10 / P50 / P90 | Hand gap m P10 / P50 / P90 |
| --- | ---: | --- | --- | --- |
| forecast | 24 | 24.0% / 29.8% / 50.0% | 8.10 / 10.31 / 18.03 | 1.18 / 2.13 / 3.17 |
| believed | 24 | 15.2% / 25.8% / 45.0% | 5.21 / 9.12 / 12.97 | 1.74 / 3.42 / 5.17 |
| true | 24 | 14.3% / 29.2% / 44.5% | 5.04 / 9.41 / 12.67 | 1.16 / 3.25 / 4.62 |

**24** called meshes reached the scheduled turn, including **7** where the runner was eligible for the read. The sample JSON contains the three witnesses for each scheduled turn.

[Sample JSON](rh48f/sample.json) · [One-lane records](rh48f/one/games) · [Four-lane records](rh48f/four/games)

## Seed-1 reference

`FINAL3_K10_RH`, Garvian Guardians (A) vs Ala Apex (B), **68–141**.

- Trace `db557342cbf17a9497cd8fd0d4cd8d707c1d7bb876aeff1286c4c2c657a339ef`
- State `b4231828c03da0123e2efbab61cc4c19ecf293421f1c36acce8ddc57b58b328f`
- Config `09a6fee7eec19ab8925179ead0a6701bc12b5f9f502e0188f45626b612ca4dcf`
- Workbook SHA-256 `6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5`
