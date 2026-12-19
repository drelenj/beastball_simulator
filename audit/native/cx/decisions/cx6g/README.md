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
