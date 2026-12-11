RB-3.48a — Read handoffs: make the exchange reachable (stride definition from NBA data, reach over the whole window, runner commitment)

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

LEAD FINDINGS ON RB-3.48 (codex/rb-3-48 @ 8f7e78d)
Implementation follows the block. The block's stride bar was set too high; the lead amendment below was written before your build and was not delivered in time.
- Lead probe (rhprobe.py: wraps read_handoff.eligible_reads, FINAL3_K10_RH Garvian–Ala seed 1, first period; every teammate within 8 m of the carrier at every carrier decision, 1,247 checks): at ≥ 50% of own top speed 0%; at ≥ 25% 15% (median 12%); coming past the carrier at ≥ 25% of top speed 9% (118). Of those 118: within combined reach at the end of the exchange window 14%, at some point during it 19%; none also at ≥ 50% speed. Exchange window median 0.14 s; combined reach median 2.67 m.
- Benchmark (8 NBA SportVU games, 431 handoffs inferred from tracking): 68% have the receiver passing the giver at ≥ 25% of his top speed; only 25% have him at ≥ 50% of top speed; median receiver speed 29% of top speed.

BASE
codex/rb-3-48a from codex/rb-3-48 @ 8f7e78d760b7092cfe78fda7df747a3e334f2b15. FINAL3_K10 stays byte-identical; only `read_handoff` behaviour changes.

TASKS (under `read_handoff`)
1. Stride definition (lead amendment). In read_handoff.eligible_reads and read_handoff.support, drop the STRIDE_SHARE (50% of top speed) condition. A runner is in stride when his velocity carries him past the carrier at a relative speed of at least PASSING_SHARE (25%) of his own believed top speed, moving toward the attacked goal. Same rule for every athlete.
2. Reach over the whole exchange window. Replace the end-of-window gap test with the closest approach of the two projected paths over [0, exchange window] (both linear projections from beliefs, as now); eligible if that closest approach is within combined reach. Use the time of closest approach as the exchange time for the read.
3. Runner commitment. A runner who chose `run_by` keeps that run (re-planning its aim each decision, not re-choosing the option) until the exchange point is passed, the carrier changes, the ball is released, or the forecast travel time plus the exchange window has elapsed, whichever is first; then the normal support menu resumes. State how it uses the existing commitment mechanism; no new constant beyond the existing exchange window and travel forecast.
4. Telemetry per run_by run: runner speed share and relative speed at closest approach to the carrier, closest approach distance, whether the carrier saw him eligible, and the carrier's read (give/keep) if any.

GATES
a) Full suite `pytest b1 native`; b) legacy rows unchanged, FINAL3_K10 70–105, trace 9c58d15d… unchanged; c) RB-3.48 unit tests updated to the new stride definition and still pass, plus: a runner passing at 30% of top speed with closest approach inside reach mid-window is eligible though out of reach at the window's end; d) 2-game sample (Garvian–Ala seeds 1 and 2): run_by runs per team-game, distributions of speed share / relative speed / closest approach at the exchange, handoff starts per team-game, share of handoffs meeting the stride definition, give/keep split, screens engaged and screen fouls; e) determinism 1 vs 4 lanes; f) zero illegal-contact fouls from screens.

DELIVERY
Push codex/rb-3-48a with checkpoint; report the gate table, the d) distributions, and the new FINAL3_K10_RH reference. Do not interpret.
