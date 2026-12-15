RB-3.50d (revised) — Open menu: calls set preference, not existence; designer cues as preference; READ in stride; passes and shots by ability

SUPERSEDES the earlier RB-3.50d "designer cue settings" block. If you started it, keep any READ staging and offline-replay work and continue under this block.

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; no position-only or role-only constants; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

SOURCES (all on claude/hp002-audit)
- audit/native/atlas/designer_audit_v1/Beastball-Audit.md — the owner's designer's decision and performance audit of 1e9df9f (54-item register, implementation sequence A–E, stop conditions), with Reviewed-findings.csv, probe_limits.py, probes.txt. Register items are cited below as #NN.
- audit/native/atlas/PLAYBOOK_DESIGNER_ANSWERS_v1.md — the designer's numeric cue answers. The audit reclassifies them: they are coaching cues that describe what a player expects to work. They must never define which legal actions exist. The designer's earlier "keep 3–30 m" advice is withdrawn by the audit.
- Playbook V2.2 (audit/native/atlas/Beastball-Playbook-v2.2.pdf), unchanged geometry.

LEAD VERIFICATION
- RB-3.50c references replay identically: FINAL4_K10_PC7 seed 1 83–106, trace 3e25b44f…, state 1a4a0b2a…; FINAL4_K10_ATLAS_EB6 seed 1 54–79, trace 25f405df…, state 95fa525f….
- The audit's probe_limits.py, run by the lead at 1e9df9f, reproduces probes.txt byte for byte. Confirmed in isolation: ordinary pass candidate exists at 30.00 m and not at 30.01 m; a 9 m open pass is absent at 599 ms of control and present at 600 ms; A4 removes an open 10 m lateral pass; one rejected_geometry:pass feedback removes both open receivers on the next read; quick pass exists at 22.00 and not 22.01 m; restart helper 4–34 m only; empty-goal shot exists at 32.00 and not 32.01 m though both have a flight; pass and shot speed requests are capped at min(80, 0.5 x max throw speed) (power 1.0: 59.5 m/s on a 40 m pass against 134.1 available); stride test flips from pass to fail on the runner's scouted top speed with identical motion; and on Flood with S holding, a 12 m ordinary pass supplied at value 100 never reaches the final card menu at either 30 or 30.01 m.
- All 68 "long" first reads in the PC6 funnel (30.35–44.67 m) have a flight solution at 35 and at 45 m/s.
- Lead conclusion: the main defect is architectural, not one constant. A card's first feasible scripted option replaces the ordinary menu (#18), and pressure, lateness or one frozen role can delete the read list (#19). That is a likely cause of the cards averaging −0.30 points per play against the older plays. Removing PASS_MAX_M alone would leave the other exclusions in place.

BASE
codex/rb-3-50d from codex/rb-3-50c @ 1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce. All existing references unchanged (FINAL4_K10, PC7 and EB6 included). All new behaviour behind new switches, kept separate so each can be turned off for diagnosis.

GOVERNING RULE FOR THIS BLOCK (audit stop condition)
No verified legal and physically reachable option may disappear solely because of a tactical threshold. Remaining exclusions are only: a rule forbids it; the athlete lacks control or hands; a genuine physical commitment already under way; no reachable trajectory found by the search (labelled "unsearched" or "nonconvergent" when that is the reason, never "impossible"). Risk, possible interception, possible drop, boundary risk and imperfect stance lower value; they do not remove the option. No physical or official limit may be weakened. No action may use hidden attributes or future outcomes.

TASK 0 — Instrument unchanged behaviour (audit A; switch-free logging)
At each choice record: config, seed, time, actor, action family, receiver, observation age, candidate origin (ordinary / scripted / specialist / restart), script preference, believed capability estimate, flight alternatives tried, every failed predicate with its exact reason (not only the first), ranked value, selected intent, motor result and official outcome. True state goes to a separate observer stream, never into a view. Run it on PC7 seeds 1–4 first; this is the baseline for everything below. Count unique players and plays alongside decisions.

TASK 1 — One menu; calls set preference (switch `open_menu`; #18 #19 #20 #21 #23)
a) The ordinary carrier menu is always built. Scripted card options are added to it, not substituted for it. An action that is both scripted and ordinary is valued once (no duplicate chance in stochastic selection).
b) The script's effect is a coordination value for the planned option (the teammate's route and timing are known), set as a behavioural default and reported, plus the order of attention. Lateness, pressure and the 4 s clock expire the scripted preference only. A frozen role removes that player's option only. Live alternatives remain until actual loss of control or a rule deadline.
c) Designer cues (PLAYBOOK_DESIGNER_ANSWERS_v1.md: trailing ±0.5 m, inside 0.5 m, movement 1.0 / 1.5 / 2.0 m/s projected toward the named player, follow margin 1.0 m, ability-to-affect, one extra look, landmark planes, open lead, per-card rulings) decide which scripted option carries the preference and how strong it is (graded, not a gate). They never remove an ordinary option. Missing observation = unknown, never "stayed outside", "did not jump", "both followed" or a won race. Thresholds are applied to the handler's own beliefs, which already carry his perception noise; add no further noise.
d) Separate look / protect / commit-to-keep / exchange rejection / release states; a scan must not set the mesh-keep flag (#20). The handler's own read tuple carries his real body velocity (#21).
e) Card route geometry, landmarks and continuations unchanged (designer: test cues independently of geometry).

TASK 2 — Passes and shots exist by ability (switch `reach_by_ability`; #01 #02 #03 #04 #08 #09 #10 #13 #14 #16)
a) Remove the distance windows as gates: ordinary 3–30 (cognition_rb3, cognition), card 3–30 (attack_options), restart 4–34 (cognition_v3, cognition), Archer-response 3–20 (contact_layer), shot 32 m (cognition / emergence params). A candidate exists for every eligible tracked teammate and credible remembered run if the passer, from his own body and ratings, can deliver it: the ball reaches the believed catch point at a catchable height with release speed ≤ his current max_throw_speed (fatigue applied), using the same ball material and stepping model as execution. Mandatory restart geometry (taker, spot, snap) stays authoritative.
b) Quick game: 22 m and its rhythm margins become the scoring of a quick-rhythm throw; a longer outlet, a contested catch and an early edge throw stay in the same menu.
c) A4 miss-to-boundary veto → expected cost = turnover value x the passer's own estimated miss probability (#03). The 600 ms new-handler lockout → removed; use actual control and hands readiness (#04). Failed-category suppression → remember the specific failed attempt and reason; other receivers, arcs and speeds re-evaluate at once (#13).
d) Shots: any reachable legal finish is generated; the policy value weights the risk (#14). Every plausible aperture in the aim grid is tested before ranking; one blocked lane (best Keeper margin) no longer cancels the shot when another lane is clear (#16). Test: blocked best lane with a clear second lane.
e) Never replace a removed cap with another fixed range or a nearest-N receiver list. If a search budget is needed, bound it by a documented physical proof or label the result incomplete and compare with a finer reference (Task 5).

TASK 3 — Throw speed chosen, not capped (switch `throw_speed_search`; #05 #15)
Replace min(80, 0.5 x max) for passes (ladder.pass_target, throw_speed.cap_for) and shots (cognition_rb3.shot_speed) with a small set of candidate speeds up to current capacity. Value each with the receiver's catch probability from the existing catch_capacity model (the reason for the old cap: in isolation 58 m/s passes of 6 m were dropped), flight time against interceptors, and the passer's own accuracy at that speed and distance. For shots, include placed and fast attempts from the same spot, with the accuracy cost. The motor and referee resolve the real attempt.

TASK 4 — Exchanges (switch `read_staging_stride` and `stride_as_value`; #24)
a) READ staging in stride (unchanged from the earlier block): under motion_record staging, jet_ready releases only when the runner, on his own acceleration and top speed, will meet the carrier at or above the in-stride share (PASSING_SHARE 0.25 of his top speed, relative to the carrier). Staging distance computed per athlete, not a constant.
b) The 25% stride test and positive forward velocity become an in-stride value bonus, not a ban: standing, lateral, slower and reversing transfers are admitted wherever rules, control and the motor's actual hand reach permit, and are valued by their real risk. The give/keep read is otherwise unchanged. Report handoffs by kind (scripted / coordinated / opportunity) and by relative speed band.

TASK 5 — Discontinuity and feasibility tests (audit stop conditions and B)
a) Boundary sweeps, both mirrors: 2.99/3, 3.99/4, 19.99/20, 22/22.01, 30/30.01, 32/32.01, 34/34.01 m; 599/600 ms; stride share 0.24/0.25; miss-to-line 0.99/1.00 s. The candidate must not appear or vanish at any of them; value may change smoothly.
b) For each of the 22 cards: a feasible ordinary outlet reaches the final menu after a frozen primary, after an expired quick read and after a failed mesh.
c) Range by ability: the same 37 m target for a top and a bottom Throw Power passer; fatigue shrinks reach; accuracy lowers value with distance and raises it with Throw Accuracy.
d) Feasibility recall: for 500 recorded decisions, compare the menu with a finer reference search (denser speeds and arcs); report false exclusions.
e) Hidden-information: swap a hidden opponent's ratings and location with unchanged delivered evidence; candidate list and valuation unchanged under the same draws.
f) Throughput: decisions per second and wall time per game, PC7 vs PC8. Report; if PC8 is more than 2x slower per game, say where the time goes before optimising.

TASK 6 — Configs and samples
FINAL4_K10_PC8 = PC7 + open_menu + reach_by_ability + throw_speed_search + read_staging_stride + stride_as_value. FINAL4_K10_ATLAS_EB7 = PC8 switches, both adaptive on prior v6. Pin both. 4-game samples (Garvian–Ala seeds 1–4) for PC8 vs PC7 with the Task 0 log: the funnel per card, first / counter / exit / ordinary shares (new: how often an ordinary option beats the scripted preference), pass length distribution and completion by 5 m band, shot distance and conversion, handoffs by kind, points per possession, catches, interceptions, turnovers, rule violations. 2-game EB7: call shares and the READ staging table (requested, staged, meets, stride share P10/P50/P90, give / keep / other, completed by kind). Do not demand a quota of deep throws or first reads; a short outlet can be the right choice.

DEFERRED (do not build here; listed so nothing is lost)
Audit C and D: 3D interception volumes and full technique comparison (#06 #07 #11 #48 #49), value saturation (#12), carry and positioning search (#17 #28 #29), race model for self vs rival (#30), pursuit and press by arrival time (#31 #34 #35), zone departure (#32), perception memory and hidden priors (#41 #43 #44), contact geometry (#38 #39 #40), Keeper and Archer menus (#45 #46 #47), readiness and motor discretisation (#33 #50), calibration items (#51 #52), dribble (#54), call availability by formation geometry (#22), mesh and jet timing limits (#26), read substituting for other carries (#27), baseline leash (#36), carrier identity (#37), exchange latency exception (#42). #53 is the audit's own false positive; no action. Owner canon questions, not to be decided in code: which actions a Keeper may take (#46), whether a 2 s handback restriction is a rule (#25), dribble eligibility (#54). The 22 defensive answers and Over Match move to RB-3.50e.

GATES
a) Full suite; b) all existing references unchanged; c) Task 5 a–e pass, f reported; d) the Task 0 baseline and Task 6 tables; e) Task 4a: in the EB7 sample at least half of staged READ meets at or above the stride share and at least one completed READ give, else report why without lowering the share; f) any test that froze an old exclusion as expected behaviour is listed with the reason it changed; g) determinism 1 vs 4 lanes; h) no hang.

DELIVERY
Push codex/rb-3-50d with checkpoint; gate table, tables, every exclusion removed (file:line, old rule, new treatment), every exclusion kept and the rule or physical reason, open questions for the designer with measured distributions, and seed-1 references for PC8 and EB7. Facts first; proposals in their own section.
