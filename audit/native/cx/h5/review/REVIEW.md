# OWNER BRIEFING

1. I independently tested the lead's CX-H5 at `02cb6006b` against CX-H4 at `b4233069`, then repaired four defects with regression tests.
2. All five fresh headline rates reproduced within six percentage points. All 470 action verdicts agree with CX-H4.
3. Open-field tackling and two-arm holds remain below their gates. Three repaired TL1 plays expired on the drive clock. This review makes no claim about game balance or human catch rates.
4. The original CI run failed its evidence comparison on both systems. The code passed all 13 tests on each. The comparison now uses the reviewed counts while retaining the earlier verdicts.
5. I recommend reviewing the three clock expiries before drawing conclusions about the approach. DreLen decides acceptance.

## Evidence

Each table identifies the tested build. “Reviewed” means the unaltered lead engine using my seeds. “Repaired” uses the same starts after the regression fixes. The simulator in Python and its references are unchanged. No laws, numbers, thresholds, tactics or menus were tuned.

### A1. Reproduction

[Initial CI run](https://github.com/drelenj/beastball_simulator/actions/runs/51163569483) on the exact lead SHA. Linux and Windows each passed 13/13 CTests. Both regenerated the same three changed evidence rows in CX-H4's file and then failed git diff. The old verifier also pinned air and Keeper contact counts from earlier builds. The repaired check reads the archived H4 verdicts without writing there. It compares every action and all five statuses with H4, all evidence with the repaired certification, and fresh air, Keeper and block results with their respective pins. No threshold changed.

| Measurement | CX-H4 | Reviewed H5 | Repaired H5 |
|---|---:|---:|---:|
| Verdicts PASS / FAIL / NOT POSSIBLE |333 / 9 / 128|333 / 9 / 128|333 / 9 / 128|
| Direct secure of 19,608 |18,691|18,701|18,700|
| Loft secure of 18,784 |17,734|17,829|17,828|
| All secure of 38,392 |36,425|36,530|36,528|
| In capture window |36,692|36,890|36,881|

The local repaired Release build passed 13/13 CTests. All 94 actions and 88 H4/H5 clips passed the comparison harness. The standards scan checked 322 sourced parameters. [Branch CI runs](https://github.com/drelenj/beastball_simulator/actions?query=branch%3Acodex%2Fcxh-5) list both systems.

### A2. Independent samples

| Endpoint | Lead H5 | Reviewed H5 | Difference in percentage points | Repaired H5 |
|---|---:|---:|---:|---:|
| TL1 tackle |159/336|157/336|−0.60|161/336|
| T2 straight |115/120|114/120|−0.83|114/120|
| T2 curve |116/120|111/120|−4.17|108/120|
| T2 late cut |98/120|102/120|+3.33|102/120|
| PL1 intended catch |729/960|738/960|+0.94|738/960|

The six-point comparison applies to the five original headline rates. The repaired curve sample is 6.67 points below the lead’s 116/120 and 2.50 below the paired 111/120. The loft subset of the fresh pass comparison also differs by more than six points, 65/107 (60.75%) versus the lead’s 46/95 (48.42%). Arc choice is endogenous. These are different sample compositions.

| Build and drill | Tackles | Goals | Sideline | End line | Ground without tackle | Clock | Held | Two arms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Lead H5 TL1 |159|163|2|1|10|1|167|60|
| Reviewed H5 TL1 |157|153|4|3|19|0|168|51|
| Repaired H5 TL1 |161|160|2|4|6|3|172|59|
| Reviewed H5 T2 |327|15|18|0|0|0|240|88|
| Repaired H5 T2 |324|18|18|0|0|0|253|85|

A boundary is classified by the final x coordinate, with end planes taking priority. The lead H5 fresh table records seed 7095 as drive_clock. The repaired TL1 clock cases are 41106, 41214 and 41260. Both independent TL1 runs had 336 commitments. The reported two-arm fraction uses plays with a hold.

| PL1 outcome | Lead H5 | Reviewed H5 | Repaired H5 |
|---|---:|---:|---:|
| Intended |729|738|738|
| Loose |216|211|212|
| Other control |15|11|10|

| Arc | Lead H5 belief / completed | Reviewed H5 belief / completed | Repaired H5 belief / completed |
|---|---:|---:|---:|
| Direct |68.0% / 356 of 447|67.8% / 338 of 421|67.8% / 338 of 421|
| Loft |53.4% / 46 of 95|52.1% / 65 of 107|52.1% / 65 of 107|
| Bounce |79.1% / 327 of 418|79.0% / 335 of 432|79.0% / 335 of 432|

### A3. One change removed per run

The same 84 TL1 starts and 72 standard PL1 starts per row, on streams starting at 62001. Standard PL1 spans 5–20 m and all three routes. The 960-pass A2 extension instead uses 10 and 15 m on route 0. Changed endings count disagreements with the full row, regardless of direction.

| Lead H5 variant | TL1 tackles / 84 | TL1 different endings | PL1 intended / 72 | PL1 different endings |
|---|---:|---:|---:|---:|
| Full |49|0|33|0|
| 1. Old brake test |44|7|33|0|
| 2. Old matching approach |14|54|33|0|
| 3. Old finish pricing |43|11|33|0|
| 4. Full leg drive |49|2|33|0|
| 5. No automatic trap |49|0|27|6|
| 6. Short horizon and no uncalled allocation |49|0|22|13|
| 7. W6 response time |49|0|33|0|

Row 4 also changed 70/336 play records on the wider paired sample, including two goals becoming boundary exits. Tackles remained 157/336. Row 7 changed four standard play records and 16 throw rows. Across the first 280 A2 starts the full build secured 206 and the W6 variant 208, with 20 different endings. Neither unchanged aggregate means the change is inert. These counts do not establish a benefit for either change.

### A4. Information boundary

| Mechanism | Input and test | Result |
|---|---|---|
| Cut | Delivered target velocities and capture times, exact own body. Hidden roster positions, Speed and Strength and ball position replaced. Compare turn, step, drive and heading. | PASS |
| Uncalled ball | Observer's filtered ball, tracked active teammates and own position. Constructed no-warning incoming flights in both directions compare full menus after hidden swaps and require Meet in the menu. | PASS |
| Trap | Compare requested hand action, commitment, sighted and placed flags, aim and normals under the same swaps. | PASS for the request. Physical contact requires the actual ball and own surfaces. |

A trap is a collision outcome in Handling::contact. It cannot truthfully be described as a pure belief calculation. Ball position and velocity decide whether there is real contact. There is no path from that physical test into the prior choice. Swapping the physical ball need not preserve the collision. The original live harness made 18,729 TL1, 5,554 T2 and 16,752 PL1 hidden-world comparisons. The strengthened repaired harness made 19,144, 5,851 and 16,753 respectively.

### A5. Physical audit of every successful trap

The first pass over all 960 plays logged possible traps even during the pending contact window. I replayed the union of 282 candidate seeds with logging restricted to the opening touch. All 282 original play rows matched. There were 64 first-touch traps, each adjudicated 16 ms later. The 29 successful ones consist of 27 intended catches and two recoveries by the passer. The remaining 35 went loose. See [all attempts](trap-all.csv), [all successes](trap-caught.csv) and [clearances](trap-surfaces.csv). Distances are centre to palm midpoint. Relative speed is against the catching body, as used by the trap law. The radial column measures motion relative to the centre of mass, not normal velocity at the surface.

I replayed the 29 successes against moving surfaces. The gap column is the minimum signed clearance over the step relative to the moving hand, forearm or chest, after both radii. A positive value means there was air between them. Ten were physically early, by 0.07–9.10 mm. A human cannot secure a ball across that gap at that instant. Nine still caught it 1–10 ms later. Seed 50172 was the one unsupported recovery, 8.49 mm clear at the chest. It went loose. I found no other clear impossibility from the measurements. Off-centre cradles are possible without touching both palms. These measurements cannot certify that the fingers could close or that a human could absorb each impact.

| Seed | Actor | Reviewed left m | Reviewed right m | Ball m/s | Body-relative m/s | Min gap mm | Repaired result |
|---:|---|---:|---:|---:|---:|---:|---|
|50018|A:00|0.191|0.196|4.043|2.783|-1.98|target|
|50059|A:00|0.220|0.214|9.039|10.126|2.33|target +1 ms|
|50095|A:00|0.312|0.223|17.055|12.324|-2.35|target|
|50172|A:01|0.258|0.298|13.365|12.839|8.49|loose|
|50186|A:00|0.169|0.165|10.082|11.602|-6.00|target|
|50204|A:00|0.339|0.280|13.918|13.197|-2.36|target|
|50225|A:00|0.227|0.263|9.420|10.281|9.10|target +10 ms|
|50239|A:00|0.113|0.177|8.309|9.784|-56.50|target|
|50249|A:00|0.224|0.265|9.476|10.340|6.12|target +3 ms|
|50270|A:00|0.210|0.224|12.566|12.548|2.83|target +1 ms|
|50287|A:00|0.247|0.284|9.364|10.121|2.19|target +1 ms|
|50333|A:00|0.179|0.184|8.906|9.833|-1.35|target|
|50355|A:00|0.125|0.182|9.002|9.749|-26.57|target|
|50370|A:00|0.200|0.256|12.463|12.508|0.47|target +1 ms|
|50417|A:01|0.222|0.225|8.930|8.603|-0.61|passer|
|50429|A:00|0.183|0.135|8.908|9.808|-49.57|target|
|50437|A:00|0.208|0.215|4.081|3.259|-3.73|target|
|50514|A:00|0.180|0.143|9.859|12.024|-27.91|target|
|50518|A:00|0.205|0.284|3.884|3.286|-3.45|target -1 ms|
|50580|A:00|0.270|0.205|9.884|11.852|-3.24|target|
|50594|A:00|0.209|0.217|4.543|4.167|-7.18|target -1 ms|
|50663|A:00|0.212|0.140|9.134|10.641|3.71|target +1 ms|
|50712|A:00|0.218|0.208|11.447|11.180|-0.59|target|
|50733|A:00|0.274|0.261|8.941|9.969|0.07|target +1 ms|
|50833|A:00|0.309|0.217|9.023|9.769|6.18|target +3 ms|
|50838|A:00|0.170|0.132|10.156|11.588|-6.96|target|
|50877|A:00|0.350|0.322|3.860|3.115|-3.95|target|
|50923|A:00|0.160|0.282|11.599|11.207|-7.69|target|
|50941|A:00|0.154|0.173|9.417|9.828|-22.47|target|

The paired repair screen had 60 traps, 28 secured. Every first contact in this screen intersects a swept surface. Two trap times advanced by 1 ms because the hand approached faster than the torso. The exposure set for these diagnostics is the original 282 candidates. The A2 repaired ladder includes all 960 starts.

### A6. Defects and disposition

Each engine repair has a separate commit and a regression in engine/tests/decision/probes.cpp. All four tests failed on the defective path before repair.

| Area | Evidence on reviewed H5 | Repair or finding |
|---|---|---|
| Trap reach | A 5 mm gap counted at 10 m/s even travelling away or parallel. A speed magnitude has no direction. | 7b92a11e sweeps the relative path for one tick against the chest and arm capsules. Incoming still traps. The arm sweep translates each link with its hand's velocity over that tick. |
| Cut history and strike | Chase, cut, block a different player, return to first runner retained the previous acceleration and the blocking error. Renewing the same pursuit also discarded the sample time. | 75916b21 ties the history to continuous pursuit and the error to the current stroke. |
| Left/right and direction | On rotating the same encounter by 180°, hand placement rotated but the lateral chest error did not. | 8a47ecb2 uses the hand's torso basis for both. The same signed local error now produces opposite world steps, tested on either flank. |
| Trap posture | A horizontal diver trapped a ball against his back. The old front vector pointed along the spine. | bb0639a3 uses the same tilted forward vector as the skeleton. Both faces tested. |
| Units | Cut Δv divided by capture interval in seconds gives m/s². Multiplication by 0.2 s returns m/s. The step interval spans 0.075–0.20 s. Leg drive uses a dimensionless ratio to own rated horizontal speed. | No unit conversion change. Release and sight times are in seconds after tick conversion. |
| Direction and ownership | At rest a strictly zero speed cannot satisfy the old reverse test. It is the first small residual velocity opposed to the command that could be cancelled. Uncalled allocation compares horizontal misses to observed positions and clamps at ground time. | No first-step or allocation change. Exact ties can leave both treating the other as closer. There is no given tie rule. The directional tests exercise a rotated encounter and both incoming directions. The ladder's mirror column alone does not swap goals. |
| CI comparison | Both original systems wrote changed contact counts into the prior archive. | 461557e3 pins H5 counts separately and preserves the entire H4 verdict comparison. |

### Reproduction and scope

* The exact lead commit was pushed before edits. Use CMake Release with CX_PYTHON enabled as in .github/workflows/cxh.yml. The independent raw data have no prefix. Repaired files have prefix repaired-. Sweep-only controls use sweep- or trapnew-. The tags lead-air and lead-keeper refer to my rerun of the lead binary.
* In a disposable checkout of 02cb6006b, apply observer.patch with git apply --unidiff-zero. It adds clip selection, a 100 ms record of the T2 runner's script, trap observations and motor twin comparisons. T2's runner is scripted, so its action record has no ranked alternatives. The defender is live. The 28 reviewed clips and 28 repaired clips use the existing JSON layout. The repaired TL1 archive includes the three clock cases.
* For each trial set CX_GRID=audit/native/cx/human/grid.csv, CX_FAST_ONLY=1, CX_EVEN_ONLY=1 and CX_H4=1. Run cx_decide engine/rules/section13.txt engine/rules/epv-v2.txt OUTPUT ladder RUNG. TL1 uses CX_FRESH=41000 and CX_REPS=48. T2 uses CX_FRESH=43000. PL1 uses CX_CALIBRATION=1 and CX_FRESH=40000. The PL1 fixture starts its seed counter at 10000. Set CX_REPLAY to the output directory and CX_CLIPS=1 to capture the review sample. Use export_play.encode with two participants. Scenes are paired by seed, never by the row number of an independently filtered file.
* For trap-only rechecks supply SUSPECTS as a file of sorted unique seed numbers from all candidate ticks (remove the !hands.pending() guard only on the scouting pass). For surface clearance, include sweep.inc immediately before s.traps.row in the observer after the relative velocity has been computed. It reads contact state and writes to stderr. No output goes back into a decision.
* For A3 copy the disposable observed engine directory, then run ablate.py COPY from the repo root once. It writes diagnostic overrides into the copy only. Build that copy and use its rules files. Set H5_OFF to 0–7, CX_REPS=12 and CX_FRESH=62000 without CX_CALIBRATION. Extension 4 repeats the A2 TL1 sample. Extension 7 repeats PL1 with CX_PAIR=1 for 280 throws. All other switches are unchanged. The control reproduced all 336 fresh TL1 play rows exactly.

## Recommendation

Keep all seven mechanisms for lead review. Every removal changed at least some decisions or outcomes. The unchanged headline counts for leg drive and direct response do not establish that either improves performance. Inspect the three clock expiries separately. The outstanding sport questions remain open.
