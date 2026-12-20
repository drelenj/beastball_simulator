# OWNER BRIEFING

1. **Accomplished.** IMPLEMENTED CX-6L on ee789114. In the 420-play test, changes without an event fell from 0.589 to 0.407 per player-second. Silent switches of marks fell from 1.303 to zero per defender-play.
2. **What the engine can do now.** Athletes remember the value error for a particular assignment and signal a changed mark. Arrows test moving bodies over the whole flight. The labs can hold throws fixed, reprice a previous throw, and trace each release against its resource cost.
3. **Unproven or incomplete.** The median bodies caught 65.6% of reachable throws. Opponent and teammate head incidents exceeded both limits. Catch, drop and goal forecasts missed calibration. Only one live pass ended with teammate control.
4. **Blocking.** Those four gates remain open. Arrow prices were charged, but only one of 76 releases was best before decision error. No severity threshold was used.
5. **Recommended action.** Review the paired throw and arrow ledgers with the lead before changing any ratings or targets. Keep the owner gates in place.

## Evidence and gates

TESTED locally. [Methods, denominators and commands](decisions/cx6l/METHOD.md) · [evidence directory](decisions/cx6l/) · [diagnostic at c8cd5375](CX6L_DIAGNOSTIC.md). The diagnostic is retained as an intermediate comparison. No Python match or reference change. Probabilities, points and contact records below are descriptive. No adjustment was made to target shot mix, saves or dives.

|Check|Evidence|Result|
|---|---|---|
|Non-event changes ≤0.5 per player-second|29,100 / 71,558.084|PASS|
|Unsignalled switches ≤0.2 per defender-play|0 / 4,620|PASS|
|A1 registration in 20–80% height band|7,881 qualifying hits, 7,881 freezes, zero outside|PASS|
|Floating hands, reported only|91.33% fresh, exact matched CX-6K replay|Reported|
|Median bodies ≥90%|657 / 1,002 reachable|MISS|
|Flagrant ≤0.01 per play|291 / 420 = 0.693|MISS|
|Teammate ≤0.02 per play|911 / 420 = 2.169|MISS|
|Expanded D3 within two SE|4 of 7|MISS|
|D10 termination|420 / 420, including 33 Drive Clock ends|PASS|
|D2 and M1–M7|168,026 mirrored evaluations plus live checks. M1 perfect arm 1,736 / 1,767. Small live oracle slice has no reachable examples.|PASS on sampled checks|
|Python and earlier proofs|1,830 tests and 23 subtests passed, one warning. Seven earlier CTest groups green, decision proofs run separately. Physical scan passed on 302 entries.|PASS locally|
|Decision signatures|[Per-row causes](decisions/cx6l/signature_changes.csv) for 50 changed or additional outputs of 64, including three new ones. [Reference comparison](decisions/cx6l/comparison.csv) agrees on 98,878 / 98,883, 427 / 427 carriers. Largest regret 3.33e−16 EP.|Reported|
|Linux / Windows signatures, sanitizers, CI|[Branch workflow](https://github.com/drelenj/beastball_simulator/actions/workflows/cx.yml?query=branch%3Acodex%2Fcx-6l)|Remote results follow push|

The 16 original trials per D9 cell are retained. A larger 128 per cell sweep includes 30 run-throughs. The smaller slice had none under the new draw. [Costs](decisions/cx6l/cost.csv) on the loaded local host include a carrier median of 11.51 ms and near, far, Keeper and Archer medians of 128, 134, 79 and 32 µs. Speed work remains separate.

## Persistence and live outcomes

The valuation error is an AR(1) by family and target with a one-second time constant. The switch margin adds 0.03 EP and half the owning rating's error SD to the change cost, including the uncovered mark's expected loss after allowing for other coverage. The incumbent is repriced on the current view. A changed mark emits a switch signal. The counts measure transmission, not successful receipt. A delivered event counts only when it brings the deadline forward. [Definitions](decisions/cx6l/METHOD.md) and [trigger masks](decisions/cx6l/after_triggers.csv) cover simultaneous events.

|[Decisions](decisions/cx6l/persistence.csv)|K|L|
|---|---:|---:|
|Consecutive pairs|552,613|469,990|
|Changes|280,495|122,851|
|Changes per player-second|3.213|1.717|
|Pulled forward by event|2.625|1.310|
|Ordinary cadence|0.589|0.407|
|Mark changes per defender-play|9.722|5.341|
|Signalled / silent, counts|38,897 / 6,018|24,675 / 0|
|Run and block flips|36,166|11,459|

The final pass forecast separates transverse launch error from longitudinal overlap. Once response has been priced, the warned receiver's conditional movement uncertainty no longer treats the entire flight as unannounced free movement. The wrist uses the two-link workspace and attainable palm orientation. After this correction the joint action and EP refit used seven 42-play batches 10–16, starting from K. Stable estimates by iteration were 0, 14, 14, 17, 17, 17 and 18 of 18. [Frozen fit](decisions/cx6l/g16/) was evaluated on batches 0–9. These batches were excluded from fitting but used for diagnosis, so this is not blind validation.

|[420 plays per build](decisions/cx6l/summary.csv)|K|Diagnostic|Final L|
|---|---:|---:|---:|
|Passes / completions|87 / 12|47 / 5|51 / 1|
|Carries / tackles|244 / 31|302 / 49|299 / 30|
|Shots / goals|289 / 92|278 / 70|291 / 69|
|Direct / high / bounce|245 / 1 / 43|216 / 0 / 62|221 / 0 / 70|
|Hand / body saves|65 / 83|84 / 82|98 / 79|
|Save rate|51.21%|59.71%|60.82%|
|Dives / lunges per play|1.760 / 0.119|1.362 / 0.076|1.593 / 0.069|
|Opponent flagrant / teammate head|421 / 1,100|280 / 804|291 / 911|

[Pass ledger](decisions/cx6l/passes.csv) and [steering](decisions/cx6l/steering.csv) reconcile the single completion with zero reachable intended targets. In play 130 A:09 caught the throw to A:10. The other first outcomes were nine bodies and 41 ground contacts. [Play ends](decisions/cx6l/plays.csv) include 70 goals overall and 69 on shots. [Sixteen controlled possessions](decisions/cx6l/drives.csv) produced 40 segments ending in 24 tackles, eight turnovers and eight loose balls, with one arrow and no freeze. [K1](decisions/cx6l/by_family.csv) recorded 260/350 hard, 79/147 lob and 223/413 bounce saves.

|[Head incidents](decisions/cx6l/head_comparison.csv)|Avoidance|Cut|Run|Servo|Dive|Standing|Falling|Prone|Diving|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Opponent flagrant|145|128|11|4|3|178|5|108|0|
|Teammate|458|389|52|8|4|332|368|206|5|

Movement and struck state are two partitions of the same events. [Severity curves](decisions/cx6l/curves.csv) are descriptive only.

|[Expanded D3](decisions/cx6l/D3.csv)|n|Believed %|Actual %|SE in points of percentage|Result|
|---|---:|---:|---:|---:|---|
|Catch|51|14.74|1.96|4.39|MISS|
|Interception|51|1.50|0|1.64|PASS|
|Drop|51|83.61|98.04|4.54|MISS|
|Boundary|51|0.15|0|0.53|PASS|
|Shot goal|291|33.80|23.71|2.57|MISS|
|Tackle|299|8.15|10.03|1.57|PASS|
|Strip|299|4.27|4.01|1.17|PASS|

## Why floating hands changed

The fresh FH test sampled the passer's selected throws. A separate replay now fixes the released states, warnings, targets, timing and seeds. Across seven Catching levels all 12,600 paired rows reproduce CX-6K. The K file gives 1,622 of 1,800 at 0.7 (90.11%, compared with 90.4% in the lead note). The fresh final sample exceeds both figures.

|[Catching 0.7, n=1,800](decisions/cx6l/fh_stages.csv)|K or locked|Diagnostic|Final fresh|
|---|---:|---:|---:|
|Median belief error, cm|6.65|7.23|6.35|
|Median set margin, ms|1,718|2,668.5|1,592|
|Late hands|0|0|0|
|Median palm to command, cm|7.50|7.54|7.46|
|Outside window|102|189|66|
|In window|1,698|1,611|1,734|
|Virtual back or edge / unseen in window|22 / 4|5 / 0|5 / 0|
|Median relative speed in window, m/s|29.42|42.71|26.48|
|Mean secure probability in window|0.945|0.879|0.949|
|Grip failures|76|193|90|
|Secured|1,622|1,418|1,644|

The 204 lost catches split into 87 additional window misses and 117 additional grip losses. FH has no articulated wrist or palm-side rejection. The side column uses a diagnostic normal opposing estimated velocity. The physical bodies retain the 60° test.

On [identical throws](decisions/cx6l/forearm_pairs.csv) changing only the wrist recovered 45 of 167 reachable forearm losses, with 108 remaining forearm-first. K caught 614/1,017 and wrist-only 628/1,013. The diagnostic caught 300/683. In the [final grid](decisions/cx6l/builds.csv) median bodies completed 36.50% overall, 65.57% conditional. Body-first was 19.56%, forearm-first 6.22%, back or edge 2.33%, window entry 37.11%. FH exceeded overall body completion by 54.83 percentage points. [P1 four arms](decisions/cx6l/M1.csv) give 98.25%, 97.11%, 54.95% and 51.10% in-window on the reachable set.

## Why longer throws won

Each row has 600 matched starts. The wrist-only command is the K command. Its own original median EP was 0.244 led and 0.245 timed. Each comparison below reprices the old command on the same situation under the named build. [Paired quotes](decisions/cx6l/quotes.csv.gz) reproduce the current scorer within 3.56e−15 EP. The paired difference is the median of within-trial differences.

|[Comparison](decisions/cx6l/quote_summary.csv)|Old → chosen flight s|Old repriced EP|Chosen EP|Paired gain EP|Reachable|
|---|---:|---:|---:|---:|---:|
|Diagnostic led|1.962 → 2.573|0.0804|0.1020|+0.0570|89|
|Diagnostic timed|2.020 → 2.567|0.0805|0.1018|+0.0612|88|
|Final led|1.962 → 1.993|0.1171|0.0561|+0.0209|253|
|Final timed|2.020 → 2.036|0.1174|0.0553|+0.0235|246|

Wrist-only reachability was 266 led and 237 timed. Every one of the 1,075 longer diagnostic moving throws increased the loose-ball contribution. For 1,070, predicted catch probability fell. Median loose gains were +0.0577 and +0.0621 EP. In an unopposed fixture the loose split awards the offence the entire recovery probability at the new spot. Final moving choices still scored below the old command on 185 trials. All 185 old commands were outside the new local refinement sample. No shared candidate was passed over for lower EP. [Route breakdown](decisions/cx6l/pass_review_routes.csv).

## Archer pricing and contact

CX-6K released 162 arrows, resolved 145 and froze nobody. The contact check sampled a single position at nominal flight time. CX-6L intersects a moving body with each flight step and tests strike height at first contact. Another body can stop an arrow without inheriting the freeze. This is an assumption for review. [All 76 releases](decisions/cx6l/after_arrows.csv) include 70 resolved, four intended bodies hit, six intervening bodies and one freeze. At resolution mean believed probability was 5.28% and median horizontal noisy aim error 2.91 m.

|[Before rating error](decisions/cx6l/arrow_costs.csv)|All 76|39 at ≤5%|37 above 5%|
|---|---:|---:|---:|
|Mean benefit EP|0.0471|0.0136|0.0824|
|Arrow cost|0.1268|0.1257|0.1279|
|Freeze point cost|0.0075|0.0041|0.0110|
|Net|−0.0871|−0.1161|−0.0565|
|Best alternative|0.0400|0.0352|0.0451|
|Covered both charges|6|1|5|
|Best before valuation error|1|0|1|
|Freezes|1|1|0|

The forecaster prices the resources. The selection also includes Disruption or Suppression and Archery comparison error. A 5% chance is not a cutoff. [Release audit](decisions/cx6l/arrow_review.csv) separates valuation and execution. Motion uses delivered velocity extrapolated over the 125 m/s flight. For 74 nominal crossings observed before stoppage, median track age was 98 ms and flight 298 ms. Median position error at release was 1.67 m and velocity error 2.88 m/s. Median lead was 2.56 m. Median error at arrival was 3.52 m without leading, 2.17 m with the intended lead and 2.42 m with execution noise. An observer-only control projecting true release motion gave 0.59 m. These measurements use the intended plane, whereas the resolution ledger follows the arrow until it stops.

[A1](decisions/cx6l/A1_arrow.csv) uses 500 trials per cell. At 20 m the Keeper Zone vetoed all 10,500 attempts and dispersion was tested separately. The [legal 30–70 m cells](decisions/cx6l/strike_band.csv) produced 10,114 body hits in 52,500 trials. Each movement column gives freezes inside the legal height band out of 2,500. The band describes location on the body.

|Bow Accuracy|Body hits / 7,500|Stationary|Running|Cutting|
|---|---:|---:|---:|---:|
|0.4|562|121|121|119|
|0.5|729|163|164|146|
|0.6|885|208|205|180|
|0.7|1,150|281|280|234|
|0.8|1,551|403|402|322|
|0.9|2,172|637|634|495|
|1.0|3,065|1,025|1,022|719|

## Replays

[12 JSON clips](decisions/cx6l/replays/) include three passes, three shots and three contact examples. [Scan](decisions/cx6l/scan_cx6l.csv) · [orientation](decisions/cx6l/orientation.csv) · [replay audit](decisions/cx6l/replay_check.csv) · [all decision logs](decisions/cx6l/intent/). The checks read 501,586 logged decisions including 3,445 in clips. Gaze, facing, current intent and intervening decisions remain available to the viewer.

## Proposals for independent review

1. Keep the fixed-throw FH comparison alongside the fresh grid. On the same live throws compare the warned receiver path with a forced meeting trajectory and the no-opponent loose recovery forecast with the actual race. Report the 185 lost refinement candidates separately.
2. Replay identical Archer views with the same resources, exposing raw and perturbed comparison ranks for every alternative. Confirm the treatment of intervening bodies before changing the arrow model.
3. Inspect the paired body sweeps during cuts and avoidance. Together these movements account for 273 of 291 flagrants and 847 of 911 teammate incidents. Keep detection unchanged.
