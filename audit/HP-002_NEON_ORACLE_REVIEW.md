The DRILL v2 finding is the most important diagnostic result you’ve produced so far: hand values are 15–30× larger than real point differences (RESULTS-42b.md:15-16, HP-002_RB342_REVIEW.md:20), off-ball defense doesn’t guard anyone (cognition.py:515-521), and off-ball Archer freezes are worth -0.008 ± 0.004 points (HP-002_RB342_REVIEW.md:26-27). Building MENTOR/PLURIBUS/DRILL on top of those two defects would waste two weeks of compute.
Here is my critique across your eight questions.
1. Is PSRO / Double-Oracle Over a Parametrised Play Library Right for MENTOR?
Yes—with two structural fixes. At ~1–2 s CPU per possession rollout (RESULTS-42_first_fit.md:181-182), full AlphaZero/Pluribus tree search over 24 continuous-time agents is computationally impossible. PSRO (double-oracle + regret matching) over a compact parametrised play library is the right abstraction for this compute budget.
What to change:
 * Don’t model a whole drive as one static matrix game. A 3-tackle possession has up to 3 scrimmages plus live transitions. Model MENTOR as a 2-level abstracted game:
   * Pre-snap matrix (per situation bucket): Offense picks a play, Defense picks a scheme + Archer policy simultaneously at scrimmage (formation.py:61-113), paying off in tackle-to-next-event EPV (using your existing continuation table RESULTS-42_first_fit.md:150-175 at the next scrimmage or turnover) rather than rolling out the entire rest of the game.
   * Mid-play counters via explicit triggers inside the play/scheme, not a deep CFR game tree: e.g., defense’s press_trigger (blitz on flat pass, switch on crossing route, drop to zone if carrier breaks contain) and offense’s check_down / audible_trigger (if defender presses, hit hot route). That captures reactive counters without multiplying the matrix size.
 * Shrink the initial situation grid from 20 buckets to 6–8. With 64,000 rollouts, 20 buckets × 8 × 8 gives only 50 rollouts/cell (SE ≈ 0.25–0.35 pts), which is too noisy to tell good plays apart. Start with 6 buckets (3 field-position zones × 2 tackle states: early tackles 0–1 vs. last tackle 2) at 100+ rollouts/cell before expanding to score/time states.
2. Hive-Mind vs. PRISM Execution Payoffs & PLURIBUS Gap Attribution
Do NOT train MENTOR solely on hive-mind payoffs. A true-state hive mind will discover fragile timing plays (blind back-shoulder throws, 3-man synchronized traps) that have high EPV(hive) and terrible EPV(PRISM).
 * Run MENTOR on PRISM execution (or a blended objective) for equilibrium solving, and use hive-mind as the upper-bound diagnostic for PLURIBUS. Specifically:
   * Solve the PSRO matrix using PRISM + current MESH payoffs so the learned playbook is actually executable by real athletes.
   * Evaluate the same top plays under hive-mind to compute the gap: \Delta = \text{EPV}(\text{hive}) - \text{EPV}(\text{PRISM}).
 * Is EPV(hive) - EPV(PRISM) sound for PLURIBUS? Only if you decompose it. Right now, that single difference mixes three completely different things:
   * Perception / staleness gap (vision cone, occlusion, 100 ms sense/latency).
   * Decision-noise gap (ERROR_WIDTH * (1 - r) in prism_core.py:89).
   * True coordination / MESH gap (missing teammate intent: route, switch call, screen, freeze alert).
 * Clean 3-step attribution (factorial ablation on the same CRN snapshots):
   * PRISM (baseline) → PRISM + zero-noise (r=1.0) → PRISM + shared teammate intents (perfect MESH, own vision) → Full Hive (true state).
   * Only the jump from PRISM to PRISM + shared intents belongs to PLURIBUS/MESH; the jump from shared intents to Full Hive is physical/perceptual limits that MESH cannot legally bypass.
3. Smallest Play/Scheme Language & Where to Hook It
Keep it to a 4-tuple of role-agnostic, geometry-relative directives (zero position-only constants—assignments bind dynamically at scrimmage by spatial slot from formation.py:99-113 or athlete ratings):
 * Offense Play (OffPlay):
   * formation_slots: relative (dx, dy) offsets from line_x (formation.py:112) for the 9 non-snapper/non-receiver field players (spread, bunch, trips, heavy).
   * routes: per-slot (waypoint_1, waypoint_2, job) where job ∈ {route, screen_carrier, clear_out, checkdown}—expressed as offsets from the snap spot or carrier.
   * carrier_plan: (primary_lane_y, read_progression_slots, aggression_bias).
 * Defense Scheme (DefScheme):
   * coverage: {man, zone, man_under_zone_deep} with explicit 1-to-1 opponent assignments (bound by nearest spatial match at snap, formation.py:100-111) or zone anchor boxes (dx, dy, radius).
   * press_rule: (rusher_count, press_trigger_dist, contain_edge).
   * archer_policy: (target_mode ∈ {carrier_hunt, route_suppress, balanced}, aggression_threshold).
Where to hook in the code:
 * Snap setup: native/rulebook/formation.py:82-113 already has the port.receiver_designation tactic hook (line 83) and writes r.rs['formation']. Extend r.rs['formation'] to carry the active off_play / def_scheme slot assignments, and pass only own-team public play directives onto AthleteView in native/port.py (no opponent play leakage).
 * Execution through existing menus:
   * Off-ball support: replace the static position_from_belief(view, ball.x, False) at native/cognition.py:505-509 with the athlete's assigned route waypoint / screen target (added as a menu option alongside support / block).
   * Off-ball defense: replace the carrier-blended mark_aim at native/cognition.py:515-521 with the athlete's assigned man-coverage opponent track (or zone box anchor), keeping press (cognition.py:523-530) gated by the scheme's rusher_count / trigger.
   * This stays 100% inside Menu.choose() (prism_core.py:68-102)—no bypassed cognition.
4. Fix Value Scale & Error Width BEFORE MENTOR?
Yes—fix the value scale and ERROR_WIDTH before running MENTOR or PLURIBUS. Right now RESULTS-42b.md:58-60 proves that HAND carrier return actually gets worse as rating goes from 0.40 → 1.00 (0.042 → 0.016), and D2-H is flat (0.059 / 0.045 / 0.050). If decision ratings don't separate at 0.4 / 0.7 / 1.0, both MENTOR's PRISM rollouts and PLURIBUS's gap attribution are measuring a broken decision layer.
Why D2-P broke the Archer (RESULTS-42b.md:109-111: 31% wasted off-ball shots, 4 arrows/game in soak):
In D2-P, values were put in points (~0.00–0.14 pts for Archer, ~0.05–0.45 pts for carrier), while ERROR_WIDTH stayed 0.75 (prism_core.py:17, 89)! At rating 0.70, spread = 0.75 × 0.30 = ±0.225 pts—which is larger than the entire 0.14-pt value of a carrier freeze, turning every 0.70 Archer menu into a uniform coin flip across 10 off-ball targets!
How to calibrate ERROR_WIDTH in points without making it a tendency knob:
 * Keep all option values in true EPV points (so every stage speaks one common currency).
 * Set ERROR_WIDTH once, globally, in points, scaled to the typical true-point spread between the best and second-best options (from your DRILL v2 split-oracle data, RESULTS-42b.md:81-82, roughly ERROR_WIDTH_PTS ≈ 0.12–0.18 pts, giving ±0.036–0.054 pts at 0.70 rating, ±0.07–0.11 at 0.40, 0.0 at 1.00).
 * Avoid tendency bias on asymmetric menus (like 1 hold vs. 9 off-ball targets): Uniform noise across 9 nearly-equal bad options creates a max-of-9 upward bias (E[max of 9 U(-s,s)] = +0.8s), which is why D2-P dumped 31% of choices onto off-ball shots! Fix that structurally by using your 2-level hierarchical menu (Archery picks between {hold, best Disruption, best Suppression}—a 3-way menu, not 1-vs-10), which eliminates the max-of-N bias while keeping symmetric, quality-only error.
5. Off-Ball Defense Assignments First—Will It Make Off-Ball Archer Freezes Valuable?
Yes—100% make individual off-ball assignments the very first addition to the plays layer. Look at native/cognition.py:515-521: every non-pressing defender ignores all 10 off-ball receivers and drifts toward a blend of position_from_belief(ball.x) and the carrier.
Once you add real man/zone assignments + offensive routes:
 * Freezing an off-ball receiver running a primary crossing route or setting a screen genuinely kills the play's first read or frees their defender to double the carrier.
 * Freezing a lead blocker inside 30 m actually opens a tackle lane.
 * Expect off-ball Suppression EV to move from -0.008 (HP-002_RB342_REVIEW.md:26) to positive territory (roughly +0.03 to +0.08 pts on high-leverage routes/blockers)—which finally gives the 2:1 point budget real strategic tension.
6. Lock-Step Generations vs. League / Fictitious Play
Use a PSRO / AlphaStar-style league of frozen past generations, NOT strict lock-step against only the latest generation.
 * Strict lock-step (Gen k trains only against Gen k-1) is notorious for rock-paper-scissors cycling—and with your soak noise (±0.45 margin slope, RESULTS-42b.md), cycling looks identical to real progress until a 210-game soak fails.
 * Better: Keep a league buffer of the last 3–5 frozen generations (plus FINAL2 as a permanent anchor) and weight opponents by their equilibrium mixture (fictitious play / PSRO meta-strategy). Any new play, scheme, or DRILL refit must beat the league mixture, not just yesterday's single policy.
7. Snapshot / Rollout Code Audit (code/native/oracle/) & Compute Savings
I inspected snapshot.py, harness.py, and rollout.py. Your snapshot engine is clean and almost ready for scrimmage branching, with three specific constraints and four big speedups:
Blockers / gotchas in the code:
 * snapshot.py:195-196: restore() rejects any driver whose config != snapshot.build.config. If MENTOR switches plays/schemes via config flags, restore() will raise ValueError. Inject plays/schemes via mutable runtime tactic slots on port (like port.receiver_designation at formation.py:83) or a Decision wrapper in harness.py:28-79, not config.
 * rollout.py:50-51 & harness.py:38-46: rollout.grade() currently requires a single-actor prepared decision and forces one athlete's menu (Force). For MENTOR, write a thin branch_scrimmage() runner that restores a snapshot taken at the scrimmage_formation dead-ball tick (before restart_release), injects (off_play, def_scheme) on port, and calls harness.run(driver, force=None, ...)—harness.run() already supports force=None (harness.py:211, 233).
 * snapshot.py:186, 200: restore() unpickles the entire match graph from BytesIO(snapshot.payload) on every replicate (rollout.py:73). Fine for 1–2 s rollouts, but keep compact=True (snapshot.py:183-184) mandatory so histories don't bloat RAM/pickle time.
How to cut rollout compute 3–5× (critical for exploiter search):
 * Truncate horizon to 1st-tackle / 10–12 s + continuation value (harness.py:202, 232): Right now rollout.py:67 runs max_ms = 120_000 (full possession). For pre-snap play evaluation, stop at the first scrimmage/tackle, score, or turnover (typically 4–8 s of game time instead of 12–20 s) and plug in your empirical continuation value table (RESULTS-42_first_fit.md:150-175). That cuts CPU/rollout by ~2–3× AND slashes variance from downstream unrelated plays.
 * Two-stage racing (Successive Halving / UCB) for the exploiter: Never spend 50 rollouts on bad candidate plays. Evaluate all candidates at 10 CRN rollouts, drop the bottom 70%, then spend 40–100 rollouts only on top contenders. That cuts exploiter search cost by ~4×.
 * Antithetic / mirrored field-side pairing: Run each scrimmage snapshot with (y, 100 - y) mirrored or paired team-strength swaps to halve variance on asymmetric plays.
 * Skip driver.port.trace hashing and unused logs during MENTOR rollouts: snapshot.py:212 still creates a sha256 and port.py hashes every intent/admission—disabling trace hashing in offline MENTOR rollouts saves meaningful Python overhead.
8. What to Do First (and What NOT to Do) Over the Next Two Weeks
Do first (in order):
 * Fix cognition.py:505-521 (off-ball routes + real man/zone defender assignments) via the minimal play/scheme hook in formation.py:112. Without this, plays don't exist and off-ball Archer freezes stay worthless.
 * Fix the value scale + ERROR_WIDTH in points (~0.12–0.18 pts) with the 3-way hierarchical Archery menu, and verify on the split-half Gauge that ratings 0.40 < 0.70 < 1.00 actually separate cleanly before running MENTOR.
 * Run a small 6-bucket × 4-play × 4-scheme MENTOR prototype using PRISM execution + 1st-tackle/10 s truncated rollouts + successive halving, and run the 3-step PLURIBUS ablation on the top 2 plays to confirm MESH messages actually move EPV.
Do NOT do right now:
 * Do NOT build a full true-state hive-mind controller first—it's extra engineering that optimizes unexecutable tactics; build the PRISM + shared intents ablation instead.
 * Do NOT run a 64,000-rollout 20-situation matrix until the 6-bucket prototype proves the plays separate by > 2 SE.
 * Do NOT run DRILL v2 carrier refits on FINAL2 again—those cell corrections become obsolete the moment off-ball routes and man/zone defense land.
 * Do NOT touch parity tuning during MENTOR—re-measure margin slope after real coverage, routes, and calibrated decision-error width are in place (calibrating ERROR_WIDTH in points will itself move parity).
