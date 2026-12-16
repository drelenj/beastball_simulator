CX-1 (final, 16 Dec 2026) — Beastball engine in C++, built toward the ideal sport: C0 reference and classification, C1 foundation

SUPERSEDES both earlier CX-1 blocks. CX is not a port of the Python build.

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches (this track: codex/cx-1). Every report starts with an OWNER BRIEFING in plain English (1 accomplished, 2 what the engine can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action), then the evidence. Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly; only DreLen ACCEPTS.
Standing principles: internal realism; any physical or cognitive ability applies to all athletes scaled by ability; no position-only or role-only constants; ratings are the only knobs for athlete performance; decision ratings measure QUALITY (error width 0.75 x (1 − r)), never preference; cognition reads beliefs only; athletes never see hidden truth. This track changes no Python behaviour and no existing reference.

OWNER DIRECTION (15–16 Dec 2026)
1. Beastball moves to a compiled engine. C++ owns the headless core (physics, ball flight, contact, perception, cognition, rules, coaching decisions, match execution). C# later owns the management game, coaching interface, league operations, visualizer and replay. Python remains the research environment.
2. CX builds toward the ideal sport, not a copy of the Python build. Parts of Python are proven, parts underdeveloped (notably the vertical game: humming line drives and arcing passes and shots), parts carry arbitrary restrictions (the autonomy audit). CX calibrates the game to the ideal with the functions that already exist, then refines.
3. Calibration to the ideal happens in the compiled engine, where many games are cheap.
4. A tendency layer (player and coach weights on decision values) is built as plumbing in CX-1's state model, with everyone flat. It is filled last.

WHAT PYTHON IS TO CX
- A record of what has been tried and measured, and the source of proven mechanisms.
- An oracle only for subsystems classified KEEP: there, C++ must match Python, so a difference is a conversion bug.
- A comparison baseline, never the target, for REBUILD and NEW subsystems: C++ is accepted against the ideal spec and its acceptance tests, and every difference from Python is reported as intended.

THE LEAD'S PRE-BUILD AUDIT (branch claude/hp002-audit, folder audit/native/cx/)
The lead has audited the whole Python engine against canon and the standing principles. Each register lists findings with code references, evidence, a proposed class and requests to you. Read them before C0(c); they are your starting classification, not a substitute for your own check.
| Register | Items | Subject |
|---|---|---|
| BODY_MOTION_AUDIT.md (+ never_called_FINAL5_K10.txt) | BM-01..15 | gaze, facing, turning, backpedal, jumps, dives, carry poses, unused anatomy and locomotion libraries, accelerations |
| RATINGS_AUDIT.md (+ ratings_consumers.json) | RT-01..10 | which ratings drive what, dead and flattened ratings |
| FIXED_NUMBERS_AUDIT.md (+ fixed_numbers_inventory.csv, 399 rows; patched_core_FINAL5/) | FN-00..11 | every fixed number on the active path, grip forces, traction, catch capacity, ball specs, placeholders |
| PERCEPTION_MEMORY_AUDIT.md | PM-01..10 | sighting, velocity estimates, eye height, occlusion, memory, knowledge of others |
| BALL_THROW_CATCH_AUDIT.md | BT-01..11 | trajectory family, pass and shot speeds, error model, catch readiness, reach, bounces, dribble removal |
| CONTACT_AUDIT.md | CN-01..14 | contact location, forces, grip loss, strips, hit stick, balance, tackle counting |
| KEEPER_ARCHER_AUDIT.md | KA-01..14 | Keeper positioning and motor, Archer aim and accuracy, freeze and immunity |
| RULES_REFEREE_AUDIT.md | RR-00..08 | rule layers, freeze and immunity timing (no defect), dead config fields, conformance table, rules for you to map |
| COACHING_ATLAS_AUDIT.md | AT-01..12 | play calls, coach ratings, adaptive coach, timeouts, challenges, rotation, playbooks |
Important for reading the code: native/substrate.py text-patches core_src/*.py and compiles the result under the original file names, then native/rules.py, native/port.py and native/rulebook/* replace methods at runtime. Audit the patched source (captured from a FINAL5 build in audit/native/cx/patched_core_FINAL5/*.py.txt) and the final runtime methods, never core_src/ as written. Line coverage of core_src/ is unreliable for the same reason. Do not run Python from inside the patched folder (its types.py shadows the standard library); use python3 -I from elsewhere. Match rosters load from ratings-0.4-k10.xlsx with load_nbl_workbook(..., technical='explicit'); the default 'ovr' flattens ratings.

THE RULEBOOK
BEASTBALL_RULEBOOK.md (version 1.1, 16 Dec 2026, repo root on claude/hp002-audit) is the sport's single rules source: the owner's ratified Rulebook Draft 1.0 (original PDF in rulebook_source/) with every later ruling folded in, a change log, and in section 13 the table of rule numbers. The engine's rules file is built from that table and nothing else. Where the Python engine disagrees with the rulebook, the rulebook wins; report each difference in RULES_MAP.md.

OWNER RULINGS THAT BIND CX (all recorded in the registers and the rulebook)
1. Body and motion: top speed, acceleration and deceleration, and agility are independent ratings; accelerations scale with speed like speeds do (BM-06).
2. Timing: reaction, perceptual latency and decision cadence scale with speed; athletes think faster and more often (FN-01).
3. Catching scales human physics to Beastball (FN-03). Keepers catch with the Catching rating (RT-09).
4. The ball's weight and size are whatever fits the best throwing mechanics, set by a throw lab (FN-04).
5. Breaking free in a hold is Strength, Balance and physics (RT).
6. Reflex is the late motor rating; Instinct is inference (RT).
7. Knowledge of others: each athlete holds a belief about every other athlete's abilities as an estimate plus uncertainty. Teammates start from a confident read (practice); opponents from league sense and visible build; both update in game from observed events, with Instinct setting the learning rate (PM-06).
8. There is no dribble in Beastball. Remove every dribble rule and mechanism (BT-10, RR-04).
9. A ball released within 3 m of the goal that scores is a carry goal worth 7 (RR-05), as is a carried ball breaking the plane in the mouth.
10. Tendencies are a later layer; CX-1 builds the plumbing with everyone flat.
11. Tip-ins: a teammate may tip or redirect a shot; the goal is valued from the last offensive touch, as a pass; defensive touches never change the value (BT-08, rulebook 5).
12. Rulebook answers (16 Dec): the 4-point band stays; line rule at least 4 set including the snapper; 3 freeze points per overtime period; the ball is the present default (0.215 m, 0.40 kg, rb321 material) until the throw lab reports; gameday roster 22.

OPEN OWNER QUESTIONS (do not decide these; keep them configurable and flag them)
- KA-07: the Ala Keeper's listed 11.41 ft and 568 kg.
- RB-3.52: the long-shot conversion target (the 4-point band itself is confirmed, rulebook 5).
- AT: which restarts carry a coach's call (scrimmages only, or also toss-ins and period starts); whether coaches are rated people on the roster.

REFERENCE
The Python reference is codex/rb-3-52 @ 0eeb037a0207de4a69d38304564e91da8fd63805, default config FINAL5_K10 (FINAL4 + read_staging_stride; accepted by the owner). Lead-verified replays, Garvian Guardians vs Ala Apex seed 1: FINAL5_K10 68–141; FINAL4_K10_ATLAS_EB7 124–154; FINAL4_K10_PC7 83–106. Lead profile of one full FINAL5_K10 seed-1 game under cProfile: about 1.08 billion Python function calls, 562 s with profiler overhead. Owner profile (RB-3-50c, PC7, first 500 steps): 4,227 decisions; 17.8 million calls; 5.15 s unprofiled; full games 31,500–33,500 steps, about 5–6 min each; time share perception and sensory capture 31%, cognition 30%, physics 23%, observation construction 12%, orchestration 4%.

TASK C0 — Reference freeze, active path, classification
a) Tag 0eeb037a0207de4a69d38304564e91da8fd63805 as ref/rb-3-52 (annotated). Confirm the three replays above (score, trace_hash, state_hash, config_digest).
b) Active path. Run FINAL5_K10 (the default match) and FINAL4_K10_ATLAS_EB7 (the same engine with ATLAS play calling), Garvian–Ala seeds 1–2 each. Measure execution by code object (sys.setprofile or sys.monitoring keyed on co_filename, co_name, co_firstlineno), so patched and runtime-installed functions are attributed correctly. Write audit/native/cx/ACTIVE_PATH.md: every function executed, grouped by subsystem (locomotion and body; ball flight and material; catch and transfer; contact and blocking; fatigue and rotation; perception and memory; observation construction; cognition by path; rules and referee; restarts; coaching and ATLAS; orchestration; substrate patches), with call counts and the switches that select it. Compare with the lead's never_called_FINAL5_K10.txt and explain any difference. Non-test code that neither config executes is not carried over.
c) Classification, audit/native/cx/CLASSIFY.md. For each subsystem and each major mechanism, propose one of:
   KEEP — proven and consistent with canon; carried over with Python parity.
   REBUILD — exists but underdeveloped, restricted or inconsistent with the standing principles; rebuilt to the ideal spec; Python is comparison only. Every autonomy audit item (audit/native/atlas/designer_audit_v1/Reviewed-findings.csv on claude/hp002-audit) belongs here unless you show it is a rule or a physical limit.
   NEW — not in Python or only as a stub; built from the spec.
   Take every register item in the table above, agree or disagree with the lead's proposed class with evidence, and answer each register's requests to Codex in CLASSIFY.md or the files they name (RULES_MAP.md for RR). Known REBUILD or NEW from the owner: the vertical game (deliberate line-drive and arcing throws for passes and shots, lobs over a defender, release height and angle as real choices); player menus and decision restrictions (autonomy audit); one airborne-contest system shared by catches, swats, jump balls and shot blocks (canon, Oct 2026); separate gaze, torso and travel headings with rated turn rates; the anatomy and limb model; coach decisions (AT).
   Give the evidence for each (tests, soaks, lab results, audit items, canon). The lead reviews; DreLen rules only where canon is involved.
d) Reproduce the owner profile on the soak runner and locally (same 500 steps and metrics, plus the top 40 functions by cumulative time), and one full FINAL5_K10 game (wall time, steps and decisions per second).

TASK C1 — Foundation
a) Layout: engine/ (C++20, CMake, no third-party runtime dependencies), engine/python (pybind11 bindings, build-time only, so Python tools and soaks can drive the engine), engine/capi (plain C ABI header for later C#: create match, step, snapshot, load snapshot, hash, destroy as stubs). Headless library and a CLI.
b) State model, 3D-first, carrying everything the registers and rulings require, even where CX-1 does not yet simulate it:
   - Body: standing height, reach height, hand heights, centre-of-mass height, eye height from anatomy (PM-02), mass; limb segments (the anatomy model, BM-10); jump state (takeoff, airborne, landing) and vertical velocity; separate travel, torso and gaze headings with their angular rates (BM-01, BM-13); carry pose (BM-09); balance state (CN).
   - Ratings: the full rating set with independent Speed, Acceleration and Agility (BM-06); no rating flattened at load (RT-01).
   - Beliefs: per athlete, a belief about every other athlete's abilities as estimate plus uncertainty (ruling 7), alongside the existing beliefs about positions and the ball.
   - Ball: full 3D position and velocity with the ball material (drag, bounce, roll); ball mass and size as parameters set by the throw lab (ruling 4). A throw is parameterised by release point (including height), speed and elevation, not distance alone. Ball shape affects handling, not flight; no spin effect unless the owner adds it.
   - Field: goal in 3D (semicircle radius 3 m front view, quadrant side view, depth 3 m), Keeper Zone 20 m, Archer platform height and setback, as canon.
   - Rules: every rule number in one rules data file built from BEASTBALL_RULEBOOK.md section 13 (RR-00, RR-01), not in code; one value per rule.
   - Coaching: a coach per team with a public-state input and a call output (AT-12 boundary), coach ratings and tendency weights as plumbing, all flat.
   - Tendencies: player and coach weight tables on decision values, all flat (ruling 10).
c) Float policy: IEEE-754 double; no -ffast-math; -ffp-contract=off. Document where bit-exact parity with CPython is expected (arithmetic, sqrt, the RNG) and where only a tolerance is possible (transcendentals across libm versions).
d) Deterministic randomness: reproduce CPython's random.Random exactly (MT19937, int seeding and str seeding as CPython 3 does it, since ATLAS and others seed with strings such as 'beastball/atlas/1/{seed}/{team}'; random() and every derived method the active path uses, per named stream). 10^6 draws per used method, bit-identical; state round-trips.
e) Snapshots: one canonical snapshot format read and written by Python and C++. A Python snapshot round-trips byte-identical and its C++ hash equals Python's state_hash. Harvest 100 snapshots from the C0 games (live play, restarts, snap-40, contact, loose ball, airborne ball, a freeze, a play call). New state fields with no Python counterpart (b) are written with defined defaults and excluded from the Python hash comparison, and listed.
f) Verification harness with two modes, used by every later phase:
   PARITY (KEEP): run one subsystem function in Python and C++ from the same snapshot inputs; compare field by field; report the first divergence with full input.
   SPEC (REBUILD, NEW): a registry of acceptance tests written from the ideal spec, independent of Python: physical laws (energy, momentum, projectile flight against the material model), rule outcomes from the rules file, and lab scenarios. Python's result on the same scenario is recorded beside each test as comparison, not as a pass condition.
   Prove both modes end to end: PARITY on one KEEP function (e.g. one player's movement integrator) over the 100 snapshots; SPEC on one throw-lab scenario (a ball launched at a given release height, speed and elevation lands where the material model says, within the step tolerance), with the Python value logged; and SPEC on one rule from the rulebook (a freeze holds 5 s and immunity ends 15 s after the hit, rulebook 9.3), with Python's value logged.
g) Benchmark harness: steps per second and per-subsystem time, Python vs C++ on the same snapshots, recorded per commit in audit/native/cx/BENCH.md.
h) CI: build, C++ tests, both harness modes in GitHub Actions on every push to codex/cx-*. Existing Python suite and soak workflow untouched.

NOT IN THIS BLOCK
No subsystem port or rebuild beyond the proof cases. No Python behaviour change (rulebook differences such as the dribble are fixed in CX, not in Python). No C# code. No calibration yet. The ideal spec (canon, measurable targets for the ideal game, the vertical game, acceptance tests per REBUILD and NEW item) is being written by the lead with the owner from these registers; CX-2 onward build against it. Do not carry any audit restriction into C++ structures, even as a default.

GATES
a) Python full suite unchanged and passing; all existing references unchanged; b) ref/rb-3-52 tag pushed and the three replays confirmed; c) ACTIVE_PATH.md, CLASSIFY.md with evidence per item and an answer to every register request, RULES_MAP.md, profile tables; d) RNG parity bit-identical, including str seeding; e) 100 snapshots round-trip with matching state_hash; f) PARITY proof green on all 100 snapshots; both SPEC proofs green with the Python comparison logged; g) CI green; h) Linux build and harness; state whether Windows builds (needed for C#).

DELIVERY
Push codex/cx-1 with a checkpoint: gate table; ACTIVE_PATH summary (functions per subsystem); CLASSIFY table (KEEP / REBUILD / NEW counts and size per subsystem, items where you disagree with the lead marked); the register answers; profile tables; float-policy decisions; the state model spec with every field from C1(b) and its source register; and a proposed CX-2 order. Facts first; proposals in their own section.
