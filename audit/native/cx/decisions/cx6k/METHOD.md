# CX-6K evidence guide

## Reproduction

Use a release build from the repository root. The refit writes to its own working directory. The independent evaluation uses the committed final expectations. Use a fresh directory for each run. The commands below assume Bash and the Python dependencies from the CX workflow.

```bash
cmake -S engine -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j2
t=engine/tests/decision
d=audit/native/cx/decisions/cx6k
b=build/cx_decide
args=(engine/rules/section13.txt engine/rules/epv-v1.txt)
bash "$t/refit_k.sh" "$b" build/refit build/estimates
cmp build/refit/expectations-v1.txt engine/rules/expectations-v1.txt
ctest --test-dir build --output-on-failure
python "$t/report.py" build/decisions --gate
python "$t/prism0.py" build/decisions
CX_GRID="$d/../cx6j/grid.csv" "$b" "${args[@]}" build/grid p1
python "$t/check_layers.py" build/grid
bash "$t/validate_k.sh" "$b" build/validation
python "$t/flight_review.py" current build/validation "$d"
python "$t/league_report.py" build/validation "$d"
python "$t/export_play.py" "$b" build/validation "$d/replays"
python "$t/flight_review.py" scan "$d/replays" "$d"
bash "$t/baseline_k.sh" build/old "$d"
python "$t/verify_clips.py" "$d"
```

Each D10 batch crosses seven restarts, both mirrors and three offensive scripts. Batches 0–9 validate on seeds 1–420. Training starts at seed 421. The first training policy uses CX-6J generation 15 as a warm start. No old observations enter the fit. Each completed batch joins the pooled sample before the next policy runs. The estimator and stopping rule are unchanged. See [estimator assumptions](../cx6j/METHOD.md). The six EP corrections retain the original seed outside the sampled support. Consecutive changes below their pooled standard errors are a stopping criterion. They do not establish population convergence.

For a quick refit check, run expectations.py with an empty prior denoted by `-` for g10 and training/r10 as its input. For g11 onward pass the previous output directory as prior and the cumulative list of training directories in numeric order. Compare expectations-v1.txt and fit.csv at each iteration.

## Decision records

* [Baseline](baseline_intent.csv.gz) records decisions through 1,500 ms for the instrumented CX-6J build. The archived comparison reruns all openings through 1,500 ms or the end of the play. The scratch instrumentation uses git archive of 1275a61e and therefore requires that ancestor locally. It adds read-only observers and the early stop. Use a new destination for the scratch engine. [Current](intent) has one compressed CSV per validation batch and continues through whistle. D10 times start on secure control after the straight snap. Snap setup is separate. Plans are numbered within athlete and play. The current plan serial increments when the selected option changes under same_plan. A follow-up is the family, a suspended plan is a packed action. Empty intent denotes a locked tick. The previous command can continue.
* Option fields separated by slash are family index, partner ID, unperturbed EP, owning rating index, perceived EP, target x, target y and combined arrow and freeze-point shadow price. Vertical bars separate alternatives. The enums in [flight_review.py](../../../../../engine/tests/decision/flight_review.py) decode the compact representation. The first five alternatives are ranked by perceived EP. Archer records keep every candidate including the selected action. Gross expected freeze value is net EP plus the shadow price. Unavailable alternatives are not padded. JSON keeps exact decision milliseconds in each athlete's intent.decisions list on the next sampled frame. Pose and facing describe the start of a tick. A decision exactly at the frame time is shown with its newly selected intent.
* Neither policy has an individual forecast of the opponent's release instant. `release` is the nominal loaded overhand duration in seconds when a ball estimate exists. `reference_release_s` estimates time remaining conditional on a first release still being outstanding, using the median of CX-6J training throws and shots by restart type and elapsed time. It is a separate observer benchmark and cannot describe a subsequent release. `arrival` is the athlete's movement-law time to the latest believed ball position. A negative time means unavailable. Neither clock inspects the future of the play.
* The opening tables cover B:00–10 and A:00,02–10. Path is horizontal motor travel through the last decision by 1.5 s, excluding later contacts and the time after the final decision. At ≤1 m the review flags are ordered. **c** means positive drive on a majority of decisions with little movement. **b** means a majority without a recent ball observation. **a** means a majority of zero-drive contest or leave choices, or residual inactivity without a consistently lost release race. **d** means every available race lost to the reference clock, with none of the stronger symptoms. The flags identify candidates for inspection. They cannot establish exclusive causality, especially on short plays.
* In [commands.csv.gz](commands.csv.gz) each movement update at decision times and every 50 ms in the first 1.5 s gives the steered heading, drive, commanded components at drive times rated speed, and resulting velocity. Drive is a motor effort. Braking has a zero target. Turning, traction, pose and contact can bind before top speed. A movement on a decision-log row is the previous tick's mode. The paired motor row shows the new one. No locomotion row is emitted during a plant lock. The time spent turning counts milliseconds with nonzero torso rate through the first 600 ms. `ball_seen` and `carrier_seen` require a delivered track captured within two sensing periods. They measure fresh evidence, including radar, not instantaneous optical visibility. Carrier coverage is evaluated only while held. True ball bearing, possession and the path diagnostics never enter the view.
* Bows record setup milliseconds relative to the snap, then the live log uses the secure-control origin. Ready, aim and limit are relevant only when the bow is drawn. D10 uses its existing 190 ms setup. Controlled drives call immediate hurry-up. `bow_events` counts launches, vetoes and successful freezes. The original play ledger deducts arrows still in flight at the whistle. The separate launch count includes those. The Archer decides whether to use the available draw time.
* [Pressure](pressure_by_line.csv) uses the first raw immediate shot and best non-shot at control. The extra probability of losing possession that would make their values equal is (shot EP − alternative EP) / (shot EP − turnover EP). Zero means the shot already trails or ties. A negative sentinel means the adverse state cannot lower its value. The median uses positive values only. This is a sensitivity calculation, without any increase to shot pressure in the engine.

## Physical checks

The navigation rollout tests clearance along the chords of successive legal motor steps over the existing avoidance horizon. Each perceived body is expanded by its width and, for a low posture, by the possible head excursion from the trunk. The projection includes moving and stationary low-body envelopes. Distant tracks can be skipped when horizontal separation exceeds the envelope plus the sum of maximum path lengths. Athlete speed is bounded above by the greater of entry and rated speed plus full acceleration over the horizon. The wide envelope covers a projected head path without giving the runner the opponent's true joint positions. It cannot guarantee clearance against unseen bodies, unexpected turns or a path that is already infeasible. All episode and flagrant counts include zero impulse.

For tackles, a private arena receives the same body inputs again each tick, with wrap, contain or drive activation delayed one reaction interval. It evolves its own links. The two ledgers cover contact and held ticks. `acquired` is the engine's grab latch. The summary uses actual active hold intervals and groups by seed, defender and carrier. The comparison measures the effect of command timing given the realised paths. It does not simulate how a lost grip would change the path. The controlled fixture uses the same comparison on prescribed approaches. The diving check compares the actual launch with run or lunge solutions at its chosen instant and at perception-spaced alternatives through one cadence beyond it. A later feasible hand position need not beat first touch.

The scan measures horizontal travel and actual frame intervals. Field paths use the 11 outfield players. All-player columns, peak speeds, reversals and flips include specialists. A flip exceeds 90° in a frame. A reversal exceeds 120° with consecutive displacement product above 0.05² m². Overlaps count unordered pairs under 0.5 m in each frame after the first and repeat the clip total on both team rows. CX-6J lacks per-player top speed and gaze. Its speed ratios use the fixture's 0.7 speed, and its gaze column is unavailable. Clips are selected by duration within event classes. Compare all 420 openings for population movement.


## Cross-checks

[Replay checks](replay_check.csv) compare the timed choices, owners and alternatives in every clip to the corresponding independent D10 batch rows and check the live decision count for every seed. A null action and plan zero mean the athlete awaited his first decision. The nominal replay fields are preserved, including the old list of arrows. The events ledger records launches. The script checks file contents only.

The two orientation reports use D10's common Vision of 0.7 with cone parameters read from the physical standards. The ball direction at tick start is measured from the moving athlete after the stride. Cone membership is horizontal and excludes no occluders. Fresh evidence comes from delivered observations. Anonymous radar alone cannot identify a carrier. Each row counts motor observations through 600 ms, including the endpoint. Turn time counts the prior 600 one-ms intervals. Opening summaries use decision observations only, so the two sampling grids give different counts.
