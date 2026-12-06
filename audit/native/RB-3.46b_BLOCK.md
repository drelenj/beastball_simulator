RB-3.46b — Adopt Neon round 4; fix the Keeper body-block zero-time loop

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

BASE
codex/rb-3-46b from codex/rb-3-46-contact @ fd5155e7eb6fd8e0dc8843e56a7d18c7aecfbe13. Bring in Neon round 4 from claude/neon-blocking @ cb01abaf7b65ac42aa6bc9ebacb861c29a87e74a: the six native files (contact_layer.py, play_options.py, port.py, prism_core.py, rulebook/handoff_block.py, rulebook/test_rb344_blocking.py) and audit/native/neon346r4/DESIGN_ROUND4.md. Since b0066c9 those files changed only in round 4, so take them whole. Reference merge for comparison: claude/rb-3-46-r4 @ fae156f.
Lead verification of that merge: Neon's 20 tests pass; full suite `pytest b1 native` 999 passed, 23 subtests; FINAL2_K10 46-92, trace 7c1ad1f3... unchanged; FINAL2_K10_CL Garvian-Ala seed 1 is now 82-111, trace cb6adef4fc27e5c28d7e9e89b0794ff1f1e5de0df70807154a095f8b41e8b06a, digest e9f94544... (state hash not taken).

DEFECT (ENGINEERING) — infinite loop at one instant
With all five switches on, 3 of 210 league games never finish: r017-s2 (Priya Arpaqu v G'Yanka Vanagu, seed 2), r026-s1 (Ndomiri Sentinels v Xenar Ignite, seed 1), ga-s07 (Garvian Guardians v Ala Apex, seed 7). Lead reproduction (r026-s1 at step 4515, now 471445; ga-s07 at step 21938, now 3057310):
- A Keeper body-blocks a low rolling ball (z = 0.11 m) in a 2 ms step. C4c contact gives velocity_out with vz < 0 (r026: in (-6.21,-0.01,2.74) -> out (-14.11,-0.01,-4.57); Keeper hand/body velocity (-14.95,-2.23,0)).
- Process_events commits it (c1_commit sets velocity, ball.resume=True), fly_on resumes the flight, the ground bounce in the same millisecond returns the ball to exactly velocity_in, and catch_contacts finds the same Keeper body in contact again at the same integer millisecond.
- Body blocks carry cooldown_ms 0, so nothing stops the next contact. The log grows by 2 events per cycle (keeper_contact + touch), forever, with s.now fixed. No restart-stall guard fires because the loop is inside one step.
Fix, with no change to any game where it never fires:
1. A player cannot make a second ball contact on the same ball in the same millisecond. Choose the physical mechanism (separation of the ball outside the body along the contact normal before the bounce is resolved, a minimum body-contact cooldown of one millisecond, or equivalent), applied to every player and Keeper alike, and say which.
2. Watchdog: if one step processes more than 200 events at a single timestamp, raise RuntimeError('event storm') with the last 20 events, ball state and nearest five players, so a soak records the game as failed instead of hanging a runner.
3. Report the Keeper's body speed at each looping contact and say whether ~11-15 m/s is a real body speed or an artefact of interpolating positions over a 2 ms sub-step. If it is an artefact, fix it in the same block.

CONFIG
FINAL2_K10_CL = FINAL2_K10 + all five switches (unchanged). Re-pin its Garvian-Ala seed-1 identity (score, trace, state, digest) in audit/native/soak/identities-k10.json.

GATES
a) Full suite `pytest b1 native`; b) legacy rows; c) FINAL2_K10 46-92, trace 7c1ad1f3... unchanged; d) r017-s2, r026-s1 and ga-s07 under FINAL2_K10_CL each finish with status final and invariants passed (report score and trace); e) a unit test reproducing the Keeper body-block loop that hangs or storms without the fix and passes with it; f) Neon's 20 tests.

DELIVERY
Push codex/rb-3-46b with checkpoint; report the gate table, the three game results and the new FINAL2_K10_CL reference so the lead can soak it. Do not run a lab. Do not interpret.
