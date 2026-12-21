CX-H: HUMAN CONVERSION (from the lead, Claude, 21 Dec 2026)
Base: your CX-6R head dc6beebc. New branch: codex/cxh. CX-6S is ON HOLD; if you have already started it, stop, push what you have to its own branch and report. CX-H comes first.

OWNER RULINGS (canon)
- Builds through CX-6R are ACCEPTED.
- Beastball has left its former IP. Athletes are real humans under Earth physics.
- Field 100 m x 70 m (goals still 100 m apart). The ball line's centre is y = 35.
- The Archer is REMOVED, with arrows, bow, freezes, thaw, freeze immunity and platform. Keeper immunity stays. 11 field players + 1 Keeper per side.
- All former team, player and people names go. Men's league first.

READ on origin/claude/hp002-audit (commit e33eabefd or later); merge or copy these files:
- BEASTBALL_RULEBOOK.md (v2.0)
- audit/native/cx/REAL_WORLD_STANDARD.md (v1.0, the source of every number below)
- audit/rosters/human-men-0.1.xlsx, sheet "Players": 647 players, 26 teams; columns Team, Player ID, Player, Position, Age, Height (m), Mass (kg), Arm span (m), Standing reach (m), then "<name> (rating)"
If you cannot reach that branch, say so and stop at H2.

DO IT IN THIS ORDER. One commit per step, tests green at each.

H1. Similarity test (before changing anything physical)
Old world = human world x scale factors, so dividing them out must give the same sport. Build a test-only physical file, section13 file and 712-player roster with: speeds /2.170, lengths /1.370, times /0.631, accelerations and N/kg /3.438, spin and turn rates x0.631, per-metre drag x1.370, masses /2.571, lambda factors = 1, ball and lab distances scaled too. Values already marked human stay. Rerun the floating-hands catch, scripted tackle, even block and standing throw labs. Every rate must match CX-6R within sampling error (two-sided 99% interval). Any mismatch is a hidden scale constant: find it, list it, fix it.

H2. Remove the Archer
Delete his code, states, ratings, menu, budget, events and tests, not just a switch. Update schemas and signatures. No "frozen" branch may remain in movement, contact, decisions or perception.

H3. Human physical file: engine/rules/physical-v2.txt
Same divisions as H1, then these overrides:
- Rating maps become lines, value = a + b x rating:
  top speed 4.3 + 6.0r; start acceleration 5.4 + 7.5r; braking 2.5 + 6.5r; lateral 3.3 + 6.5r; leap max(0.30, -0.515 + 1.685r); standing overhand throw -2.5 + 32.5r. Units m, s.
  Every place that uses anchor x rating, or a league maximum, must call one shared function.
- gravity 9.81; plant_divisor 8; plant_limit 6.18; get-up 1.0 s
- grip 11.6, leg drive 14.5, push 14.5, shed 12.98, security 5.82 N/kg; hand_mass 1.2; roll 0.9
- body height limits 1.60 to 2.15 m
- lambda factors are deleted, not set to 1.
Every line keeps its source tag. Refit the league regressions, fall/escape/strip responses, k_fix, and the catch and tackle tables on the new roster. Expected-points table and action priors: keep values, lateral band centres 5.25, 15.75 and 28 m, mark PROVISIONAL.

H4. Field, rules and roster
section13 values from rulebook v2.0 section 13. Nothing may assume a square field or y = 50: add a test that runs the same scene at widths 70 and 100. New roster importer for the "Players" sheet. No former names in any new file, log, test or replay.

H5. Real ball
Diameter 0.188 m, mass 0.45 kg, air density 1.204.
- Drag: Cd 0.45 up to 12 m/s, linear to 0.25 at 18 m/s, then 0.25. Acceleration = 0.5 rho A Cd v^2 / m.
- Spin curve: same formula with Cl = min(spin x radius / speed, 0.25), direction spin cross velocity.
- Bounce: vertical 0.60, friction 0.6, tangential restitution 0, shell inertia 2/3.
Flight tables, aiming, catch prediction and Keeper prediction must all use the same drag and curve. Reference flights, release height 1.9 m, arrival height 1.4 m, 20 m away:
  23.5 m/s: 0.952 s, arrives 19.8 m/s; with 30 rad/s pure sidespin, 0.97 m sideways
  30 m/s: 0.737 s, arrives 25.1 m/s; with 30 rad/s, 0.75 m sideways
Match within 1%. Aim error with zero noise: under 2 cm at 20 m, spin included.

H6. Recertify rung N at human scale
Sweep physical ratings at 0.65, 0.80, 1.00; skill ratings at 0.4, 0.7, 1.0. Gates:
- 36.576 m sprint, no reaction time: 4.35 s at 1.00, 4.82 s at 0.80, each +/- 0.05
- standing leap 0.83 m at 0.80, 1.17 m at 1.00, +/- 0.02
- standing throw 23.5 m/s at 0.80; planted throw up to 1.075 x standing
- passes at 5, 10, 15 and 20 m: secured share of catchable in-air passes >= 90% (ratings 0.7, p50 body); report the uncatchable share separately
- accuracy, 18 m, within 0.51 m of the aim point: >= 95% at 1.0, 40-50% at 0.7, 15-25% at 0.4
- scripted tackles >= 90% at even 0.7
- even block still engaged at 2.5 s: 45-55%; if outside, re-solve k_shed only
- all other rung N gates as in CX-6R, distances /1.370
Do not tune a value to pass a gate, except k_shed. Report failures as failures.

H7. Two reports, no gates
- Keeper lab: save rate by shot distance (5, 10, 15, 20 m) with goal radius 3.0, 2.5 and 2.0 m, Keeper ratings 0.4, 0.7, 1.0. The rule stays 3.0 m; the owner will decide.
- Speed: seconds per simulated minute of 11v11 on one core, before and after CX-H. Include how many decisions each player makes per second.

DELIVER
Commit SHA; CTest totals; the full pass/fail/not-possible table beside CX-6R's; the H1 list of hidden constants; the final physical-v2.txt pasted in full; H7 tables; and at least one replay per action in the same JSON format as CX-6R. Python simulator and its references stay untouched. Begin with the owner briefing: what was accomplished, what works now, what is unproven, what blocks the next step, what you recommend.
