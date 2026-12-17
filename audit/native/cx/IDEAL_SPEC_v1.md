# Beastball ideal specification, part 1: scale standard, engine contracts, body and timing (CX-2 steps 1–2)

Lead: Claude · 16 Dec 2026 · status: DESIGN COMPLETE (lead) · owner confirmation requested on S-1 and S-2 only.
Authority: `BEASTBALL_RULEBOOK.md` v1.1 for rules; owner rulings recorded in the nine `audit/native/cx/` registers; this document for physical and engine targets. Where a target here conflicts with canon, canon wins and the lead corrects this document.
Later parts: part 2 (throw lab, ball and the vertical game, one airborne contest), part 3 (perception, beliefs, contact, decision menus), part 4 (calibration targets for whole matches, coaching).

---

## 1. The scale standard (S-1)

### 1.1 Derivation from the owner's rulings
- Top speed is canon: 44.704 m/s × Speed (rating 1.0 = 100 mph, Nov 15).
- Acceleration, braking and turning scale with speed (BM-06, 16 Dec). Reaction, perceptual delay and decision cadence scale with speed (FN-01, 16 Dec). Catching scales human physics to Beastball (FN-03, 16 Dec). Ball release at Throw Power 1.0 is about 3x top speed, the NFL ratio (Nov 4).
- Read together, these say one thing: **a Beastball athlete is an elite human field athlete scaled up in size and sped up in time, with the same proportions between running, stopping, turning, seeing, thinking and throwing.** The engine needs that as numbers.

### 1.2 Scale factors
| Factor | Value | Basis |
|---|---|---|
| Speed λv | 4.34 | 44.704 m/s ÷ 10.3 m/s (fastest NFL-class field athlete, about 23 mph) |
| Length λL | 1.37 | league stature 8 ft 4 in ÷ human 6 ft 1 in (bodies, strides and reach) |
| Time λt = λL/λv | 0.316 | a Beastball action takes 0.316 of the human time |
| Acceleration λa = λv/λt | 13.75 | every acceleration capacity (start, brake, turn) |
| Throw speed | 3 x top speed at Throw Power 1.0 | canon (Nov 4), consistent with λv |

**Lead default:** λL is the body ratio (internal realism: strides, reach and stopping distances follow the body). The alternative, λL = 1 (human distances on a 100 m field), gives λt 0.23 and λa 18.8. All targets below are computed from the factors, so a change to λL changes them by formula, not by hand. The factors live in the engine's physical-standards file, not in code.

### 1.3 What it means on the field (rating 1.0 unless stated)
| Quantity | Elite human (anchor) | Beastball target | Engine today (Python) |
|---|---|---|---|
| Top speed | 10.3 m/s | 44.7 m/s | 44.7 m/s |
| Time to 90% of top speed | 1.84 s | 0.58 s | about 4 s (0.7) |
| Distance to 90% of top speed | 11.6 m | 15.8 m | about 80 m |
| Starting acceleration | 12.9 m/s² | 177 m/s² | 12.5 m/s² |
| Braking (mean) | 9.0 m/s² | 124 m/s²: full stop in 0.36 s over 8.1 m | 16.9 × Agility m/s²: about 68 m at 0.7 |
| Lateral (turning) | 9.8 m/s² | 135 m/s²: radius 14.8 m at 44.7 m/s | 16.3 × Agility m/s²: 99–164 m |
| Simple reaction | 0.17 s | 54 ms | not modelled separately |
| Decision cadence | 0.30 s | 95 ms | 264–336 ms |
| Perceptual delay | 0.10 s | 32 ms | 200 ms |
| Crossing the 100 m field at top speed | — | 2.2 s | 2.2 s |

Plays run about 3.2x faster than a football play, over distances 1.37x longer, on bodies 1.37x bigger. The forces involved are far beyond human; that is canon (Oct 28: "the body, the cleats and the field can all withstand the loads, so traction and lateral standards may be raised").

### 1.4 S-2 Gravity (owner question, needed before part 2)
Gravity cannot follow the scale. Under real gravity (9.81 m/s²):
- A ball arc or a jump of a given shape takes about 1.17x its human duration, while everything else runs 3.2x faster. In play terms every lob, rainbow pass and jump hangs about 3.7x longer than in football. Defenders can run under almost any lob; a rated-1.0 throw at 45° would carry about 1.8 km without drag.
- A jump scaled like running would rise 17 m, so jumps cannot scale with speed. They must stay body-scale (about 1.2 m) and then hang for about 1 s, a slow-motion jump.

Two coherent choices:
- **A. Real gravity.** Running, thinking and throwing are fast; the air game is slow by comparison. Arcs need very high hang times to clear defenders; jump balls and lobs favour whoever arrives first. Simple and Earth-like.
- **B. Beastball gravity, 13.75 x Earth (about 135 m/s²).** True scaling: arcs, jumps, dives and falls all look like football at speed. A rated-1.0 throw at 45° carries about 133 m, about the field, as a strong quarterback's throw carries about two-thirds of a football field. Lobs, line drives and jumps keep football's proportions. A dropped ball falls 2.5 m in 0.19 s; an arrow drops about 2.7 m over 50 m.

The vertical game the owner wants (humming line drives and arcing passes and shots) works as in football under B and needs special treatment under A. The lead's recommendation is B; this is the owner's call because it changes the world. Part 2 waits on it. Step 2 below does not depend on it: running, braking, turning and timing are horizontal or rating-timed, and jumps move to part 2.

---

## 2. Engine contracts (CX-2 step 1)

### 2.1 Units and frames
SI throughout (m, s, kg, N, rad); match time as integer microseconds; ratings as doubles in [0, 1]; field frame x along the field (0 at team A's goal plane), y across (0 to 100), z up; angles counter-clockwise from +x. No unit conversions inside the engine; imperial values (heights in feet) are converted once at roster load.

### 2.2 Step and ordering
- Physics step: 1 ms (an athlete at 44.7 m/s moves 4.5 cm, a 134 m/s ball 13 cm). Ball flight may sub-step further for contact instants (part 2).
- Perception and decisions run on per-athlete clocks derived from section 3.4, on whole-millisecond ticks.
- Order within a tick, fixed and documented: (1) sense: due athletes capture observations of the state at the start of the tick; (2) belief update; (3) decide: due athletes choose from their own beliefs only; (4) motor commands applied; (5) physics integration (bodies, ball, arrows); (6) contact and catch resolution; (7) rules adjudication on the new state; (8) events and records. Within a phase, entities are processed in ascending stable id; no phase reads state written later in the same phase.
- Determinism: one named RNG stream per subsystem and per athlete where draws are per-athlete; draw order fixed by the ordering above. Same seed, roster, rules file and standards file give the same match, bit-identical, on Linux and Windows.

### 2.3 Identity
Every athlete, ball, arrow and official has a stable id (`team:source_id` for athletes, as in CX-1); ids never reused within a match. Events carry ids, never indexes.

### 2.4 Information boundary
Three typed inputs and nothing else: the athlete's own body and abilities (SELF-1: exact for now), the athlete's own beliefs (estimates with uncertainty, updated only from delivered observations and signals), and public state (score, clocks, possession, budget, freeze and immunity indicators, zone clocks, rule events). Coaches get public state only (AT-12). A test in every phase: changing a hidden truth an athlete has not observed never changes that athlete's decision.

### 2.5 Rule witnesses
Every rule event (score, foul, turnover, restart, freeze, zone violation) is adjudicated in one place per event type and records a witness: rulebook section, rule-number keys from section 13, the state values it used and the instant. A rules SPEC test exists for every section-12 violation and every section-5 scoring method.

### 2.6 Standards file
All physical constants of this document (scale factors, anchors, rating maps, segment proportions) live in one versioned physical-standards file beside the rules file, with the source of each line (canon ruling, scale derivation, or lab result). Code holds no physical number.

---

## 3. Body, movement and timing (CX-2 step 2)

Every map below is universal: the same function for every athlete, Keepers included (no role constants). Ratings are absolute (a rating gives the same output whatever the body), and size and mass act through physics. Rating maps are the lead's starting forms; the labs tune their shape against the targets, and the owner sees the results before any match calibration.

### 3.1 Body geometry
- Height valid range 6–12 ft (1.83–3.66 m) for every player; out-of-range roster data is rejected at load (owner, 16 Dec).
- The ten body segments are sized from height, arm span, standing reach and mass using one set of human proportions scaled to each body. Eye height, shoulder, hip, centre of mass and hand positions come from the segments (replaces 0.72 H eyes, 0.62 H reach sphere and fixed release heights: PM-02, BT-06, BM-15, FN-09).
- Acceptance: for every roster athlete the derived standing reach is within 2% of the workbook's; eye height lies between 0.90 and 0.95 of height.

### 3.2 Running: Speed and Acceleration
- Top speed = 44.704 × Speed (canon), reduced by fatigue (part 3).
- Driving force falls linearly with speed: a(v) = a0 (1 − v / vmax), with a0 = 177 × Acceleration m/s² (λa × the human anchor, proportional like Speed).
- Targets: rating 1.0/1.0: 90% of top speed in 0.58 s and 15.8 m (±5%); 0.7/0.7: 50 m in 1.85 s (±5%).
- Cat-and-mouse (Oct 30): Speed 0.6 / Acceleration 1.0 leads Speed 1.0 / Acceleration 0.6 from the start by at least 0.5 m at its maximum, and is overtaken between 5 and 25 m. The starting maps give 0.73 m and 10.5 m.

### 3.3 Stopping and turning: Deceleration and Agility
- Braking capacity = 124 × Deceleration m/s² (constant up to the traction limit).
- Lateral capacity = 135 × Agility m/s²; radius at speed v = v² / lateral.
- Cuts: a direction change of θ at speed costs speed through braking and lateral limits only; no extra fixed cut penalty. Targets at rating 1.0 from 44.7 m/s: stop in 0.36 s and 8.1 m (±5%); turn radius 14.8 m (±5%); a 90° cut completed (heading changed, speed back to 90%) in under 0.6 s.
- Cat-and-mouse: Agility 1.0 / Speed 0.6 evades Speed 1.0 / Agility 0.6 in a 1v1 lab when he starts within 5 m; the fast player wins a straight race past 25 m. The lab reports the escape rate across starting gaps.
- Traction: one traction limit for the combined vector (start, brake and turn share it), Balance setting how close an athlete can work to it without stumbling (part 3 contact uses the same limit).

### 3.4 Facing, gaze and movement modes
- Three headings per athlete (travel, torso, gaze), each with its own maximum turn rate. Torso rate scales with Agility; gaze rate is universal (head turning is not a rated skill yet; the lab reports whether that matters). Human anchors scaled by λt: torso about 360°/s human gives 1,140°/s at Agility 1.0; head about 600°/s human gives 1,900°/s.
- Backpedal and side-shuffle (BM-05): top speed as a fraction of forward top speed, from human anchors (backpedal about 0.6, shuffle about 0.5) and the same acceleration maps. Turning the hips to run costs torso turn time.
- Acceptance: no athlete's torso or gaze heading ever changes faster than its rate; gaze can face away from travel.

### 3.5 Timing: Reaction, Reflex, perception and decisions
- Perceptual delay: 32 ms at the league average (λt × 0.10 s).
- Decision cadence: 95 ms × (1 + 0.4 × (0.7 − Reaction)), the present spread kept, scaled base (FN-01).
- Simple reaction to a new stimulus: 54 ms × (1 + 0.4 × (0.7 − Reaction)).
- Reflex: how late a motor response can still change before an event (0 ms to 63 ms, λt × up to 0.2 s human), linear in Reflex.
- Acceptance: at 44.7 m/s an average athlete moves about 4.3 m between decisions and 1.4 m during the perceptual delay, the human proportions (3 m and 1 m at 10.3 m/s).

### 3.6 Labs and their acceptance
| Lab | Content | Pass |
|---|---|---|
| L1 sprint | Rating sweeps 0.4–1.0 by 0.1 for Speed × Acceleration; v(t), x(t), T90, D90 | 3.2 targets; monotone in each rating; no rating changes another's output |
| L2 brake | Deceleration sweep from top speed and from half speed | 3.3 stop targets; monotone |
| L3 turn and cut | Agility sweep; 45°, 90°, 135°, 180° cuts at three speeds; curve radius | 3.3 targets; continuous in angle and speed |
| L4 cat and mouse | Quick vs fast, agile vs fast, 1v1 with gaps 1–30 m | 3.2 and 3.3 crossover targets |
| L5 facing | Torso and gaze turn tasks; backpedal; shuffle; hip turn | 3.4 rates never exceeded; mode speeds |
| L6 timing | Stimulus-to-response for Reaction and Reflex sweeps; decision intervals | 3.5 targets and spreads |
| L7 body | Segment build for all 712 roster athletes | 3.1 acceptance |
Each lab is a SPEC test (target from this document, tolerance stated), with the Python engine's result logged beside it as comparison only.

---

## 4. Roster
Use `audit/rosters/ratings-0.5-k10.xlsx` (ratings 0.5 = ratings 0.4-k10 + Deceleration). Initial Deceleration = (Acceleration + Agility) / 2, rounded half up (owner, 16 Dec 2026); built by `audit/native/cx/tools/add_decel.py`. The Python loader ignores the new column, so Python references are unchanged; the CX roster adapter reads `Deceleration (rating)` as an authored value.

## 5. Status
| Item | Status |
|---|---|
| Scale standard (1.2–1.3) | DESIGN COMPLETE; owner to confirm S-1 |
| Gravity (1.4) | Owner question S-2; blocks part 2 only |
| Contracts (2) | DESIGN COMPLETE; engineering, settled by evidence with Codex |
| Body, movement, timing (3) | DESIGN COMPLETE; rating maps are lead defaults to be tuned by the labs |
