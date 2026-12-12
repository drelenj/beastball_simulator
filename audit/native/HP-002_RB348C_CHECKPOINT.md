# RB-3.48c checkpoint

## OWNER BRIEFING

1. Added timed carrier commitments, renewed runner deadlines and exchange-speed telemetry under `read_handoff`.
2. Native can carry toward a chosen runner, schedule a read for the exchange window and resume the ordinary carrier menu after the read or an interruption.
3. Verification covers two full games and controlled scenarios. The league-wide rates and scripted scrimmage use remain unmeasured.
4. No open CANON question was identified.
5. Review the read timing, speed witnesses and movement changes in the raw pairs.

Base `dda97abeeffb2a5eb8acd167d95b4e24bdc5a35d`. Engine commit `0fb0efb80cbaa9d18c1e771816a6c400de46a7cf`. CPython 3.13.5. The trial is `FINAL3_K10_RH` on the default 10 ft Keeper workbook.

| Scope | Status |
| --- | --- |
| Mesh commitment, scheduled read and runner deadline renewal | DESIGN COMPLETE / IMPLEMENTED / TESTED |
| Mesh and exchange witnesses | DESIGN COMPLETE / IMPLEMENTED / TESTED |

## Implementation

- Selecting a mesh stores the runner and forecast meet with the athlete's own admitted movement. The next decision is due at the later of the forecast meet minus one exchange window and the athlete's existing Reflex interval after the choice. The live step yields at that millisecond so the decision can run between normal physics ticks. The ordinary Reaction phase resumes after the read. The existing Playmaking error width of `0.75 × (1 − r)` still applies to choosing the mesh and the subsequent read.
- Any earlier decision for the committed carrier re-forecasts the meet with the same teammate and re-aims through the existing motor. If his observations show the runner unavailable or leaving the exchange route, or the earlier defender arrival check succeeds, the carrier returns to his menu. The carrier infers the runner's continued availability from his local track and has no access to the runner's private commitment. Loss of own ball control and the passing of the original forecast meet can terminate the admitted mesh. At the scheduled turn the existing immediate read options compete with the ordinary carrier options. A new mesh is withheld for that turn.
- On re-aim, the runner takes his revised travel forecast plus the existing exchange window as the new deadline relative to the current time. Release, change of carrier, passing the exchange point, defender arrival and deadline checks still end the run.
- A mesh counts as reaching a read when its committed runner is eligible at the scheduled carrier decision. The raw record distinguishes the scheduled time, the actual decision time and the time the targeted read was offered. A read outcome of `none` includes scheduled turns where this runner never became eligible.
- Each issued give records the believed and actual runner speed share and relative speed at decision, command admission and successful transfer. Belief at decision comes from the delivered track. At admission and completion the witness uses the latest observation available to the carrier, including remembered tracks within their retention window. The actual witness samples both athletes' physical velocities. The movement record tracks semantic changes to admitted locomotion commands, including aim updates. The start and completion timestamps reconcile to their handoff events. The metrics do not enter cognition.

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
| a) Full suite `pytest b1 native` | PASS | 1032 passed, 23 subtests passed in 1310.30s (0:21:50) |
| b) Legacy rows and `FINAL3_K10` | PASS | All six legacy rows matched byte for byte. Switch-off seed 1 reproduced 70–105, trace `9c58d15de4642bb45413dbd120f3541b25f071d38eb1ed9554724e0e804cd268` and state `8fef91420802c731655d2f4c59dcedac3accde07cefdec046f5252390a2004e5`. |
| c) Controlled scenarios at Playmaking 1.0 | PASS | 22 focused tests. A selected 0.6 s mesh schedules one window early subject to Reflex, holds through an intermediate decision, then ends on a newly perceived earlier defender arrival. The runner deadline moves with the re-planned meet. |
| d) Garvian–Ala seed 1 and 2 | TESTED | Both reached final with invariants passed. See paired artifacts and tables below. |
| e) One versus four lanes | PASS | Both games produced identical scores, trace and state hashes, box scores, read and speed witnesses and compressed raw records. |
| f) Screen legality | PASS | Zero screen-attributed illegal-contact fouls across six screen engagements. |

[Full suite](rh48c/pytest.txt) · [Legacy hashes](rh48c/legacy.txt) · [FINAL3_K10 preflight](rh48c/final3-preflight.txt) · [Focused tests](rh48c/scenarios.txt) · [View round trip](rh48c/serialization.txt)

The parallel four-lane shell wrapper returned exit 1 after both games finished. Each lane then returned exit 0 on a resumable invocation. The completed records were retained and both matched the one-lane records byte for byte.

## Two-game sample

| Seed | Score A–B | Run-bys | Mesh choices | Meshes reaching a read | Give / keep / other / none | Handoff starts | Starts in stride | Read completions in stride | Shot-clock turnovers A / B | Screen engagements / fouls |
| --- | ---: | ---: | ---: | ---: | --- | ---: | --- | --- | --- | --- |
| 1 | 82–86 | 228 | 40 | 18/40 (45.0%) | 7 / 11 / 0 / 22 | 23 | 8/23 (34.8%) | 9/18 (50.0%) | 6 / 7 | 3 / 0 |
| 2 | 100–98 | 219 | 35 | 13/35 (37.1%) | 6 / 5 / 2 / 22 | 19 | 9/19 (47.4%) | 8/17 (47.1%) | 2 / 8 | 3 / 0 |

Across four team-games, the sample recorded **18.75 mesh choices**, **10.50 handoff starts** and **5.75 shot-clock turnovers** per team-game. **31/75 (41.3%)** meshes reached a read with the committed runner eligible. Mesh outcomes were **13 / 16 / 2 / 44** give / keep / other / none. **17/42 (40.5%)** starts and **17/35 (48.6%)** read completions met the physical stride criterion at their respective instants. Movement commands changed in **12** of **35** completions.

### Mesh ends

| Reason | Count |
| --- | ---: |
| `meet_passed` | 2 |
| `not_admitted` | 2 |
| `read_due` | 31 |
| `read_unavailable` | 40 |

### Run-by ends

| Reason | Count |
| --- | ---: |
| `ball_released` | 134 |
| `carrier_caught` | 51 |
| `carrier_changed` | 196 |
| `command_ended` | 3 |
| `deadline` | 35 |
| `exchange_point_passed` | 28 |

### Receiver speed through the exchange

| Stage | Witness | n | Share of top speed P10 / P50 / P90 | Relative speed m/s P10 / P50 / P90 |
| --- | --- | ---: | --- | --- |
| read | believed | 42 | 15.1% / 28.1% / 45.5% | 8.37 / 11.54 / 14.40 |
| read | true | 42 | 10.2% / 21.9% / 39.9% | 4.73 / 8.24 / 15.61 |
| start | believed | 42 | 15.1% / 28.1% / 45.5% | 8.37 / 11.54 / 14.40 |
| start | true | 42 | 10.2% / 21.9% / 39.9% | 4.73 / 8.24 / 15.61 |
| complete | believed | 35 | 14.2% / 25.8% / 43.5% | 6.98 / 10.68 / 15.82 |
| complete | true | 35 | 10.8% / 23.3% / 38.0% | 4.00 / 9.79 / 15.44 |

Percentiles above use every available sample at that stage. The next table holds the cohort fixed to exchanges that completed.

| Stage | Witness | n | Share of top speed P10 / P50 / P90 | Relative speed m/s P10 / P50 / P90 |
| --- | --- | ---: | --- | --- |
| read | believed | 35 | 15.7% / 28.2% / 45.4% | 8.35 / 10.98 / 14.63 |
| read | true | 35 | 11.1% / 24.3% / 41.8% | 4.81 / 9.06 / 15.97 |
| start | believed | 35 | 15.7% / 28.2% / 45.4% | 8.35 / 10.98 / 14.63 |
| start | true | 35 | 11.1% / 24.3% / 41.8% | 4.81 / 9.06 / 15.97 |
| complete | believed | 35 | 14.2% / 25.8% / 43.5% | 6.98 / 10.68 / 15.82 |
| complete | true | 35 | 10.8% / 23.3% / 38.0% | 4.00 / 9.79 / 15.44 |

Movement command changes among completions, by new command kind: `block` 2, `position` 1, `pursue` 1, `support` 8. The raw exchange records include the admitted targets, aims and techniques. Actual read time minus scheduled read time, in ms, P10 / P50 / P90: seed 1 **[0.0, 0.0, 0.0]**, seed 2 **[0.0, 0.0, 0.0]**.

[Sample JSON](rh48c/sample.json) · [One-lane raw records](rh48c/one/games) · [Four-lane raw records](rh48c/four/games)

## Seed-1 reference

`FINAL3_K10_RH`, Garvian Guardians (A) vs Ala Apex (B), **82–86**.

- Trace `3f835e00f9d76c15c81ce1296ecd6080caf5037ce841035f5aa8fd0ee02e3980`
- State `a986fef2e7381243bef059f992128d22827386f466ef3bf7d29e025a81710a5a`
- Config `09a6fee7eec19ab8925179ead0a6701bc12b5f9f502e0188f45626b612ca4dcf`
- Workbook SHA-256 `6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5`
