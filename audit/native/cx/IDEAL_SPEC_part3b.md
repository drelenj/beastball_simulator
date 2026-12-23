# Beastball ideal specification, part 3b: contact (CX-5)

Lead: Claude · 18 Dec 2026 · status: DESIGN COMPLETE (lead defaults where marked; v1.1 18 Dec: illegal head contact ruled, section 9; blocking forces made calibration knobs, section 5. v1.2 18 Dec after CX-5 review: capture point measured against the gait, section 3; hand-fight execution noise, section 5).
Builds on parts 1, 2 and 3a and `BEASTBALL_RULEBOOK.md` (sections 4.2, 6.2, 8). Registers addressed: CN-01..14, BM-02, BM-09, BM-10, BM-11, RT-03, FN-02.
Scale (canon 17 Dec): λL 1.370, λt 0.631, λa 3.438, gravity g′ = 33.72 m/s². Every force here is per kilogram of the athlete applying it, a human anchor × λa (the world's accelerations and gravity scale together, so forces per kilogram scale by λa), and lives in the physical-standards file. Decisions about contact (whom to hit, contain or drive, when to strip, which move) are part 3c; this part is what happens physically once a choice is made.

## 0. Canon this part rests on
- Contact follows rugby and gridiron; who goes down in a collision is left to the physics (mass, velocity, centre of gravity), no special rule (Oct 2026).
- Strength is force per kilogram of body mass (Oct 2026); ratings are absolute, size and mass act through physics.
- A defender may wrap and grip the ball carrier from the neck down and choose to hold him up or drive him down (Nov 1). A single defender must be able to tackle a carrier in open space: strip from behind, ankle wrap, drag from behind; the hit stick needs no grip, only knocking him off balance enough to ground him or dislodge the ball (Oct 28).
- A high wrap pins the arms: a carrier who had not started his throw usually cannot make it and goes down with the ball or coughs it up (Oct 2026). Holds act on the body's parts: an arm pin hurts throws, a leg pin hurts the stride (Oct 29).
- Breaking free is Strength, Balance and physics (16 Dec). A carrier with enough strength and balance can loosen a grip and escape if the wrap does not bring him down first (Oct 2026).
- Off-ball contact only between the neck and the hip, shoulders and arms included; pushing and stabbing with the hands legal, pulling and gripping not (Nov 1; rulebook 8.1). A non-carrier hold is a defence minor (Nov 16). Blocking may push and obstruct but not grab or restrain (Nov 20).
- From behind means directly behind only (Oct 2026). The ball is spotted where it was at first grounding, though the body may slide on (Oct 28). A tackle attempt is an engagement with the carrier with intent to take him down (Nov 25).
- Carry poses Exposed, Tucked, Braced, Loaded, Extended (Oct 29); a juke needs Extended or below from Loaded, a spin at least Exposed, and a stiff-arm cannot be made from Braced (Oct 31). Each evasion move has its own rating (Nov 23): Juke, Spin, Hurdle, Stiff Arm, Truck. Ball Handling covers any dislodging of the ball (Nov 23). Takedown is the decision rating once a takedown is committed; Tackling, Blocking and the move ratings are techniques.
- Fatigue degrades technique less than physical ability, scaled by the technique rating (Oct 28; fatigue is a later part).

## 1. Bodies in contact
- **Segments and contact points.** Contact is detected between the athletes' segment volumes (part 1, 3.1) and reported with the body parts touched: head, neck, upper torso, lower torso, hips, upper arm, forearm and hand, thigh, shin and foot. Legality, injury hooks and the effect on the body come from where contact lands, never from a declared surface (CN-01).
- **Segment masses** follow one set of human mass fractions scaled to each athlete's mass (lead default: head 8%, trunk 50%, each arm 5%, each leg 16%).
- **Traction.** One ground-force limit per athlete (part 1, 3.3, shared by starting, braking, turning and contact): μ × m × g′, with μ = 1.0 running and 1.3 when braced with both feet set (cleats dug in; human anchor; lead default). Because gravity carries λa, traction scales with the world automatically.

## 2. Collisions
- **Impulse:** when segments meet, an equal and opposite impulse along the contact normal, momentum conserved, restitution 0.2 (bodies are soft; lead default), using each athlete's effective mass at that contact point (the struck segment plus the share of the body behind it given his posture). A braced athlete adds ground reaction up to his traction limit during the impact.
- **Hit stick (CN-05):** not a separate formula. It is a chosen collision (line, speed and contact point, part 3c) resolved by this law; it knocks the carrier off balance (section 3) and can dislodge the ball (section 6). It acts only when bodies actually touch.
- **Contact while airborne** uses the same law, with no traction for the airborne athlete.

## 3. Balance and going down (replaces the load abstraction, CN-07)
- Each athlete is an inverted pendulum over his feet: centre of mass at about 0.55 of his height (from the segments), ω = √(g′ / h_com).
- **Capture point against the gait (v1.2, corrects v1.1).** v1.1 used the absolute velocity, which makes any sprinting athlete "fall" with no contact at all (CX-5 found it: a 22 m/s runner's capture point is about 4.5 m ahead, step reach about 1.2 m). Running is a controlled fall that the gait catches every stride, so the test applies to the **velocity error** e = v − v_ref, where v_ref is the motor layer's reference velocity (part 1, always within the acceleration, braking and lateral limits). Capture-point error = e / ω. Unperturbed motion at any speed, cuts and stops included, has e = 0 and never falls. Contact, holds, pushes and impulses create e; each tick the motor layer drives e back toward zero within part 1's limits (traction shared with any push he is making). v_ref is re-based to the athlete's actual velocity only when the decision layer re-plans (part 3c), never to hide a push.
- He stays up if he can get a foot to his capture-point error: reachable step distance = leg length × (0.6 + 0.4 × Balance), one step taking 0.16 s (0.25 s × λt), with traction bounding how hard he can push back toward his base. Applied holds and pushes move the centre of mass and the capture point through the physics.
- If the capture-point error leaves the reachable region, he falls. **Grounded** = any body part other than feet and hands touches the surface (rugby and gridiron); the ball's position at that instant is the spot (rulebook 6.2, canon Oct 28).
- **Controlled descent:** a held carrier may choose to go down (part 3c); a containing defender may support part of the carrier's weight to keep him up (contain), or drive him down (Nov 1).

## 4. Holds and grips
- **Who may grip whom:** a defender may grip the ball carrier from the neck down. Any other grip is illegal (a non-carrier hold is a minor; holding in a block is a minor; rulebook 8.2), and the engine reports it as a rule event.
- **Grip capacity** (force the holder's grip can sustain before it tears): 40 × Strength N/kg of the holder, × 0.5 for one hand, × hold quality by location (both arms wrapped round the torso 1.0, one arm round the torso 0.8, a leg wrap 0.8, an arm 0.6, a jersey or wrist grab 0.4). Human anchor about 12 N/kg for a strong wrap, × λa. Tackling (technique) adds efficiency: × (0.6 + 0.4 × Tackling).
- **Escape** (CN-03, RT-03): the carrier's drive, twist and leg drive load the grip through the physics; a grip tears when the force on it exceeds its capacity for 0.06 s (0.1 s × λt). The carrier's drive capacity is 50 × Strength N/kg, bounded by his traction and his balance (section 3). No flat resistance term (CN-03).
- **What a hold does to the body (BM-02, Oct 29):** a grip on the throwing arm, or a wrap round the upper torso pinning both arms, makes a throw impossible until it breaks (part 2 hook); a throw already in its release phase completes. A leg wrap limits the stride: top speed × 0.3 and no jump while it holds. Holds pull on the held segment's mass, moving the body through the physics.

### 4.1 Low tackles (v1.4, 21 Dec; gap found in CX-6N)
CX-6N's tackler reached for the hip, thigh and ankle from an upright shoulder and never got a thigh or an ankle. A tackler lowers himself: he bends at hips and knees so his shoulder drops to as little as 0.45 × his height within one step (0.16 s), at a top speed × 0.8 while low (lead defaults), which reaches the hip and thigh. The ankle needs that posture or a dive (part 2 §4.1; prone, 0.38 s to rise). The height of the wrap is a Takedown choice priced with those costs.

## 5. Pushing, blocking and hand fighting
- **Push capacity:** k_push × Strength N/kg, bounded by the pusher's traction and balance, applied with the hands on the opponent's legal band (neck to hip). **Owner ruling 18 Dec: the pushing and blocking forces are whatever gives useful engagement and disengagement rates** (the earlier 35 N/kg at 0.7 is no longer canon). k_push and the shed force k_shed are calibration knobs in the standards file, starting at 50 (k_shed = k_push); the structure (traction, balance, legal band, ratings) stays fixed. Note that braced traction is 1.3 g′ = 43.8 N/kg, so above Strength about 0.88 the starting push is already traction-limited; if calibration needs more, the lab says so rather than quietly raising traction.
- **Engagement targets** (behavioural, lead default, set in part 4 calibration): football's pass-block win rate counts a block as won when it holds 2.5 s, which is 1.58 s at Beastball tempo (× λt). Default: an even matchup (same Strength, Blocking and mass against the defender's shed) holds past 1.58 s about half the time; a 0.3 rating edge makes it about 80/20 either way. CX-5 lab C7 reports hold-time distributions and shed rates against rating gap and mass at the starting values; the knobs are then tuned to the targets, not the targets to the knobs.
- **Hand-fight execution noise (v1.2, lead default).** Each hand action (set, rip, swim, re-fit, stiff arm) is applied with force × (1 + N(0, σ)), σ = 0.05 + 0.20 × (1 − Blocking), and starts with a timing jitter N(0, (0.02 + 0.06 × (1 − Blocking)) s × λt), on a named contact-motor stream. Without it, equal forces from rest give exactly zero hand travel and every even block holds forever (CX-5 C7: 126/126), a knife edge rather than a contest. Which hand action to make and when is part 3c. Hold-time calibration happens after CX-6, when decisions make the hand fight.
- **Blocking:** sustained hand contact on the defender's chest or shoulders, pushing and steering; efficiency × (0.6 + 0.4 × Blocking). The defender sheds by moving the blocker's hands off his frame (rip or swim, a hand action resolved by the same push law) and stepping past; a block ends when there is no hand contact. Grabbing or restraining is holding (minor). No blocking a frozen player or one inside the thaw buffer (rulebook 8.1).
- **Hand fighting** off the ball (contests for position and for a ball in the air): pushes and stabs with the same law; whoever's pushes overcome the other's traction and balance moves him.
- Frozen players are obstacles (rulebook 8.1): contact with them uses the collision law with the frozen body unable to step (it can still topple).

## 6. Ball security and strips (replaces the random strip rate, CN-04)
- **Security capacity**, the force the carrier's hands and arm can hold against: 20 × Strength × (0.5 + 0.5 × Ball Handling) N/kg of the carrier (human anchor about 6 N/kg for a tucked ball, × λa), × pose factor: Braced 1.5, Tucked 1.0, Exposed 0.5, Loaded 0.4, Extended 0.25. Arm pins and hits to the carrying arm count through the physics.
- **Strips are chosen actions** (part 3c): a punch (an impulse from the hand: about 3 kg of hand at the hand's speed) or a rip (a grip on the ball pulling with the defender's grip capacity at hand share 0.15), with efficiency × (0.6 + 0.4 × Tackling). The ball comes loose when the force on it (impulse / 0.02 s for a punch) exceeds the security capacity.
- **Hits jar the ball (v1.4, 21 Dec; corrects a lead spec defect found in CX-6N).** Earlier text applied the whole collision's impulse to the ball, so any upper-arm contact between two bodies (76–138 kN against 2.7 kN of security) knocked the ball out every time. The hold sees only its own share:
  - Only a contact on the **carrying forearm, the carrying hand or the ball** can jar it. An upper-arm, shoulder or trunk contact does not.
  - The load is the force needed to change the velocity of the forearm, hand and ball together: (2.2% of the carrier's mass + 0.40 kg) × Δv_out / 0.02 s, with Δv_out from the segment-level collision between the striking part and that mass (restitution 0.2).
  - Δv_out is the component **away from the trunk**. A blow that presses the ball into the body does not loosen it.
  - The ball comes loose when that load exceeds the security capacity. It leaves with the hand's velocity at the contact, under the flight law (part 2).
  - Yardstick for part 4, not a rung N gate: NFL running backs fumble about once per 120 touches. The loose-ball rate per grounding is reported every block.

## 7. Evasion moves (each its own technique rating)
| Move | What it does physically | Rating effect | Pose rule (Oct 31) |
|---|---|---|---|
| Juke | a sharp sidestep: a lateral push at the traction limit for one step, with the upper body selling the other way | Juke sets the speed kept through the move (0.6 + 0.3 × Juke of entry speed) and how late the sell commits (forecast noise added for defenders, 3a) | needs Extended or Exposed (not Loaded) |
| Spin | a full turn of the torso while travel carries on | Spin sets the time (0.25 s × λt × (1.4 − 0.6 × Spin)) and speed kept (0.5 + 0.4 × Spin); a grip on the torso slips if its quality is 0.6 or less | at least Exposed |
| Hurdle | a running jump over a low defender | Hurdle sets the clearance timing; the height is the leap law (part 1, 3.6) | any |
| Stiff arm | the free arm pushes the defender's upper body | push law with efficiency × (0.6 + 0.4 × Stiff Arm); legal on the neck-to-hip band | not from Braced (the off arm is busy) |
| Truck | lowering the shoulder into the defender | brace μ 1.3 and posture raise his effective mass at the contact by (1 + 0.3 × Truck); the collision law decides | any |
Evasion (the carrier's decision rating) chooses among them in part 3c.

**Repairs after CX-6R (v1.5, 21 Dec; lead defaults).** Four of the five moves did not improve with their rating, because the table gave the rating too little to do:
- **Juke:** the rating also sets how much of the traction limit he can use sideways, 0.6 + 0.4 × Juke (it was always the full limit, so a better juker only ran into the tackler faster). The sell works on the tackler's read: it adds 0.126 s × Juke to his reaction to the change of direction.
- **Hurdle:** the rating also sets how far he tucks his legs, lifting knees and feet by (0.1 + 0.3 × Hurdle) × leg length at the top of the jump.
- **Stiff arm:** while the hand is planted on the tackler's upper body, the push keeps the two trunks apart. Success is no torso or leg wrap for 0.32 s; a grip on the stiff arm itself is allowed and is the usual price.
- **Truck:** he leans into the hit, which raises the velocity error he can absorb in that collision by × (1 + 0.6 × Truck). A tackler knocked past his own balance limit by the same collision cannot close a grip from it.

## 8. Tackles and the record
- **Tackle attempt:** an engagement with the carrier with intent to take him down (canon Nov 25): the defender's committed takedown choice plus contact (part 3c supplies the intent).
- **Tackle:** the carrier grounded (section 3) while one or more defenders are in contact through a hold, a drive or a collision within the last 0.32 s (0.5 s × λt); credited to the defenders in contact. The ball is spotted where it was when he grounded (canon Oct 28); the tackle count follows rulebook 6.2.
- Witnesses: every grounding, tackle, illegal grip, block hold, contact on a frozen or thawing player, and head or neck contact emits a rule event with the body parts and forces involved; head or neck contact is then judged as section 9.

## 9. Illegal head contact (owner ruling 18 Dec)
**Rule.** No player may initiate contact with an opponent's head or neck (teammates: no foul; owner 18 Dec. No one leaves for evaluation until injuries are modelled). Judged on what happened, never on intent: a strike aimed at the torso that lands high is a foul; a head that moves into a hand or body already on a legal path is no call and play continues. Any force counts (force is still recorded). Penalty (owner, 18 Dec): a flagrant foul, rulebook 8.3a: 3-point award plus the ball to the fouled team, offender excluded 120 s; his second is also a DQ. Enforcement belongs to the rules engine; part 3b supplies the verdict.

**How the engine judges "who initiated"** (lead default, ENGINEERING): when any segment of player A touches player B's head or neck at time t_c, rewind B alone. Take B's head position and velocity at t_c − τ, τ = 0.126 s (0.2 s × λt, about the referee's sense of an established course), and carry it forward at constant velocity to t_c, while A keeps his actual motion. If A's actual striking segment would still have met that counterfactual head (within the contact radius at any instant in [t_c − τ, t_c]), A initiated: foul on A. If not, B's head moved into the contact: no call. Both directions are tested, so in a head-to-head clash each player whose own motion brought the contact is flagged (lead default: both flagged when both did).

**Cost.** Each athlete keeps a ring buffer of head position and velocity over the last 0.126 s (sampled every 2 ms: 64 entries × 28 athletes, written each tick for a few nanoseconds); the test itself is a swept-sphere check run only when head or neck contact actually happens, a handful of times a match. It is negligible against the engine budget, and C10 reports it separately.

### 9.1 Targets and the force question (owner, 19 Dec)
- **Owner-confirmed targets:** opponent flagrant incidents ≤ 0.01 per play (football-like: 1–3 per match); teammate head incidents ≤ 0.02 per play; reached by avoidance, technique and servoing.
- **Severity tracking (v1.3, 19 Dec, corrected after CX-6H):** every head or neck contact records (a) the impulse delivered through the head or neck contact point itself, not the whole collision's impulse shared among all contact points, and (b) the struck head segment's own velocity change over the contact episode, measured from its kinematics (as an instrumented mouthguard would), not impulse ÷ head mass. CX-6H's first version attributed whole-body collision impulses (up to about 1,100 N·s) to the head and divided by 8% of body mass, giving impossible head velocity changes up to 71 m/s, three times top speed. Each block reports the flagrant rate per play as a function of a minimum-severity threshold and the threshold at which the target is met. Any force still counts until the owner rules on a threshold from that evidence.

## 10. Labs (CX-5) and their acceptance
| Lab | Content | Pass |
|---|---|---|
| C1 collisions | Head-on, glancing and from-behind collisions across masses, speeds, braced or not | momentum conserved to 1e-9; energy never increases; restitution 0.2; the heavier or faster athlete moves the other as the law says |
| C2 balance | Pushes and impulses of growing size on standing and running athletes (0 to rated top speed), Balance sweep; unopposed sprints, cuts and stops at every speed | no unopposed fall at any speed; falls begin exactly where the capture-point error leaves the reachable step; the fall threshold in velocity error is the same at every running speed; monotone in Balance and mass |
| C3 holds | One-hand and two-hand grips at each location, Strength and Tackling sweeps; carrier driving to escape, Strength and Balance sweeps | grip capacities as section 4; escapes happen when force exceeds capacity for 0.06 s; monotone in each rating, each moving only its own direction |
| C4 arm and leg pins | Wraps on a carrier before and during a throw; leg wraps on a runner | no throw starts under a pin; a throw in release completes; leg wrap caps speed at 0.3 and blocks jumps |
| C5 tackling | One defender against one carrier in the open: ankle wrap, drag from behind, hit stick, high wrap, contain then drive; masses and ratings swept | each canon open-field tackle can ground a carrier; grounding spot = ball position at grounding; tackle credited to defenders in contact |
| C6 strips | Punches and rips on each carry pose, Ball Handling and Strength sweeps; hits to the carrying arm | ball comes loose exactly when force exceeds security (section 6); pose order Braced > Tucked > Exposed > Loaded > Extended |
| C7 blocking | Blocker against defender, masses and ratings swept; rip and swim sheds | push law and traction bounds respected; sheds happen when the hands come off the frame |
| C8 evasion moves | Each move against a reaching defender, rating sweeps; pose rules | move effects as section 7; illegal pose transitions refused |
| C9 legality | Contacts on every body part, carrier and off-ball, frozen and thawing players | correct rule event and legality for every case (rulebook 8) |
| C11 head contact | A strike aimed at the torso that lands high on a still, steady or moving player; a player ducking or lunging into a hand or shoulder on a legal path; head-to-head clashes; glancing contacts at the edge of the 0.126 s window | aimed-high strikes are fouls on the striker; duck-ins are no call; clashes flag each player whose own motion brought the contact; the verdict is the same at any tick phase |
| C10 cost | 28 athletes in a crowded scrimmage for 30 s | report µs per tick by stage; propose a budget within the engine plan |
Python's results are logged as comparison where an equivalent exists.

## v1.6 (21 Dec 2026, after CX-H3): the open-field tackle
Replaces interception at full speed for Chase, Contain, Commit and Finish against a ball carrier.
- **Phase 1, match.** Wanted velocity = believed carrier velocity + gap x rate. The rate comes from the defender's own limits: the largest one for which he can still match the carrier's velocity, including reversing his own, before the gap reaches one arm. The carrier's velocity is believed, never true.
- **Phase 2, close.** Inside one arm plus one step: trunk turns to the man, closing speed 2 to 3 m/s relative to him, both arms go to him.
- **Reach timer.** A finish on the same target keeps its first release time. Re-deciding never postpones it.
- **Two arms.** The arms aim at opposite sides of the trunk. When the second arm arrives, the hold becomes two-handed and its limit rises.
- **Open goal.** A carrier's breakaway chance counts only paths he can turn onto from his present velocity, and equal chances are separated by time to score.

## v1.7 (22 Dec 2026, after CX-H4): square up, then hit through
Replaces phases 1 and 2 of v1.6. Matching the carrier's velocity is withdrawn: head-on it asks a man to run backwards at sprint speed. The reach timer, two arms and open goal rules stay.
- **Close.** Run at the interception line until the time to contact reaches the square-up time.
- **Square up.** Two separate goals. Sideways, measured across the line to the carrier: match his believed sideways velocity and remove the predicted miss. Along the line: slow to the approach speed. The approach speed is the highest from which the defender, after his own sensing and reaction delay, can still answer a full cut and arrive with the trunks overlapping. Derive it from his motor. Reference: 2 m/s from 1.0 s out was best in the engine; professionals measure 2.8 m/s.
- **Hit through.** Trunk to trunk. Both arms go round as the bodies meet. Closing speed is not limited: the body contact absorbs it. The arms keep him.
- **Beaten.** Once the carrier is nearer the goal than the defender, turn and chase his future position.
- **Tackling rating** sets how accurately the chest, not only the hand, arrives. It must change the result.

## v1.8 (22 Dec 2026, built as CX-H5): refinements to v1.7
- **Read the cut.** Project his turn 0.2 s ahead from successive sightings; otherwise the tackler mirrors him one reaction late.
- **Step across.** When the bodies would pass each other, one hard step aimed at the predicted miss, not at where he is now. Allowed in every pursuit mode, not only a chosen finish.
- **Finish prices.** A hit needs trunk reach. A wrap includes the same body contact. Use the approach speed, never a sprint.
- **Held runner.** His leg drive falls linearly to zero at his own top speed.
- **Tackling rating** sets how truly the chest arrives. The measured effect is still small.

## Receivers (CX-H5)
- An airborne ball is catchable until it comes down; the look-ahead never cuts it off.
- An uncalled pass belongs to the team-mate it flies closest to.
- A two-handed attempt that will miss one palm falls back to the body trap.

## Passing principle (owner, 22 Dec 2026)
A passer throws to a place, with an arc and a speed. The receiver is meant to meet the ball somewhere along its path. The unit of choice is the throw; the man is who is expected to meet it.
