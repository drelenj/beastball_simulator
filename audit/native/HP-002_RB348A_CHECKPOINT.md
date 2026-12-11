# RB-3.48a checkpoint

## OWNER BRIEFING

1. The read handoff uses the revised stride definition and closest approach during the full exchange window.
2. A runner chooses a run-by once and can re-aim that admitted run on later decisions. Each run records its closest approach and any read made by the carrier.
3. The full-match sample and replay checks are in progress.
4. The stride and screen checks depend on the finished sample.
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
