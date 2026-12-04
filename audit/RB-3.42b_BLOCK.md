RB-3.42b — DRILL v2 refit from the existing grades (no new rollouts)

ROLE AND RULES
Same as RB-3.42 (Codex builder, codex/ branches only, OWNER BRIEFING first, DESIGN COMPLETE / IMPLEMENTED / TESTED, no keep judgements, canon and standing principles unchanged).

BASE
Branch codex/rb-3-42b-refit from drill-results/47319751602 @ 6d0b64a (it contains the code at 39d2a7d plus the 3,840 grade files, mining records and artifact). Everything in this block runs locally from those grades in minutes. Do not start a new Actions run.

LEAD FINDINGS (recomputed from the grades)
1. Weighting bug: weights 1/SE^2 of CRN paired differences. Options that equal the reference on 23 of 24 replicates get a tiny SE and huge weight; the top 1% of options carry 99% (carrier) / 100% (Archer) of total weight, all with r near 0, so the fitted scale collapses to 0.0013 / 0.0011. Unweighted slopes are 0.066 / 0.035. D2 reference game became 67-148 (FINAL2 57-117).
2. The Gauge compares each choice with the best of 8-12 noisy option means, so regret (about 0.6 points for every arm and rating) is mostly selection noise.
3. V_ref takes the mean of max(0, best strike r), which has the same upward bias.

TASK 1 — Fix the fit
- Weights: equal weight per MOMENT (each moment's options share weight 1, i.e. 1/n_options each). No inverse-variance weights.
- Keep everything else of B2 (scale a_s, cells, shrinkage toward zero, k_s by 4-fold game CV over TRAIN games 2001-2032, scale chosen between unit and fitted by the same CV).
- V_ref: use split replicates. Pick the best strike on replicates 1-12, score its r on replicates 13-24 (and the reverse; average). Report with SE.

TASK 2 — Honest Gauge (HOLDOUT games 2033-2040)
For every moment: choose with the decision model using values computed from replicates 1-12 only where the arm needs learned values (cells are fitted on TRAIN, so only the selection noise matters here) and score the chosen option's mean return on replicates 13-24; repeat with the halves swapped; average. Regret reference = the option with the best mean on the scoring half is NOT used; report instead the mean relative return of the chosen option (higher is better) per stage x rating {0.40, 0.70, 1.00} x arm, with paired SE over moments, plus the oracle (best option chosen on the other half) as a ceiling.

TASK 3 — Three value arms (decision error stays 0.75 x (1 - r) on the option values; only the values change)
- HAND: today's values.
- D2-H (hand units): value = h + c(cell) / a_s, i.e. corrections converted into hand units; the error keeps today's meaning.
- D2-P (points units): value = a_s x h + c(cell), i.e. values in points; the same error width is then large relative to the values.
Archer for all arms: hold = 0; the shadow price term applied after, in the arm's units (D2-H: today's price; D2-P: price with V_ref from Task 1).
Report per arm: Gauge table (Task 2), choice shares by option kind at 0.70 (carrier kinds; Archer hold / carrier / off-ball), and the cell table.

TASK 4 — Configs and references
Add FINAL2_D2H and FINAL2_D2P to audit/native/soak/run.py using a new artifact native/oracle/artifacts/drill-v2b.json (schema oracle-drill-v2/2, SHA pinned). Play Garvian Guardians vs Ala Apex seed 1 for both and record score, trace, state and config digest in audit/native/drill2/identities.json. Leave FINAL2_D2 / FINAL2_D2V as they are (historical).

GATES
a) Full suite; b) legacy rows; c) FINAL2 57-117 trace 06cf5d64f966..., C6A, C6B identities unchanged; d) determinism of the refit (same grades -> byte-identical artifact); e) firewall test covers the new artifact.

DELIVERY
Push codex/rb-3-42b-refit with code, artifact, RESULTS-42b.md and checkpoint. OWNER BRIEFING first. No soak; the lead runs soaks on Actions afterwards.
