# CX-H4 • Open-field tackle

## OWNER BRIEFING

1. IMPLEMENTED W1–W7 on the human engine from fc3b4dbb. Python simulation and references are unchanged.
2. TESTED 400 solo starts scored on time. Reach persisted between decisions. Both holds acquired in the final even ladder used two hands.
3. The tackle gates remain open. Eight tackles in 84 starts at each rating. The defender missed contact in 59 of 84 even starts. Two unpressured end-line exits remain.
4. The blocker for the tackling ladder is getting into controlled hand contact. Two holds do not establish reliable two-arm tackling.
5. Recommend lead review of the last approach and the change in velocity through contact before any change to athlete ratings or grip strength.

## TL1

Every row uses the same 84 starts. Endings are mutually exclusive. No sideline exit, stall or loose ball in W1–W7. Ground means no tackle credited. Distances are centre separations. Gap and horizontal relative speed are medians at each play's minimum. Range is mean milliseconds per start at ≤1.2 m, an observer threshold. Released is the fraction of those ticks with Finish due. Wrap is Wrap, Contain or Drive as a fraction of released ticks. Columns H and 2 count plays with a hold and a two-handed hold. Rows in w1 through w7 contain the per-start evidence.

|Step|Gap m|Relative m/s|Range ms|Released %|Wrap %|H|2|Commit|Tackle|Goal|End line (>5 m)|Ground|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|W1|0.874|8.908|298.55|27.82|25.41|3|0|83|5|52|27 (23)|0|
|W2|0.889|9.027|184.00|91.47|5.60|0|0|83|9|49|26 (21)|0|
|W3|0.873|9.023|181.36|90.07|16.10|2|0|83|11|49|24 (22)|0|
|W4|0.873|9.023|181.18|90.07|15.94|2|0|83|11|49|24 (22)|0|
|W5|0.833|9.413|211.75|84.67|13.97|2|2|84|8|70|2 (2)|4|
|W6|0.833|9.413|211.75|84.67|13.97|2|2|84|8|70|2 (2)|4|
|W7|0.833|9.413|211.75|84.67|13.97|2|2|84|8|70|2 (2)|4|

|Tackling|Hold|Two|Tackle|Goal|Side|End|Ground|Stall|Loose|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|0.4|1|1|8|69|0|3|4|0|0|
|0.7|2|2|8|70|0|2|4|0|0|
|1.0|2|1|8|70|1|3|2|0|0|

Even gate verdicts are FAIL for holds (2.38% vs 70%), PASS for two hands (2/2 vs 60%), FAIL for committed success (9.52% vs 60%), PASS for zero stalls, FAIL for isolated exits (seeds 62 and 63, 13.82 and 16.21 m away), FAIL for rating order. The even miss ledger is 59 approach, 15 evasion, one lost grip and one drive. See low, w7 and high for the individual records.

### Mechanisms and parameters

W1 projects the athlete's own movement motor in quarter sensor intervals (25 ms), commands one frame at the trial rate then tries to match velocity within one lateral acceleration step before one arm. Eight bisections between zero and the maximum closing rate approximate the fastest feasible rate, subject to the existing four-second prediction horizon. This is a finite search with constant believed runner velocity. It cannot guarantee a match against a subsequent cut. The servo brakes straight on a reversal, tracks the runner with gaze under anatomical limits and faces him inside one arm plus one step. New close_speed is 2.5 m/s, midpoint of the specified range. Actual W1 full straight braking averaged 7.03 m/s², turning 4.25. The rated maximum is 7.05 at 0.7. The existing balance-weighted traction constraint shares the acceleration budget between braking and lateral movement. A command to brake does not give full longitudinal braking during a cut.

W2 keeps the earliest due time on the same Finish target and preserves the same continuing Block or Shed stroke. W3 changes the failed strike continuation. W4 puts the two palm targets on opposite lateral faces of the perceived trunk. A continuing grip gains a second arm on legal opposite-hand contact. Quality and capacity are recomputed. No change to grip, tear, traction or skill ratings.

W5 projects carry momentum through the gait, adds a bearing to the nearest legal crossing, tests turning radius and braking room, and charges score_time_ep of 0.02 EP/s on scoring paths. These and close_speed are the only new standards. The turn check is a kinematic bound. It still admits the two exits above. In solo.csv each of 40 cells contains ten starts from rest, facing downfield or sideways (alternating signs). The comparator integrates rated acceleration to cover the straight-line distance to the nearest legal mouth at carry height with no rotation penalty. This lower bound makes the time test conservative. All 400/400 met 1.10 times the bound. PASS. All endings were goals.

### W3 • best EP before judgement noise

B attacks toward decreasing x at 6 m/s, one metre in front of A. Cover is an additional teammate two metres goal-side and one metre across. Each entry is the highest raw value for that technique. Files w3/previous.csv and w3/values.csv isolate the W3 change. w3/final.csv includes W5.

|View|Hit|Wrap|Contain|Drive|Punch|Rip|
|---|---:|---:|---:|---:|---:|---:|
|x 50, alone|−1.243|−0.387|−0.387|−0.387|−6.798|−6.814|
|x 10, alone|−3.361|−3.280|−3.280|−3.280|−6.962|−6.966|
|x 10, cover|−2.920|−2.545|−2.545|−2.545|−4.031|−4.032|

Previously the break term credited the defender with continued coverage even after a failed hit or strip. A hit can earn immediate grounding and a strip can earn a turnover, while the old price understated a miss. At midfield W2 gave a punch −2.479 EP with 99.18% break mass. W3 gave the best punch −6.919. The wrap was already ahead in these examples. Cover reduced the miss cost. The expected dominance of wrapping in live last-man play did not materialize. No finish was removed.

### Lost grips

Last applied load, limit and consecutive overload at loss, from W4 when this instrumentation began. Loss does not necessarily imply a tear. Repeated identical losses are grouped.

|Run|Seed|Arms|N|Limit N|Overload ms|
|---|---:|---:|---:|---:|---:|
|W4|76|1|901|287|95|
|W4|84|1|771|287|95|
|W5–W7|15|2|1472|717|95|
|0.4|15|2|1607|620|95|
|1.0|15|2|1187|815|95|
|1.0|51|1|2328|326|88|

## Scripted dodging • report only

The test driver alone substitutes the specified heading every 100 ms from delivered opponent tracks. Full effort through the normal motor, ±45° from travel, no pass or shot. Start x=20. Each cell repeats the same 200 draws from seed 411. The second defender starts eight metres beyond the first. Gain is mean final x minus 20. Closest is median minimum separation from either defender. Shadow is pooled defender time 3–7 m away with separation constant or increasing divided by all defender time. No end-line exits, loose balls or 25 s timeouts. See dodge_trials.csv for offsets, durations and raw counters.

|Defenders|w|Tackle|Goal|Side|Gain m|Closest m|Shadow %|
|---|---:|---:|---:|---:|---:|---:|---:|
|1|0.5|35|165|0|69.34|0.992|12.06|
|1|1|21|179|0|73.38|1.111|14.90|
|1|2|9|191|0|77.21|1.647|11.41|
|2|0.5|64|136|0|60.25|0.696|8.65|
|2|1|39|161|0|67.90|1.036|11.60|
|2|2|9|189|2|76.51|1.696|13.55|

## W6 • observer and passing forecast

Each calibration run has 960 independent starts (seeds 10001–10960, alternating 10 and 15 m, stationary job). The play and release choices remain live. Match by start, not by chosen arc. In the *_throws files, arc 0 is direct, 1 loft and 2 planned bounce. The observer marks arrival at the closest two-palm workspace on the recorded path. First sight means first delivered measurement captured after launch or the last prior floor contact. Usable milliseconds run from that delivery to arrival. A negative value means no delivery. Late deliveries may still miss the motor revision deadline. The forecast includes that deadline in the hand correction calculation. The nominal gap compares receiver and predicted route up to the planned meeting time or earlier end of observation. It is a path diagnostic, not a measured palm miss.

The H3 policy in pre.csv priced almost all bounce choices at 82–83%. For 293/390 the closest approach came before any floor impact. Those had 209 completions. For the other 97 only 14 completed, including 1/12 with under 100 ms and 0/6 with no usable sight. The original estimate counted the entire flight toward sight and foot correction after a rebound. It also assumed the announced target revealed the actual release deviation. The intermediate diagnostic in rebound_only.csv reset the correction clock but omitted early receptions and discarded the warning's effect on route uncertainty. It predicted 16.6% on 612 bounce attempts and saw 57.8%. Of those completions, 334 occurred on the initial leg.

The final forecast separates scheduled route information from observed throw dispersion. A warning can start preparing hands and reduce route uncertainty. A new leg needs its own delivery and reaction before the feet can correct. A descending shoulder-height opportunity uses the launch path, projected teammate and transverse error before the floor. A first touch consumes that branch even on a drop. Only a miss can use the rebound. The forecast uses league Reflex for another athlete. No empirical correction multiplies completion probability. For loft, all 136 baseline throws had at least 600 ms after first sight but only 68 were reachable on the recorded path. First-sight latency alone cannot explain those losses. The nominal gap median was 0.986 m. Run response and arrival uncertainty remain approximations.

The separate 72-start standard PL1 ladder ended in 26 target completions, 44 loose and 2 other controls, with no goals, tackles, exits or stalls. By chosen arc 8/15 direct, 1/11 loft, 17/46 bounce. See PL1_plays.csv, PL1_thrown.csv and PL1_live_arms.csv. H3 had 46/72 total. The calibration extension is reported separately.

## Replay and reproduction details

The archives TL1.zip, PL1.zip and solo.zip contain 16, 8 and 8 JSON replays. Each frame has facing, gaze and intent. Each participant has a decision history. Together there are 6,767 frames and 1,358 recorded decisions. TL1 includes both holds and both isolated exits. Selection orders holds first, then non-goals, with four goal examples added. PL1 takes the first eight seeds. Solo samples both facings and all distances.

Use a Release build with Python bindings and CTest. From the repository root set CX_GRID=audit/native/cx/human/grid.csv, CX_FAST_ONLY=1 and CX_EVEN_ONLY=1. With a fresh output path, run the following for each fixture. Choose one of TL1, PL1, solo or dodge for RUNG. Only the first three need CX_REPLAY. Use CX_TACKLE=4 or 10 for the other TL1 ratings. For the calibration extension set CX_H4=1 and CX_CALIBRATION=1 on PL1, and omit CX_REPLAY. Use W5 with the W6 observer patch for pre. The intermediate diagnostic was a development run.

```sh
CX_REPLAY="$OUT" build/cx_decide engine/rules/section13.txt engine/rules/epv-v2.txt "$OUT" ladder "$RUNG"
CX_FINISH_VALUES=prices.csv build/cx_decide engine/rules/section13.txt engine/rules/epv-v2.txt "$OUT-pricing" human
```

Use engine/tests/human/h4.py with each TL1 folder named for its step. Use engine/tests/human/h4_labs.py with paths ending in w7, PL1, solo, dodge or the calibration sample name. After CTest, copy build/anchors.csv into build/nulla and run engine/tests/human/h4_check.py build for the H3 comparison and replay checks.

### W6 calibration results

|Sample|Arc|n|Belief %|Secured %|Reachable|Target|Loose|Other|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|Before|Direct|434|68.0|67.7|389|294|140|0|
|Before|Loft|136|52.1|31.6|68|43|88|5|
|Before|Bounce|390|82.6|57.2|350|223|154|13|
|Final|Direct|437|48.1|70.9|391|310|127|0|
|Final|Loft|102|51.3|28.4|47|29|69|4|
|Final|Bounce|421|78.9|58.4|366|246|160|15|

No goal, tackle, sideline, end line or stall in either calibration sample. Both gated arcs FAIL the ten-point limit. Direct also worsened. The runs pair starts and allow different choices. The arc counts therefore change. The final_pass.csv breakdown conditions the original release forecast on subsequent observations, so these cells describe where misses occurred. They do not represent an athlete who could see the eventual sighting time at release.

|Final bounce choices by arrival leg and usable ms|n|Belief %|Targets|Actual %|
|---|---:|---:|---:|---:|
|Initial, ≥600|322|79.3|230|71.4|
|After floor, none|11|76.5|0|0|
|After floor, 0–99|12|79.8|1|8.3|
|After floor, 100–299|31|79.7|7|22.6|
|After floor, 300–599|33|76.5|7|21.2|
|After floor, ≥600|12|73.1|1|8.3|

After impact the final arm oracle allowed 68/99 on the recorded paths, but only 16 were secured. Loft's 47 reachable out of 102 are already fewer than the sum of the predicted completions. Median loft path gap was 1.29 m. Correcting the input clocks leaves both path and catch errors unresolved.

## W7 • flight reuse

Spinning forecasts used to integrate to a crossing then repeat all of those steps in the ground solver. Reuse the last above-ground state and elapsed time with the original full-stride Newton seed. Keep the same fallback, impulse, time step and trial order. Skip the unused derivative probe following the last unsuccessful correction. Expose the existing acceleration and drag expressions to compiler inlining. There are no new trajectory caps, samples or menu filters. A separate proposal cache was tested locally and discarded.

The speed test uses cx_minute with base and front, two repeats (4 s simulated, 22 players, 308 decisions at 3.5/s per player), comparing the median of three process CPU measurements. The clock excludes startup. timing.csv includes wall times and startup separately. Other labs shared the two-core sandbox during these measurements.

|Fixture|H2 CPU s/min|W6 CPU s/min|H4 CPU s/min|H4 / H2|H2 wall s per 4 s|H4 wall s per 4 s|
|---|---:|---:|---:|---:|---:|---:|
|Base|15.70|33.56|20.25|1.289|1.57|2.37|
|Ten visible|72.95|70.63|49.18|0.674|7.24|4.93|

Base narrowly passes on the H3 CPU metric. The individual H4 CPU measurements per 4 s were 1.350, 1.281 and 1.481 s. Wall ratio on the shared host was 1.51. H2 was rebuilt at 1a6ebb45 with its own rule files. The first optimization without explicit compiler inlining measured 1.352× H2 on base. All six final timed decision logs compared byte-identically with W6 for family, partner, arc, style and target.

## Checks

The rung N certification file is byte-identical to H3. All 94 actions and 470 verdict cells are retained, including earlier failures and unavailable checks. No PASS became FAIL. The standards scan covered 317 entries. The rulebook scan counted 30 rows and 68 numeric entries. D2 mirrored evaluations numbered 6,262 on final TL1, 1,972 on PL1 and 17,413 on the final calibration extension. The Python simulator and references are untouched.

## Proposals for review

1. Replay the 62 approaches inside 1.2 m with the carrier paths fixed. Only eight had any released wrap time. Separate the predicted velocity-match instant from actual sideways error at hand arrival, then compare the finish choices on identical tracks.
2. Compare the first-leg shoulder crossing against actual palm access, especially on the 99 bounce choices that had a floor contact before closest approach. Check the receiver's predicted corrective displacement against his actual displacement on the 55 unreachable loft paths. No change to the grip or throw-error law is proposed.
