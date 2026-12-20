# Beastball ideal specification, part 3d: PRISM NULLA (PRISM 0), motor control

Lead: Claude · 18 Dec 2026 · status: DESIGN COMPLETE (lead defaults where marked; v1.1 18 Dec after CX-6G: catch interception point and pass aim point; v1.2 19 Dec: catch arm configuration; v1.3 19 Dec: palm face). Named by the owner: PRISM 0 (18 Dec), called PRISM NULLA (20 Dec), the motor layer under PRISM I CORE. Certification ladder: `BUILD_LADDER.md`.
Builds on parts 1, 2 (v2.6), 3a, 3b (v1.2) and 3c (v1.2). Scale (canon 17 Dec): λL 1.370, λt 0.631, λv 2.170.

## 0. Why this part exists
Parts 1–3c say what bodies can do and how athletes choose. Between choosing and the physics sits execution: turning an intent ("catch that ball", "wrap him at the waist") into body motion. Until now each skill's execution was written where it was needed, and some skills had none: CX-6E found that nothing told a receiver to set his hands in time or move them to the ball. PRISM 0 gives every motor skill the same contract, so the audit can find every gap at once instead of one broken play at a time.

**Owner direction (18 Dec):** technique ratings decide how close to perfect form an action comes; judgement and perception ratings throttle the timing and placement of motor functions.

**Calculated, not learned (lead, ENGINEERING):** bodies here are segments moving within physical limits, not muscles and joints, so the best execution of each skill can be solved exactly (time-optimal paths, takeoff times, hand paths). A learned motor layer would be slower, harder to keep deterministic and buys little at this body detail. If a richer body is needed later (the 3D game), ORACLE's tools can learn on top of this contract.

## 1. The skill contract
Every motor skill states:
1. **Goal:** what the intent asks (a point and time to meet the ball, a target spot, a wrap location).
2. **Perfect form:** the best execution of that goal **from the athlete's own beliefs**, solved within his physical limits (earliest meeting, least time, least cost among skills that reach the goal). Perfect form never uses truth he has not perceived.
3. **Limits:** the physical ratings that bound it (part 1, 2, 3b laws).
4. **Precision:** the technique rating that sets how far execution lands from perfect form: an unbiased error, σ = base + slope × (1 − r), drawn per execution on a named stream (existing laws keep their forms: Throw Accuracy, Touch, Blocking hand noise, Bow Accuracy).
5. **Inputs:** the beliefs it plans on, whose quality comes from the perception ratings (3a).
6. **Timing choice:** the parameters chosen by the decision layer (when to take off, when to start the set, which wrap location), carrying the owning decision rating's valuation error (3c §3).
7. **Late correction:** how much new information can still change execution: the motor re-solves perfect form at every perception frame while the intent stands (section 2), and Reflex sets how late before the event a correction still lands (part 1: 0–126 ms × Reflex).
8. **Commitment:** the physical point after which the body cannot change course (takeoff, release start, plant, dive launch), from parts 1–3b. No other locks.
9. **Schedule:** motor events the intent carries with their start times (hand set, takeoff, plant, release, draw), executed on time by the motor layer without waiting for another decision.

## 2. Servoing between decisions
- Decisions choose intents at the decision cadence (189 ms × the Reaction factor). Inside an unchanged intent, the motor layer re-solves perfect form at every perception frame (63 ms, each athlete's own phase) from his updated beliefs: hands follow the ball, a Keeper's meeting point moves with the flight, a tackler's approach bends with the carrier.
- Observations arriving after the last frame before an event still change execution if they arrive inside the Reflex window before it; later ones cannot.
- A change of intent (a new choice) is a decision and waits for the cadence or an event (3c §1).

## 3. Choosing among skills that reach the goal
Where several skills can reach the same goal (run and reach, lunge, jump, dive), perfect form takes the least costly one that reaches it in time: cost = time to recover and be useful again, fall and contact risk (3b), foul risk (3c §2). Order of typical cost: run and reach < lunge < jump < dive. A dive is the last resort because it ends prone for 0.38 s.

## 4. The skills
| Skill | Perfect form | Limits | Precision (technique) | Timing choice | Reflex / commitment |
|---|---|---|---|---|---|
| Run, cut, brake, turn | time-optimal path and speed profile to the target (part 1 a(v), braking, lateral, turn rates) | Speed, Acceleration, Deceleration, Agility | none (footing is exact; lead default) | owning decision rating | re-solved each frame; avoidance 3c §7.1 |
| Backpedal, shuffle | same, with part 1 fractions | as above | none | owning decision rating | as above |
| **Lunge (new)** | one reaching step with the feet down, then arms to the ball: step reach = leg length × (0.6 + 0.4 Balance) (3b capture step), step time 0.16 s; he stays up and leaves the lunge at no more than half his entry speed along travel (lead default) | Balance, leg length, arm span | as the skill it serves (Catching for a catch, Tackling for a wrap) | In-Air or Live Ball Pursuit; Takedown | step direction fixed at plant; arms correct within Reflex |
| Jump | takeoff time and spot so a hand meets the ball at the earliest reachable point (part 1 §3.6; running jumps keep momentum) | Jumping | none on the leap; hands as the skill served | In-Air Ball Pursuit | committed at takeoff; arms and hands still move in the air |
| Dive | launch direction and time to intersect (part 2 §4.1), lands prone, 0.38 s to rise | Jumping | as the skill served | In-Air or Live Ball Pursuit; Goalkeeping | committed at launch |
| Catch | scheduled hand set so hands are set at believed arrival with a margin; hands placed and re-aimed to the **earliest reachable point on the believed incoming path in front of the body** (hands meet the ball before it reaches the torso; part 2 v2.6); **arm configuration: palms face the ball and lead along its incoming path, forearms and elbows trail behind them** (v1.2, 19 Dec: CX-6I had 186 forearm-first contacts with set hands); **each hand has a palm face (v1.3, 19 Dec): a facing direction carried by the hand; the capture window works only for a ball arriving on the palm side (within 60° of the palm's facing, lead default); a ball meeting the back of the hand or the fingertips edge-on is a solid contact (4.2)** | Catching (v50), arm reach, hand speed 11 m/s | **hand placement error σ = λL × (0.01 + 0.06 × (1 − Catching)) m per hand** (new, lead default: 0.038 m at 0.7, 0.063 m at 0.4, against the 0.20 m two-hand window); securing by v50 as now | In-Air Ball Pursuit; Goalkeeping | Reflex window corrections; ball meets body only outside every capture window |
| Swat, tip | hand contact steering the ball to the chosen direction (part 2 §4) | Jumping, reach | Ball Handling (direction error, part 2) | In-Air Ball Pursuit; Goalkeeping | as catch |
| Throw, shot | launch solving for the chosen target and flight family (part 2 §2), technique and plant per option; **a pass aims at the receiver's believed catch point (his hands' reachable zone in front of his body at arrival), not his body centre** | Throw Power | Throw Accuracy (direction), Touch (speed and spin) | Passing; Finishing | aborts allowed until release starts |
| Carry pose changes | part 2 transition times | — | Ball Handling (transition times, part 2) | Playmaking | committed per transition |
| Tackle approach, wrap, hit stick | intercept path to the carrier and contact at the chosen location and technique (3b) | Speed, Acceleration, Agility, Strength, mass | **aim-point error σ = λL × (0.02 + 0.10 × (1 − Tackling)) m** (new, lead default); grip as 3b | Defending (commit), Takedown (technique, location) | re-solved each frame until contact |
| Strip (punch, rip) | hand to the ball or carrying arm (3b §6) | Strength | aim error as tackle (Tackling); efficiency 3b | Takedown | as tackle |
| Block, hand fight | hands to the opponent's legal band (3b §5) | Strength, mass | Blocking: force and timing noise (3b v1.2) and **hand placement σ = λL × (0.02 + 0.10 × (1 − Blocking)) m** (new, lead default) | Playmaking (blocker), Defending (shedder) | re-aimed each frame |
| Evasion moves | 3b §7 move paths | physical as 3b | each move's own rating | Evasion | committed per move phase |
| Escape from a hold | 3b drive against grip | Strength, Balance | none (physical, owner 16 Dec) | Evasion | continuous |
| Controlled descent | 3b §3 | Balance | none | Evasion / Takedown | continuous |
| Archer draw, aim, release | release solving for the believed target motion (part 2 flight, 125 m/s) | Bow physics | Bow Accuracy | Archery (Disruption, Suppression) | abort until release |
| Gaze and torso turns | part 1 rates | Agility (torso), universal (gaze) | none | owning decision rating (3c §6) | continuous |
| Signals | 3a delivery and duration | — | none | owning decision rating | committed when spoken |

**Head contact and technique.** The aim-point and hand-placement errors above are how a strike aimed at the chest lands on a head: lower Tackling and Blocking mean more illegal head contact for the same choices, and decisions price that risk (3c §2).

## 5. Later hooks (not built now)
- **Fatigue (owner, 28 Oct):** degrades technique less than physical ratings, scaled by the technique rating itself.
- **Injuries:** body-part specific, tied to the technique for that part (owner, 28 Oct).
- **Tendencies:** none at the motor level.

## 6. Audit and labs (the next block)
- **Skill audit:** a table mapping every skill in section 4 to its implementation, with each of the nine contract items marked present, partial or missing, and the code location. Every missing item is built or justified.
- **M1 perfect form:** with technique 1.0 and perfect beliefs, execution equals the oracle optimum for each skill (the CX-6D reachability oracle generalised).
- **M2 precision:** execution error σ matches each technique law, unbiased, monotone in the rating.
- **M3 servoing and Reflex:** a target that changes course before, inside and after the Reflex window: correction lands only when it should.
- **M4 schedule:** scheduled events fire on time with no decision in between.
- **M5 skill choice:** balls just out of reach: lunge chosen where it suffices, jump where height is needed, dive only where nothing cheaper reaches; dives per play reported.
- **M7 chains and suspended plans (3c v1.3 §7.2):** catch-then-shoot and catch-then-carry fire their follow-up on completion without waiting for a decision (time from secure to release or first stride reported); carry-to-spot interrupted by an evasion move resumes toward the spot when still valid.
- **M6 head contact by technique:** strikes aimed at the chest across Tackling and Blocking 0.4–1.0: head-contact rate falls with the rating.
