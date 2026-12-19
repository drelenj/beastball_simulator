# Beastball ideal specification, part 2: throwing, the ball, catching and the one airborne contest (CX-3)

Lead: Claude · 17 Dec 2026, version 2.6 (18 Dec, after CX-6E: catch commitment is scheduled and hands are placed, section 3; v2.5, 18 Dec: the ball collides with bodies, section 4.2, a lead spec gap found in the CX-6B review; accuracy measured by effort in the situation, owner ruling 17 Dec 2026; throwing on the move, section 2.3, with the planted throw corrected twice; T2, T5 and T9 protocols amended after the CX-3 and CX-3B reviews; handball-style spin, section 1.1, owner ruling 17 Dec 2026) · status: DESIGN COMPLETE (lead defaults; no owner questions open).
Builds on `IDEAL_SPEC_v1.md` v1.1 (scale standard, contracts, body, movement, timing, leap) and `BEASTBALL_RULEBOOK.md` v1.1. Registers addressed: BT-01..11, BM-02..04, BM-07, BM-08, BM-09, BM-15, FN-03, FN-04, KA-02, KA-04, KA-05, PM-06 (as an input), RT-09.
Scale (canon 17 Dec): λv 2.170, λL 1.370, λt 0.631, λa 3.438, gravity 33.72 m/s². Every number below is either canon or a human anchor scaled by these factors (marked "anchor × scale"), and lives in the physical-standards file.

Canon this part rests on: throws come from a whole-body chain; Throw Power sets release speed and reach, Throw Accuracy sets accuracy, Touch picks the right speed, and throw speed trades against precision (Oct 29, Nov 3); hardest throw 3 × top speed = 67.06 m/s at Throw Power 1.0 (Nov 4, 17 Dec); carry poses Exposed, Tucked, Braced, Loaded, Extended, with the Extended touch pass costing mostly power, and carrying-to-throwing a real cost (Oct 29, Oct 31); one catch model for everyone, Keepers included, with the Catching rating (Nov 4, 16 Dec); one airborne-contest system for catches, swats, jump balls and shot blocks (Oct 29); catching scales human physics to Beastball (16 Dec); ball shape affects handling, not flight (Oct 29); the ball material is fictional and the present default stands until this lab reports (21 Nov, 16 Dec); no dribble (16 Dec); tip-ins valued from the last offensive touch (16 Dec); handball-style spin: spin changes bounces, curve in the air kept slight (17 Dec; section 1.1).

---

## 1. The ball
| Property | Value | Source |
|---|---|---|
| Diameter, mass | 0.215 m, 0.40 kg | rulebook 3.3 (present default) |
| Air drag | a = −k·|v|·v, k = 0.0003 /m | lead default: a thrown football's drag (about 0.0004 /m) ÷ λL; the present 0.0005 /m is within the lab's sensitivity range and is reported beside it |
| Bounce | horizontal speed kept 0.44, vertical restitution 0.6 | present default |
| Rolling | deceleration 3 m/s² | present default (the throw lab reports whether it should follow λa) |
| Flight | full 3D from the release state; one trajectory family (no "loft" offset, no fixed bounce point) | BT-01, BT-09 |
### 1.1 Spin (owner ruling 17 Dec 2026: handball style)
- The ball carries a spin vector from release. Spin acts at ground contact: the bounce is an impulse with Coulomb friction on a thin-shell ball (moment of inertia 2/3 m r²), so sidespin kicks a bounce sideways, backspin makes it check and topspin makes it skid on (the handball spin shot). Friction and tangential restitution are chosen so that a spinless bounce reproduces the present default (0.44 of the horizontal speed kept) at a 30° incidence; the variation with angle is reported. Contact changes the spin by the same impulse; rolling ends with spin matched to the roll.
- Curve in the air: a Magnus lift coefficient in the standards file, **set to 0** until the owner sees the lab's "slight curve" option (the value giving at most 0.3 m sideways at 25 m for maximum spin at full power); spin does not decay in flight while the coefficient is 0.
- Spin at release is the thrower's choice: axis free, rate up to 190 rad/s (a handball spin shot, about 20 rev/s, × 1/λt); heavy spin costs release speed, share × (1 − 0.15 × spin rate / 190). Execution error from Touch (owner confirmed 17 Dec 2026: Touch is the fine control of the release, its speed and its spin; choosing them is Passing or Finishing): rate σ = (0.05 + 0.25 (1 − Touch)) × chosen rate, axis σ = 5° + 25° (1 − Touch).
- In-universe the ball's engineered attached-flow skin keeps its drag low (section 1); it also grips the floor strongly, which is what makes the spin shot bite.

Range check at Throw Power 1.0 from 3 m release height: 10° 58 m, 30° 118 m, 45° 132 m (no drag 136 m). A full-power deep ball covers the field, as a strong quarterback's covers two-thirds of a football field.

## 2. Throwing

### 2.1 Release state
- **Release speed** (the ball's speed relative to the hand): chosen by the thrower up to the technique's maximum, max = 67.06 × Throw Power × technique share.
- **Ball velocity = thrower's body velocity + release velocity** (BT-03): throwing on the run adds the run.
- **Release point** from the anatomy (spec part 1, 3.1), by technique, never a fixed height (BM-15, FN-09):

| Technique | Release point | Power share | Release time from Loaded | Accuracy multiplier |
|---|---|---|---|---|
| Overhand | hand above and ahead of the throwing shoulder at full arm | 1.00 | 0.22 s (0.35 s human × λt) | 1.0 |
| Sidearm | shoulder height, arm out | 0.85 | 0.16 s (0.25 s × λt) | 1.15 |
| Extended touch pass | from the Extended pose, chest height | 0.60 | 0.08 s (0.12 s × λt) | 1 + 0.3 (1 − Throw Accuracy) (negligible for accurate throwers, canon) |
| Underhand pitch | hip height | 0.40 | 0.09 s (0.15 s × λt) | 1.0 |

- **Pose transitions into Loaded** (the carrying-to-throwing cost, canon): Exposed 0.06 s, Tucked 0.16 s, Braced 0.22 s (human 0.10 / 0.25 / 0.35 s × λt), each × (1 + 0.4 (0.7 − Ball Handling)). Extended releases a touch pass directly. Throwing is the arm segment acting (BM-02): the throw is impossible while the throwing arm is pinned (part 3 contact supplies the pin).
- **Direction and elevation are free choices**: any elevation from −10° to 75°, from a humming line drive to a lob (BT-01). There is no pass-speed cap and no shot cap (BT-02, BT-03): how hard to throw is the thrower's decision (Passing, Finishing and Touch, part 3), made from his beliefs about the receiver's hands (PM-06), never from the receiver's true rating.

### 2.3 Throwing on the move (CX-3B; owner direction 17 Dec 2026)
Throwing power comes from the legs and hips through the trunk to the arm, and the front-foot plant is what converts the body's momentum into rotation. So a moving thrower has two different throws:
- **Planted throw** (the crow hop, the javelin plant): one plant step of 0.063 s (0.1 s × λt); the front leg blocks and the run-up's momentum toward the target goes into the arm. A plant can only block an approach toward the target up to 13.41 m/s (0.6 of top speed at Speed 1.0; javelin throwers approach well below their sprint speed): an athlete coming in faster first brakes to 13.41 m/s at his Deceleration capacity (extra time) and then plants. Through the plant the body keeps half its velocity (in whatever direction it was moving). The arm's release speed relative to the body = max × share × (1 + u_t / (3 × 22.352)), where u_t is the approach speed toward the target at the start of the plant (0 if moving away or across), so 1.20 × max at 13.41 m/s; it never exceeds that. Ball velocity = body velocity after the plant + release velocity. Results: toward the target at 13.41 m/s the ball leaves at 1.30 × the standing speed (80.5 + 6.7 m/s at Throw Power 1.0); moving across or away the arm gives only its standing maximum and the leftover body velocity works against or across the throw. (Corrected twice on 17 Dec: the first version counted the run-up twice; the second let the arm exceed its maximum to make up for leftover sideways or backward momentum, which is not possible.)
- **On-the-run throw** (the scrambling quarterback, the shortstop): no plant time. Release speed = max × share × P, with P = 1 − (u / 22.352) × (0.20 + 0.20 × (1 − cos φ) / 2), where u is body speed and φ the angle between running direction and throw direction. At top speed: about 20% lost running toward the target, about 30% across, about 40% fading away. Ball velocity = body velocity + release velocity (so running toward the target still adds its speed to the ball).
- The choice between them is the thrower's (part 3); at rest both are the standing throw.

### 2.2 Execution error (motor; decisions are part 3)
- Direction and elevation errors are independent normals with σ = (0.6° + 3.0° × (1 − Throw Accuracy)) × (0.6 + 0.4 × E) × M_move × technique multiplier. **E is effort: the arm's release speed relative to the body ÷ the most that arm can deliver in that exact situation** (technique share × on-the-run factor for that direction, or × the plant boost when planted; standing: the technique maximum). So a throw at full effort has E = 1 whatever its situation, a strong arm throwing a given speed is at lower effort than a weak one, and a running thrower straining toward his reduced ceiling pays for it (owner ruling 17 Dec 2026; replaces release speed ÷ standing technique maximum). M_move = 1 + (u / 22.352) × (0.5 + 0.6 × |sin φ| + 0.3 × (1 − cos φ) / 2) for an on-the-run throw (at top speed: 1.5 toward the target, 2.25 across, 1.8 away), and for a planted throw the same formula with the residual body speed and half the coefficients; it covers balance and the moving release point only. Faster throws and throws on the move are less precise (canon trade-off); across the body is worst, then fading away, then toward.
- Speed error: normal, σ / chosen speed = 0.01 + 0.08 × (1 − Touch).
- Targets (lab T2), full-power overhand, standing, 25 m: share landing within 0.7 m of the aim point ≥ 95% at Throw Accuracy 1.0, 40–50% at 0.7, 15–25% at 0.4.

## 3. Catching (one model for everyone)
- **Capacity.** v50, the ball speed relative to the hands at which a sighted, set, two-handed catch is secured half the time: v50 = λv × (10 + 20 × Catching) = 21.7 + 43.4 × Catching m/s (anchor: a human receiver's v50 18 / 24 / 30 m/s at Catching 0.4 / 0.7 / 1.0). P(secure) = 1 / (1 + exp((v_rel − v50) / (0.1 v50))). Replaces `ladder.catch_capacity` (v50 212 m/s at 1.0, FN-03).
- **Readiness.** The hands must be set: 0.19 s after the athlete commits to the catch (0.3 s × λt), and the ball must be seen (gaze, part 3; in this part a sighted flag). Unsighted or not fully set: v50 × 0.6 (BT-05).
- **Commitment is scheduled, not waited for (v2.6).** A catch intent (Meet, or holding position for an announced pass) carries its hand-set start time, chosen so the hands are set at the believed arrival with a margin; the motor layer starts the set at that time without waiting for another decision. An athlete who believes a pass to him is coming may commit early and hold the set; while holding it and running, his top speed is × 0.9 (arms not pumping; lead default).
- **Hand placement (v2.6).** During an attempt the hands move inside arm reach toward the believed ball position at the believed arrival, at a hand speed of up to 11 m/s (human about 5 m/s × λv; lead default), re-aimed every perception frame from the athlete's own ball track. Observations inside the last Reflex window before arrival (0–126 ms × Reflex, part 1) can still move the hands; later ones cannot. The ball meets the body (4.2) only where it misses every capture window.
- **Hands.** The capture window is where the ball passes the hands: two hands 0.20 m, one hand 0.12 m from the hand centre (human 0.15 / 0.09 m × λL). One-handed: v50 × 0.6. Body trap (ball reaches the torso inside the arms): v50 × 0.5. Airborne: v50 × (0.85 + 0.15 × Balance). Reach comes from the arm segments in any pose, not a sphere (BT-06).
- **Failure.** An unsecured ball deflects off the hands: restitution 0.3 along the hand normal plus a 30° random cone; it is live and can be caught again (a juggle; a second touch by the same athlete is legal, there is no dribble rule left to break).
- **After securing.** Ball Handling governs holding the ball under contact and strip attempts (part 3).

## 4. The one airborne contest
Every interaction between athletes and a ball in the air goes through this one system: catches, interceptions, jump balls, tip-ins, swats, shot blocks and Keeper saves (BT-07, KA-04). No role has its own model.
1. **Intent** is the athlete's decision (catch, swat or leave it), from his beliefs (part 3; In-Air Pursuit is the decision rating for timing and position, with error width 0.75 × (1 − r)).
2. **Reach.** Each athlete's hands move as arm segments within the body (standing, running, jumping or diving). A hand can act on the ball only where the ball passes within its capture window.
3. **First contact.** The earliest hand contact in time wins first touch (1 ms resolution). An earlier swat ends the others' chances unless the deflected ball stays in reach.
4. **Simultaneous contact.** Opposing hands within 10 ms of each other on the same ball: each catch attempt is rolled with the catch model; if both secure, possession is decided by grip: each side's score = Strength × hands on the ball (1 or 2) × (0.85 + 0.15 × Balance if airborne), and the winner is drawn in proportion to the scores; if neither secures, the ball deflects as in 3.
5. **Swat.** Needs only hand contact within 0.20 m: the ball's new velocity follows conservation of momentum between the ball (0.40 kg) and an effective hand mass of 3 kg moving at the hand's velocity, with restitution 0.5. A swat can be aimed (direction error as for throws, using Ball Handling in place of Throw Accuracy).
6. **Scoring touches.** A tip or redirect by the offence counts as a release from that point (rulebook 5); a defensive touch never changes the value.

### 4.1 Jumping and diving for the ball
- Jump: standing leap 3.0 m × Jump (part 1, 3.6); a running jump keeps horizontal momentum; takeoff timing is the athlete's choice.
- **Dive (universal, BM-08):** a horizontal launch at up to 0.8 × the athlete's leap takeoff speed (11.4 m/s at Jump 1.0) in any direction, arms extended to full span. The athlete lands prone and needs 0.38 s to rise (0.6 s × λt). Keepers dive with the same law; Goalkeeping is only their decision rating.

### 4.2 The ball meets a body (v2.5, 18 Dec; closes a lead spec gap)
v2.4 defined only hand contacts inside a catch or swat attempt, so a ball could pass through a torso, a leg or a Keeper standing in the goal mouth. Every body is solid to the ball:
- **Geometry:** the same segment capsules as contact (part 3b), for every athlete, Keepers included. The thrower's own arm is ignored until the ball has left his reach after release.
- **Impulse:** a ball touching any segment outside a successful catch rebounds by an impulse along the contact normal with restitution 0.35 (padded uniform over muscle; human anchor 0.3–0.4, lead default) and Coulomb friction μ 0.5 on the tangential part, against the segment's velocity with the athlete's effective mass by posture (part 3b, so the body barely moves). Spin changes by the friction impulse (thin-shell I = 2/3 mr², section 1.1).
- **What it means:** a shot into a Keeper's body is blocked; a pass into a defender's chest is knocked down; a ball can still hit a hand that is not attempting anything (it bounces off like any segment). Deflections are live balls; a defender's deflection into his own goal scores for the shooter (canon 16 Nov), an offensive tip counts from that point (4, item 6).
- **No collision through a catch:** a ball inside a capture window during a catch or trap attempt is resolved by section 3 first; only a failed attempt falls back to the failure deflection (3) and then to this law for anything else it meets.

## 5. Shots and the Keeper
- A shot is a throw aimed at the goal with the same model (all techniques). A goal needs the whole ball inside the 3 m semicircle; bounced shots are allowed and score by release distance (rulebook 5).
- The Keeper saves only through section 4: positioning, jumping, diving, catching, swatting or simply being in the way (4.2), with his own body (10 ft roster default) and the same catch model.
- **Yardstick (owner, 4 Dec 2026):** Keeper save rates of 20% and 40% are the reference band. Part 2 reports the save map (shot speed × placement × distance × Keeper ratings); part 4 calibrates whole-match rates against it.

## 6. Labs (CX-3) and their acceptance
| Lab | Content | Pass |
|---|---|---|
| T1 release | Throw Power sweep 0.4–1.0; every technique and pose transition; release point from anatomy for all 712 bodies; throws on the run | max speed 67.06 × TP × share (±0.5%); release times ±1 ms; ball velocity = body + release exactly |
| T2 accuracy | Throw Accuracy × speed share × distance 10–60 m × thrower speed; 10,000 seeded throws per cell | 2.2 targets; the angular and speed error (motor precision) is monotone in each input. Hit rate on a disk is reported, not gated for speed: a slower throw to the same spot flies a higher arc, so its landing error follows the trajectory, not the precision (CX-3 review) |
| T3 flight family | Elevation −10° to 75° by 5° at three speeds; drag k 0, 0.0003, 0.0005 | range and flight time within 1% of an independent RK4 solution; section 1 range check within 2% |
| T4 catch | v_rel sweep × Catching × sighted/unsighted × one/two hands × airborne | v50 targets ±2%; modifiers as specified; monotone |
| T5 contest | Two identical athletes on a symmetric jump ball: then one rating changed at a time (Jump, Catching, Strength, Balance, Reaction); swat vs catch; three-athlete crowd | symmetric case 50% ± 2% of secured balls over 2,000 seeds; each rating moves the outcome in its own direction only **when each athlete times his own jump well** (takeoff chosen so the hands are set and at the top of the jump where they meet the ball's path). A fixed takeoff after the reaction time is a reported row, not a gate: mistiming a big leap is a real failure that the In-Air Pursuit decision rating governs in part 3 (CX-3 review) |
| T6 shot map | Shots 5–45 m, speed share 0.6–1.0, placement across the semicircle, against a 10 ft Keeper at Goalkeeping and Catching 0.4–1.0 with ideal positioning | report the save map; no pass gate (yardstick for part 4) |
| T7 bounce | Bounce throws to marked spots; bounced shots | bounce geometry matches section 1 material within 1% |
| T8 dive | Dive reach envelope by Jump rating; get-up time | 4.1 targets |
| T9 throws on the move (CX-3B) | Planted and on-the-run throws at body speeds 0–22.35 m/s, φ 0–180° by 15°, Throw Power and Throw Accuracy sweeps; standing reference | release ratios at top speed 0.80 / 0.70 / 0.60 (toward / across / away, ±1%); planted ball-speed ratio to standing 1 + 0.5 × min(u_t, 13.41)/22.352 (1.30 at 13.41 m/s and above, ±1%), body after the plant 0.5 × approach; plant 0.063 s; motor error (angular σ) ordered toward < away < across at each speed and mode, both at full effort (E = 1 in every direction) and at equal actual arm speed; 25 m hit rates reported, not gated (a slow or backward-moving throw may not reach 25 m at all, so the hit rate measures range as well as precision: CX-3B review); relative arm speed never above its maximum (1.20 × max when planted toward); ball velocity = body + release exactly |
| T10 spin (CX-3C) | Spin shots off the floor: sidespin, backspin, topspin by rate, incidence angle 10–60°, Touch sweep; spinless bounce; release speed cost; Magnus coefficient 0 and the reported "slight curve" value | spinless bounce keeps 0.44 at 30° (±1%) and matches the T7 table elsewhere; spin effects follow the impulse model within 1% of an independent calculation; energy never increases at a bounce; spin rate and axis error as specified; report kick angle and speed after bounce by spin |
Python's results are logged beside each as comparison only (Python runs the superseded 100 mph scale and the old ladder).

## 7. What this part does not decide
How hard, where and when to throw; whether to catch or swat; when to jump; where to stand (decisions, part 3). Contact during a catch (part 3). Arrows (part 3, with the Archer's decision layer; the arrow flies at 125 m/s under the same flight code, with its own drag to be set there).
