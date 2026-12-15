CX-1 — Compiled engine: C0 reference freeze and C1 foundation (C++ core, parity harness, benchmark)

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches (this track: codex/cx-1). OWNER BRIEFING first (1 accomplished, 2 what the engine can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly.
This is a separate track from the RB blocks. It changes no Python behaviour and no existing reference.

OWNER DIRECTION (15 Dec 2026)
Beastball moves to a compiled engine. C++ owns the core simulation (physics, perception, cognition, contact, ball flight, rules, match execution) and runs headless. C# will own the management game, coaching interface, league operations, visualizer and replay (later; not in this block). Python stays as the research environment and behavioural reference (experiments, statistics, calibration, automated tests). Phases: C0 freeze reference; C1 architecture, deterministic randomness, state serialization, benchmarking; C2 physics, ball flight, contact, collision; C3 perception, sensory memory, reaction, belief; C4 PRISM cognition, rules, ATLAS, full match; C5 capability-based decisions (autonomy audit); C6 C# application. Each ported subsystem is benchmarked and checked against Python before the next. Arbitrary decision restrictions are not carried into the permanent architecture; a compatibility mode exists only to separate conversion bugs from intentional changes.

OWNER PROFILE (RB-3-50c, PC7, Garvian Guardians vs Ala Apex, first 500 steps, owner's machine)
4,227 player decisions; 17.8 million Python function calls; 5.15 s without profiler; full games record 31,500–33,500 steps, so an estimated 5–6 min per game. Time share: perception and sensory capture 31%, cognition 30%, physics 23%, observation construction 12%, orchestration 4%.

TASK C0 — Reference freeze and active-path inventory
a) Tag 1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce as ref/rb-3-50c (annotated). It is the Python reference for C1–C3.
b) Active path: run FINAL4_K10, FINAL4_K10_PC7 and FINAL4_K10_ATLAS_EB6, Garvian–Ala seeds 1–2 each, under line coverage. Write audit/native/cx/ACTIVE_PATH.md: every module and function executed, line counts executed vs total, grouped by subsystem (physics, ball flight, contact, perception, observation, cognition by path, rules, ATLAS, orchestration, patches in substrate.py), and the switches that select each. List the non-test code under native, native/rulebook, native/emergence, core_src and b1 that none of these configs executes. Only the active path is ported. The owner's designer audit inventory (audit/native/atlas/designer_audit_v1/inventory.py on claude/hp002-audit) is a lead, not the answer.
c) Reproduce the owner profile on the soak runner and locally: same 500 steps, same metrics, plus per-function top 40 by cumulative time. Then one full game each of FINAL4_K10 and PC7: wall time, steps per second, decisions per second.

TASK C1 — Foundation
a) Layout: engine/ (C++20, CMake, no third-party runtime dependencies), engine/python (pybind11 bindings, build-time only), engine/capi (a plain C ABI header so C# can call the engine later by P/Invoke; stub entry points only: create match, step, snapshot, load snapshot, hash, destroy). Headless library and a CLI that loads a snapshot, runs N steps and prints hashes.
b) Float policy: IEEE-754 double throughout; no -ffast-math; -ffp-contract=off; no x87; same libm on the same platform for parity runs. Document where bit-exact parity with CPython is expected (arithmetic, sqrt, the deterministic RNG) and where only a tolerance is possible (transcendental functions across libm versions), and how each is tested.
c) Deterministic randomness: reproduce CPython's random.Random exactly (MT19937 state, seeding from int, random(), and every derived method the active path uses: inventory them per named stream, e.g. m.rng['ball'], including uniform, gauss/normalvariate, choice, shuffle, randrange as used). Test: 10^6 draws per method per stream, bit-identical to Python, and state get/set round-trips.
d) State model and serialization: C++ structs for match state (players with body, ratings, fatigue, control and clocks; ball; restart; rule clocks; RNG states; ATLAS public state) and one canonical snapshot format readable and writable by both Python and C++. A Python snapshot loaded into C++ and written back is byte-identical, and the C++ hash of it equals Python's state_hash. Harvest 100 snapshots from the C0 games (varied phases: live play, restarts, snap-40, contact, loose ball).
e) Parity harness (the tool every later phase uses): given a Python snapshot at step k, run one subsystem function in Python and in C++ on identical inputs and compare outputs field by field; report first divergence with the full input. Supports bit-exact and documented-tolerance modes. Ship it with one trivial ported function (for example the movement integrator for one player) to prove the loop end to end.
f) Benchmark harness: steps per second and per-subsystem time for Python and C++ on the same snapshots, recorded per commit in audit/native/cx/BENCH.md.
g) CI: build and run the C++ tests and the parity harness in GitHub Actions on every push to codex/cx-*. The existing Python suite and soak workflow are untouched.

NOT IN THIS BLOCK
No subsystem port beyond the proof function (C2 is next: physics, ball flight, contact, collision). No change to any Python behaviour, config or reference. No C# code. Perception and cognition are not ported until the lead issues C3/C4; the cognition reference will be the post-autonomy Python build, not the restricted RB-3-50c menus.

GATES
a) Python full suite unchanged and passing; all existing references unchanged; b) ref/rb-3-50c tag pushed; c) ACTIVE_PATH.md and the profile tables; d) RNG parity 10^6 draws per used method, bit-identical; e) 100 snapshots round-trip byte-identical with matching state_hash; f) parity harness green on the proof function across all 100 snapshots; g) CI green; h) build and parity run on Linux; state whether Windows builds (needed later for C#).

DELIVERY
Push codex/cx-1 with checkpoint: gate table, ACTIVE_PATH.md summary (ported-path size in lines and functions per subsystem), profile tables, float-policy decisions, snapshot format spec, and a proposed C2 order with estimated size per subsystem. Facts first; proposals in their own section.
