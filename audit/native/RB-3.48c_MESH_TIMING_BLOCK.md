RB-3.48c — Read handoffs: time the read to the meet (carrier mesh commitment, scheduled read, runner deadline follows the meet)

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

LEAD FINDINGS ON RB-3.48b (codex/rb-3-48b @ dda97ab)
Verified: full suite 1,030 passed (lead rerun); FINAL3_K10_RH seed-1 replay 76–98, trace 3de461c0…, state 96e22a8d… identical.
League soak (210 games; 48a = 48883025588, 48b = 48921791581), per team-game: handoffs 7.8 → 6.5; points 85.8 → 85.1 (FINAL3_K10 90.9); shot-clock turnovers 6.1 → 6.2 (FINAL3_K10 3.7). The mesh did not raise the handoff rate.
Mesh runs (18 in the two sample games, from your carrier_decisions telemetry):
- The geometry now works: 11 of 18 came within 2.7 m, several within 1 m.
- The read is missed on timing. Carrier decisions during a run land about 300 ms apart; the exchange window is about 140 ms. The read only happens if a decision falls inside the last window before the meet; in the sample about half did not. Example: seed 1, t 1421897 mesh chosen with meet in 0.44 s; next decision at 1422197 sees the runner 0.07 m away with no failed condition, but the run ends at 1422288 (deadline) at 0.6 m — the hand-off window had already gone by.
- The carrier re-chooses at the next decision: mesh offered again but not chosen in several runs, so he drifts off the meet.
- The runner's deadline (travel + window, fixed at admission) expires at the meet itself: 14 of 18 mesh runs ended 'deadline'; in 11 of them the closest approach was within 10 ms of the run's end (so the runner was still closing when his commitment expired); 10 of 18 mesh runs had no read at all.
Diagnosis: decision cadence (~300 ms) is coarser than the exchange (~140 ms), and neither side holds the mesh until it happens.
Owner direction (DreLen): what matters is that the read handoff works and is useful when it is set up; freelance volume is not a target (it may matter most in scripted plays from scrimmage, a later block).
Lead aftermath probe (3 RB-3.48b games, 60 handoffs): receivers moving at ≥ 25% of top speed at the catch gained a median 13.6 m; slower receivers 4.2 m (pass catch 5.3 m). 42 of 60 receivers were below 25% at the catch, although a give is only chosen when the carrier believes the runner is in stride.

BASE
codex/rb-3-48c from codex/rb-3-48b @ dda97abeeffb2a5eb8acd167d95b4e24bdc5a35d. FINAL3_K10 stays byte-identical; only `read_handoff` behaviour changes (re-pin FINAL3_K10_RH).

TASKS (under `read_handoff`)
1. Scheduled read. When the carrier chooses `mesh`, his next decision is scheduled at the forecast meet minus one exchange window (never sooner than his reflex time; use the existing prism decision scheduler the way evasion and takedown use reflex time; carry the forecast in the intent, e.g. wait_ms). At that decision the RB-3.48a read (give/keep) runs as now.
2. Carrier mesh commitment. A carrier who chose `mesh` keeps the mesh (re-aiming at the re-forecast meet with the same runner at each decision, not re-choosing) until: the read decision in task 1, the runner's run ends, an opponent is believed to reach him before the meet (same carrier_caught test), or the forecast meet passes. Then the normal carrier menu resumes. Same mechanism shape as the runner's RunCommit.
3. Runner deadline follows the meet. On each re-aim in continue_run, set the deadline to now + re-planned travel + exchange window (not the admission-time value), so the run cannot expire at the meet. Keep the other end conditions.
4. Receiver speed through the exchange. For every give, record the runner's believed and true speed share and relative speed at the read, at handoff_start and at handoff_complete, and whether the runner's movement command changed between read and catch (and to what). Do not change behaviour for this; it is evidence for why many receivers are slow at the catch.
5. Telemetry. Per mesh: chosen time, forecast meet time, scheduled read time, actual read time and outcome (give/keep/other/none) and why it ended. Keep RB-3.48b telemetry.

GATES
a) Full suite `pytest b1 native`; b) legacy rows unchanged, FINAL3_K10 70–105, trace 9c58d15d… unchanged; c) unit tests at rating 1.0: a carrier choosing mesh with a meet 0.6 s ahead is scheduled to decide one exchange window before the meet; he keeps the mesh at an intermediate decision; mesh ends when an opponent is believed to reach him first; a runner's deadline moves with the re-planned meet; d) 2-game sample (Garvian–Ala seeds 1 and 2): mesh choices; share of meshes that reach a read (RB-3.48b: 8 of 18); read outcomes; handoff starts per team-game; share of starts and of completions in stride; task 4 speed table; run end reasons; shot-clock turnovers; e) determinism 1 vs 4 lanes; f) zero illegal-contact fouls from screens.

DELIVERY
Push codex/rb-3-48c with checkpoint; report the gate table, the d) numbers, and the new FINAL3_K10_RH reference. Do not interpret and do not tune toward any benchmark figure.
