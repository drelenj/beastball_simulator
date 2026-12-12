# RB-3.48d checkpoint

## OWNER BRIEFING

1. Added the run call, cancellation and mesh answer under `read_handoff`.
2. A carrier can commit to a mesh after receiving a runner's call. The immediate opportunity read and scripted exchange remain available. The box score separates planned, coordinated and opportunity completions.
3. The evidence covers two full games and controlled scenarios. The two-game sample does not measure league-wide rates.
4. No open CANON questions.
5. Review the call and answer timing alongside the handoff speed witnesses in the raw records.

Base `4e18a56ce4fd4377e0d2560160ab80efac1cc726`. Engine commit `24568f51af26801dbd18713cc5482b6531ca46a3`. CPython 3.13.5. Sample configuration `FINAL3_K10_RH` on the 10 ft Keeper workbook.

| Scope | Status |
| --- | --- |
| Run and cancel shouts, called mesh and mesh answer | DESIGN COMPLETE / IMPLEMENTED / TESTED |
| Handoff classification, box score and telemetry | DESIGN COMPLETE / IMPLEMENTED / TESTED |

## Implementation

- `comms.run_call` uses the lossless perception-latency model of `comms.pass_call`. The team receives the shout at send time plus that team's configured perception latency. The named athlete can use it in a view at or after delivery. The primitive uses no noisy transport or extra decision interrupt. The audit counts each team shout once.
- A run call includes its original admission ID, runner and carrier, forecast exchange spot and timestamp, and expiry at exchange time plus the runner's exchange window. Every admitted re-aim refreshes it. Cancel messages follow the same delivery clock. A cancellation for an earlier run ID cannot erase a later call. A receiver can act only on the call available to his own view, so a cancellation may still be in transit.
- A carrier offers a mesh only when he has both the addressed call and the existing stride, reach and earlier-defender forecast. The forecast and aim continue to come from his own perceived track. On admission he answers with the scheduled read time and that handoff's exchange window. An answer linked to the runner's current commitment protects the deadline through that read plus the exchange window. Another existing end condition can still terminate the run.
- An immediate in-window read does not require a call. A give is coordinated when the scheduled read selected the called runner, opportunity for any other read and planned for an existing scripted transfer. Both handoff events carry the admitted kind. The box-score fields count completions and reconcile to total handoffs. The historical schemas and events stay unchanged with `read_handoff` off.
- The tables distinguish scheduled meshes from immediate reads. The immediate row therefore has no mesh count or mesh-to-read share. Answer receipt is delivery to the runner's perception channel before the scheduled timestamp. The retained speed witnesses use the believed track and physical motion at each instant.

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
| a) Full suite `pytest b1 native` | PASS | 1035 passed, 23 subtests passed in 1103.96s (0:18:23) |
| b) Legacy hashes and `FINAL3_K10` | PASS | Six hash rows matched byte for byte. Switch-off seed 1 reproduced 70–105, trace `9c58d15de4642bb45413dbd120f3541b25f071d38eb1ed9554724e0e804cd268` and state `8fef91420802c731655d2f4c59dcedac3accde07cefdec046f5252390a2004e5`. |
| c) Controlled scenarios at Playmaking 1.0 | PASS | 25 focused tests. The no-call immediate path remains eligible. Mesh offers require a delivered, unexpired, uncancelled call. An answer protects the runner's deadline. A separate motor witness preserved all three handoff tags across start and completion. |
| d) Garvian–Ala seeds 1 and 2 | TESTED | Both finished with invariants passed. Fastest and slowest delivery in the records were both 200 ms. |
| e) One versus four lanes | PASS | Both completed game records matched byte for byte, including trace, state, handoff kinds, box scores and signal records. |
| f) Screen legality | PASS | No illegal-contact fouls attributed to seven screen engagements. |

[Full suite](rh48d/pytest.txt) · [Legacy rows](rh48d/legacy.txt) · [FINAL3_K10 preflight](rh48d/final3-preflight.txt) · [Focused tests](rh48d/scenarios.txt) · [Tag and serialization checks](rh48d/tag-and-serialization.txt)

The first full-suite attempt exposed an omitted row in the generated primitive limitations list. The focused registry check and the full suite passed after that row was added. The four-lane wrapper reported exit 1 despite logging exit 0 for each lane. Both scheduled game files reached final with invariants passed and matched the one-lane copies byte for byte.

## Two-game sample

| Seed | Score A–B | Starts planned / coordinated / opportunity | Completions planned / coordinated / opportunity | Called mesh choices | Called meshes reaching a read | Answers delivered before read | Shot-clock turnovers A / B | Screen engagements / fouls |
| --- | ---: | --- | --- | ---: | --- | --- | --- | --- |
| 1 | 78–116 | 0 / 3 / 14 | 0 / 3 / 13 | 7 | 3/7 (42.9%) | 7/7 (100.0%) | 6 / 5 | 5 / 0 |
| 2 | 51–84 | 0 / 0 / 18 | 0 / 0 / 13 | 3 | 1/3 (33.3%) | 3/3 (100.0%) | 7 / 10 | 2 / 0 |

| Handoff kind | Starts per team-game | Completions per team-game |
| --- | ---: | ---: |
| planned | 0.00 | 0.00 |
| coordinated | 0.75 | 0.75 |
| opportunity | 8.00 | 6.50 |
| Total | **8.75** | **7.25** |


| Read path | Mesh choices | Meshes per team-game | Meshes reaching a read | Give / keep / other / none |
| --- | ---: | ---: | --- | --- |
| called | 10 | 2.50 | 4/10 (40.0%) | 3 / 1 / 0 / 6 |
| immediate | 0 | 0.00 | 0/0 (—) | 33 / 32 / 24 / 0 |

At handoff admission **18/35 (51.4%)** starts met the physical stride definition. At transfer **13/29 (44.8%)** read completions met it. The runner's admitted locomotion changed in **6 of 29** completions. There were **7.00** shot-clock turnovers per team-game.

### Team shouts

| Kind | Sent | Delivered |
| --- | ---: | ---: |
| run | 662 | 662 |
| cancel | 360 | 360 |
| answer | 10 | 10 |

Delivery latency P10 / P50 / P90 in ms was **[200.0, 200.0, 200.0]**. The sent count includes shouts whose delivery fell after the record ended.

| Mesh end | Count |
| --- | ---: |
| `meet_passed` | 1 |
| `read_due` | 4 |
| `read_unavailable` | 2 |
| `run_call_ended` | 3 |

### Receiver speed through the exchange

| Stage | Witness | n | Share of top speed P10 / P50 / P90 | Relative speed m/s P10 / P50 / P90 |
| --- | --- | ---: | --- | --- |
| read | believed | 35 | 17.5% / 27.9% / 42.1% | 8.96 / 10.94 / 16.68 |
| read | true | 35 | 7.6% / 24.2% / 36.8% | 5.05 / 10.06 / 15.54 |
| start | believed | 35 | 17.5% / 27.9% / 42.1% | 8.96 / 10.94 / 16.68 |
| start | true | 35 | 7.6% / 24.2% / 36.8% | 5.05 / 10.06 / 15.54 |
| complete | believed | 29 | 17.2% / 26.5% / 38.9% | 8.08 / 10.52 / 14.99 |
| complete | true | 29 | 8.1% / 27.1% / 38.0% | 3.91 / 9.86 / 16.08 |

The next table holds the cohort fixed to completed transfers.

| Stage | Witness | n | Share of top speed P10 / P50 / P90 | Relative speed m/s P10 / P50 / P90 |
| --- | --- | ---: | --- | --- |
| read | believed | 29 | 18.5% / 27.4% / 42.6% | 8.98 / 10.81 / 16.34 |
| read | true | 29 | 7.7% / 27.3% / 37.5% | 6.91 / 10.47 / 15.23 |
| start | believed | 29 | 18.5% / 27.4% / 42.6% | 8.98 / 10.81 / 16.34 |
| start | true | 29 | 7.7% / 27.3% / 37.5% | 6.91 / 10.47 / 15.23 |
| complete | believed | 29 | 17.2% / 26.5% / 38.9% | 8.08 / 10.52 / 14.99 |
| complete | true | 29 | 8.1% / 27.1% / 38.0% | 3.91 / 9.86 / 16.08 |

[Sample JSON](rh48d/sample.json) · [One-lane records](rh48d/one/games) · [Four-lane records](rh48d/four/games)

## Seed-1 reference

`FINAL3_K10_RH`, Garvian Guardians (A) vs Ala Apex (B), **78–116**.

- Trace `c77b09016e7d133571a32c26aaaa966df9130b11d9ee5c576eefcd527a047558`
- State `a243b35400366dc066948f0f295879a2051691810ecd83da739c7f1b52c6db0c`
- Config `09a6fee7eec19ab8925179ead0a6701bc12b5f9f502e0188f45626b612ca4dcf`
- Workbook SHA-256 `6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5`
