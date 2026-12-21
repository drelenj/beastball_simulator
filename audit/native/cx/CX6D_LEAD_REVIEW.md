# CX-6D lead review (Keeper, receivers, grounded bodies)

Lead: Claude · 18 Dec 2026 · delivery `codex/cx-6d` @ d42efe32 · no spec change.

## Verdict
**Recommend ACCEPT.** Real fixes with matched before/after evidence: the Keeper now braces at his line, revises his target from observations and attempts contact; save rate 2.7% → 22.2% (inside the owner's 20–40% band, though mostly body blocks: 10 body, 1 hand); opponent head incidents 73 → 46, flagrant 50 → 33; live marginal calibration all seven outcomes within 2 SE. Passing is still broken; the per-pass audit now shows why.

## Independent verification (lead workspace, 2 cores)
8/8 tests; `report.py --gate` exit 0; decision and contact signatures byte-identical to the delivery; no Python files changed.

## Lead reading of the audits
1. **Passes are thrown to where the receiver was, not where he is going.** In every snap-40 pass the aim point sits within about 1 m of the receiver's position at release (e.g. aim 39.6, 61.7; receiver starts 40.2, 61.0) while he runs 4–5 m downfield during the 0.3–0.5 s flight; gap to aim 5–8 m. The passer's forecast of a teammate running a called route is the failure, not the receiver's hands.
2. **The receiver rarely knows the ball is coming.** Pass signal never sent or sent at release in most cases; the ball is in his view at zero or one decision (running away from the passer); Meet chosen in 2 of 36 audited cases; hands-ready margin always negative. The pass signal must reach him before release when a pass to him is planned, and his gaze should value the passer when a pass is likely (3c §6, §12).
3. **Keeper hand saves:** 30 of 36 shots reachable by the oracle; 26 lost to forecast or target misses (his estimate of the flight). Codex's observer-only replay proposal is the right next step.
4. **Prone players:** the largest head-incident state after the fixes (20–32 opponent incidents per arm, nearly all flagrant, nearly all with the prone body seen). Avoidance does not yet make runners step around a seen body on the ground, and the counts suggest many players end up prone; report why (dives, falls) and how often.

## Acceptance
**ACCEPTED** by DreLen, 21 Dec 2026 ("I accept All builds").
