# RB-3.48e checkpoint

## OWNER BRIEFING

1. Changed called mesh offers to test the runner's projected arrival speed and the separation at the announced exchange.
2. Native can offer a mesh to a runner who is still accelerating. The read still requires an in-stride runner in the carrier's current beliefs. With `read_handoff` on, the completion event carries a handoff kind.
3. The evidence covers controlled scenarios and two full games. League-wide rates are unmeasured. The lead's three-game unmatched cases could not be attributed from the two archived RB-3.48d games.
4. No open CANON questions.
5. Review the delayed call forecast and the read-speed witnesses side by side. Use command IDs to join handoff starts with completions.

Base `cd68609669b39c5a21066c272cd44dd720a5bdfe`. Engine commit `e742103af3c9cd42f1774c916800f71e9d31a39b`. CPython 3.13.5. Sample configuration `FINAL3_K10_RH` on the 10 ft Keeper workbook.

| Scope | Status |
| --- | --- |
| Called-path forecast and unchanged immediate read | DESIGN COMPLETE / IMPLEMENTED / TESTED |
| Forecast telemetry and handoff-kind coverage | DESIGN COMPLETE / IMPLEMENTED / TESTED |

## Implementation

- The runner's announced spot and time define the called arrival. The carrier advances his own position as in RB-3.48b and uses his perceived runner track to set the path to the announced spot. The existing runner `approach` model estimates arrival speed by projecting the runner's current velocity along that path, braking any reversal and accelerating over the distance up to the believed top speed. Teammate estimates use nominal team scouting acceleration, braking and top speed, with the existing typical-athlete fallback. The forecast has no read of the teammate's live fatigue or movement command.
- The offer tests relative speed along the forecast runner heading, forward movement, combined hand reach, zone restrictions, hand-back eligibility and whether a defender can reach the carrier first. The call supplies the arrival time. The policy does not require an independent match against a second time estimate. Within the immediate exchange window the ordinary read remains available.
- A carrier already committed to a called mesh uses that forecast if a decision re-aims his carry. The scheduled read uses the existing current-belief eligibility for give, keep and other options. The Playmaking error formula is unchanged. Calls still require receipt and an active matching call ID.
- The forecast witness logs each received call at each carrier decision with the called time, predicted speed share, relative speed, hand gap and first failed condition. An absent track or a passed called time can leave speed or gap unavailable. The prior RB-3.48d telemetry remains in the raw record.
- There is one engine emitter of `handoff_complete`. With `read_handoff` on it preserves the admitted kind and supplies the planned or opportunity fallback if old pending metadata is absent. Both archived RB-3.48d seed records contain tags on all 29 completions and match all 29 to a tagged start by command ID. The lead's eight unmatched gains from the wider probe cannot be classified from those archived records. Switch-off historical events retain their original schema.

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
| a) Full suite `pytest b1 native` | PASS | 1038 passed, 23 subtests passed in 1391.29s (0:23:11) |
| b) Legacy hashes and `FINAL3_K10` | PASS | All six hash rows matched byte for byte. Switch-off seed 1 reproduced 70–105, trace `9c58d15de4642bb45413dbd120f3541b25f071d38eb1ed9554724e0e804cd268` and state `8fef91420802c731655d2f4c59dcedac3accde07cefdec046f5252390a2004e5`. |
| c) Controlled scenarios at Playmaking 1.0 | PASS | 28 focused tests. The called path forecasts 30% from a 10% starting speed and produces an offer. Without the call it offers no mesh. Slow arrival produces no give option. The planned and opportunity fallback tags were exercised. |
| d) Garvian–Ala seeds 1 and 2 | TESTED | Both reached final with invariants passed. |
| e) One versus four lanes | PASS | Both game records matched byte for byte, including forecast telemetry and named box scores. |
| f) Screen legality | PASS | No screen-attributed illegal-contact fouls across 7 engagements. |

[Full suite](rh48e/pytest.txt) · [Legacy rows](rh48e/legacy.txt) · [FINAL3_K10 preflight](rh48e/final3-preflight.txt) · [Focused tests](rh48e/scenarios.txt) · [Handoff tag audit](rh48e/tag-audit.txt)

The four-lane wrapper reported exit 1 while logging exit 0 for all four lanes. Both designated games reached final with invariants passed. Each original game file matched its one-lane copy byte for byte.

## Two-game sample

| Seed | Score A–B | Starts planned / coordinated / opportunity | Completions planned / coordinated / opportunity | Called offers / choices / reads / give / keep | Shot-clock turnovers A / B | Screen engagements / fouls |
| --- | ---: | --- | --- | --- | --- | --- |
| 1 | 62–119 | 0 / 2 / 28 | 0 / 1 / 25 | 35 / 28 / 4 / 2 / 2 | 5 / 5 | 4 / 0 |
| 2 | 89–133 | 0 / 3 / 27 | 0 / 3 / 25 | 39 / 28 / 6 / 3 / 2 | 6 / 7 | 3 / 0 |

| Handoff kind | Starts per team-game | Completions per team-game |
| --- | ---: | ---: |
| planned | 0.00 | 0.00 |
| coordinated | 1.25 | 1.00 |
| opportunity | 13.75 | 12.50 |
| Total | **15.00** | **13.50** |

Called mesh outcomes were **5 / 4 / 1 / 46** give / keep / other / no read. **10/56 (17.9%)** choices reached a read. The sample had **18.50** offers, **14.00** choices and **5.75** shot-clock turnovers per team-game. **52/52 (100.0%)** admitted mesh answers were delivered before the read time. Immediate reads recorded **55 / 39 / 32** give / keep / other. The engine emitted **54** completion events with **zero untagged**. Every completion matched a tagged start by command ID.

### Called-run forecast

| First failed condition | Seed 1 | Seed 2 | Total |
| --- | ---: | ---: | ---: |
| `called_time_passed` | 13 | 18 | 31 |
| `carrier_caught` | 1 | 5 | 6 |
| `forward` | 13 | 18 | 31 |
| `inside_window` | 4 | 4 | 8 |
| `none` | 42 | 50 | 92 |
| `passing_speed` | 104 | 135 | 239 |
| `reach_in_window` | 59 | 64 | 123 |
| `unobserved` | 1 | 2 | 3 |
| `zone` | 0 | 1 | 1 |

Across **534** carrier-decision × call records, arrival forecast P10 / P50 / P90 was **23.3% / 37.6% / 54.7%** of believed top speed, **2.72 / 9.12 / 17.30 m/s** relative speed and **1.25 / 3.16 / 6.86 m** hand gap. Percentiles omit unavailable samples.

### Receiver speed through the exchange

| Stage | Witness | n | Share of top speed P10 / P50 / P90 | Relative speed m/s P10 / P50 / P90 |
| --- | --- | ---: | --- | --- |
| read | believed | 60 | 13.3% / 27.3% / 50.4% | 8.59 / 11.04 / 16.91 |
| read | true | 60 | 10.7% / 24.2% / 47.0% | 5.74 / 10.29 / 15.86 |
| start | believed | 60 | 13.3% / 27.3% / 50.4% | 8.59 / 11.04 / 16.91 |
| start | true | 60 | 10.7% / 24.2% / 47.0% | 5.74 / 10.29 / 15.86 |
| complete | believed | 54 | 13.0% / 26.1% / 51.7% | 8.36 / 11.49 / 15.11 |
| complete | true | 54 | 10.1% / 23.2% / 50.6% | 5.07 / 10.25 / 14.63 |

At admission **39/60 (65.0%)** starts met the physical stride definition. At transfer **33/54 (61.1%)** read completions met it. The runner's admitted movement changed in **19 of 54** completions.

[Sample JSON](rh48e/sample.json) · [One-lane records](rh48e/one/games) · [Four-lane records](rh48e/four/games)

## Seed-1 reference

`FINAL3_K10_RH`, Garvian Guardians (A) vs Ala Apex (B), **62–119**.

- Trace `643b3746d4fa0d5827e2de7c3a3b2ffb4937315cfaab5724d46ccdc446ad1a69`
- State `f917388b9ad9b91fe3eaf7711c360d57b0bc65120ea80f8ee739c3e39c46ce44`
- Config `09a6fee7eec19ab8925179ead0a6701bc12b5f9f502e0188f45626b612ca4dcf`
- Workbook SHA-256 `6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5`
