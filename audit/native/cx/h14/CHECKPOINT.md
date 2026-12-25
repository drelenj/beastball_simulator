# CX-H14 • OWNER BRIEFING

1. **Accomplished.** Pacing the go from the snap raised timed slant-go catches from 19 to 39 of 72 before footwork. Committed steps brought that result back down to 22. The earlier look alone was unsuccessful and was removed.
2. **What works.** The motor holds a support choice while eyes and torso turn. A defender sees the shoulders only through a delivered upper-body observation. The receiver and carrier can choose a show. The four film-lab traces reproduce exactly. All eight uncontested routes made their timing gate.
3. **Unproven.** The fake gained 1.5 mm per start on the isolated runner's measure. That small sample mean does not establish a useful advantage. Real-card passing, the standing bank, PL1, PL2 and jogging cards regressed.
4. **Blocking.** Steps cost both sides. The standing bank alone lost 56 first hand contacts. Out-dig was underpriced even before steps.
5. **Recommended action.** Review the passing repair separately. Keep the full footwork build experimental pending the catch approach comparison proposed below.

## Evidence and scope

Base f2ed8e77c. Engine and final trial harness 745e6d0. IMPLEMENTED in C++ on codex/cxh-14. TESTED on the cases below. No Python simulator, physical standards, ball, throw, grip, voice or tackle changes. No after-catch tackle repair. All rates below are sample observations.

### Before the motor change

PL3 with the H13 man/deep/rush call and play continuing after a catch. Starts 85,000,001–24 plus each of 11 further offsets of 100,000. First throws and intended catches by card in cards.csv. The last column below uses only the 24 seeds shared with the diagnostic controls. **Drill limitation** — the first diagnostic harness compacted its slant-only seed counter. Its 72 starts are not all paired with the baseline. Only the first two starts of each shard match. All 72 starts match for the original, earlier-look, pace and full-build comparisons.

|Slant-go control|Starts|First throws|Go targets|Intended catches|Paired catches /24|
|---|---:|---:|---:|---:|---:|
|H13 timed|72|71|60|19|8|
|Move the go marker to x=99, retain deep|72|72|62|35|10|
|Remove just the go runner's own window|72|72|60|41|11|
|Offer only slant as passing outlet|72|68|0|22|8|
|Look earlier using expected ball flight|72|71|60|15|7|
|Pace straight run over available time|72|71|60|39|12|
|Routes alone with pacing build|72|72|40|36|12|
|Full H14 timed|72|72|59|22|8|

The go runner already chose Meet on all 60 H13 go releases. Of the 60, 44 first met nobody, 14 met his hands, one his body and one the marker's body. Removing the marker changed the outcome, but direct marker contact explained only one loss. Forcing the outlet set down to the slant yielded no gain on common seeds. Changing runner timing kept the same number of go targets. The timed motor had spent the sensing and reaction allowance waiting at the snap while the passer expected progress toward a moving catch. In ddfae72 a straight route uses remaining distance divided by remaining time. The runner at release went from mean x 23.27 to 24.72 m and 5.54 to 6.15 m/s forward. First contact with his hands rose from 14 to 34. Misses with no contact fell from 44 to 22. Across all four cards the paired intended-catch gain was 7.29 percentage points per start, normal 95% half-width 3.16. The fully stepped motor later lost the gain despite mean release x 24.74. See contrast.csv and paired.csv.

|Timed forecast, all launches|Pace throws|Pace believed %|Pace caught %|H14 throws|H14 believed %|H14 caught %|
|---|---:|---:|---:|---:|---:|---:|
|Slant-go|72|54.2|54.2|73|54.7|30.1|
|Out-dig|70|66.9|87.1|58|68.0|72.4|
|Curl-post|73|40.1|42.5|73|45.4|32.9|
|Cross-over|70|56.7|51.4|71|59.0|49.3|
|Overall|285|54.3|58.6|275|56.2|44.7|

**FAIL** on per-card calibration, including the pace-only build. Pace-only timed deciles with ≥40 throws were within 10 points. Full H14 missed in all three populated timed deciles, 50–60, 60–70 and 70–80%. The file calibration.csv includes routes-only, small bins and all launches. A catch is assigned to the most recent preceding launch. No completion training or post-hoc probability adjustment.

## Ground control and vision

- Ported Steps from claude/footwork-lab f1277be44. The held heading, pace, mode and support side drive the existing motor. The chest and gaze remain free to change. Special movements, planted lunges, contact control, takeoff, diving and falls preempt the latch. The underlying move integrator is unchanged.
- The corner search reserves braking room for the next support and uses the same stepped steering and unopposed traction projection as the running body. A first attempt without reserving that distance could not solve the dig. The schedule retains its existing reaction plus sense margin.
- TESTED with the corrected source scripts via engine/tests/human/h14_trace.sh. All 24 checks and exact CSV comparison passed. Release, return, bend and glance have 0 cm difference at recorded precision. SHA256 7b0dc14b60bb4130c324996b3d7c930147ac6c40166b325fc10c7001a84a2720. Lab Reader stayed outside the engine.
- These are lab assumptions. Joint sensitivity on 216 corrected pairs per setting follows. The clear subsets differ, so these are not individual parameter effects.

|Step range ms|Inside authority|Clear pairs|Mean 1 s gain all, cm|Mean gain clear, cm|
|---|---:|---:|---:|---:|
|135–210|.68|107|1.45|0.34|
|155–230|.58|149|8.21|8.57|
|175–250|.48|87|4.85|−2.25|

The existing frame carries torso yaw with its azimuth error and angular uncertainty only if Upper was visible. Radar has no chest direction. Estimate 200 ms heading error on 15,790 moving pairs from 24 separate pre-footwork training plays starting 80,000,001. Velocity and torso mean square wrapped residuals were .019346 and .207333 rad² respectively, using zero-centred errors as variance estimates. They include motion after the route. The observed velocity turns toward the chest by a fraction equal to Anticipation times velocity variance divided by the sum of both variances, visual variance and learned distrust. Only a consecutive delivered turn opposite a distinguishable cue adds Instinct-weighted squared lateral discrepancy to that man's profile. No new perception delay. This is a short training set and the variance model does not estimate cross-covariance.

The new footwork CTest checks a four-second straight sprint against the continuous motor tick for tick, held feet versus free gaze and chest, head-only and upper-body observations, hidden route and body twins, and learning from contradictory sightings. The timing gate uses the H13 held-passer, remote-defence arm g, within 1 m and ±0.3 s. All 72/72 on each route passed. The isolated CV1 instantaneous distance is a different measure. In particular short cross on one mirror was 1.53 m off at the exact tick. See timing.csv and cv1.csv.

## RL1 and cover

A show is optional at a new support before the route break or on a carry. The alternatives turn either way at partial or full available amplitude. Agility limits the slew and amplitude. The runner predicts the nearest contestable space from observed motion and estimated side acceleration, compares a lateral response with speed lost through hip twist over support and recovery, and charges additional exposure inside reach. No reward for the act. The first implementation charged the full twist for the whole step and never chose it in 576 starts. The motor now integrates the changing cap over the turn and return. This remains a local estimate, not an opponent-policy simulation.

RL1 includes body contact, no ball, two mirrors, two first support feet, slant and go, eight replications per combination. The parked ball had to retain its material when contact was enabled. The runner is .7 and the rating column varies the defender. Value is usable metres at opening, separation minus the distance the runner still has to correct. This is a local measure of the space and time trade, not expected points. The mean went from .93728 to .93882 m. **PASS on the mean only**. Of 96 starts with a show, 61 improved and 35 lost an average .303 m. Contact was 251/576 either way. The 1 m cells had no shows. Full cells and paired records are in release.csv and rl1-pairs.csv.

|Gap m|Defender|Separation off → on, m|Contact off → on %|Shows in 64 starts|Net change cm|
|---|---:|---:|---:|---:|---:|
|1|.5|3.47 → 3.47|100 → 100|0|0|
|1|.7|2.04 → 2.04|54.7 → 54.7|0|0|
|1|.9|1.88 → 1.88|50 → 50|0|0|
|2.2|.5|2.77 → 2.75|50 → 50|10|−2.05|
|2.2|.7|2.12 → 2.14|50 → 50|14|+1.91|
|2.2|.9|2.02 → 2.06|12.5 → 12.5|16|+3.39|
|3.1|.5|2.22 → 2.22|50 → 50|18|+0.001|
|3.1|.7|2.29 → 2.26|21.9 → 21.9|16|−2.97|
|3.1|.9|2.24 → 2.25|3.1 → 3.1|22|+1.10|

CV1 keeps the H13 no-contact isolation. On slant, out, dig and curl together the .9 defender finished 28 cm closer than the .5 defender. Only about 3 cm of that difference came from reading shoulders. Both were farther away than in H13. Each mean below covers 576 starts. See coverage.csv for route, rating and goal-side share.

|Rating|H13 m|Steps, velocity only m|Steps plus shoulders m|
|---|---:|---:|---:|
|.5|4.862|5.650|5.612|
|.7|5.149|5.679|5.638|
|.9|4.904|5.397|5.334|

## Live paired comparisons

In PL3 with reads and cover, 288 of 288 plays included at least one sale attempt, 921 across the whole play. The control was set before the first frame and logged zero. The first attempt at a control leaked 42 offers on the opening frame and was discarded. Compared with selling disabled, the full motor improved end value on 102 starts and lost on 100. Mean change +0.021 EP, 95% half-width 0.406, with 122 intended catches on first launches against 123. Against the H13 engine on identical starts H14 lost 0.532 EP per start, 95% half-width 0.469. This is a regression even though the isolated RL1 measure passed.

|Trial and outcome|Starts|H13|H14 with only offence stepped|H14 with only defence stepped|Full H14|Gate|
|---|---:|---:|---:|---:|---:|---|
|TL1 tackles|336|148|170|129|144|Report|
|TL2S tackles|336|226|244|205|227|Report|
|PL1 intended|72|63|—|63|57|FAIL −8.33 pp|
|Standing intended|960|925|—|925|863|FAIL −6.46 pp|
|PL2 intended|144|118|—|106|94|FAIL −16.67 pp|
|Jogging cards intended|288|280|—|273|242|FAIL −13.19 pp|
|T2 tackles|360|321|—|—|334|PASS +3.61 pp|
|Solo goals|400|400|—|—|400|PASS count|

Both tackle controls point in the same direction. The runner alone on steps is easier to tackle, while a stepped defence misses more. The two effects partly cancel. None of the four one-side estimates alone excludes zero at 95%. See changes.csv for paired wins, losses and normal intervals. For the passing controls the entire offence reverted to continuous steering with no sale and the defence retained steps. Standing first hand contacts fell from 943 to 887, bodies rose 16 to 63, untouched rose 1 to 10. All three counts recovered with continuous offence. No fake occurred in the standing bank or PL1. PL2 lost 12 catches with only defence stepped and another 12 with offence stepped. The controls identify the movement layer, without isolating a particular missed plant. In solo, the 400 outcomes matched, but only 129 end clocks matched. Mean duration rose from 7.185 to 7.204 s. **FAIL** if unchanged requires identical paths or timing.

Costs in cpu.csv are process CPU seconds, median of three trials of 12 simulated seconds each, 924 decisions, paired on the same machine. Base fixture 4.111 to 4.265 s (1.038×), front 9.752 to 9.750 s (1.000×), **PASS**. The historical minute fixture imposes translation, so these figures do not measure full live stepping cost.

## Verification

- Local Release CTest **13/13**. Physical literal scan passed. The new lab assumptions live in footwork.hpp, outside the existing standards inventory. No physical file was modified.
- The old Keeper reference correctly detected changed movement on both platforms. H14 pins only the new Keeper table in this folder. The H9 ball and historical Keeper files remain intact. The 60 rows total 13,917 saves from 33,040 trials against 13,653 previously. The air table compared byte for byte with H9. The verify script still checks every named Keeper column exactly.
- [Engine and platform checks](https://github.com/drelenj/beastball_simulator/actions/runs/51812940250) at 745e6d0. Trial artifacts are [H13 baseline](https://github.com/drelenj/beastball_simulator/actions/runs/51809765410), [look](https://github.com/drelenj/beastball_simulator/actions/runs/51810532285), [pace](https://github.com/drelenj/beastball_simulator/actions/runs/51811194467), [full](https://github.com/drelenj/beastball_simulator/actions/runs/51812125483) and [clean controls](https://github.com/drelenj/beastball_simulator/actions/runs/51812940114). The reporting commit changes documents, data and analysis tools only.

### Reproduction

Build cx_decide and cx_minute with CMake Release. Use the bank workflow at each named revision or unpack samples-0 through samples-11 of each linked run into a common working directory. Those runs map to old, pass, pace, final and clean. Superseded controls from final are ignored. To recreate CV1 from the repository root with binaries under build, set CX_FAST_ONLY=1, CX_H4=1, CX_EVEN_ONLY=1, CX_CARDS=real, CX_FRESH=5000000 and CX_GRID=audit/native/cx/human/grid.csv. Run build/cx_decide engine/rules/section13.txt engine/rules/epv-v2.txt WORK/eyes CV1. Repeat with CX_BLIND=1 for WORK/blind and CX_RL1=1 for WORK/release, separately. Use the baseline executable for WORK/oldcv. The vision controls are velocity-only versus cue fusion, with identical observed motion noise. The base and front cpu runs use cx_minute with the same two rule paths, output path, scene and 6 repeats, storing basecpu and cx_minute prefixes followed by scene, trial 1–3 and .csv. Run python engine/tests/human/h14_report.py WORK OUTPUT. To repeat the heading fit, use the 69d4ca0 engine with the feet logger in 1c35b06, CX_FRESH=80000000, CX_COVER=1, CX_PLAN=c, CX_GROUPS=3, CX_PLAY_ON=1 and ladder PL3, then engine/tests/human/shoulders.py on feet.csv.

## Proposals for review

1. Replay the 70 standing wins that became losses against the same launches. Compare the selected palm intercept with the earliest reachable intercept after completing the committed step. Use this discrepancy in the receiver and passer forecasts before changing any odds.
2. Compare shoulder cues at the actual plant rather than across every frame of a play. Check signed movement and time to the break on a held-out bank before proposing any change in weight.
3. Retain the straight-route pacing comparison as its own decision. Do not infer that an isolated step-controller match establishes a live advantage.
