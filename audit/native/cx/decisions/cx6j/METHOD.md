# CX-6J methods and reproduction

## Fitting

Training and validation have different seeds. Training uses cumulative batches of 42 D10 plays each, seeds 421–672. Validation uses seeds 1–420. The 42-play proof block is the first validation batch and runs the exact reference alongside the fast search. No match updates a league table.

Each g10–g15 directory contains a fit and the numbers supplied to the next generation. To check the fit from the compressed training observations, run from the repository root in Bash.

```bash
d=audit/native/cx/decisions/cx6j
previous=-
inputs=()
for i in {10..15}; do
  inputs+=("$d/training/r$i")
  python engine/tests/decision/expectations.py "build/g$i" "$previous" "${inputs[@]}"
  cmp "build/g$i/expectations-v1.txt" "$d/g$i/expectations-v1.txt"
  previous="build/g$i"
done
cmp engine/rules/expectations-v1.txt "$d/g15/expectations-v1.txt"
bash engine/tests/decision/repeat_league.sh build/cx_decide build/expanded
```

The seed EP table is unchanged. A sidecar stores two rows of action estimates followed by six x-bin offsets. For each probability use a Jeffreys posterior from successes and attempts. With no observations, pool across the split. Charge one posterior SD as the uncertainty of each mean. The response split uses a timed route versus none. Its observation is a Meet decision on the intended receiver's recorded flight. The other splits use the existing deep scoring band. Keeper training uses actual release distance as a proxy for the intended release. Commitment uses the drive starting line as a proxy for carry location and counts defensive decisions with a Finish option. Strip is conditional on choosing Finish. The carry spell rows use position at the beginning of the spell. These are coarse priors. They do not model within-play correlation. The effective sample for some outcomes is small.

Keeper save frequency and predicted physical interception share the remaining shot opportunity equally after field blocks. The response prior scales the receiving envelope. Commitment replaces certain acquisition, and strip replaces a uniform choice among four responses. The immediate contest still uses the CX-5 physics surrogate. Unengaged, uncontrolled whole-spell forecasts use the learned spell rates. This leaves less resolution for individual carry forecasts than for immediate contact prices.

EP fitting uses each starting line's residual against the seed net value. A goal pays its points minus opponent snap-40 gross value. A grounding continues at a scrimmage at the final spot, advancing the tackle count on a tackle. Other endings use negative opponent scrimmage gross value. These are continuation approximations for the minimal play judge. The estimator takes a single Bellman step using the previous offsets and the original scrimmage prior weight. It applies the same x correction across lateral, clock, tackle and phase cells, retaining the original interpolation. Unsupported bins retain the seed. EP uncertainty uses the sample standard error of the residuals including one zero anchor. The stopping test compares consecutive estimates with their current uncertainty. This is an empirical stopping check for the pooled sample, not a proof of population convergence. The bootstrap games ran during implementation. The first batch lacked the elbow bend, the next used an earlier palm initialization and avoidance revision. The saved sufficient observations support exact refits. Rerunning those two batches on the final motor need not give identical plays.

## Execution and observation

* The prior motor left the wrist on the shoulder-to-palm radius. The new motor places it downstream when reach permits. The contact rig folds the two links away from the incoming path. At full extension the radial wrist is compulsory. The initial facing comes from the option's believed arrival velocity, updated from sightings. A two-hand catch needs both sides inside the 60° half-angle. Back and edge approaches yield no capture or solid-hand exemption. The grid counts back or edge when a solid hand hits and either palm fails the direction check. Other solid-hand hits plus in-window touches are classified palm-side. Legacy fixtures that supply no palm normal retain their unconstrained orientation.
* The intermediate face and elbow rows are sequential development runs. The final row includes the fitted table, steering and skill choices. The actual trajectories and reach denominators can differ. No severity threshold is applied.
* Positioning previously received a full stop benefit even when contact was imminent. Its continuation now depends on the probability of remaining outside reach after the next cadence. The Takedown menu keeps its grip, contact and foul calculations. The decision log is separate from credited tackles.
* At a common goal and time, use the lowest recovery among reachable skills. Check again against the updated aim at launch. Dive options are attempts to launch, including cancelled attempts. Match to actual dives by seed, player and millisecond.
* Steering compares alternative braking and turning commands over the existing horizon with all delivered tracks. Low profiles cover the estimated body length and the moving and stationary endpoints of the path. Prioritise clearance of low bodies, then the worst penetration, then total squared penetration. This is a limited set of motions with an approximate one-step rollout. It cannot guarantee clearance. Physics and the head verdict are unchanged.
* After a pass warning the athlete turns toward the announced point through braking while waiting for sight. The observer copies the receiver at delivery, holds the previous instruction in one copy and steers the other toward the signalled point. Both use the same recorded throw. The copies do not receive subsequent contacts or perceptual updates. The three gaps are minimum ball-to-shoulder-centre distances. They are distinct from the reach oracle and actual palm gap.
* Training seed 468 uncovered a ground root on the rising branch. A launch can round to floor height while still rising. The lower bracket now advances while vertical velocity is positive. The original failing setup then completed at 10.932 s. No change to drag, gravity or bounce impulse.

## Viewer

The exporter follows audit/replay/export_replay.py on the lead branch. The trace uses 33 ms samples and a final sample, SI coordinates, torso facing in radians, pose strings and a separate carry pose. These are standalone fixture clips with synthetic teams, period and clocks. The fixture has no fatigue progression or arrow position stream. It reports zero fatigue and empty arrows. Events cover contact ledger entries, throws, control and the terminal result. To regenerate a clip, set CX_REPLAY to an existing directory, set CX_BATCH to the zero-based batch and run cx_decide with the plays selector and seed. The CSV observer does not feed the simulation.
