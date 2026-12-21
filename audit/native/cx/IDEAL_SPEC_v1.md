# Beastball ideal specification, part 1: scale standard, engine contracts, body and timing (CX-2 steps 1–2)

> **21 Dec 2026:** section 1 (scale standard) and every scaled number in parts 1-3d are superseded by `REAL_WORLD_STANDARD.md`. Archer and freeze sections of all parts are withdrawn. The laws, interfaces and methods stay in force.

Lead: Claude · version 1.1, 17 Dec 2026, amended the same day with the CX-2 lab protocols (v1.0 of 16 Dec superseded) · status: DESIGN COMPLETE; scale standard ruled by the owner 17 Dec 2026.
Authority: `BEASTBALL_RULEBOOK.md` v1.1 for rules; owner rulings recorded in the nine `audit/native/cx/` registers; this document for physical and engine targets. Where a target here conflicts with canon, canon wins and the lead corrects this document.
Later parts: part 2 (throw lab, ball and the vertical game, one airborne contest), part 3 (perception, beliefs, contact, decision menus), part 4 (calibration targets for whole matches, coaching).

---

## 1. The scale standard (owner rulings, 17 Dec 2026)

### 1.1 How it was set
- The owner's rulings of 16 Dec say acceleration, braking, turning, reaction, perceptual delay and decision cadence all scale with speed, and catching scales human physics to Beastball. Read together: **a Beastball athlete is an elite human field athlete scaled up in size and sped up in time, with the same proportions between running, stopping, turning, seeing, thinking, throwing and jumping.**
- In the feel lab (17 Dec) the owner judged the world at half the earlier tempo to be how Beastball looks. The ruled standard is that world: every distance and shape as before, every time doubled. **This supersedes the 100 mph top-speed anchor (Oct 2026, Nov 15).**

### 1.2 Scale factors (canon, 17 Dec 2026)
| Factor | Value | Basis |
|---|---|---|
| Speed λv | 2.170 | 22.352 m/s ÷ 10.3 m/s (fastest NFL-class field athlete) |
| Length λL | 1.370 | league stature 8 ft 4 in ÷ human 6 ft 1 in |
| Time λt = λL/λv | 0.631 | a Beastball action takes 0.631 of the human time; plays run about 1.6× football tempo |
| Acceleration λa = λv/λt | 3.438 | every acceleration capacity (start, brake, turn) and gravity |
| Gravity | 3.438 × Earth = **33.72 m/s²** | the world's gravity follows λa, so arcs, jumps, dives and falls keep football's proportions |
| Top speed | **22.352 m/s × Speed (50 mph at 1.0)** | replaces 44.704 × Speed |
| Hardest throw | **3 × top speed: 67.06 m/s at Throw Power 1.0** | canon ratio (Nov 4) kept |
| Arrow | **125 m/s fixed** (was 250), provisional, may be recalibrated | owner, 17 Dec 2026 (rulebook 9.1) |
| Standing leap | **3.0 m at Jumping 1.0** (about 1.2 body heights; takeoff 14.2 m/s, 0.84 s in the air) | owner, 17 Dec 2026; deliberately above the football-scaled 1.23 m for the arcade look (NFL Blitz / NFL Street) |

The factors live in the engine's physical-standards file, not in code; every target below is computed from them.

### 1.3 What it means on the field (rating 1.0 unless stated)
| Quantity | Elite human (anchor) | Beastball target | Python engine today |
|---|---|---|---|
| Top speed | 10.3 m/s | 22.35 m/s (50 mph) | 44.7 m/s |
| Time to 90% of top speed | 1.84 s | 1.16 s | about 4 s (0.7) |
| Distance to 90% of top speed | 11.6 m | 15.8 m | about 80 m |
| Starting acceleration | 12.9 m/s² | 44.3 m/s² | 12.5 m/s² |
| Braking (mean) | 9.0 m/s² | 30.9 m/s²: full stop in 0.72 s over 8.1 m | 16.9 × Agility m/s² |
| Lateral (turning) | 9.8 m/s² | 33.7 m/s²: radius 14.8 m at top speed | 16.3 × Agility m/s² |
| Simple reaction | 0.17 s | 107 ms | not modelled separately |
| Decision cadence | 0.30 s | 189 ms | 264–336 ms |
| Perceptual delay | 0.10 s | 63 ms | 200 ms |
| Gravity | 9.81 m/s² | 33.72 m/s² | 9.81 m/s² |
| Hardest throw; carry at 45° without drag | about 31 m/s | 67 m/s; about 133 m (the field) | 134 m/s |
| Crossing the 100 m field at top speed | — | 4.5 s | 2.2 s |

---

## 2. Engine contracts (CX-2 step 1)

### 2.1 Units and frames
SI throughout (m, s, kg, N, rad); match time as integer microseconds; ratings as doubles in [0, 1]; field frame x along the field (0 at team A's goal plane), y across (0 to 100), z up; angles counter-clockwise from +x. No unit conversions inside the engine; imperial values (heights in feet) are converted once at roster load.

### 2.2 Step and ordering
- Physics step: 1 ms (an athlete at 22.35 m/s moves 2.2 cm, a 67 m/s ball 6.7 cm, an arrow 12.5 cm). Ball and arrow flight may sub-step further for contact instants (part 2).
- Perception and decisions run on per-athlete clocks derived from section 3.5, on whole-millisecond ticks.
- Order within a tick, fixed and documented: (1) sense: due athletes capture observations of the state at the start of the tick; (2) belief update; (3) decide: due athletes choose from their own beliefs only; (4) motor commands applied; (5) physics integration (bodies, ball, arrows); (6) contact and catch resolution; (7) rules adjudication on the new state; (8) events and records. Within a phase, entities are processed in ascending stable id; no phase reads state written later in the same phase.
- Determinism: one named RNG stream per subsystem and per athlete where draws are per-athlete; draw order fixed by the ordering above. Same seed, roster, rules file and standards file give the same match, bit-identical, on Linux and Windows.

### 2.3 Identity
Every athlete, ball, arrow and official has a stable id (`team:source_id` for athletes, as in CX-1); ids never reused within a match. Events carry ids, never indexes.

### 2.4 Information boundary
Three typed inputs and nothing else: the athlete's own body and abilities (SELF-1: exact for now), the athlete's own beliefs (estimates with uncertainty, updated only from delivered observations and signals), and public state (score, clocks, possession, budget, freeze and immunity indicators, zone clocks, rule events). Coaches get public state only (AT-12). A test in every phase: changing a hidden truth an athlete has not observed never changes that athlete's decision.

### 2.5 Rule witnesses
Every rule event (score, foul, turnover, restart, freeze, zone violation) is adjudicated in one place per event type and records a witness: rulebook section, rule-number keys from section 13, the state values it used and the instant. A rules SPEC test exists for every section-12 violation and every section-5 scoring method.

### 2.6 Standards file
All physical constants of this document (scale factors, anchors, rating maps, segment proportions, gravity) live in one versioned physical-standards file beside the rules file, with the source of each line (canon ruling, scale derivation, or lab result). Code holds no physical number.

---

## 3. Body, movement and timing (CX-2 step 2)

Every map below is universal: the same function for every athlete, Keepers included (no role constants). Ratings are absolute (a rating gives the same output whatever the body), and size and mass act through physics. Rating maps are the lead's starting forms; the labs tune their shape against the targets, and the owner sees the results before any match calibration.

### 3.1 Body geometry
- Height valid range 6–12 ft (1.83–3.66 m) for every player; out-of-range roster data is rejected at load (owner, 16 Dec).
- The ten body segments are sized from height, arm span, standing reach and mass using one set of human proportions scaled to each body. Eye height, shoulder, hip, centre of mass and hand positions come from the segments (replaces 0.72 H eyes, 0.62 H reach sphere and fixed release heights: PM-02, BT-06, BM-15, FN-09).
- Acceptance: for every roster athlete the derived standing reach is within 2% of the workbook's; eye height lies between 0.90 and 0.95 of height.

### 3.2 Running: Speed and Acceleration
- Top speed = 22.352 × Speed m/s (canon, 17 Dec), reduced by fatigue (part 3).
- Driving force falls linearly with speed: a(v) = a0 (1 − v / vmax), with a0 = 44.3 × Acceleration m/s² (λa × the human anchor, proportional like Speed).
- Targets: rating 1.0/1.0: 90% of top speed in 1.16 s and 15.8 m (±5%); 0.7/0.7: 50 m in 3.70 s (±5%).
- Cat-and-mouse (Oct 30): Speed 0.6 / Acceleration 1.0 leads Speed 1.0 / Acceleration 0.6 from the start by at least 0.5 m at its maximum, and is overtaken between 5 and 25 m. The starting maps give 0.73 m and 10.5 m.

### 3.3 Stopping and turning: Deceleration and Agility
- Braking capacity = 30.9 × Deceleration m/s² (constant up to the traction limit).
- Lateral capacity = 33.7 × Agility m/s²; radius at speed v = v² / lateral.
- Cuts: a direction change of θ at speed costs speed through braking and lateral limits only; no extra fixed cut penalty. Targets at rating 1.0 from 22.35 m/s: stop in 0.72 s and 8.1 m (±5%); turn radius 14.8 m (±5%); a 90° cut completed (heading changed, speed back to 90%) in under 1.2 s **with the torso following travel (the best technique)**. Other techniques (turning the hips toward the new heading at once) are measured and reported, not gated: they are choices athletes make, and costing more is correct (lead ruling on the CX-2 protocol, 17 Dec 2026).
- Cat-and-mouse: Agility 1.0 / Speed 0.6 evades Speed 1.0 / Agility 0.6 in a 1v1 lab; the fast player wins a straight race past 25 m. **Protocol (lead ruling, 17 Dec 2026):** the starting gap is the clear gap beyond touch (centre distance minus the touch distance); the runner chooses his cut, so the target is met when **at least one** of the six cuts (±45°, ±90°, ±135°) escapes at every clear gap from 0.5 m to 5 m; every cut's result is reported. A shallow cut being caught is expected (speed beats a shallow cut).
- Traction: one traction limit for the combined vector (start, brake and turn share it), Balance setting how close an athlete can work to it without stumbling (part 3 contact uses the same limit).

### 3.4 Facing, gaze and movement modes
- Three headings per athlete (travel, torso, gaze), each with its own maximum turn rate. Torso rate scales with Agility; gaze rate is universal (head turning is not a rated skill yet; the lab reports whether that matters). Human anchors scaled by 1/λt: torso about 360°/s human gives 570°/s at Agility 1.0; head about 600°/s human gives 950°/s.
- Backpedal and side-shuffle (BM-05): top speed as a fraction of forward top speed, from human anchors (backpedal about 0.6, shuffle about 0.5) and the same acceleration maps. Turning the hips to run costs torso turn time.
- **Gaze range (20 Dec, lead default after the CX-6J replays):** the gaze may point up to 150° either side of the hips' heading (human anchors: neck about 80°, shoulder twist about 40°, eyes about 30°), which lets a defender run near full speed looking back over his shoulder like a cornerback. Looking further round needs the hips to turn, which costs speed through the backpedal and shuffle law above. Until now no range was set, so a runner could look straight behind him at no cost.
- Acceptance: no athlete's torso or gaze heading ever changes faster than its rate; gaze can face away from travel. Gaze never exceeds the 150° range.

### 3.5 Timing: Reaction, Reflex, perception and decisions
- Perceptual delay: 63 ms at the league average (λt × 0.10 s).
- Decision cadence: 189 ms × (1 + 0.4 × (0.7 − Reaction)), the present spread kept, scaled base (FN-01).
- Simple reaction to a new stimulus: 107 ms × (1 + 0.4 × (0.7 − Reaction)).
- Reflex: how late a motor response can still change before an event (0 ms to 126 ms, λt × up to 0.2 s human), linear in Reflex.
- Acceptance: at 22.35 m/s an athlete moves about 4.2 m between average decisions and 1.4 m during the perceptual delay, the human proportions scaled by λL (3.1 m and 1.0 m at 10.3 m/s).

### 3.6 Jumping (body only in this step; airborne contests are part 2)
- Standing leap = 3.0 m × Jumping (lead default form; the lab tunes the shape), takeoff speed √(2 g h) under 33.72 m/s². Running takeoffs add horizontal momentum; no extra vertical bonus until part 2 measures it.
- Targets at Jumping 1.0: 3.0 m (±3%), takeoff 14.2 m/s, 0.84 s in the air; hand height at the top = standing reach + leap.

### 3.7 Labs and their acceptance
| Lab | Content | Pass |
|---|---|---|
| L1 sprint | Rating sweeps 0.4–1.0 by 0.1 for Speed × Acceleration; v(t), x(t), T90, D90 | 3.2 targets; monotone in each rating; no rating changes another's output |
| L2 brake | Deceleration sweep from top speed and from half speed | 3.3 stop targets; monotone |
| L3 turn and cut | Agility sweep; 45°, 90°, 135°, 180° cuts at three speeds; curve radius | 3.3 targets; continuous in angle and speed |
| L4 cat and mouse | Quick vs fast, agile vs fast, 1v1 with gaps 1–30 m | 3.2 and 3.3 crossover targets |
| L5 facing | Torso and gaze turn tasks; backpedal; shuffle; hip turn | 3.4 rates never exceeded; mode speeds |
| L6 timing | Stimulus-to-response for Reaction and Reflex sweeps; decision intervals | 3.5 targets and spreads |
| L7 body | Segment build for all 712 roster athletes | 3.1 acceptance |
| L8 leap | Jumping sweep, standing and running | 3.6 targets |
Each lab is a SPEC test (target from this document, tolerance stated), with the Python engine's result logged beside it as comparison only (Python runs the superseded 100 mph scale).

---

## 4. Roster
Use `audit/rosters/ratings-0.5-k10.xlsx` (ratings 0.5 = ratings 0.4-k10 + Deceleration). Initial Deceleration = (Acceleration + Agility) / 2, rounded half up (owner, 16 Dec 2026); built by `audit/native/cx/tools/add_decel.py`. The Python loader ignores the new column, so Python references are unchanged; the CX roster adapter reads `Deceleration (rating)` as an authored value.

## 5. Status
| Item | Status |
|---|---|
| Scale standard, gravity, arrow, leap (1) | Ruled by the owner 17 Dec 2026; arrow speed provisional |
| Contracts (2) | DESIGN COMPLETE; engineering, settled by evidence with Codex |
| Body, movement, timing, leap (3) | DESIGN COMPLETE; rating maps are lead defaults to be tuned by the labs |
| Part 2 (throw lab, ball, air contests) | Unblocked; to be written next |
