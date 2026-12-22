# OWNER BRIEFING · CX-H3

1. IMPLEMENTED V1–V5 on CX-H2 1a6ebb45. The Python simulator and reference records are untouched.
2. TESTED all 200 solo runs finished in the goal within 10% of the fastest time. No TL1 play stalled. The defender committed in 82 of 84 starts.
3. Tackling success, live catching, bounce calibration and the first speed budget failed. Finding a bounce trajectory does not establish its chance of completion.
4. The main measured tackle problem is approach. The defender was in Finish on 78 plays at closest approach but only 11 plays earned a tackle. Four evasion outcome curves remain flat.
5. I recommend reviewing the closest-approach frames and the paired rebound catches before changing any sport parameter.

## Tests and play endings

Local Linux Release CTest 13/13. The rules scan read 30 rows and the standards scan passed 315 parameters. The 94-action rung N table is identical to H2 across 470 cells (333 PASS, 9 FAIL, 128 NOT POSSIBLE). See certification.csv and changes.csv. No prior pass lost. D2 mirrored evaluations numbered 6,319 TL1, 4,600 solo, 1,945 PL1 and 8,353 supplemental. The separate Keeper fixture changed from 13,121 to 13,310 saves in 33,200 attempts under the shared decision and catch changes. No Keeper parameter changed. CI checks the new Keeper rows, H2 air and block counts, the full certification table and the new replay logs.

| Sample | Starts | Goal | Tackle | Side | End line | Stall | Loose | Ground without credit | Target | Other |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| H2 TL1 |84|0|10|25|0|49|0|0|0|0|
| H3 TL1 |84|37|11|5|29|0|0|2|0|0|
| H2 PL1 |72|0|0|0|0|6|46|0|20|0|
| H3 PL1 |72|0|0|0|0|0|46|0|24|2|
| H3 stationary extension |480|0|0|0|0|0|191|0|281|8|
| H3 solo |200|200|0|0|0|0|0|0|0|0|

Side uses y outside [0,70]. Ground means a grounding with no credited tackle. Other is a non-target control ending. The breakdowns below subdivide these samples. PL1 has no goal, tackle or boundary ending in any breakdown.

| Gate | Evidence | Result |
|---|---|---|
| TL1 stalls and side exits | 0 and 5 | PASS |
| TL1 committed ≥80% | 82/84 (97.6%), H2 43/84 | PASS |
| TL1 successful ≥60% of commitments | 11/82 (13.4%), H2 8/43 | FAIL |
| Solo ≥98% and within 10% | 200/200 | PASS |
| PL1 ≥80% of oracle-reachable | 24/37 (64.9%), H2 20/36 | FAIL |
| PL1 calibration within 10 pp, ≥100 throws | direct 1.83 pp, bounce 26.16 pp in extension | PASS direct, FAIL bounce |
| Bounce search ≥95% | 1,954/1,954 | PASS |
| Rung N regressions | 0 | PASS |
| First timing fixture ≤1.5× | matched repeat 1.94× | FAIL |

## V1 and V2

epv-v2.txt is PROVISIONAL. The 1,440 rows use 5 m cell centres and lateral offsets 5.25, 15.75 and 28 m. D = hypot(100−x, 0.6 offset). Gross = 5.2 exp(−D/38) times 1, .75 or .48 by count and .93 for scrim and snap40. The low-clock row uses exp(−(100−x)/45). Existing interpolation runs from 5 to 20 seconds. P = min(.95, gross/4.6). Deduct P times fresh centre start at x=40 and (1−P) times fresh opposing start at 100−x at the same offset. Fresh starts use live gross with full clock and zero tackles. The table generator checks all adjacent x and clock cells for both gross and net. Removed six spatial residuals. Loose-v1 also reversed locally (first row −.572 to −.653), so loose and rebound now mix the two possession values by recovery probability. Action priors retained.

Both sides evaluate eight points to the nearest mouth point inset by the ball radius. Meeting uncertainty adds 5% of range and .30 m to track SD. Best meeting probability per opponent is weighted by .8, clock width .5 s. Carries blend seven points with end state value. The defence projects itself for each option. Contain uses the first reachable sample. Pursuit horizon .9 to 4 s. Judgement coefficient .5 to .2 EP (SD .06 at .7). Certain seven-point paths share a goal identity with full forward first among ties. Otherwise identical-value paths could receive independent draws for wandering away from the goal.

| Start x | Fastest s | Median s | Max s | Goal | Tackle | Side | End line | Stall | Loose |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|20|10.210|10.220|10.304|50|0|0|0|0|0|
|40|7.857|7.859|7.967|50|0|0|0|0|0|
|60|5.503|5.505|5.613|50|0|0|0|0|0|
|80|3.135|3.137|3.239|50|0|0|0|0|0|

Fastest solves 100−x = 8.5 [t−τ(1−exp(−t/τ))], τ = 8.5/10.65. Use solo/cases.csv for starting x. The generic line field in plays.csv is the common setup line.

## V3 approach

A closing-time crossing of next decision plus reaction wakes the defender once per approach. An occluded snap uses the public receiver prior until contrary evidence. Mark no longer targets a known carrier. Close options against him resolve to Finish within reach plus step. The pursuit motor estimates lateral travel from rest with the two rated acceleration ramps, gives the runner the sensory and reaction lead and reserves lateral speed subject to braking. Some cuts exceed the remaining coverage even with full lateral acceleration.

| Active at closest | n | Median centre gap m | Signed closing m/s | Defender m/s | Under 1.2 m |
|---|---:|---:|---:|---:|---:|
| Finish |78|.883|.0072|6.460|45|
| Contain |4|3.510|−.0006|4.899|0|
| Help |1|2.450|4.5666|7.410|0|
| Zone |1|.325|2.9042|7.494|1|
| All |84|1.019|.0061|6.374|46|

Signed radial closing is measured at the minimum, so a fast crossing can have near-zero closing. TL1/closest.csv joins plays.csv and drill.csv by seed. Of 71 failed commitments, 58 were classified approach, 10 evasion, two grip lost, one collision.

## V4 pass losses

Pre-repair diagnostic on the first 200 direct and bounce launches at 5–20 m from the stationary 10/15 m extension. Identical initial ball states verified for A, B and C. B supplies true flight samples starting one tick after release at sensory cadence. C imposes the forecast horizontal path. D keeps the command and removes motor noise. Each intervention compares independently to A. Goal, tackle, side, end and stall were all zero throughout.

| Arc | n | A played | B true flight | C nominal path | D clean throw | Post-repair same starts |
|---|---:|---:|---:|---:|---:|---:|
| Direct |182|122/60/0|120/62/0|131/51/0|136/46/0|125/54/3|
| Bounce |18|9/9/0|13/5/0|8/9/1|10/8/0|11/7/0|

Cells are target / loose / other. The last column groups by original arc and permits new choices. Direct B, C and D recovered/lost 20/22, 32/23 and 22/8 catches. Bounce pairs were 6/2, 1/2 and 2/1. Direct had the largest single recovered group under C and the largest net gain under D. Bounce had the largest net gain under B. Median first post-release sight was 149 and 139.5 ms respectively. Median horizontal path discrepancy through nominal arrival was .483 and 3.535 m. The original forecasts were 67.06% and 80.65%.

The motor now coasts when it has certified a hand solution along that path instead of driving the shoulder toward the palm point. Forecasting propagates paired angle and clipped-speed errors through drag, spin and impact. It uses elapsed viewing time for fixation and restarts the sighting estimate after impact. Throw noise itself is unchanged. Bounce aiming separates the vertical seed from horizontal drag compensation, differentiates the two-leg endpoint including impact-time effects and tries the descending branch when needed. arcs.csv uses the H2 union of oracle and menu as denominator. Bounce went from 1,707/1,950 to 1,954/1,954, including 891/891 independent oracle positives. Direct remained 2,000/2,000 and loft 1,933/1,954.

| H3 sample | Arc | Believed | Target / thrown | Loose | Other | Calibration |
|---|---|---:|---:|---:|---:|---|
| Standard | direct |54.84%|9/18|9|0|small|
| Standard | loft |41.42%|1/11|10|0|small|
| Standard | bounce |76.39%|14/43|27|2|small|
| Stationary extension | direct |68.44%|156/222 (70.27%)|66|0|PASS|
| Stationary extension | loft |51.71%|19/70 (27.14%)|49|2|small|
| Stationary extension | bounce |82.54%|106/188 (56.38%)|76|6|FAIL|

Extension uses 480 starts including diagnostic seeds. It is neither a held-out test nor a substitute for the mixed routes. Secured 281/405 reachable. No standard arc reaches 100 throws.

## V5 rating effects

First committed contact, medians while the technique is active. Each rating has 36 trials. at_contact.csv includes trials without contact and trials where the move already expired. Negative contact_ms marks no contact. Pair force includes impact and cannot be interpreted as muscular force. Push capacity samples the motor immediately before contact resolution.

| Quantity | .4 | .7 | 1.0 | Success per 36 |
|---|---:|---:|---:|---|
| Juke lateral m/s |1.549|1.712|1.833|24 each|
| Spin rad/s |21.666|25.646|31.416|24 each|
| Spin duration ms |290|245|200| |
| Stiff arm demand N |786|910|1,034|30 each|
| Available push N |596|596|596| |
| Truck effective mass multiplier |1.12|1.21|1.30|0 each|
| Truck recoverable velocity error m/s |3.187|3.650|4.112| |
| Truck excess error m/s |1.438|1.149|.849| |

Juke remained active on 6/6/8 of 12 contacts and spin on 12/6/6. Generic locomotion was turning the hips back after spin and overwriting the angular rate. The motor now respects the spin rotation. Both moves escaped at trigger times 438/448/459 ms across the three bodies and failed 100 ms later. This brackets the needed timing change without claiming an exact minimum. All 36 stiff arms were active. Support limits capped push, and failed wraps occurred a median 389 ms before the required half-second protection ended. Truck was active at only 12/36 contacts per rating and still exceeded balance capacity there. No parameter was tuned.

## Speed and reproduction

Release builds, 22 players, two 2 s scenes, 308 decisions, 3.5 per player-second. Timings below are CPU seconds per simulated minute excluding startup, extrapolated by 15. Same-host H2 was rebuilt from 1a6ebb45. Archived H2 base/front were 2.86/25.51 and did not reproduce locally.

| Pair | Base H2 | Base H3 | Ratio | Ten visible H2 | Ten visible H3 |
|---|---:|---:|---:|---:|---:|
| Initial |15.48|33.13|2.14|62.88|71.63|
| Sequential repeat |15.76|30.65|1.94|58.83|66.50|

See oldbase/front and base/front, then old2 and new2 CSVs. For the ladders set CX_FAST_ONLY=1, CX_EVEN_ONLY=1, CX_GRID=audit/native/cx/human/grid.csv and CX_REPLAY to the output folder. Run cx_decide with section13.txt, epv-v2.txt, output folder, ladder and TL1, PL1 or solo. Use CX_CALIBRATION=1 for the stationary extension. Use arcs in place of ladder and rung for the search test. h3_clips.py takes a parent folder and rung names. Each replays.zip contains viewer JSON at the existing frame cadence with gaze and decision logs. Paired diagnostics require the pre-repair launch policy, CX_PAIR=a/b/c/d and the additional CX_EXTRA=1 batch in the e-prefixed directories for pairs.py.

## Proposals for review

Inspect whether the 29 end-line exits arise from the mouth projection or steering after a cut. Replay failed Finish attempts with the same carrier path to separate braking from hand placement. Split rebound calibration by actual first post-bounce sighting. Profile the added flight solves before proposing search changes.
