RB-3.50d — Playbook v2.2: designer cue settings, READ staging in stride, pass range by ability

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; no position-only or role-only constants; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

ATLAS FRAME (unchanged)
Coaches read public state only; everything recorded and deterministic; canon holds with FREE fallback; coach quality from Offence/Defence ratings, built at 100. Owner naming convention as in RB-3.50a. Card source: Playbook V2.2 (audit/native/atlas/Beastball-Playbook-v2.2.pdf on claude/hp002-audit), teal ATTACK halves of pp. 10–41 and page 2.
NEW SOURCE: the owner's playbook designer has answered your QUESTIONS.md. The full text is audit/native/atlas/PLAYBOOK_DESIGNER_ANSWERS_v1.md on claude/hp002-audit. It is the governing spec for Task 2; read all of it, including "Ordering and clocks" and "Builder notes and verification". Where this block and that file differ, this block's PRECEDENCE section decides.

LEAD FINDINGS ON RB-3.50c (codex/rb-3-50c @ 1e9df9f)
Verified: FINAL4_K10_PC7 seed 1 83–106, trace 3e25b44f…, state 1a4a0b2a…; FINAL4_K10_ATLAS_EB6 seed 1 54–79, trace 25f405df…, state 95fa525f…; both replay identically.
- Accepted as diagnosis: the funnel (228 true first-pass predicates → 27 selected; 68 long, 64 late, 27 unseen, 23 pressured, 19 other), the CARDS.md register, and the EB5 READ diagnosis (90 staged meets, all below the 25% stride share, so zero gives; jet_ready under motion_record tests position only, no approach speed).
- PC7's corrections did not move first-read share (29.2% → 25.2%, paired −4.7 pp, SE 4.7). Drift was real but not the bottleneck. The PC7 and EB6 soaks are not being run; the next soaks compare this block's configs.
- Pass range: PASS_MAX_M = 30 in cognition_rb3.py is a placeholder inherited from the M1 single-athlete slice (b1/core.py `3 <= distance <= 30`), carried into RB-3.12 "as in M1", marked provisional and never searched. cognition_v3.py uses 34; play_options caps quick passes at min(PASS_MAX_M, 22). None depends on the passer. It is a fixed constant applied to every athlete regardless of Throw Power, which breaks the standing principles. 68 of 228 true first reads died on it (Flood and Sail S→J ≈ 37 m, Glance and Return J at 37–40 m, Seam ≈ 32 m).

BASE
codex/rb-3-50d from codex/rb-3-50c @ 1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce. All existing references unchanged (PC7 and EB6 included). All new behaviour behind new switches.

PRECEDENCE (lead rulings on the designer file)
P1. Pass range. The designer wrote "keep the 3–30 m range" in the shared table and in the priority checks; that was written without knowing the 30 m was an untested placeholder. Keep the experiment separable: PC8 keeps 3–30 m exactly as the designer asked; PC8_ARM is PC8 plus Task 3 and nothing else. Every other designer ruling is identical in both.
P2. Designer thresholds are applied to the handler's own beliefs, which already carry his perception noise. Add no further noise to them, and do not let the decision-rating error width move the thresholds themselves.
P3. Own motion is proprioception, not inference. The designer notes the handler tuple currently supplies zero self-velocity. Fix the tuple to carry the handler's own body velocity (view.body) for every card, not only Boot, and never treat a missing value as zero.
P4. Do not change route geometry, landmarks or card text in this block (designer: "Test these choices independently of changes to the play geometry"; Dagger and Seam route performance is diagnosis only, Task 5).
P5. A missing observation is unknown everywhere. Never as "stayed outside", "did not jump", "both followed", or a won race.

TASK 0 — READ staging in stride (switch `read_staging_stride`, on in PC8 and PC8_ARM)
Under motion_record staging, jet_ready releases the snap when the runner is at the staging spot, with no speed condition, so every READ meet happens at walking pace and the carrier (correctly) never gives.
Fix: the runner stages far enough back, on his own acceleration and top speed, to arrive at the forecast meet already moving at or above the existing in-stride share (PASSING_SHARE = 0.25 of his top speed, relative to the carrier, as stride_failure measures it), and jet_ready additionally requires that his perceived approach speed toward the lane, carried forward to the meet on his own acceleration, will reach that share. Same rule for every athlete, scaled by his own kinematics; the staging distance is computed, not a constant. Do not lower PASSING_SHARE and do not change the give/keep read.
Report, in a 2-game EB sample on the PC8 switches (both adaptive on prior v6, config FINAL4_K10_ATLAS_EB7, pinned), the same READ staging table as READ.md: requested, staged, meets, true relative stride share P10/P50/P90, share ≥ 25%, give / keep / other with reasons, completed handoffs by kind (scripted / coordinated / opportunity).

TASK 1 — Offline replay of the designer cues (before any simulation)
Per the designer's builder notes: replay every Task 2 cue definition against the recorded PC6 and PC7 decision beliefs (atlas50c/decisions.json.gz and the PC7 equivalents) wherever the inputs exist. Per card: decisions, cue true under PC7 rule, cue true under designer rule, inputs unavailable (named), and the cases that switch. State plainly that a replay cannot predict how athletes would have moved after a different choice.

TASK 2 — Designer cue settings (switch `playbook22_designer_v1`, on in PC8 and PC8_ARM)
Implement PLAYBOOK_DESIGNER_ANSWERS_v1.md: the Shared decisions table (whose view, coordinates, trailing ±0.5 m, inside 0.5 m, movement tiers 1.0 / 1.5 / 2.0 m/s projected toward the named player, ability-to-affect 4 m or TTC ≤ 0.75 s, follow margin 1.0 m, personal step interval from hold-clear, one extra handler decision per card possession, TTC < release time pressure, landmark planes and 1.0 m settle points, open lead 0.5–5 m ahead and ≤ 2 m off with ≥ 2 m free run, safe-pass checks), the open-runner-on-a-give test, Ordering and clocks 1–5, and all 22 per-card rulings. Range clause as P1.
State the designer needs recorded (spent scan, weak-side read time, observed route turns, movement since release, actual release cues per runner on his own clock; the scan flag must not set the mesh-keep flag). Expose race margins (defender ETA minus carrier ETA) for Channel (0.20 s), Sweep, Screen and Boot, with the 2 m path tested at start, midpoint and end with the same reach model; an unseen threat is unknown, and an empty threat list never proves a win.
Tests, all mirrored: the designer's boundary list (−0.51/−0.50/0/+0.50 m; 0.99/1.00, 1.49/1.50, 1.99/2.00 m/s; 1,500/1,501 ms; TTC exactly at release; race leads 0.19/0.20 s), removal of each named observation in turn asserting both the intended read and the actual fallback, and the conflict cases (Orbit closes and widens; Switch trade; Seam with only two weak retreats; Scissors with unequal 270/340 ms delays; Screen with a stationary 7 in the turn; Power with G across midfield but behind R laterally; Relay deflection instead of B control). Positive constructed tests: a winning Channel race and a controlled Relay catch with B's read.

TASK 3 — Pass range by ability (switch `pass_range_by_ability`, on in PC8_ARM only)
Remove the fixed upper bound from pass consideration in cognition_rb3 (PASS_MAX_M), cognition_v3 and attack_options / play_options wherever it gates a candidate. Keep PASS_MIN_M. Keep QUICK_MAX_DIST_M (22 m) as the definition of a quick-game throw, a play category, but report how often it binds.
Replace it with the passer's own capability, from his own body and ratings only:
a) Reach: the ball can arrive at the believed target point at a catchable height with release speed ≤ his current max_throw_speed (fatigue applied), using the real ball material model (ball_material.path), and arrive before the existing projected-arrival and interceptor checks fail. If not, the candidate does not exist.
b) Accuracy: the pass value includes his own estimated catch probability for that distance, from his throw_error_base_deg and the receiver's reach (the same body model the exchange solver uses). No new cutoff; a poor arm simply sees long throws as low-value.
c) Everything else unchanged: lane clearance, arrival clearance, receiver space, PASS_DIST_W length penalty, zone and legal-field checks, designer safe-pass rules.
Tests: a top and bottom Throw Power passer facing the same 37 m target (one considers it, one does not, from reach alone); accuracy lowers value monotonically with distance and rises with Throw Accuracy; fatigue shrinks reach; mirrored.
Report: the considered maximum range by Throw Power and Throw Accuracy decile in the 4-game sample; pass length distribution and completion rate by 5 m band, PC8 vs PC8_ARM.

TASK 4 — Configs and samples
FINAL4_K10_PC8 = PC7 + read_staging_stride + playbook22_designer_v1 (30 m kept). FINAL4_K10_PC8_ARM = PC8 + pass_range_by_ability. FINAL4_K10_ATLAS_EB7 = PC8 switches, both adaptive on prior v6. Pin all three. 4-game samples (Garvian–Ala seeds 1–4) for PC8 and PC8_ARM, with PC7 as the comparison: the RB-3.50c funnel per card (true, selected, and the ordered failing gate, recording every failed gate as well as the first), first / counter / exit shares, points per possession, and the designer's separate counts (calls, handler decisions, observed cues, true cues, feasible options, selected actions, releases, catches; scans separate from first actions; requested vs executed calls; both mirrors, SET-FREE and SET-MAN, ordinary and snap-40 starts).

TASK 5 — Route diagnosis only (no route changes)
Dagger (D depth P90 0.43 m against an 11 m dig) and Seam (D cue true 0 of 47): time to break, blocking, perception and script termination per sample play. Report; do not alter routes.

GATES
a) Full suite; b) all existing references unchanged, PC7 and EB6 included; c) every Task 2 and Task 3 test listed above; d) Task 0: in the EB7 sample, at least half of staged READ meets at or above the 25% stride share and at least one completed READ give; if not met, report why rather than lowering the share; e) Tasks 1, 3, 4 and 5 tables; f) determinism 1 vs 4 lanes; g) no hang.

DELIVERY
Push codex/rb-3-50d with checkpoint; gate table, the tables, every place the designer file was ambiguous and how you resolved it (as questions for the designer, with measured distributions, not new thresholds), and seed-1 references for PC8, PC8_ARM and EB7. Facts first; proposals in their own section. The 22 defensive answers and Over Match move to RB-3.50e.
