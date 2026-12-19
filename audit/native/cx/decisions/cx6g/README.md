# OWNER BRIEFING

1. The four catch controls isolate where the palms land.
2. Every pass has a replay of the same approach, incoming flight and initial hand state under four combinations of information and technique.
3. The controls measure placement conditional on a meeting instruction. They cannot tell us whether the athlete would have chosen that meeting or secured the ball.
4. A pass with no usable frame has no measurable belief or placement error.
5. Read the controlled results alongside actual first touches and completions.

## Catch experiment

The observer in `engine/tests/decision/replay.hpp` stops at the first physical intervention or the end of the pass. It samples both shoulders every millisecond on the recorded route. For each palm let d be the vector from that shoulder to the ball, L the full arm length less half a hand, u the release-time palm offset and t the elapsed flight. A lower bound on the miss is max(0, |d| − L, |d − u| − 11t). Both palms must pass at the same instant. The test uses the instant of greatest joint slack, including the negative slack of unreachable passes. This is an optimistic oracle. Separate bounds can include an infeasible intersection. They never exclude a feasible two-hand reach on the sampled path. An athlete changing his run or choosing one hand would be a different experiment.

The fixture imposes the meeting time and corresponding shoulder frame in every arm. It runs the speed-limited production palm actuator in those coordinates. Constant-target intervals can be integrated in one straight segment. Arms a and b get perfect knowledge of the incoming trajectory from release. Arms c and d wait for an actual delivered observation of this flight and re-aim up to the Reflex deadline. Arms a and c use Catching 1.0, b and d use the actual rating. The same independent Gaussian components are rescaled per hand across controls. Even at rating 1 the residual palm standard deviation is 13.7 mm per axis.

`belief_m` measures the last usable estimate at the assigned meeting epoch against the actual ball there. `placement_m` measures maximum palm distance to the estimate, `slew_shortfall_m` measures remaining travel to the constrained noisy request and `gap_m` measures maximum palm distance to the ball. These are vector norms and do not add. Missing observations use −1 and are excluded only from observed medians. First segment reports the actual play independently of the imposed hand task. Numeric codes 0 through 9 are head, neck, upper torso, lower torso, hip, upper arm, forearm, thigh, shin and foot.

The path table groups delivered forecasts by milliseconds left until the same closest approach, in half-open 100 ms intervals. All usable and late deliveries up to that point count, one per sighting. K1 uses the Keeper as observer. Across builds paths can change after a different decision.

## Flight estimation

Each policy consumes every new delivered ball observation, even between decisions. The filter advances the mean by the gravity, drag and material table. It keeps one 2×2 position and velocity covariance per axis. The transition uses the local drag derivative along that axis. Kalman updates use both measured position and directly sensed velocity with their delivered variances. The approximation omits drag cross-axis covariances. The repeat guard uses capture time. A sighting gap cannot manufacture a velocity.

Visible releases, secures and drops invalidate the old arc. The predicted floor impulse, a near-floor vertical reversal or an incompatible six-component innovation restarts at the observation. The engineering threshold is the 0.999 quantile of chi-square with six degrees of freedom. It can miss a subtle deflection or restart on a noisy but valid frame. No official touch event reaches this filter.

## Athlete forecasts of a responding opponent

An intermediate D10 run of 37 shots predicted 62.32% goals and observed 40.54% (SE 7.75 percentage points). See [the diagnostic](pre_response.csv). The old conditional arrival model charged an opponent for free acceleration uncertainty throughout the very pursuit it also integrated. The hand model aimed at the original launch even when the flight allowed new sightings. These assumptions no longer describe the motor.

In the conditional pursuit branch, free intent drift runs until the opponent can react. Speed uncertainty still grows over the entire race. The passive body branch retains the full drift. In the hand branch, after reaction, combine the launch variance in each transverse direction with one late, usable central sighting. If launch variance is V and observation variance is R, use VR/(V+R), then add the estimated palm variance of the other athlete. R is time squared times the sum of squared relative speed times bearing variance and velocity variance. Observation age is delivery delay plus half a frame plus the latest correction lead. For unknown Clarity and Reflex use the standards centre. Infer Catching from believed v50. This is an analytical prior for another athlete, independent of his actual sights. It is deliberately distinct from fusing one's own evidence. The packed and scalar implementations use the same order. No outcome rate enters either calculation.

## Motor and continuation

Movement candidates to the same sampled point and epoch share one intent. Compare legal run, single support step, ascending jump or apex, and dive after path risk and recovery have both been charged. The chosen execution alone enters the judgement draw. The support step keeps its initial direction. Its extension follows 3t² − 2t³ on normalised step time with linear reduction of entry speed. The mean displacement at 2 m/s is 0.24 m of gait plus the reaching step. External velocity error is kept separate. Once launched, a jumper or diver can still re-aim his arms.

Catching scatter is drawn independently per palm in shoulder space. Strike scatter is shared by the two hands for the chosen contact point. Both use independent Cartesian components. M6 measures head or neck overlap of an aimed strike, without claiming every overlap is an officiated flagrant. The official contact history is still used in D10.

A catch plan may carry one forward stride or a central shot. A new decision can update it. Price the change from ordinary catch continuation by multiplying by the probability of securing. On success, check the current lane, remaining time, grip and the reach of the shot from the actual release arm. Start the load from first contact, or carry tucked. The continuation model is a local one-step comparison. The shot proxy estimates spread at the aperture and the carry considers one cadence. The full airborne menu does not recursively run another carrier search. A suspended route has one slot. It competes with the active alternative on recovery. A rejection is remembered and wakes the decision clock.

## Replay

For the baseline and filter controls use commits 4ce74a91 and a3c75f5b respectively. Configure CMake in Release mode in each checkout. Build cx_decide. From the checkout root run each of the following three modes into the same directory for that build.

```sh
for mode in p1 k1 plays
do
  CX_FAST_ONLY=1 build/cx_decide engine/rules/section13.txt engine/rules/epv-v1.txt results "$mode"
done
```

On the final checkout run the ordinary CI command sequence. After CTest and the decision report, reduce the three sets with the following commands. The per-pass arm files use the same row order as the P1 grid, four rows per trial.

```sh
python engine/tests/decision/prism0.py baseline/results filter/results build/decisions
python engine/tests/decision/summary_g.py baseline/results filter/results build/decisions output
```

### Response checks

On the first feedback build (a2994d57), the lane forecast still used the lowest upright hand height for an athlete with time to dive and applied unreduced launch uncertainty even to a moving torso explicitly pursuing a sighted shot. It predicted 26.90 goals on 39 launches, with 18 observed. Seed 7 also predicted a certain tackle on an uncredited grounding. The raw forecast rows are in [the intermediate ledger](before_low_reach.csv).

The dive branch now reaches down to the surface only after reaction plus the physical fall interval. The estimated COM uses the observer's own COM fraction and the other's perceived height. Active torso correction uses the same transverse posterior as a palm with reaction time in place of Reflex lead. It only corrects laterally. No body can correct the ball's height. A controlled descent still ends the carry. Tackle mass now depends on contact instead of automatically assigning credit for the descent. The other mass carries the value of uncredited grounding. These changes affect choices upstream. The intermediate populations cannot be pooled to score the final build.

### Data keys

D10 includes the aggregate and one row per seed. A carry is a priced carry spell in the predictions file. A save is Keeper contact with a non-goal outcome under the existing D10 definition. K1 reports touches separately from saves and omits rows with no tested flight from denominators. Longer drives prescribe contact on a ground carry, without pass or shot opportunities. D10 head rows are episodes, with the struck athlete's state at the first verdict. Filter is the isolated ballistic change. CX-6G includes all subsequent work.

### Sight versus inferred defence

With the late palm and torso responses in place, [the release ledger](before_prior.csv) still totals 26.13 predicted goals in 37 shots with 18 goals observed. On those seeds the [first shot selections](unseen_before.csv) each assigned zero probability to a save. A decision-time probe of the delivered tracks found zero opposing Keeper tracks in those choices. It logged the first shot choice in each affected play before motor acceptance, so its probabilities may differ from the launch ledger.

An unseen on-field Keeper now contributes a position prior in shot search. The anchor is the centre of the goal plane and the uncertainty is the standard deviation of uniform lateral coverage over the mouth, radius divided by √3. The existing isotropic lane model uses this scale. The prior uses public eligibility and the athlete's own uncertain ability estimates. It has no velocity observation. A delivered track takes precedence. The temporary projection never enters the track store, the pass search or the gaze menu. D2 checks the difference between an absent Keeper and an unobserved one. This is an engineering assumption for review. No fitted save rate enters it.

### Forecast and outcome horizons

[First-action forecasts](before_approach.csv) refer to one movement. D10 resolves the carry until release, turnover or grounding. In [seed 41](carry41.csv) the first forecast concerned a duel at time zero. After 13 intentions including an attempted pass the carrier fell at 2.113 s with tackle credit. The old forecast of a tackle was 0.00001193. A [separate path probe](path_probe.csv) priced the strongest visible approach at every sensing interval along the movement using arm reach plus torso radius. It still predicted 0.00001113 in this scene. This probe is excluded from the build.

The whole-spell forecast is frozen when the original action is chosen. First count the immediate tackle and strip mass. On a surviving continuation, estimate the probability of keeping through one more challenge by comparing the best ground and release values under independent fresh judgement errors with their owning widths. Use one if no release is available. Take the first active opponent able to reach the intended spot within the remaining clock. Multiply the response by his Pursue weight from the observer's five-way intent mixture. The [all-pursuit control](conditional_pursuit.csv) assigned certainty to that action and predicted 4.64 tackles in eight spells with one observed. Reachability is conditional on choosing to pursue, just as in defensive help valuation. Estimate his closing speed over his final sensing interval using the movement law. Condition the same contact response on his reaching that spot. Add these terminal risks weighted by the surviving and continuing mass. A grounding or held carrier has no such extra branch. The reported marginal uses the same spells, events and standard-error test. The action-only predictions remain available for comparison.

This is a one-challenge approximation. It assumes the current menu represents the next release opportunity, uses an independent draw instead of simulating future correlated errors, and freezes the destination. It does not use future actions or reactions, observed carry duration or realised truth. EP at the endpoint already includes continuation, so the estimate affects the terminal forecast only. It cannot change choices or score the continuation twice.

### Timing and verification

Run `CPU=2 engine/tests/decision/bench_prism0.sh build-pgo` from the repository root on Linux with a spare CPU listed by taskset. The script uses GCC profile-guided and link-time optimization. D10 scenarios 3 and 27 supply compiler counts. The timed pass uses all 42 plays. Both the play ledger and predictions must match Release byte for byte. The input distribution overlaps the benchmark by design. The profile is a compiler input only and is never shipped as an athlete parameter.

The [Release cost](cost_release.csv) was measured during paired testing. The [concurrent profile-guided run](cost_concurrent.csv) also overlapped another process. The [isolated profile-guided build without link-time optimization](cost_pgo.csv) recorded a near-attack median of 61.80 µs. The [full optimization run](../cost.csv) also enabled link-time optimization, direct external calls and a vector-width preference of 512 bits on the same machine. The cost gate uses this isolated full-set replay. The `target_us` column records the longer-term aims, which differ from the hard gates.
