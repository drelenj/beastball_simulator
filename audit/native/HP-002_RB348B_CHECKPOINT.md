# RB-3.48b checkpoint

## OWNER BRIEFING

1. Added the mesh option and the early-contact forecast on branch `codex/rb-3-48b`.
2. Native can offer the carrier a route to meet a moving teammate before handoff range. The runner can abandon the attempt if he believes a defender will reach the carrier first.
3. Full-game telemetry covers Garvian–Ala seeds 1 and 2. League-wide rates are unmeasured.
4. No open CANON question was identified.
5. Review the two-game traces, including the difference between the carrier's forecast and physical stride at handoff admission.

Base `ac31c83b490ae04211f6d4316c354f328d37115f`. Engine commits `aec0882` and `7095b590009b50345e377059800ecc4189e9769c`. CPython 3.13.5. The trial is `FINAL3_K10_RH` on the default 10 ft Keeper workbook.

| Scope | Status |
| --- | --- |
| Carrier mesh and runner contact forecast | DESIGN COMPLETE / IMPLEMENTED / TESTED |
| Run, mesh and exchange telemetry | DESIGN COMPLETE / IMPLEMENTED / TESTED |

## Implementation

- The existing RB-3.17 handoff delay sets the immediate exchange window. The mesh extends the same forecast by the existing run-by approach allowance of 1 s. The calculation uses the carrier's known velocity and the runner's believed positions at the start and end of the horizon. It tests the closest approach over that interval against combined hand reach, including the height adjustment. The existing stride, own-zone and hand-back restrictions apply.
- The carrier offers a mesh when the meet is later than the exchange window and the believed path remains reachable. Its aim is the carrier's projected position at the meet. The existing read projects the conflict defender to that time and prices give and keep. The mesh uses the better of those values on the same menu scale as other continuations. Playmaking owns the decision and uses the existing error width of `0.75 × (1 − r)`. The carrier can reconsider at his next decision. When the meet moves into exchange range, the existing immediate read applies.
- The carrier and runner both check for an earlier interception of the carrier's path using the existing free-run arrival model, the observer's perceived opponent motion and public reach. The check samples the projected carrier path at intervals no greater than the existing free-run path step and pursuit time step. It takes the first predicted arrival before the meet. An admitted runner checks again at his next decision and can end his commitment with `carrier_caught`. The motor, handoff execution and screen legality rules stay as they were.
- The observer associates active run-bys with the carrier's decision record. Its diagnostic uses the carrier's unexpired belief track to report the first failed immediate eligibility condition and the longer-horizon forecast. With no current track it records `unobserved` and null forecast values. An offer and a choice refer to the carrier menu. The separate physics witness measures actual closest approach and handoff stride at command admission. Neither observer feeds the policy.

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

| Gate | Result | Evidence |
| --- | --- | --- |
| a) Full suite `pytest b1 native` | PASS | 1030 passed, 23 subtests passed in 1360.92s (0:22:40) |
| b) Six legacy hashes and `FINAL3_K10` | PASS | All six rows matched byte for byte. Garvian–Ala seed 1 matched 70–105, trace `9c58d15de4642bb45413dbd120f3541b25f071d38eb1ed9554724e0e804cd268` and state `8fef91420802c731655d2f4c59dcedac3accde07cefdec046f5252390a2004e5`. |
| c) Controlled scenarios at Playmaking 1.0 | PASS | A 0.6 s meet is offered with a clear path and withheld if a defender can arrive at 0.3 s. A runner declines or ends the run for an early defender. The late-arrival check includes freeze-immune defenders. Twenty focused tests passed. |
| d) Two-game sample | TESTED | Garvian–Ala seeds 1 and 2 both finished with invariants passed. |
| e) Replay with one versus four lanes | PASS | Both games produced byte-identical compressed raw records, including scores, hashes, box scores and handoff telemetry. |
| f) Screen legality | PASS | Zero attributed fouls across four screen engagements in the two-game sample. |

[Full suite](rh48b/pytest.txt) · [Six legacy rows](rh48b/legacy.txt) · [FINAL3_K10 preflight](rh48b/final3-preflight.txt) · [Focused tests](rh48b/scenarios.txt)

## Garvian–Ala two-game sample

| Seed | Score A–B | Admitted run-bys | Runs seen eligible | Mesh options offered / chosen | Handoff starts | Starts in stride | Give / keep / other | Screen engagements / fouls | Shot-clock turnovers A / B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 76–98 | 205 | 12/205 (5.9%) | 75 / 46 | 18 | 7/18 (38.9%) | 18 / 20 / 25 | 2 / 0 | 4 / 6 |
| 2 | 54–106 | 189 | 12/189 (6.3%) | 67 / 43 | 15 | 11/15 (73.3%) | 16 / 22 / 15 | 2 / 0 | 11 / 8 |

Per team-game across both seeds: **98.50** admitted run-bys, **35.50** mesh offers counting runner options, **22.25** mesh choices, **8.25** handoff starts and **7.25** shot-clock turnovers. The carrier saw **24/394 (6.1%)** runs immediately eligible and chose a mesh during **18** admitted runs. At handoff admission **18/33 (54.5%)** starts met the physical stride definition. Eligible immediate reads chose give / keep / other **34 / 42 / 40**.

### End reasons and eligibility

| Run end reason | Seed 1 | Seed 2 | Total |
| --- | ---: | ---: | ---: |
| `ball_released` | 53 | 43 | 96 |
| `carrier_caught` | 16 | 13 | 29 |
| `carrier_changed` | 84 | 71 | 155 |
| `command_ended` | 1 | 1 | 2 |
| `deadline` | 40 | 40 | 80 |
| `exchange_point_passed` | 11 | 21 | 32 |

| First failed immediate condition at a carrier decision | Seed 1 | Seed 2 | Total |
| --- | ---: | ---: | ---: |
| `forward` | 8 | 6 | 14 |
| `none` | 13 | 14 | 27 |
| `passing_speed` | 165 | 168 | 333 |
| `reach_in_window` | 43 | 34 | 77 |
| `unobserved` | 1 | 0 | 1 |

### Run distributions at closest physical approach

| Seed | Runner speed share P10 / P50 / P90 | Relative speed m/s P10 / P50 / P90 | Hand gap m P10 / P50 / P90 |
| --- | --- | --- | --- |
| 1 | 2.8% / 22.8% / 38.6% | 1.00 / 6.18 / 12.04 | 1.86 / 4.95 / 10.12 |
| 2 | 2.9% / 25.6% / 46.7% | 1.16 / 5.60 / 13.98 | 1.78 / 4.87 / 11.01 |
| Pooled | 2.8% / 24.0% / 42.3% | 1.03 / 5.93 / 12.54 | 1.81 / 4.90 / 10.71 |

[Sample summary](rh48b/sample.json) · [One-lane raw records and box scores](rh48b/one/games) · [Four-lane raw records and box scores](rh48b/four/games)

## Seed-1 reference

`FINAL3_K10_RH`, Garvian Guardians (A) vs Ala Apex (B), **76–98**.

- Trace `3de461c019cd7c12f396713820bf2990ad9ab7c389cd967030a07ce2f92a4098`
- State `96e22a8dc5e1a144ae7eb24e57c3ffbb8a080312d24373aee4e48f8281191535`
- Config `09a6fee7eec19ab8925179ead0a6701bc12b5f9f502e0188f45626b612ca4dcf`
- Workbook SHA-256 `6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5`
