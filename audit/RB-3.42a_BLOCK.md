RB-3.42a — DRILL v2 fix: forced Archer strikes must be carried through to release

ROLE AND RULES
Same as RB-3.42 (Codex builder, codex/ branches only, OWNER BRIEFING first, DESIGN COMPLETE / IMPLEMENTED / TESTED, no keep judgements, canon and standing principles unchanged).

BASE
codex/rb-3-42-drill2 @ 1103c488ac4c88fa7b7f1a64cdee68fb218a7a7a. The lead CANCELLED Actions run 47263147175 before grading began (it was still in preflight). Reason below.

FINDING (lead, from your pilot grades)
In all three pilot Archer moments every strike option returned exactly the same result as hold on every one of the 24 replicates (same net points, end reason and next start), although the traces differ. Cause: ForceEmitted forces only the first turn (start the draw). About 300 ms later the Archer decides again mid-draw under the normal FINAL2 policy, and at mined moments the policy had preferred hold, so it chooses abort_draw. No forced arrow is ever released, so the experiment measures "start a draw and abandon it". The carrier side is unaffected (a carrier option is a legitimate "do this now" action and passes and shots are irreversible).

FIX 1 — Strike commitment in grading
A forced Archer strike means "shoot this target": from the forced turn until the arrow is released, every decision of that Archer emits continue_current on the forced target, then release_arrow when ready (the existing draw/aim cycle sets the timing; no new timing). The commitment ends early only if the strike becomes impossible under the rules (target no longer a legal target, budget cannot cover it under release legality, draw limit reached, period end); record which. After release, or after an early end, the normal policy resumes. Hold means the normal policy at the forced turn, as now. Record per rollout: released (bool), release delay ms, hit (bool), froze (bool), target holder at impact, end-of-commitment reason.

FIX 2 — Same meaning at runtime (D2 and D2V)
Under drill_v2 the mid-draw decision currently drops the corrections (menu.stages = ()), so a draw started on corrected values is judged on hand values one turn later and can be aborted. Make the mid-draw continue/abort comparison use the same corrected value for the pending target that started the draw (same cell, a_s and c_s, price applied as at start). With drill_v2 off nothing changes.

FIX 3 — Scale guard
a_s must not be free to collapse the hand values when the data carry no signal (e.g. a_s near 0 would make every strike tie with hold). Choose between a_s = 1 and the fitted a_s by the same 4-fold game cross-validation used for k_s; use the fitted value only if it lowers cross-validated error. Report both errors and the choice per stage.

CHECKS BEFORE RELAUNCH (add to the gates evidence)
1. Repeat gates a-f (full suite, legacy rows, determinism incl. 1 vs 4 lanes, FINAL2 57-117 / C6A / C6B identities, fidelity 20/20, firewall).
2. Pilot again (seed 2001, the same 3 carrier + 3 Archer moments, 24 CRN replicates). Report per Archer option: share of rollouts with an arrow released, hit, freeze, and the paired return difference vs hold with SE. Pass condition for relaunch: in every pilot Archer moment, at least 90% of forced-strike rollouts release an arrow, and at least one strike differs from hold in return on at least one replicate. If not, stop and report instead of launching.
3. Carrier pilot grades must be byte-identical to the 1103c48 pilot (the fix must not touch the carrier path).

DELIVERY
Push codex/rb-3-42-drill2 (fix commits + checkpoint update), then push that commit to codex/drill-run-v2-2 to start the full run. Report the run id. Same RESULTS.md content as RB-3.42 Part D, plus the Archer release/hit/freeze shares per group.

---
LEAD DECISION (4 Dec 2026, after Codex's 39d2a7d report)
The 90% release condition was mis-specified by the lead: it mixed "forcing works" with "how often a live possession
lasts through a draw". Plumbing is proven by moment 2001/1831337 (192/192 released, hits and freezes, 129 strike
replicates differ from hold). The shortfalls elsewhere are legitimate rule outcomes (scores, turnovers, targets
entering a zone, insufficient freeze points), and they belong in the value of starting a draw. Gate overridden;
full run dispatched by the lead on 39d2a7d: Actions run 47319751602 (workflow_dispatch, codex/rb-3-42-drill2).
Watch items for the review: fitted scales (pilot hand-only slopes were carrier 0.03, Archer -0.09; a near-zero or
negative scale would swamp or invert choices), choice shares at 0.70, and the Gauge.
