# Beastball ideal specification, part 3a: perception, memory, beliefs and the play layer of MESH (CX-4)

Lead: Claude · 17 Dec 2026 · status: DESIGN COMPLETE (lead defaults where marked; canon cited).
Builds on parts 1 and 2 and `BEASTBALL_RULEBOOK.md` v1.1 (amended 17 Dec, sections 6.6 and 10.1). Registers addressed: PM-01..10, BM-01, BM-13, KA-01, KA-03, KA-14, RT-05, RT-06, the autonomy audit's information items (e.g. #43).
Scale (canon 17 Dec): λv 2.170, λL 1.370, λt 0.631. Every number is canon, a human anchor scaled by these factors, or a lead default (marked), and lives in the physical-standards file.

This part is PRISM I (CORE) up to the moment of decision, plus the first working layer of PRISM II (MESH). Contact is part 3b; decisions are part 3c.

## 0. Canon this part rests on
- **Individual, imperfect knowledge (IA-001, Nov 6–7):** the engine keeps the true state for physics; an athlete knows only what he observed and inferred. No athlete, decision or motor command reads hidden attributes. Body dimensions are observable with error; capabilities are inferred (Nov 7).
- **Order (Nov 7):** observe → update beliefs → decide, with sensing delay. A typed per-athlete view (AthleteView) is the only input to his decisions.
- **Ratings (Oct 31, Nov 23, 16 Dec):** Vision sets the cone, Awareness sets the radar, and the other ratings shape how well each works. Clarity, Reaction, Anticipation, Instinct and Focus are the perception and processing ratings. Focus = how much and how long perceived information is kept and how close it stays to what was seen. Instinct = inference. Reflex = late motor response (part 1). Reaction = timing (part 1).
- **Knowledge of others (16 Dec):** athletes never know ratings. Each holds a belief, estimate plus uncertainty, of every other athlete's abilities in physical terms. Teammates start with a confident read from practice, opponents from league sense and visible build, and every observed event refines it, at a rate Instinct governs. Athletes know their own abilities exactly (SELF-1, Nov 12).
- **Ratings measure quality, not bias:** a weaker rating means noisier perception and inference, never a systematic lean (lead default, KA-03).
- **MESH (Nov 13, 17 Dec):** full team communication waits until play emerges, but the play layer is built now: the coach's radio, audibles and on-field signals (owner, 17 Dec), with the rulebook's Snap Clock, radio cutoff and hurry-up (section 6.6).

## 1. Seeing
### 1.1 Where an athlete looks
Gaze is the athlete's own heading (part 1, 3.4), separate from travel and torso and rate-limited. Where to look is a decision (part 3c); in this part labs set gaze directly.

### 1.2 The cone (Vision) and the radar (Awareness)
- **Cone:** half-angle 50° + 40° × Vision about the gaze heading (66° at 0.4, 78° at 0.7, 90° at 1.0; human useful field of view about 75–90°; lead default). Inside the cone the athlete sees detail: positions, motion, the ball, body build, wind-ups and signals.
- **Edge softness:** precision falls off toward the cone's edge: the sensing noise in 1.3 is multiplied by 1 + 2 (θ / half-angle)², θ the angle off gaze (lead default).
- **Radar:** radius λL × (3 + 6 × Awareness) m (7.4 m at 0.4, 9.9 m at 0.7, 12.3 m at 1.0; lead default), all round. Inside the radar but outside the cone the athlete senses bodies (presence, position and motion with three times the cone noise), not detail: no identity beyond team colour, no build, no wind-ups or hand signals; the ball is sensed only within 1/3 of the radius.
- **Body sight lines (PM-02, PM-03):** the eye is at the anatomical eye height (part 1, 3.1) for field players, Keepers and Archers, the Archer's from the platform (5 m) plus his eye height. A body is sighted if any of its head, upper torso or lower torso points is visible; occluders are the other athletes' segment volumes. A partial sighting reports only the visible parts (build is measured only from what is seen). The ball is a sphere, sighted if its centre is visible.
- **Archers (PM-08, KA-14)** use exactly this law from the platform, including their own gaze heading: no all-seeing view, no fixed 70 m limit.

### 1.3 Sensing noise (Clarity)
- **Sampling:** each athlete captures a frame every 63 ms (λt × 100 ms), with his own phase offset (drawn once per match from a named stream) so that athletes do not all sense at the same instants (PM-07). Each frame reaches his beliefs after his perceptual delay (63 ms, part 1).
- **Position:** bearing error σ = 0.5° + 2.0° × (1 − Clarity); range error σ = range × (0.02 + 0.08 × (1 − Clarity)); both × the edge factor (human anchors: good bearing acuity, range judged within a few per cent at best; lead defaults).
- **Motion is seen, not averaged (PM-01):** velocity is perceived directly from the frame with error σ = λv × (0.3 + 1.0 × (1 − Clarity)) m/s + 5% of speed, × the edge factor. No velocity is ever formed from two sightings separated by a gap.
- **Body build:** height, reach and mass are perceived per sighting with σ = 3% / 3% / 8% × (1 + (1 − Clarity)) (lead default), averaged over sightings into the belief.
- **The ball in flight** is recognised as a ballistic object: every athlete knows how a ball flies in his world (gravity, drag, bounce; league knowledge, not a rating), so his belief of its path is the world's flight law applied to his noisy estimate of its state.
- **Fusing a flight (v1.1, 18 Dec, after CX-6F):** that estimate is the fusion of all his sightings of the current flight, not the latest snapshot: a ballistic filter with the flight law as its motion model and the sensing noise of 1.3 as its measurement noise (an optimal estimator; for a linearised flight a Kalman filter), restarted at any touch, bounce or deflection he perceives. His path uncertainty therefore shrinks with every sighting and with closeness, as a fielder's does. Every athlete, Keepers included, uses the same filter; Clarity (noise) and the sightings his gaze gives him are what make one better than another.
- **Fixation (v1.2, 18 Dec, after CX-6G):** an object within 5° of the gaze axis (the fovea and its immediate surround) is sensed with the 1.3 noise × k_fix. The human anchor: a skilled catcher's hand-point error at the catch is about 5 cm (× λL ≈ 7 cm). k_fix is solved in the lab so that a Clarity 0.7 receiver fixating a 15 m pass at 30 m/s has a fused estimate of the ball's position at the catch with σ ≈ 7 cm, then held fixed and reported (lead default form; Clarity still scales it). CX-6G measured 0.24 m median in the final 100 ms with the unscaled law, about three times the anchor and wider than the 0.20 m capture window.

## 2. Memory (Focus)
- **Tracks:** a belief per entity: estimated position and velocity with an uncertainty (a covariance), held between sightings.
- **Capacity:** at most 20 + 8 × (Focus − 0.7) tracks besides the ball (the present law, kept); beyond capacity the least recently seen is dropped.
- **Retention:** a track not refreshed for more than λt × (2 + 2 × Focus) s is dropped (1.77 s at 0.4, 2.15 s at 0.7, 2.52 s at 1.0).
- **Drift (PM-04):** a remembered track's uncertainty grows with age beyond its motion prediction, by a random walk of (0.3 + 1.2 × (1 − Focus)) × λL m per square-root second, and its estimate wanders by a draw of that size (the memory "stays close to what was seen" at high Focus). The ball's own track is always kept while it is live.
- **Prediction between sightings:** players by constant velocity with an acceleration noise (section 3); the ball by the flight law.

## 3. Prediction (Anticipation)
- An athlete forecasts where others will be. Forecast uncertainty about a player τ seconds ahead grows as (0.25 + 0.75 × (1 − Anticipation)) × 44.3 m/s² × τ² / 2 on top of the track's present uncertainty (lead default; 44.3 m/s² is the rating-1.0 starting acceleration). The forecast's mean is unbiased: Anticipation sets precision only (KA-03, PM-05).
- Forecasts use the athlete's ability beliefs (section 4): a player believed fast is forecast to cover more ground.
- The plan (section 5) enters as a prior: a teammate believed to be running a route is forecast along it until sightings say otherwise.

## 4. Beliefs about other athletes' abilities (owner ruling 16 Dec)
- **What is believed**, for every other athlete, in physical units, each as a mean and a standard deviation: top speed, starting acceleration, braking, lateral capacity, standing leap, catch capacity (v50), throwing arm (maximum release), strength in contact.
- **Teammates:** mean = the true value plus a fixed practice error drawn once per pair at the match start, σ = 0.25 × the league spread; belief σ = 0.25 × the league spread (a confident read, not exact; lead default).
- **Opponents:** mean = league-typical value adjusted by the athlete's believed build (height, reach, mass) through the league's build relations; belief σ = the league spread (season scouting deferred, Dec 13).
- **Learning from events:** observed sprints bound speed from below; observed catches and drops at a perceived ball speed update catch capacity through the catch law (part 2); observed throws bound the arm; contact outcomes update strength (part 3b). Updates are Bayesian under the athlete's own perception noise, with the evidence weight scaled by 0.5 + 0.5 × Instinct (lower Instinct learns more slowly and less surely; lead default).
- **Self:** exact (SELF-1).
- **Nothing else reaches beliefs:** no rating, no exact body value, no hidden intent (replaces PM-06's exact teammate Catching and spans).

## 5. The play layer of MESH (rulebook 6.6, owner rulings 17 Dec)
### 5.1 The radio window
- **Who hears:** every player of a team, the Keeper and the Archer included, at once, intact.
- **What the coach sends:** the play (formation and each player's assignment: path or route with timing, blocking or coverage responsibility, the snap receiver, the Archer's plan), tactical adjustments, and up to four preloaded alternative plays.
- **Time cost (lead defaults, later scaled by a coach rating):** a play call takes 3.0 s to get across, each adjustment 1.5 s, each preloaded play 2.0 s. A message counts only if it finishes before the radio closes (the cutoff at 10 s left on the Snap Clock, a hurry-up declaration, or the snap). In this part the coach is a fixture that supplies its messages; ATLAS decides them later.
- **Hurry-up:** declared by the offence's snap receiver as an on-field signal the referee and both teams perceive; the radio closes for both teams at that instant.

### 5.2 The plan as belief
Each player holds his team's plan: his own assignment and his teammates'. It enters his beliefs as a prior on where teammates will go (section 3), and as the menu of preloaded plays an audible can switch to. Opponents never receive it. Following, adjusting or abandoning the plan is a decision (part 3c).

### 5.3 On-field signals
- **Kinds:** audible calls (one word or a short phrase) and hand signals. Senders: the snap receiver (audibles: switch to a preloaded play, change one player's assignment), the defence's signal caller (coverage changes), any player (call for the ball, the pass signal, the handoff signal, switch, "I've got him", help).
- **Delivery:** a call takes 0.19 s to say (0.3 s × λt) and is heard within λL × 18 m (24.7 m), with the chance of catching it falling linearly from 1.0 at half that distance to 0.5 at its edge (crowd noise; lead default). A hand signal is received only if the sender is sighted inside the receiver's cone. A missed signal is simply not received.
- **Opponents perceive the same signals** (they hear the call or see the sign) but do not know their meaning. Each opponent holds a belief over what a signal means and learns it from what follows it, at a rate set by Instinct; meanings are each team's own.
- **Defaults (owner, 17 Dec):** the snap receiver is the coach's choice, by default the available field player with the highest Playmaking (on the field, not frozen or excluded, not the snapper, able to reach the receiver spot in time); the defensive signal caller is by default the highest Defending.

## 6. The view and the boundary
Each decision tick, an athlete's view contains only: his own body and abilities; his tracks and their uncertainties; his ability beliefs; his team's plan and the signals he received (with their believed meanings); public officiating (phase, clocks, score, tackle count, possession status, freeze and immunity indicators, Keeper Zone clocks, restart spot, the Snap Clock and whether the radio is open); and observable cues inside his cone (wind-ups, an Archer at full draw). A test in every lab: changing any hidden truth the athlete has not observed leaves his view and his decision unchanged.

## 7. Labs (CX-4) and their acceptance
Decisions are not built in this part; where a lab needs one, a simple stub decision reads the view only (for example, "pass to the teammate with the highest believed catch chance").
| Lab | Content | Pass |
|---|---|---|
| P1 sight | Constructed scenes: a tall player behind a shorter one (head and shoulders clear), cone edges by Vision, radar by Awareness, an Archer on the platform, partial sightings | the tall player is sighted with only his visible parts; cone and radar match 1.2 to the degree and centimetre; the Archer's sight follows the same law |
| P2 sensing | Seeded sightings at 5–80 m, Clarity 0.4–1.0, on and off the gaze axis | position and velocity errors match 1.3 (±5% in σ), mean error zero within sampling error; **no velocity bias after gaps** (PM-01 case: a falling ball after a 0.5 s gap) |
| P3 ball read | Thrown balls (part 2 techniques) watched from receivers and defenders at several distances | predicted landing point error matches the flight law applied to the sensing error (±5%); unbiased |
| P4 memory | Tracks out of sight for 0–3 s, Focus sweep; capacity overflow | capacity, retention and drift as in section 2 |
| P5 forecast | Players running and cutting; forecasts 0.1–1.0 s ahead, Anticipation sweep | forecast error growth as section 3 (±10%); unbiased |
| P6 ability beliefs | Teammates and opponents of known ratings; scripted events (sprints, catches, drops, throws); Instinct sweep | starting beliefs as section 4; posterior means converge toward truth as events accrue, faster with Instinct; no rating or exact body value reachable from any view (scan) |
| P7 radio | Snap Clock windows with calls, adjustments and preloads of different total length; cutoff; hurry-up; both teams | messages arrive exactly when their time cost is spent; anything unfinished at the radio's close is lost; the plan reaches every teammate and no opponent |
| P8 signals | Audibles and calls at 5–40 m, in and out of the cone, both teams | delivery chances and delays as 5.3; opponents' meaning beliefs learn over repeated exposures, faster with Instinct |
| P9 boundary | Every lab's view under a changed hidden truth (another rating, an opponent's real route) | view and stub decision unchanged |
| P10 cost | All 28 athletes sensing and updating over a 30 s possession | report time per tick and per possession on one core; propose a budget |
Python's results are logged as comparison where it has an equivalent (it does not for most of this part).

## 8. Not in this part
Where to look, what to do with a belief, whether to follow the play (part 3c). Contact and what it teaches about strength (part 3b). Coaching decisions (ATLAS). Free-form sharing of observations and learned team coordination (later MESH).
