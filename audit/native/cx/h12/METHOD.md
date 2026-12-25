# OWNER BRIEFING

1. The original alignment reproduced the missing outlet. Moving the passer five metres back made the second man visible in almost every early search even with the previous engine.
2. The new engine can also price a missing teammate from the shared timetable. It brakes for the break and turns the head separately.
3. The trial measures the value at the end of the drill. It does not follow the next scrimmage to a score.
4. The rush or a pass often interrupts the route before its window. Clean live timing alone cannot establish the performance of all eight routes.
5. Read the paired results in [the checkpoint](CHECKPOINT.md) alongside the no-release controls.

## Drill and freeze

The unchanged-engine drill commit is 5cc88706, on ab45dc0ad. The original real-card replay uses 32000000 plus 0 through 9 times 10000 as batch offsets, with starts 1–24 each. It reproduces 77 intended receptions on 104 throws and zero second outlets in 565 first-read searches at 300–1500 ms. The other alignments share new starts. No slack is supplied.

| CX_ALIGN with CX_CARDS=real | Passer x | Defence | Timetable |
|---|---:|---|---|
| lead | 20 | 3 | Original |
| level | 20 | 3 | Motor |
| drop | 15 | 3 | Motor |
| Unset, primary fixture | 15 | 4 | Motor |

The runners stand at x 20 and y 25/45. Their marks start six metres deeper at nine metres off centre. The rusher starts seven metres deeper in the middle and the added deep man starts 20 metres deeper in the middle. Both sides mirror. The two observed marks in the decoy study are the two initial wide defenders. All four defend under their own policy.

For an exact polyline a discontinuous heading at finite acceleration requires stopping at the vertex. [The scheduler](../../../../engine/tests/decision/pl3.hpp) uses the assigned athlete's millisecond movement step. It drives as hard as possible while still able to stop, then pivots from rest before driving the next leg. The allowed next speed solves the trapezoidal step plus remaining stopping distance. Straight landmarks preserve speed. The [times](schedule.csv) are earliest for that exact stop-and-pivot technique, not bounds for rounded corners or cutting across the route. Add one reaction plus one decision interval at the start, 470 ms in this sample. The same delay shifts both knots. The window stays open one second. Knots after the window opens continue along the exit leg.

## Engine changes

* [Search](../../../../engine/src/menu.cpp) builds a temporary belief overlay after sensory updates and learning. Only the offence's own scheduled jobs and passer qualify. A never-seen teammate starts on the interpolated path, the passer at the last snap-time ball location or the public spot. The same calculation runs for the receivers. A delivered measurement up to two sensing intervals old wins outright. Beyond that the last track can move toward the schedule only within believed acceleration. Variance includes speed uncertainty over the gap, residual disagreement and another term at each missed turn from vector velocity change over one uncertain frame. An unseen passer can also drift by acceleration. Ended routes stop generating priors. Synthetic tracks are never written to the observation store.
* Progression values time spent inspecting a later outlet using the slower of the gaze and hip requirements plus sensory delay, subject to the next decision cadence. Continuing to hold faces the existing risk compounded over the wait and the perceived rushers' travel in that time. The pass itself still uses the uncertain movement, clearance and flight search. A route can supply an option without certifying the receiver was seen.
* [Movement](../../../../engine/src/specialists.cpp) computes coast speed and braking from remaining distance, time and the runner's actual limits, every motor step. Straight legs reserve enough speed to cover the continuation. At a plant the runner looks back and turns his feet to exit. On the go, he chooses the nearest perceived opponent who can cover the lane and looks back when level. With no such cover he turns in time for the window from his own angular rates and perception delay. The first evaluation revealed that crossing a straight waypoint early could reverse the direction used for this check. The final revision uses the forward leg and tests both directions. Catch pursuit and avoidance can interrupt the job.
* [Decision probes](../../../../engine/tests/decision/probes.cpp) cover the absent teammate, unobserved cut, fresh sight, opponents, real menu and early straight waypoint. In the paired decision harness the twin reverses the passer's private read order before building each defender's view. Every defender must still receive no offensive jobs or reads and make the same decision until visible evidence changes. [Counts](boundary.csv) include all athletes in the twins.
* The only new data file in engine/rules is [presentation-v3.txt](../../../../engine/rules/presentation-v3.txt). It has an attempt row followed by a palm-presentation row. No physical, throw, grip, ball, voice, reference or Python simulator changes.

## Training

The [fit](../../../../engine/tests/human/h12_fit.py) uses 2,197 thrown balls on distinct training batches from 35000000 up to 36910000. Outcomes are attempted pursuit or first hand of the intended man, and whether that hand touched first, including drops. No completion, possession, score, drill identity or card name enters the model. Each seed stays in one fold across drills. This is a single fit for the multi-outlet search. The old single-outlet law remains. The held-out evaluation uses the same coefficients after the waypoint correction.

| Fivefold training validation | Throws | Observed try | Estimated try | First hand | Warning alone | Add schedule and spatial terms | Also include turn, motion and pressure |
|---|---:|---:|---:|---:|---:|---:|---:|
| Full-speed | 938 | 99.57% | 99.54% | 81.56% | 80.25% | 85.55% | 81.56% |
| Jog | 480 | 100% | 99.06% | 97.08% | 75.39% | 81.93% | 87.76% |
| Open | 779 | 92.94% | 93.57% | 50.45% | 64.43% | 53.66% | 54.85% |

The last three columns estimate first hand. Jogging and full-speed receivers nearly always tried. The difference was in getting a hand there. An approaching turn changes the velocity needed at the next knot. A perceived mark can also close on the runner without crossing the ball's path. Both are distinct from hearing a call. The last column improves discrimination between straight and breaking routes, with a persistent shortfall on jogging starts. This is observational evidence from selected throws.

Coefficient order is intercept, alignment with the window, estimated warning receipt, scatter divided by scatter plus width, offset divided by offset plus width, maximum remaining change in unit direction divided by two, velocity mismatch divided by mismatch plus top speed, and projected marking proximity. Training uses logistic links with unit ridge penalty except on the intercept. The conditional hand stage includes log spatial opportunity as an offset, multiplied by lane survival. The two flight legs share the adjustment. The existing conditional grip law supplies the final stage. The [training rows](training.csv) include the fold predictions. Only evaluation joins receptions to forecasts.

## Measurement

* [Outcomes](outcomes.csv) and [per-start ledger](starts.csv) use the same engine League::at for both builds. A secured pass uses the ball's location and remaining live clock. Grounding uses scrimmage and advances the count for credited tackles. Carry goals get seven plus opponent possession at snap-40. Interceptions, line exits and clock losses give possession to the other side. Loose balls remain unresolved at the drill stop, so the observer uses an equal split in the engine's loose-state lookup. Runs are no-pass endings beyond the line. Sacks are credited tackles at or behind it. Runs and sacks describe the endings and should not be added to the outcome counts.
* Paired intervals use the mean of within-seed differences plus or minus 1.96 sample standard errors. Numeric decile 2 means 20% to below 30%. Forecast events are intended catches per throw. Regression is per start. [Availability](availability.csv) counts actual pass candidates for the second receiver in carrier menus. The early subset requires a first read with a nonempty look between 300 and 1500 ms. The full count includes exits.
* For [timing](windows.csv), exclude a closed play before opening, an earlier pass in flight or warning to the man, an opponent within combined half-spans, or avoidance altering direction or drive. Count closest distance at most 1 m with absolute timing error at most 300 ms. The sample can be very small in live play. Control d holds release with active defenders, e also removes the second route, g places defenders far downfield. Diagnostic clocks stop at five seconds. Decoy shift compares the initial mark's endpoints at equal time. The man remains present in both arms.
* [Motion](motion.csv) uses the first decrease of speed before the stem through renewed acceleration, with minimum horizontal speed over this interval. Control g isolates the route. Live pursuit and contact can trigger an earlier speed change. Head-round uses the first time the passer lies within the central 50 degrees either side of gaze through the catch, a direction proxy without occlusion. Visibility at opening is separately ray tested. The owner's footage is a successful-play reel measured to about 0.15 s. It supplies technique comparisons only.
* [Timing cost](cpu.csv) is process CPU for 20 simulated seconds in each of three alternating pairs per fixture, excluding startup. The standard cx_minute load moves 22 athletes on fixed rails with live decisions. It does not benchmark a full match.

## Reproduction

Use [the workflow](../../../../.github/workflows/cxh12.yml) and [bank launcher](../../../../engine/tests/human/h12.sh). Each of 20 shards starts at 40000000 plus 100000 times its index. Each real arm and open play use two groups of 24 at offsets 0 and 10000. Jogging uses only the first group. The alignment and no-release controls use the first group on shards 0–9. PL1, PL2 and the remaining ladders have their own shard assignments in the launcher. Independent base, fit and evaluation artifacts unpack into the same parent directory with subdirectories base, fit and eval.

Run from the repository root with the artifact parent named by BANKS, the three sets of paired cx_minute CSVs in its speed directory and the output directory named by OUT.

```sh
python engine/tests/human/h12_fit.py "$BANKS/fit" "$OUT/training.csv" > "$OUT/coefficients.txt"
diff engine/rules/presentation-v3.txt "$OUT/coefficients.txt"
python engine/tests/human/h12_report.py "$BANKS" "$OUT"
```

Last-place coefficient rounding can depend on the numerical library. The committed model is used unchanged for evaluation.

For the extra first-read decoy study, use the evaluated binary rebuilt with the lab-only CX_REMOVE_FIRST selector in pl3.hpp. Keep the passer frozen in both arms, pair with real-d and change only which job arm e omits.

```sh
for i in {0..9}; do
  n=$((40000000 + 100000*i))
  dir="$BANKS/first/$n"
  mkdir -p "$dir"
  CX_REMOVE_FIRST=1 CX_PLAN=e CX_CARDS=real CX_GROUPS=3 CX_FAST_ONLY=1 CX_FRESH=$n \
  CX_GRID=audit/native/cx/human/grid.csv CX_EVEN_ONLY=1 CX_H4=1 CX_REPS=48 \
  build/cx_decide engine/rules/section13.txt engine/rules/epv-v2.txt "$dir" ladder PL3
done
python engine/tests/human/h12_report.py "$BANKS" "$OUT"
```
