CX-1 (revised) — Beastball engine in C++: built toward the ideal sport. C0 classification and C1 foundation

SUPERSEDES the first CX-1 block. CX is not a port of the Python build.

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches (this track: codex/cx-1). OWNER BRIEFING first (1 accomplished, 2 what the engine can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly.
Standing principles: internal realism; any physical or cognitive ability applies to all athletes scaled by ability; no position-only or role-only constants; ratings are the only knobs for athlete performance; decision ratings measure QUALITY; cognition reads beliefs only; athletes never see hidden truth. This track changes no Python behaviour and no existing reference.

OWNER DIRECTION (15 Dec 2026)
1. Beastball moves to a compiled engine. C++ owns the headless core (physics, ball flight, contact, perception, cognition, rules, match execution). C# later owns the management game, coaching interface, league operations, visualizer and replay. Python remains the research environment.
2. CX builds toward the ideal sport, not a copy of the Python build. The Python build has been R&D for the form of Beastball simulation; parts of it are proven, parts are underdeveloped (notably the vertical game: humming and arcing passes and shots), and parts carry arbitrary restrictions (the autonomy audit). CX is the chance to calibrate the game to the ideal with the functions that already exist, then refine further.
3. Calibration to the ideal happens in the compiled engine, where many games are cheap.

WHAT PYTHON IS TO CX
- A record of what has been tried and measured, and the source of proven mechanisms.
- An oracle only for subsystems classified KEEP (below): there, C++ must match Python, so a difference is a conversion bug.
- A comparison baseline, never the target, for REBUILD and NEW subsystems: there, C++ is accepted against the ideal spec and its acceptance tests, and every difference from Python is reported as intended.

OWNER PROFILE (RB-3-50c, PC7, Garvian Guardians vs Ala Apex, first 500 steps, owner's machine)
4,227 player decisions; 17.8 million Python function calls; 5.15 s without profiler; full games 31,500–33,500 steps, about 5–6 min per game. Time share: perception and sensory capture 31%, cognition 30%, physics 23%, observation construction 12%, orchestration 4%.

TASK C0 — Reference freeze, active path, classification
a) Tag 1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce as ref/rb-3-50c (annotated).
b) Active path: run FINAL4_K10, FINAL4_K10_PC7 and FINAL4_K10_ATLAS_EB6, Garvian–Ala seeds 1–2 each, under line coverage. Write audit/native/cx/ACTIVE_PATH.md: every module and function executed, executed vs total lines, grouped by subsystem (locomotion and body, ball flight and material, catch and transfer, contact and blocking, fatigue and rotation, perception and memory, observation construction, cognition by path, rules and referee, restarts, ATLAS, orchestration, runtime patches in substrate.py), and the switches that select each. List non-test code that none of these configs executes; it is not carried over.
c) Classification proposal, audit/native/cx/CLASSIFY.md. For each subsystem and each major mechanism within it, propose one of:
   KEEP — proven and consistent with canon; carried over with Python parity.
   REBUILD — exists but underdeveloped, restricted or inconsistent with the standing principles; rebuilt to the ideal spec; Python is comparison only. Every item in the autonomy audit register (audit/native/atlas/designer_audit_v1/Reviewed-findings.csv on claude/hp002-audit) belongs here unless you show it is a rule or a physical limit.
   NEW — not in Python or only as a stub; built from the spec.
   Start body and motion from the lead's register audit/native/cx/BODY_MOTION_AUDIT.md on claude/hp002-audit (BM-01 to BM-15, with code references, evidence and proposed class), and answer its four requests to Codex.
   Start fixed numbers from audit/native/cx/FIXED_NUMBERS_AUDIT.md (FN-00 to FN-11, inventory CSV, and the patched kernel source captured from a FINAL5 build in audit/native/cx/patched_core_FINAL5/); audit the patched source and runtime replacements, never core_src/ as written. Owner rulings recorded there (16 Dec): reaction, perceptual latency and decision cadence scale with speed (faster, more frequent thinking); catching scales human physics to Beastball; the ball's weight and size are set by what fits the best throwing mechanics (throw lab).
   Start rules from audit/native/cx/RULES_REFEREE_AUDIT.md (RR-00 to RR-08) and answer its three requests.
   Start Keeper and Archer from audit/native/cx/KEEPER_ARCHER_AUDIT.md (KA-01 to KA-14) and answer its three requests.
   Start contact and tackling from audit/native/cx/CONTACT_AUDIT.md (CN-01 to CN-14) and answer its four requests.
   Start ball, throwing and catching from audit/native/cx/BALL_THROW_CATCH_AUDIT.md (BT-01 to BT-11) and answer its three requests. Owner rulings (16 Dec): no dribble in the sport (BT-10); athletes hold beliefs about others' abilities as estimate plus uncertainty, teammates starting with a confident read from practice, opponents from league sense and visible build, updated in game from observed events (PM-06); the state model carries these per-athlete beliefs.
   Start perception and memory from audit/native/cx/PERCEPTION_MEMORY_AUDIT.md (PM-01 to PM-10) and answer its three requests.
   Start ratings from audit/native/cx/RATINGS_AUDIT.md (RT-01 to RT-10) and answer its three requests. Owner rulings recorded there (16 Dec): breaking free in a hold is Strength, Balance and physics; Reflex is the late motor rating and Instinct is inference; Keepers catch with Catching; decision ratings are quality only, and a separate tendency layer (player and coach weights on decision values) is built as plumbing with everyone starting flat.
   Give the evidence for each (tests, soaks, lab results, audit items, canon). The lead reviews; DreLen rules only where canon is involved. Known REBUILD or NEW from the owner: the vertical game (deliberate flat line-drive "humming" throws and arcing throws for passes and shots, lobs over a defender, release height and angle as real choices; at present launch_for solves only the flatter root at one requested speed and the only alternative is one fixed "loft" option); player menus and decision restrictions (audit); one airborne-contest system shared by catches, swats, jump balls and shot blocks (canon, Oct 2026).
d) Reproduce the owner profile on the soak runner and locally (same 500 steps and metrics, plus top 40 functions by cumulative time), and one full game each of FINAL4_K10 and PC7 (wall time, steps and decisions per second).

TASK C1 — Foundation
a) Layout: engine/ (C++20, CMake, no third-party runtime dependencies), engine/python (pybind11 bindings, build-time only, so Python tools and soaks can drive the engine), engine/capi (plain C ABI header for later C# use; stub entry points: create match, step, snapshot, load snapshot, hash, destroy). Headless library and a CLI.
b) 3D-first state model. Every body has vertical extent: standing height, reach height, hand heights, centre of mass height, jump state (takeoff, airborne, landing) and the body's vertical velocity. The ball state is full 3D position and velocity with the canonical ball material (drag, bounce, roll). A throw is parameterised by release point (including height), speed and elevation, not by distance alone. Per canon the ball's shape affects handling, not flight; no spin effect on flight unless the owner adds it. Goal geometry in 3D (semicircle radius 3 m front view, quadrant side view), Keeper Zone, Archer platform height and setback, as canon.
c) Float policy: IEEE-754 double; no -ffast-math; -ffp-contract=off. Document where bit-exact parity with CPython is expected (arithmetic, sqrt, deterministic RNG) and where only a tolerance is possible (transcendentals across libm versions).
d) Deterministic randomness: reproduce CPython's random.Random exactly (MT19937, int seeding, random() and every derived method the active path uses, per named stream). 10^6 draws per used method, bit-identical; state round-trips. Needed so KEEP subsystems can be checked exactly.
e) Snapshots: one canonical snapshot format read and written by Python and C++. A Python snapshot round-trips byte-identical and its C++ hash equals Python's state_hash. Harvest 100 snapshots from the C0 games (live play, restarts, snap-40, contact, loose ball, airborne ball).
f) Verification harness with two modes, used by every later phase:
   PARITY (KEEP): run one subsystem function in Python and C++ from the same snapshot inputs; compare field by field; report the first divergence with full input.
   SPEC (REBUILD, NEW): a registry of acceptance tests written from the ideal spec, independent of Python: physical laws (energy, momentum, projectile flight against the material model), rule outcomes, and lab scenarios. Python's result on the same scenario is recorded beside each test as comparison, not as a pass condition.
   Prove both modes end to end: PARITY on one KEEP function (e.g. one player's movement integrator) over the 100 snapshots; SPEC on one throw-lab scenario (e.g. a ball launched at a given speed and elevation lands where the material model says, within the step tolerance), with the Python value logged.
g) Benchmark harness: steps per second and per-subsystem time, Python vs C++ on the same snapshots, recorded per commit in audit/native/cx/BENCH.md.
h) CI: build, C++ tests, both harness modes in GitHub Actions on every push to codex/cx-*. Existing Python suite and soak workflow untouched.

NOT IN THIS BLOCK
No subsystem port or rebuild beyond the two proof cases. No Python behaviour change. No C# code. No calibration yet. The ideal spec (canon, measurable targets for the ideal game, the vertical game, and acceptance tests per REBUILD and NEW item) is being written by the lead with the owner; CX-2 onward build against it. Do not carry any audit restriction into C++ structures, even as a default.

GATES
a) Python full suite unchanged and passing; all existing references unchanged; b) ref/rb-3-50c tag pushed; c) ACTIVE_PATH.md, CLASSIFY.md with evidence per item, profile tables; d) RNG parity bit-identical; e) 100 snapshots round-trip with matching state_hash; f) PARITY proof green on all 100 snapshots; SPEC proof green with the Python comparison logged; g) CI green; h) Linux build and harness; state whether Windows builds (needed for C#).

DELIVERY
Push codex/cx-1 with checkpoint: gate table, ACTIVE_PATH summary (lines and functions per subsystem), CLASSIFY table (KEEP / REBUILD / NEW counts and size per subsystem, contested items marked), profile tables, float-policy decisions, snapshot and state model spec including the vertical fields, and a proposed CX-2 order. Facts first; proposals in their own section.
