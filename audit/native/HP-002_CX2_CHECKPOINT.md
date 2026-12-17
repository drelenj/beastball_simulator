# OWNER BRIEFING

1. **Accomplished.** CX-2 steps 1–2 establish the 17 December scale, the movement clock and eight repeatable labs. The sprint, stop, timing, facing, body and leap targets passed. Two findings need review.
2. **What works now.** C++ runs movement trials for any athlete on the new roster. The same engine can run a seeded two-athlete scenario with observation delay, decisions, motor onset and a witnessed freeze.
3. **Unproven.** A quarter turn took 1.042 s when the torso followed travel and 1.240 s when the hips turned early. The runner escaped 20 of 30 close-gap trials. Neither result predicts match outcomes.
4. **Blocking.** No build blocker. The evasion target lacks a starting geometry and a definition of escape. At a 1 m centre gap this protocol begins inside reach. Match-level determinism awaits match execution.
5. **Recommended action.** Have the lead review the cut and chase protocols before changing any ability maps. Leave calibration for the compiled game.

## Evidence · 17 December 2026

The lead's [specification v1.1](cx/IDEAL_SPEC_v1.md) is DESIGN COMPLETE for these steps. The contracts and movement labs are IMPLEMENTED and TESTED within this scope. No C# work, new ball or arrow simulation, airborne contest or whole-game calibration. The original CX-1 flight proof continues to use its historical gravity for comparison only.

|Gate|Evidence|Result|
|---|---|---|
|a · Python|[1,830 tests and 23 subtests passed](cx/labs/python-suite.txt) in 1,226.74 s on CPython 3.13.5. No diff from ref/rb-3-52 in b1, native, core_src, the soak runner or reference pins. CX-1 geometry and state checks still pass on 100 captures.|PASS|
|b · contracts|Seed 17, 3,000 ticks, reversed insertion order, same per-frame bytes. Two platform signatures below. Includes the new clock and movement paths only.|PASS|
|c · information|Changing the unseen B player's speed rating and location left A's delivered evidence, movement and event sequence identical across 3,000 ticks.|PASS|
|d · source scan|[51 named parameters](../../engine/rules/physical-v1.txt), 36 numeric rule rows, 83 rule keys. [Literal audit](../../engine/tests/standards.py) checks motion, cycle, core, declarations, CLI and bindings. Unit conversions, algebraic factors, dimensions and series order are allowed.|PASS|
|e · L1–L8|[Measured verdicts](cx/labs/gates.csv). CI compares the recorded verdicts including misses. Neither target was loosened.|L3 mixed, L4 partial|
|f · CI|[Run 50069421853](https://github.com/drelenj/beastball_simulator/actions/runs/50069421853) on Windows and Linux. Linux also checks CX-1 RNG and both harness modes.|PASS|

### Frozen inputs

The rulebook, spec and [ratings 0.5 K10](../rosters/ratings-0.5-k10.xlsx) come from `claude/hp002-audit` at `f674b8bd9009135fa072fec72796066aa59d5042`. Workbook SHA-256 is `b37487d2d7c4fd123720e47ce57ec24b2633d3341a947dd3667fb08695062b1f`. All 712 Deceleration cells were read directly and separately verified against the half-up initialization. Archery and Suppression are unset. The roster uses existing SI columns. The two limit heights in feet convert once on admission. No new fallback ratings.

The versioned standards record the ruled rounded scales 2.170, 1.370, 0.631 and 3.438. For example the stipulated 33.72 m/s² gravity and 30.9 m/s² braking control their maps even where products of rounded anchors differ. The throw ratio and capacity are data only. Arrow speed has one numerical owner at 125 m/s in [§13 data](../../engine/rules/section13.txt).

### Measurements

![Eight movement lab plots](cx/labs/movement.png)

|Lab and check|CX measurement|Python comparison|Verdict|
|---|---|---|---|
|L1 · 90% speed at 1/1, 1.16 s and 15.8 m ±5%|1.161 s, 15.810 m|3.219 s, 64.750 m|PASS|
|L1 · 50 m at .7/.7, 3.70 s ±5%|3.700 s|3.381 s|PASS|
|L2 · stop at 22.35 m/s, 0.72 s and 8.1 m ±5%|0.724 s, 8.083 m|1.324 s, 14.801 m|PASS|
|L3 · curve radius 14.8 m ±5%, 90° under 1.2 s|14.823 m, 1.042 s following travel|30.740 m, 2.160 s pure arc|PASS|
|L3 · same 90°, immediate torso turn|1.240 s to recover the required speed|No independent hips|MISS|
|L4 · quick starter leads ≥0.5 m and loses lead at 5–25 m|0.727 m and 10.519 m. At the faster athlete’s 25 m crossing the other had travelled 21.007 m.|19.185 m and 127.852 m on an unbounded straight|PASS|
|L4 · evade inside 5 m|20/30 paths at gaps 1–5 m, 20/24 starting outside touch|4/30 over 1–5 m|MISS under all-paths reading|
|L5 · turn rates and half turns|570°/s torso, 950°/s gaze. 316 and 190 ms at 1.0. Full-speed backpedal 13.411 m/s, shuffle 11.176 m/s.|Travel-locked heading. No distinct modes.|PASS|
|L6 · travel at 22.35 m/s, average reaction|4.224 m per decision, 1.408 m per sensory delay, within 5% of 4.2 and 1.4 m|6.705 and 4.470 m at same speed|PASS|
|L7 · reach ±2%, eye .90–.95 H|712/712. Max absolute relative error 0.0197%. Eyes .943206–.943401 H.|.72 H sensor, measured reach input|PASS|
|L8 · 3 m ±3%, 14.2 m/s ±0.1, 0.84 s ±0.01|3.000 m, 14.224 m/s, 0.844 s. First roster body reaches 6.474 m at apex.|1.3 m rating map, 5.05 m/s equivalent|PASS|

Python columns use frozen top-speed, acceleration, braking, lateral and clock maps evaluated for the same inputs. Sprint uses the constant-acceleration solution and turn uses the constant-speed radius. Leap compares the legacy jump-height map under Earth gravity. These are isolated comparisons. L4 separately calls the installed FINAL5 propulsion method, with live edges and collisions disabled, the same 94 ms imposed stimulus lag and an unbounded distant target. There is no general Native backpedal or independent eye-turn time to report.

### Rating sweeps

|Rating|T90 s|50 m s|Stop m|90° s|Torso 180° ms|Cadence ms|Response ms|Lead ms|Leap m|
|---|---|---|---|---|---|---|---|---|---|
|0.4|1.161|6.097|20.207|2.605|790|212|120|76|1.2|
|0.5|1.161|4.978|16.166|2.084|632|204|116|63|1.5|
|0.6|1.161|4.233|13.471|1.737|527|197|111|50|1.8|
|0.7|1.161|3.7|11.547|1.489|452|189|107|38|2.1|
|0.8|1.161|3.3|10.104|1.303|395|181|103|25|2.4|
|0.9|1.161|2.989|8.981|1.158|351|174|98|13|2.7|
|1.0|1.161|2.739|8.083|1.042|316|166|94|0|3.0|

Columns use equal ratings in each sweep except for the start speed of the stop and turn tests, which is fixed. The response column measures simple onset. Lead means minimum time remaining for a motor revision. The [full sprint matrix](cx/labs/sprint.csv) crosses Speed and Acceleration independently. [Sampled paths](cx/labs/paths.csv) give v and x every 100 ms. Also see [brake](cx/labs/brake.csv), [cuts](cx/labs/turn.csv), [facing](cx/labs/facing.csv), [timing](cx/labs/timing.csv), [body](cx/labs/body.csv) and [leap](cx/labs/leap.csv).

### Chase protocol and results

Both start along +x at the slower athlete's top speed. The pursuer starts directly behind. Speed/Agility pairs are .6/1 and 1/.6. Other trial inputs are 1. The agile athlete cuts ±45°, ±90° or ±135° at the start. Both torsos follow the preceding travel heading. The chase fixture supplies exact visible bearing after the initial reaction delay and updates the direction command each tick. It isolates motor capability without introducing an athlete decision policy. The fast athlete accelerates from the start. A touch is centre distance within the median half-span of 1.26075 m. Escape means no touch through 25 m of nominal runner travel, 1.865 s in CX. There is no tackle solver. The six paths per gap are deterministic, with paired mirrors. They are not independent random observations.

|Gap in m|CX escapes per six|Python escapes per six|
|---|---:|---:|
|1|0|0|
|2–3|6|0|
|4–5|4|2|
|6|4|2|
|7–15|4|6|
|16–30|6|6|

[Every gap and minimum distance](cx/labs/chase.csv) · [straight race](cx/labs/race.csv) · [Python comparison](cx/labs/python_chase.csv). At 4–5 m the two 45° paths were caught. The faster player wins the straight race beyond crossover. No slice was discarded.

### Map shapes and modeling choices

* **Running.** The lead's linear maps remain unchanged. Maximum speed is 22.352 × Speed. Starting acceleration is 44.3 × Acceleration and falls by the fraction of speed already achieved. Deceleration gives 30.9 × rating and Agility gives 33.7 × rating lateral acceleration. One millisecond explicit velocity increments and trapezoidal displacement. A zero maximum speed gives no propulsion. Force for a given acceleration scales with mass. No height, mass or position multiplier changes a rating.
* **Shared traction.** Normalize absolute longitudinal demand x by the appropriate start or brake capacity, and lateral demand y by lateral capacity. Divide both by max(1, (1−Balance)(x+y) + Balance√(x²+y²)). This interpolates from a diamond to an ellipse while preserving each axis. This engineering choice affects combined efforts only. Tests check the envelope across ratings. No stumble or contact law yet.
* **Cuts.** Heading change is bounded by lateral capacity divided by speed, using the torso rate at rest. A 1 ms step is the resolution of the completion clock. The tests sweep 45°, 90°, 135°, 180° and 25%, 50%, 100% of 22.35 m/s. Completion requires the requested heading and ≥90% of entry speed. [Local continuity probes](cx/labs/continuity.csv) vary inputs by ±0.000001 degree or m/s. All 168 cases stayed within one tick. This is a sampled check.
* **Facing.** Torso turns at 570°/s × Agility, gaze at 950°/s. Hip mismatch interpolates linearly through forward, shuffle and backpedal speed shares 1, .5, .6. An explicit mode also bounds speed. Rotating immediately toward the final heading incurs real braking while the body is sideways. Following the tangent leaves available acceleration for turning. No cut penalty. Opposite gaze is attainable with unchanged travel direction.
* **Clocks.** The 189 ms and 107 ms bases scale by 1 + .4 × (.7 − Reaction), rounded to nearest ms. Capture period and delivery delay both use 63 ms pending a separate sampling specification. Revision requires at least 126 × (1 − Reflex) ms remaining, rounded to the nearest ms. The interpretation lets a high-Reflex athlete revise later. Motion is tested independently of the future perception model.
* **Anatomy.** Overhead pose, two hands, arms, legs and feet plus head and trunk. Shoulder breadth .23 H, hip height .53 H. The workbook implies a median shoulder estimate near .865 H after subtracting half the span net of shoulder breadth from overhead reach. Use the midpoint of the height estimate and that individual estimate. Eye height is 58% along the head segment. Hands occupy the last quarter of shoulder-to-tip length. COM is the mass-weighted midpoint sum. [Proportions](../../engine/rules/physical-v1.txt) include approximate human segment allocations. This reach check is an in-sample consistency test because the fit uses measured reach. Height range was 1.831–3.634 m. Both exact bounds were tested, along with rejection below and above them.
* **Leap.** Rise is 3 × Jumping. Launch vertical speed √(2gh), g = 33.72. Running takeoff retains horizontal velocity. Integrate constant gravity to the first landing tick. Hand height is reconstructed standing reach plus vertical displacement. No ground steering while airborne.

### Contract evidence

The [typed inputs](../../engine/include/cx/motion.hpp) expose own body and ratings, delivered beliefs, public state and an independent random stream. Coaches retain the CX-1 public interface. Match time is integer microseconds. SI coordinates place A's plane at x=0, y across, z up, positive rotation counterclockwise from +x. The [cycle](../../engine/src/cycle.cpp) sorts team:source_id keys, captures a common start frame, delivers due observations, queues decisions, applies due commands, integrates independent bodies, takes resolved hit facts, adjudicates and publishes events. The ID registry also covers reserved ball, arrow and official identities. Rules consume actual validated hits in the proof. No arrow is simulated.

The sole implemented timed ruling, §9.3, carries ID, actor, instant, section, used keys and input/output values. [Pending SPEC inventory](../../engine/tests/pending.csv) has all 7 scoring and 20 violation rows with expected results. CI checks the inventory against the rulebook. Production scoring and violations remain pending. The [contract tests](../../engine/tests/contracts.cpp) cover order, clocks, duplicate IDs, hidden state, traction, heights, mass and witness content.

Named streams include subsystem and stable ID. Strict floating point and fixed-order sine evaluation avoid platform-specific trigonometric kernels for movement. Cross-platform tests compare exact hashes against the same files. The roster digest uses 712 bodies, clocks and four command intervals per player, including a running jump. The seeded tick digest covers positions, velocities, heading angles and rates, freeze times, delivered samples and the event sequence. Neither proves unbuilt match paths.

|Fixture|SHA-256|
|---|---|
|Tick sequence|`dc3380a189cc533da7980b063f843b1af481da481bb0834bda02d25c954982df`|
|Ratings 0.5 roster|`8f9eff330e4444e23354320986f71c79c170cb23ed14f636a8fa8a6cc49d1ee3`|

[Reproduction instructions](../../engine/README.md) · [lab verdicts](cx/labs/gates.csv). An initial Windows run stopped during player-name output. Explicit UTF-8 resolved the encoding problem without altering any physics inputs.

## Proposals for review

1. Specify whether the evasion test starts at a centre gap or a gap beyond touch, and whether a successful counter must exist or every cut must work. Universal success at a 1 m centre gap conflicts with a 1.261 m touch radius at time zero. The six trials at 4 m also demonstrate that angle matters.
2. State which torso instruction defines the 90° target. The two measured instructions differ by 198 ms with identical ratings. Retain both measurements through the next review.
3. Keep the movement and clock curves at the lead defaults pending those definitions. Only body proportions were fitted. No match statistics or team outcomes informed the maps.
