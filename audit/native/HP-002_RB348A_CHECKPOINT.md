# RB-3.48a checkpoint

## OWNER BRIEFING

1. The read handoff uses the revised stride definition and closest approach during the full exchange window.
2. A runner chooses a run-by once and can re-aim that admitted run on later decisions. Each run records its closest approach and any read made by the carrier.
3. The two-game Garvian–Ala sample covers the open-play checks. League-wide rates remain unmeasured.
4. No gate blocked delivery. At actual command admission, 16 of 37 handoff starts met the stride definition.
5. Review the measured exchange and run-by records in the drive lab.

Base `8f7e78d760b7092cfe78fda7df747a3e334f2b15`. The opt-in trial remains `FINAL3_K10_RH` on the 10 ft Keeper workbook, with `FINAL3_K10` the default. CPython 3.13.5.

## Exchange and commitment

- Stride requires positive velocity toward the attacked goal and relative speed along the runner’s own heading of at least 25% of his believed top speed. There is no separate minimum on his absolute speed. The lead’s benchmark covered 431 inferred NBA exchanges in eight games, of which 68% met the relative threshold and 25% reached half of nominal top speed.
- On the carrier’s forecast, the runner follows the line between the existing projected positions at the start and end of the RB-3.17 exchange window. The carrier’s own position advances on his known velocity. If `d` is the initial separation and `u` the relative velocity, closest approach occurs at `clamp(−dot(d,u)/dot(u,u), 0, window)`, with time zero when relative velocity is zero. The combined hand reach test includes the height difference. The read uses both athletes’ positions and defender forecast at that time. An admitted read give schedules its contact attempt at the nominated millisecond, bounded by the existing handoff window. The motor still checks actual reach, legal participation and custody at contact. Scripted JET retains its existing timer and choices.
- The ordinary Playmaking support menu selects the initial run-by. Its accepted locomotion command starts a commitment in the port and is delivered to the athlete as his own action memory. Later decisions update that command’s aim on the chosen side without redrawing the menu. The commitment has a fixed deadline of the initial travel forecast plus the estimated handoff window. The runner resumes normal choices when he passes the exchange point, observes a different carrier or a release, reaches his deadline, or the command ends through existing admission or zone constraints. A missing sighting can leave the last admitted route in place until evidence or the deadline.
- The run observer samples true hand separation and velocities through each physics step and interpolates the minimum along the sampled segment. It records speed as a share of nominal top speed, relative speed along the runner’s heading, and hand separation in metres. The carrier’s menu record links eligibility and any give or keep to the runner’s active run. The observer stops tracking on a true release or change of custody and supplies no world-state information to cognition. Stride share among handoff starts is measured at command admission.
- The 48a replay comparison covers scores, config, trace and state hashes, the raw read events and the run records. The historical RB-3.48 sample still reproduces with its original stride measure.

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

## Gate results

| Gate | Result | Recorded evidence |
| --- | --- | --- |
| a) Full suite `pytest b1 native` | PASS | 1026 passed, 23 subtests passed in 1374.61s (0:22:54) |
| b) Six legacy hashes and FINAL3_K10 | PASS | Six rows exact. Garvian–Ala seed 1 reproduced 70–105 and the pinned trace, state and config digest. |
| c) Controlled scenarios | PASS | 16 tests, including a 30%-of-top-speed runner within hand reach mid-window and out of reach at both endpoints. Commitment ends and re-aiming were checked. |
| d) Two-game sample | RECORDED | 801 runs, 37 handoff starts, 16/37 (43.2%) in stride at command admission. |
| e) One versus four lanes | PASS | Scores, trace and state hashes, and raw run and read records matched for both games. |
| f) Screen legality | PASS | 0 screen-attributed fouls across 4 block engagements. |

[Full suite](rh48a/pytest.txt) · [Legacy rows](rh48a/legacy.txt) · [FINAL3_K10 preflight](rh48a/final3-preflight.txt) · [JET and view serialization](rh48a/continuity.txt) · [Controlled timed motor and screen](rh48a/motor.txt)

## Garvian–Ala two-game sample

| Seed | Score A–B | Run-bys | Runs with eligible read | Handoff starts | Completed | Starts in stride | Give / keep / other | Screens engaged | Screen fouls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| ga-s01 | 63–79 | 386 | 11 | 17 | 16 | 6 | 17 / 25 / 16 | 1 | 0 |
| ga-s02 | 77–107 | 415 | 14 | 20 | 15 | 10 | 21 / 28 / 13 | 3 | 0 |

Across four team-games, **200.25 runs** and **9.25 handoff starts** per team-game. Stride at admission was **16/37 (43.2%)**. The 120 eligible carrier decisions selected give 38 times, keep 53 times and another action 29 times. The sample recorded 57 screen offers, 56 admissions, 4 engagements and 0 attributed fouls.

### Run distributions at closest approach

| Seed | Runner speed share P10 / P50 / P90 | Relative speed m/s P10 / P50 / P90 | Hand gap m P10 / P50 / P90 |
| --- | --- | --- | --- |
| ga-s01 | 2.9% / 23.2% / 38.2% | 0.92 / 6.91 / 12.15 | 2.22 / 5.43 / 10.39 |
| ga-s02 | 3.0% / 22.2% / 39.7% | 0.99 / 6.56 / 11.95 | 2.27 / 5.61 / 10.92 |
| Pooled | 2.9% / 22.6% / 39.6% | 0.97 / 6.79 / 12.08 | 2.27 / 5.56 / 10.62 |

[Sample JSON](rh48a/sample.json) · [One-lane raw records](rh48a/one/games) · [Four-lane raw records](rh48a/four/games)

## Seed-1 reference

`FINAL3_K10_RH` Garvian Guardians (A) vs Ala Apex (B) scored **63–79**.

- Trace `325ac9251948747c9df2f1be300113e56cf4441d4e6e2c39df92c38d2fa1ecd5`
- State `55d926927dd6c53c3c1663322de99131c761802de6aabf6b35f288f57343fa47`
- Config `09a6fee7eec19ab8925179ead0a6701bc12b5f9f502e0188f45626b612ca4dcf`
- Workbook SHA-256 `6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5`

RB-3.48a is **DESIGN COMPLETE / IMPLEMENTED / TESTED**, with the gates recorded above.
