# OWNER BRIEFING

1. I measured loose play in CX-6L, then ran the new decision and motor code through small-sided play and D10.
2. Four exercises use the live sensory, decision, flight, hands, contact and ground adjudication loop. Each has its own event and decision replays.
3. D10 stops at a play result. It cannot measure the actual points of the next possession. The model uses estimated continuation there.
4. Sampling at the edges is sparse. The closest-player label in the lab is observable to the recorder alone.
5. Use the checkpoint's gate table and the individual trials together. Keep the open-sport results separate from the prescribed exercises.

## Measurement contract

**Loose states.** The CX-6L control has an observer on the first uncontrolled instant following a dropped or deflected pass, a contested shot, or a strip. A deliberate first bounce is part of a bounce pass. Count a second spill only after control. Label each event by attacking x and by the nearest field athlete or Keeper in the horizontal plane. The outcome is common to events in one play, so the cross-check omits the entire play. Recovery records identify the next holder if one exists. An empty recovery is a play that ended without another holder. Compare the table's own and other endpoints at the observed spot and remaining clock with the net at the D10 stop. The old endpoint uses perfect identification of the nearer team for this diagnostic. It is distinct from the blended quote in a live menu.

The points column counts points scored by the stop. Net adds the CX-6L continuation, using a fresh clock for the opponent after a score or turnover, or the offence after grounding, with the tackle count advanced on credit. This estimates the value at the horizon of the minimal judge. It does not extend play or award points. The same initial 420 seeds recur in the M build, so this is a paired policy comparison, not an independent league validation.

**Fit.** Separate rebound and field-ball surfaces, each with nearest side and five equal attacking bands. Field balls include strips. On each side compute the pooled mean and event variance s², then estimate between-band variance as the positive part of the sample variance of populated cell means minus the mean of s²/n. Weight each cell by this between-band variance divided by itself plus s²/n. A zero variance estimate or empty cell gives the pooled mean. Interpolate between band centres and clamp outside them. The held-out estimate for each L event excludes all rows of that play. M uses the frozen full L fit. Only uncontrolled continuations change. Controlled EP, catch, throws, contact, tendency and rating parameters are unchanged. Without the optional table the bootstrapping calculation remains available. Search uses its existing belief-based mixture weight, including one minus opponent arrival pressure for throws, as a proxy for the chance of being the nearer side. No measured future recovery appears in a view.

**Passing.** PL1 uses one eligible target. PL2 runs two attackers against one defender and three against two. Handlers choose target, release timing, technique, speed and aim from the pass exercise. Receivers start stationary, in stride at half rated speed, or in stride with a timed job. They follow that starting command until a warning or a Meet response, with joint avoidance still active. The stationary job stays at the start. The timed job extrapolates the runner's starting velocity to four seconds. Once warned they can change their minds. A second runner in 3v2 is displaced laterally by half the start gap. All use the median grid body and 0.7 ratings. No snap flight is injected. The denominator for completion and reach is releases, with no-throw starts and completion per start separate. A reach is the CX-6G oracle on the intended athlete's actual path. It tests access to the capture window, not possession. A PL trial stops at first resolution, including the first loose ball. D10 continues through loose play.

**Tackling.** The carrier gets the full ground menu. The TL1 defender starts opposite, TL2 defenders one arm span either side. Count a commitment once per trial when a defender selects a Finish technique. Count success when the carrier is grounded with tackle credit. A tackle without that choice remains in total tackles. Duplicate means concurrent Finish actions, distinct from two players committing at any times. Classify misses by first applicable condition in the recorded history. Approach means no contact after commitment, lost grip means a hold then no active hold, drive means a surviving grip without a tackle, evasion means a move selected without a grip, wrap means a selected wrap failed to acquire, and collision is the remaining contact. These are trace categories, not inferred counterfactual causes. The rating sweep uses two trials per gap and rating pair, twelve per gap at even 0.7. D10 uses carry spells ending on release, grounding or change, with a commitment if any Finish was chosen in that interval. Misses count committed spells without tackle credit. The D3 tackle row instead counts every recorded carry risk.

**Bodies.** A ball-facing palm places its centre half a hand ahead of the wrist. Test the trailing wrist against the available arm chain and intersect both wrist workspaces along the incoming path before asking for lateral correction. Retain hand speed, reflex, set, facing, capture, capacity and solid contacts. Use all 108 prior wrist-only forearm trials without reselecting any of them. Verify the release bank row for row against CX-6K. The CX-6L policy and the M policy can take different receiver paths on the same launches. Only the new 1,800-start median grid sets the body gate.

**Avoidance.** For every believed body within the speed horizon, project current relative velocity onto the nearest cutoff circle or tangent leg of the 0.3 s velocity obstacle. Use a one-step separation plane for overlap. Share the correction equally with an active teammate and take the entire correction for an opponent or a grounded obstacle. Include stationary constraints at both ends of a low body's forecast sweep. A deliberate contact with the intended upright target is exempt. Intersect all obstacle constraints with the speed disk and an inscribed 16-edge traction polygon. Project the requested velocity onto each violated line subject to preceding constraints. If infeasible, bisect the common obstacle deficit for 16 iterations, preserving motor limits. The nearest permitted velocity supplies a heading and drive request. The existing motor applies turn, braking, traction and hip/gaze limits. This linearisation does not guarantee clearance in a noisy or already overlapping crowd. Head detection and verdict thresholds did not change.

## Reproduction

Use the repository root and a Release build with BIN set to the path to cx_decide. Give ROOT enough scratch space. OUT is the evidence directory. The scripts do not modify the Python simulator.

```bash
t=engine/tests/decision
l=audit/native/cx/decisions/cx6l
export CX_GRID=audit/native/cx/decisions/cx6j/grid.csv
args=(engine/rules/section13.txt engine/rules/epv-v1.txt)
for rung in PL1 PL2 TL1 TL2; do
  bash "$t/validate_m.sh" "$BIN" "$ROOT" "$OUT" "$rung"
done
CX_FAST_ONLY=1 "$BIN" "${args[@]}" "$ROOT/grid" p1
python "$t/check_layers.py" "$ROOT/grid"
CX_FAST_ONLY=1 CX_QUOTES="$l/cx6k_commands.csv" CX_PAIR_COMMANDS="$l/forearm_pairs.csv" \
  "$BIN" "${args[@]}" "$ROOT/paired" p1
unset CX_GRID
bash "$t/validate_m.sh" "$BIN" "$ROOT" "$OUT"
"$BIN" "${args[@]}" "$ROOT/proof"
python "$t/prism0.py" "$ROOT/proof"
python "$t/report.py" "$ROOT/proof" --gate
```

To reproduce the L control, use the M observer with CX-6L production navigation and specialist sources, omitting loose-v1.txt from the EP directory. Leave the added laboratory exercise field at Open. Run plays with CX_FAST_ONLY=1 and CX_BATCH from 0 through 9 into numbered directories. Verify each plays.csv row against cx6l/plays.csv excluding the sample label. Run loose.py OUT BASE ROOT, where BASE contains those ten directories and ROOT contains r0 through r9. For the PL1 ablation run the current binary against a separate EP directory containing epv-v1, expectations-v1 and tackle-v1 only. The general check_m.py script checks the committed samples. CI replays one seed per rung on both platforms in addition to the existing whole decision signature and full paired body grid.
