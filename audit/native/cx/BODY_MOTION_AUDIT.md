# Body and motion audit (lead) — input to CX-1 classification

Lead: Claude. Requested by DreLen, 15 Dec 2026. Audited tree: `codex/rb-3-52` @ `0eeb037a0` (FINAL5 default).
Purpose: record every anatomical or motion abnormality found so that CX-1's C0 classification starts from a finished register instead of rediscovering it. Each item says what happens, where in the code, how it was established, the canon involved, and the proposed CX class (KEEP / REBUILD / NEW).

## Method and caveats

- **Code reading** of the active path: `native/port.py`, `native/cognition_rb3.py`, `native/prism_motion.py`, `native/ladder.py`, `native/roster.py`, `native/substrate.py`, and the frozen Pocket kernel `core_src/match.py` as patched by `native/substrate.py`.
- **Execution evidence**: one full FINAL5_K10 game (Garvian Guardians vs Ala Apex, seed 1, 68–141, trace `52ff11dc…`, identical to the pinned reference) run under `cProfile`. Function names called are listed in `never_called_FINAL5_K10.txt` beside this file.
- **Caveat for Codex**: `native/substrate.py` compiles text-patched copies of `core_src/*.py` under the original file names, so **line-coverage tools mis-attribute lines in `core_src`**. Several Pocket functions are also replaced at runtime by lambdas in `native/port.py` (e.g. `c3_region`, `c3_escape_effort`, `c3_withhold`). A function absent from the profile is therefore not proof that its behaviour is absent. Each item below was checked by reading the replacement as well.
- Line numbers refer to the unpatched files at `0eeb037a0`.
- Status: **CONFIRMED** = established by code reading and, where stated, the profiled game; **CHECK** = suspected, needs Codex measurement in C0.

## Register

### BM-01 Gaze locked to travel direction (CONFIRMED; in RB-3.53)
- What: an athlete's vision cone is centred on `facing`, and `facing` is set to the velocity direction only above 0.3 m/s and kept on a stop. No head, no gaze, no turning to look. Outside the cone only the Awareness radius senses.
- Code: `core_src/match.py:1365` (active contact-integrated path) and `:797` (legacy path), `if p.speed>.3:p.facing=unit(p.vx,p.vy)`; `native/port.py:310–323` cone test on `p.facing`, comment "PLACEHOLDER sensor".
- Evidence: RB-3.52: 308 of 364 untouched 60 m+ goals had no Keeper ball belief; 345 with the Keeper facing his own net.
- Canon: B1 rulings (Nov 7) "attention-dependent tracking is allowed"; Vision sets cone size, Awareness radar size (Oct 31).
- CX: REBUILD (perception, body state carries gaze separate from torso and travel).

### BM-02 Throw direction independent of the body (CONFIRMED)
- What: release delay and achievable speed do not depend on where the thrower faces. A player sprinting away can release a full-power throw straight behind him with the same delay as one in front.
- Code: `native/cognition_rb3.py:224–231` `release_time_s` (own release ms = 250 × (1.35 − 0.5 × ball_handling), see `native/prism_lab.py:223`); `native/port.py:701–712` launch from ball position to aim, no facing term; the only angular check is `angle>60` against the wind-up velocity (`:714`), not against the body.
- Canon: throwing is a whole-body chain (Oct 29); carry-to-throw transition is a cost (Oct 29).
- CX: REBUILD (throw kinematics relative to torso; release arc limits; turning to throw costs time).

### BM-03 Thrower's own velocity ignored (CONFIRMED)
- What: the ball's launch velocity is solved in the ground frame and capped by max throw speed in that frame. Physically the ball leaves at body velocity + release velocity relative to the body. A runner at 40 m/s with a 134 m/s arm can throw about 174 m/s forward but only about 94 m/s backward; the engine gives both 134.
- Code: `native/port.py:704–710` (`release_speed=min(i.speed, p.native_max_throw_speed)`, `launch_for(origin, aim, release_speed, …)`; no `p.vx, p.vy` term).
- Consequence: backward pitches while sprinting cost nothing physically (hot-potato fuel); forward throws on the run gain nothing.
- CX: REBUILD (ball physics in the thrower's frame).

### BM-04 Catching independent of the body (CONFIRMED)
- What: the catch model knows skill, miss distance, mass and flags, not body orientation or which hands can reach. Over-the-shoulder and behind-the-back catches are as secure as chest-high in front once in position.
- Code: `native/ladder.py:29` `catch_capacity(skill, miss, mass, flags)`; no `facing` in throw or catch code (grep).
- Canon: one catch model for everyone, shared with Keepers (Nov 4).
- CX: REBUILD (catch zones by hand reach relative to torso; seen versus unseen ball).

### BM-05 No backpedal or side-shuffle (CONFIRMED)
- What: body heading always equals travel direction (BM-01 lines). A defender giving ground must turn his back. Locomotion limits (`c3_desired`, `core_src/match.py:1204`) act on the velocity vector only; there is no gait that faces one way and moves another.
- CX: NEW (locomotion modes: run, backpedal, shuffle, each with its own speed and transition costs from ratings).

### BM-06 Speeds scaled to Beastball, accelerations not (CONFIRMED; owner rulings 16 Dec 2026)
- **Owner ruling (16 Dec 2026, evening):** Deceleration is its own rating, independent of Acceleration and Agility (supersedes the 16 Nov ruling that braking comes from Agility). The physical set is Speed, Acceleration, Deceleration and Agility (turning), all independent and all scaled with speed.
- What: top speed is 44.7 m/s × Speed (Nov 15 canon). Acceleration 12.5 × rating, braking 16.875 × Agility, lateral (turning) 16.25 × Agility, all m/s² with `traction_scale` 1.0 (`native/roster.py:55–64`, `native/rulebook/config.py:94`). Lateral acceleration is a constant, so turning radius = v²/a:

  | Agility | Lateral m/s² | Radius at 20 m/s | Radius at 40 m/s |
  |---|---:|---:|---:|
  | 0.60 | 9.8 | 41 m | 164 m |
  | 0.70 | 11.4 | 35 m | 141 m |
  | 0.80 | 13.0 | 31 m | 123 m |
  | 1.00 | 16.3 | 25 m | 99 m |

  An average athlete at 40 m/s cannot turn inside the 100 m field and needs about 68 m to stop (braking 11.8 m/s²). Speeds are about 4.5x human; braking and turning are about 1x human, so stopping and turning distances are about 20x human.
- Canon: Oct 28 "cuts must be fluid at speed; traction and lateral standards may be raised"; Oct (physical rulings) acceleration, turning and braking built relative to running speed; Nov 15 "today's acceleration model stays for now, tested after the attribute step"; Oct 30 cat-and-mouse (speed vs agility).
- Consequence (hypothesis): carriers cannot evade at speed, which pushes decisions toward passing.
- **Owner ruling (16 Dec 2026):** acceleration, braking and turning scale with speed, in general. Individual ratings must be able to produce a player with high top speed who is slow to accelerate and decelerate, a player who changes speed efficiently without much top end, and everything in between. Design consequence: magnitudes are set relative to top speed (so time to reach speed, stopping and turning are on a Beastball scale, not a human one), while Speed, Acceleration and Agility (braking and turning, Nov 16 canon) stay independent ratings. Numbers to be set by lab against the cat-and-mouse principle (Oct 30) and the 100 m field. Supersedes the Nov 15 "today's acceleration model stays for now" for the CX build.
- CX: REBUILD (locomotion standard) under the ruling above.

### BM-07 Field players never jump except to hurdle (CONFIRMED)
- What: the only field-player vertical impulse is the hurdle (`native/prism_motion.py:12, 23`, `HURDLE_JUMP_FRACTION=.36`). Catches, swats, contested balls and shot blocks happen at standing reach. Only Keepers launch (`native/port.py:833–848`, `b1/emergence_intents.py:253 plan_keeper_motor`). Legacy `update_keepers_jump` is not called.
- Canon: one airborne-contest system for catches, swats, jump balls, juggled-ball contests and shot blocks (Oct 29).
- CX: NEW (jumping and the shared airborne contest; part of the vertical game).

### BM-08 Diving is a Keeper-only motor (CONFIRMED; principle conflict)
- What: dive, push-off, extension and launch constants exist only for Keepers (`core_src/match.py:10–11, 31–32`: `keeper_pushoff_frac .4`, `keeper_extension_frac .3`, `keeper_dive_hand_frac .3`, `keeper_dive_time_s .25`, `keeper_launch_min_s .1`, …). No field player can dive for a ball.
- Canon: no position-only constants; Keeper planting approved only as a universal athlete property (Nov 26).
- Partly universalised already: FINAL5's `universal_set_speed` and `universal_unset` switches (see FIXED_NUMBERS_AUDIT FN-06).
- CX: REBUILD (dive and lunge as universal motor options scaled by ratings; Keepers use the same model).

### BM-09 Carry poses absent (CONFIRMED)
- What: postures in the engine are `upright`, `airborne`, `grounded` (and slide). The canon poses Exposed, Tucked, Braced, Loaded, Extended exist only in the unused anatomy module (`beastball_anatomy.py:12`). Their effects are approximated: release delay from ball handling (BM-02) and a 0.35 strip multiplier when the carrier's contact intent is `brace` (`native/substrate.py` contact_layer patch).
- Canon: carry poses and transitions (Oct 29); juke needs Extended from Loaded, spin needs at least Exposed, stiff-arm excludes Braced (Oct 31).
- CX: NEW (pose state machine with transition times; security, throw readiness and evasion depend on it).

### BM-10 Limb and anatomy system unused (CONFIRMED)
- What: `beastball_anatomy.py` (v0.1, 10 parts: head, torso, both arms, hands, legs, feet; `build(…, ball_hand, ball_pose, head_yaw, …)`), `beastball_anatomy_v02.py`–`v04.py` (force-bearing grips, held-ball retention, `GripConfig` 950 N traction, 1200 N rupture) are not imported by `native/`, `core_src/` or `b1/` and do not run in a match (profiled game). Contact uses a two-region hold model (upper / lower) chosen by the defender's cognition (`native/port.py:214–219`), bodies are discs with a planar reach "a declared limit, not anatomy" (`core_src/match.py`, comment in `c3_region`).
- Canon: holds split by the 10 anatomy parts (arm pin hurts throws, leg pin hurts kicks) (Oct 29); high wrap pins the arms (early contact rulings; implemented coarsely as upper-region restraint `arm_pin_grip .5`).
- CX: REBUILD from the anatomy module's design (it is the closest existing source), not from the two-region kernel.

### BM-11 Locomotion and physical-standard libraries unused (CONFIRMED)
- What: `beastball_locomotion_v31…v37.py`, `beastball_unified_locomotion_v30.py`, `beastball_physical_standard_v1…v20.py`, `locomotion_bridge_v1.py`, `throwing_v1.py`, `body_requirements_v34.py`, `cut_standard_options.py` are not imported by the engine. Active motion is the frozen Pocket kernel (`core_src/match.py`, `c3_desired` / `c3_move` / `c4b_*` gait) patched by `native/substrate.py`.
- Note: the active gait (`c4b_step`, `c4b_plant`, `c4b_lift`; foot planting) does run (about 630 k `c4b_step` calls per game).
- CX: C0 must compare each unused standard with the active kernel and record which carries the owner's physical canon (Oct 27 "physical standards", v3.2 acceleration profile accepted Oct 28).

### BM-12 Contact legality and blindside avoidance use travel heading (CONFIRMED; dependency)
- What: "from behind" for legality (`core_src/match.py:1337`) and the blindside-avoidance controller (`:1242` in `c3_desired`) read `q.facing`, which is travel direction. Once gaze is separated (RB-3.53) these must read torso heading, not gaze. With no backpedal (BM-05), a retreating player always presents his back.
- CX: REBUILD with the body state (torso heading as the legal reference).

### BM-13 Body turns instantly to its velocity (CONFIRMED; minor)
- What: `facing` snaps to the velocity direction each step above 0.3 m/s. Velocity itself changes within the limits of BM-06, so the effect is small, but there is no torso rotation rate.
- CX: REBUILD with BM-01 and BM-05.

### BM-14 Vertical leap on a human scale (CHECK)
- What: jump height = 1.3 m × Jump rating (`native/roster.py:255`), about 0.9 m at 0.70, while speed is 4.5x human. Whether vertical ability should scale with the rest of the Beastball body is an owner question for the vertical game.
- CX: decide with BM-06 and BM-07.

### BM-15 Hand and release heights fixed by body, not by action (CHECK)
- What: release origin is the ball position or `p.hand_height` for restarts (`native/port.py:701–702`); there is no overhead, sidearm or underhand release height, and no jump release. Codex to confirm all release-height sources in C0.
- CX: NEW with the vertical game (release point is a choice within anatomy).

## Resolved or not abnormal (for the record)
- Off-ball 0.88 speed cap in the Pocket kernel is patched out (`native/substrate.py`, `top=p.a.maximum_speed*(.70+.30*p.fatigue)`).
- The legacy 9 m/s speed ceiling near opponents (`core_src/match.py:775–778`) is in `move_players`, which returns to `c3_move` when C3 is on; `c3_desired` states "No speed ceiling near opponents".
- Keeper-only rating overrides (`core_src/match.py:62`) are in the old Pocket mode and are overwritten by roster ratings in native runs.
- Body sizes, reach (0.529 × height) and mass come from the roster.

## Requests to Codex for CX-1 C0
1. Use this register as the starting point of CLASSIFY.md for body and motion; add any item it misses.
2. For BM-11, a table: each unused standard or library, what it defines, and whether its numbers match the active kernel.
3. Measure BM-06 in matches: distribution of player speeds, turning radii and stopping distances actually used, and how often a carrier at speed is caught because he could not turn.
4. Confirm BM-15 release-height sources.
