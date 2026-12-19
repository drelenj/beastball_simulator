# OWNER BRIEFING

1. CX-6H measures whether a ball can be caught on the recorded run, whether the hands reach it and whether the player keeps it.
2. The same replay now reports the movement, information, impulse and estimated head speed change for head and neck contacts.
3. These small samples cannot establish a league drop rate or medical severity.
4. Six of the 42 plays start with two teammates in the same spot. Those incidents alone exceed the teammate limit.
5. Read [the checkpoint](../../../HP-002_CX6H_CHECKPOINT.md) and the raw incident rates before considering a minimum severity.

## How to read the evidence

The baseline is 46b2aea1. The instrumented baseline reproduces its 42 play rows. The first three data arguments to `precision_report.py` are the original decisions directory, the replay with only the new witness fields, and the P1 run with optical fixation alone. The fourth is the current decisions directory. Intermediate development runs after the output argument are optional. They affect only steps.csv. The compressed witnesses retain the baseline strike ledger. The joined control in fixation_control.csv.gz retains the isolated optics results.

For current evidence, use a Release CMake build from the repository root. The solve mode repeats the calibration without modifying the standards file.

```sh
cmake -S engine -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j2
build/cx_decide engine/rules/section13.txt engine/rules/epv-v1.txt build/solve solve
ctest --test-dir build --output-on-failure
python3 engine/tests/decision/report.py build/decisions --gate
python3 engine/tests/decision/precision_report.py BASE LEDGER OPTICS build/decisions OUT
```

The C++ tests check invariants, paired choices and the controlled motor laws. The existing decision report enforces D3. The separate gates.csv reports the owner floors using the raw event counts, including every zero-impulse episode. CI success alone does not establish those floors.

### P1

* 8 distances × 3 routes (0 stationary, 1 led, 2 timed) × 2 initial facings × 2 warning choices × 7 Passing × 7 Catching ratings = 4,704 attempts. Each row is one pass. Passing controls decision quality. The experiment does not silently reassign Throw Accuracy or Clarity. The seed changes across rating cells. The unopposed grid is not a paired causal estimate of the effect of Catching.
* The owner slice is warning sent, facing, 5–20 m and Passing 0.7. At each Catching rating this gives 12 attempts. [Heard only](heard_only.csv) restricts 0.7 to received signals as a check. Reported accuracy is the share the intended receiver could reach on his recorded path. It includes route and movement error. It is not an isolated measure of arm precision.
* [Full grid](P1_full.csv.gz), [four arms](P1_arms.csv.gz), [gate attempts](gate_passes.csv), [by rating](ratings.csv), [distance including first contact and set timing](distance.csv), [routes](routes.csv). Fields from P1_catch take precedence for set margins. A negative raw margin with active=0 does not measure how late a chosen catch was. The ball can pass within reach of only one palm and still hit the other forearm. Site 6 is forearm including hand.
* The [CX-6G oracle](../cx6g/README.md) is unchanged. It checks a necessary two-palm reach bound on the actual shoulder path until first intervention. It can include geometrically optimistic cases. The most favourable time in that interval is imposed only on replay arms a–d. Arms a/b use perfect information, c/d delivered evidence. Arms a/c use Catching 1, b/d actual Catching. In-window is placement, not securing. The arm-d comparison measures the effect of knowing **when** to meet the ball, conditional on the recorded path and orientation.
* [Live leads](leads.csv) compare the projected receiver centre (fx, fy) with the palm aim (tx, ty). Join [passes](passes.csv), [catch attempts](live_catch.csv) and [replays](live_arms.csv) on sample, seed and release. The pass ledger can credit an unexpected teammate. The replay always follows the named player. K1 includes all launchable trajectories in its family summaries. D10 saves are non-goals with Keeper contact, divided by all shot releases. Carries count spells scored for tackle risk. The 16 longer possessions are imposed contact trials, with no shot or pass selection.

### Severity

The strike ledger is [before](CX-6G_witnesses.csv.gz) and [after](CX-6H_witnesses.csv.gz). Keep one episode per unordered athlete pair in the existing contact ledger. [Incidents](incidents.csv) retain first initiator or first witness if neither initiated, plus separate peak severity in each metric. Teammate rates count all teammate episodes. Opponent rates use only episodes with a flagrant verdict, and peaks only over flagrant strikes. No force floor is applied to verdicts. Repeated contacts do not sum. These are local normal impulses before resolution. The reported change in speed is the specified impulse divided by 8% of struck mass. D10 athletes weigh 200 kg so the two curves differ by a factor of 16 in the horizontal axis. This is not measured whole-body velocity or a prediction of injury.

[Curves](curves.csv) report the unfiltered count (`all`), the count strictly above zero, and the count above each distinct observed peak. Between adjacent values the curve is constant. [Thresholds](thresholds.csv) gives the lowest **strict** cut that attains the requested rate. For an inclusive comparison it would have to be above that value. A zero-event sample already meets the limit at `all`. Since even one event in 42 exceeds either floor, the D10 cut is the sample maximum whenever events occur. It provides no out-of-sample guarantee.

[Movement](heads.csv) records the effective movement at the witness, with dive or planted lunge taking priority over avoidance, then servo correction or cut and run. Inactive prone/falling strikers are labelled separately. A tracked identity and a nearby anonymous radar return are distinguished. The latter cannot establish that the athlete recognised the struck player. The state is the struck player's posture. [Initial overlaps](initial.csv) remain in all reports. No witness is supplied to decision code.
