# CX-6I lead review (catching in two layers, real severity, 420 plays)

Lead: Claude · 19 Dec 2026 · delivery `codex/cx-6i` @ bfd34cef · part 3c v1.4 and part 3d v1.2 written after this review.

## Verdict
**Recommend ACCEPT** as measurement and progress. The two catching layers work as designed and the 420-play sample finally makes the live picture readable. All four owner gates are still missed; the reasons are now specific.

## Independent verification (lead workspace, 2 cores)
8/8 tests; `report.py --gate` exit 0; decision and contact signatures byte-identical; no Python files changed.

## What the numbers say
1. **Hand skill is nearly there.** Floating hands secure 71% → 94% from Catching 0.4 to 1.0 (91.1% at 0.7 against the 93% gate). The shape is right; the remaining two points sit in the catch law's numbers (part 2 v50), a calibration item rather than a bug.
2. **The body costs 23 points** (median body 67.7%), mostly forearm-first contacts with set hands (186). Part 3d v1.2: palms lead along the incoming path, forearms and elbows trail.
3. **Live forecasts are stale.** Expanded D3: goals forecast 35% vs 26% actual (3.9 SE), tackles 12% vs 1%, strips 0.06% vs 1%. Shooters overrate shots and carriers overrate the tackle threat, both pushing toward shooting (360 shots, 53 passes, 194 carries in 420 plays). Cause: the action priors were built before the current Keeper and defence. Part 3c v1.4: priors are league knowledge fitted from the engine's own live play, refitted with the EP table to a fixed point.
4. **The defence barely tackles live:** 2 tackles in 420 plays (32 in the controlled possessions). Defending's commit decision needs tracing.
5. **Live receivers:** reachable on 10 of 53 intended passes.
6. **Head incidents come mostly from avoidance:** 32 of 38 opponent flagrants during avoidance, 22 on prone athletes; teammate incidents led by avoidance into falling players. Avoidance steers around one body into another and does not anticipate falling bodies.
7. **Severity:** opponent flagrants reach the owner's rate with a minimum head velocity change of 2.47 m/s (about 1.1 m/s in human terms, a light knock); teammate incidents would need 8.3 m/s, so those must be fixed by behaviour. Owner decision pending.

## Owner decision
**ACCEPTED** by DreLen, 19 Dec 2026. Head-severity threshold: wait one block (behaviour fixes first). Floating-hands 93% target moved to part 4 calibration (reported, not gating); the body layer (p50 ≥ 90%) remains the catching gate.
