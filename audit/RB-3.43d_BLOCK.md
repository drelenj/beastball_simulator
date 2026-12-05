RB-3.43d — Lab Archer budget fix, JET handoff/toss in stride, full lab rerun

ROLE AND RULES
Same as RB-3.43c (Codex builder, codex/ branches only, OWNER BRIEFING first, DESIGN COMPLETE / IMPLEMENTED / TESTED, no judgements on which tactic is better).

BASE
codex/rb-3-43d from codex/rb-3-43c @ 873e394ce074eaf368649944dd54606a4893f4c4.

LEAD FINDINGS
1. ARCHERS NEVER SHOT IN THE LAB. Across all 5,700 drives of run 47547853253 (and the earlier lab runs) arrows and freezes are 0 in every drive. Cause (reproduced by the lead): the authored scene (audit/native/lab43/run.py drive_scene -> native/oracle/scenes.py) starts mid-period from a dead restart and never issues the Archer budget, so engine.rb.quotas is {'A': {'arrows': 0, 'freezes': 0}, 'B': {'arrows': 0, 'freezes': 0}} at kickoff. Full matches are unaffected (budgets are issued at period start).
2. JET (run 47547853253): completed shovels are effectively handoffs (median flight 13 ms, 1.7 m); intercepted ones are slow lobs (median 1,058 ms, 7.1 m), released about 1.06 s after the snap after the jet man has run past the receiver.

OWNER RULING (5 Dec 2026)
The jet sweep exchange is a handoff, or a toss that hits the runner in stride. No lobs or led passes that hang.

TASKS
1. Scenes: when a scene authors a restart, initialise the Archer budgets exactly as the rules would hold them at that point: the period's freeze points (5 per regulation period; carrier freeze 2, off-ball 1) and the possession's arrows (5 per possession) for both teams, using the same rulebook code that issues them in a match, not literals. A scene may override budgets explicitly; the lab does not. Add a test that a lab scene's quotas equal a real match's quotas at the start of a possession in period 1.
2. JET exchange: the receiver's JET directive is formed while the snap is in flight. Time the snap so the jet man arrives level with, and about 1 m in front of, the receiver as he secures the snap (use the real snap flight and secure time), while satisfying R2 and R3 (start the motion earlier or wider if needed; report motion distance, lane clearance at snap initiation and the jet man's speed at the exchange).
   - Handoff when the jet man is within the receiver's reach at the exchange (use the engine's hand-to-hand transfer if one exists; if not, a release with near-zero flight to the jet man's hands, and report which).
   - Otherwise a toss only if it reaches the jet man in stride within 0.35 s of flight, aimed at his chest at his running pace (no lead beyond his stride).
   - Otherwise the receiver keeps the ball and freelances (fallback).
   Report handoffs, tosses, completions, drops, interceptions, fallbacks, flight time and distance.
3. Re-run the WHOLE lab (all 57 cells, seeds 1-50 per mirror, median teams, 10 ft generic Keeper, BASE ZONE, JET at R-opp10) by pushing to codex/lab-run-43-4, since the Archer now plays in every cell. Add per-drive Archer measures: arrows, freezes, carrier vs off-ball freezes, freezes that caused a fumble/turnover, and freeze points left at drive end.

GATES
a) Full suite; b) legacy rows; c) FINAL2_K10 46-92 unchanged (full matches do not use scenes); d) determinism 1 vs 4 lanes; e) zero R2/R3 violations; f) lab pilot R-50 and R-opp10 all arms seeds 1-2 per mirror showing non-zero Archer activity and the JET exchange measures.

DELIVERY
Push codex/rb-3-43d with checkpoint; start the lab on codex/lab-run-43-4; report the run id. OWNER BRIEFING first; do not interpret.
