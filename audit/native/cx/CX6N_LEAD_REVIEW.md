# CX-6N lead review (rung N certification)

Lead: Claude · 21 Dec 2026 · delivery `codex/cx-6n` @ 60067ef7. Spec part 3b v1.4 and BUILD_LADDER anchors amended after this review.

## Verdict
**Recommend ACCEPT** as the certification bench. Rung N itself is **not certified**: 308 PASS, 42 FAIL, 130 NOT POSSIBLE. Several failures are defects in the lead's spec or gates, not in the engine.

## Independent verification (lead workspace, 2 cores)
CTest 9/9; `certify.py` exit 0 with the same 308/42/130; `report.py --gate` exit 0; decision signature byte-identical; no Python, reference or workbook files changed. 164 clips loaded into the lead viewer.

## Findings from the raw data
1. **The catch bank is mostly bounce passes.** 1,650 of the 1,800 frozen launches reach the floor before their planned arrival (every stationary pass at 10–20 m, every led and timed pass). Of the 1,354 reachable throws at Catching 0.7, 1,050 were met after a floor contact (866 secured, 82.5%) and 304 in the air (230 secured, 75.7%). The gate's yardstick is about passes caught in the air, so 80.95% answers a different question.
   - In the air: stationary at 5 m 149/150. The failures are 65 body-first contacts, 61 of them on led and timed 10 m passes; likely passes that cross the body of a receiver moving away (to be confirmed).
   - After a floor contact: 88 solid-hand and 56 forearm contacts.
   - Median planned flight of the bounced launches is 1.31 s for passes of 5–20 m; a direct 30 m/s throw covers 20 m in about 0.7 s. The passer's preference for slow floor-reaching throws is a rung D fault to trace. It was not noticed in the lead's earlier P1 reviews; median P1 arrival times were already above 1 s at 10–20 m in CX-6I.
2. **Tackle approach is fixed.** 72 of 72 contacts. All 20 uncredited tackles are balls knocked loose by an upper-arm contact, because part 3b §6 sent the whole collision's impulse to the ball (lead defect). Corrected in v1.4.
3. **Low wraps missing.** No thigh or ankle wrap was ever acquired: the tackler cannot lower himself. Specified in part 3b §4.1.
4. **Throw target gate withdrawn.** The "1 m target at 20 m ≥ 90%" contradicts the accuracy law and its own T2 targets (lead defect). The measured 35% within 0.5 m and 82% within 1 m follow the law. Speed bias at full effort is a clipped ceiling, not a fault: test the law on the motor command, and delivered speed at effort ≤ 0.9.
5. **Evasion fixture cannot certify the moves.** The pair starts 2.0–3.65 m apart, closing at rated top speed, nearly head-on; after the move the bodies coast without steering, and truck and stiff arm are judged on getting past cleanly. New definitions are in BUILD_LADDER.
6. **Opportunity handoffs** are refused when the runner is moving away (`compatible`, menu.cpp). Part 3c §10 allows standing, slower and reversing exchanges; remove that condition.
7. **Even block 16% past 1.58 s** (21/128) with one shed attempt every cadence. The owner's 18 Dec ruling lets the forces be solved to the target.
8. **Bow Accuracy uses the hand-throwing error law** (0.6° + 3.0° × (1 − rating), `bow_error`). In-band hits on a standing middle body at 0.7: 22% at 20 m, 9% at 40 m, 2% at 70 m; at 1.0: 71%, 38%, 15%. No specified law ever existed (KA-08 said rebuild). Owner question.

## Next
CX-6R (O, P and Q skipped to avoid confusion with zero and with CX-6P, CX-6Q).

## Acceptance
**ACCEPTED** by DreLen, 21 Dec 2026 ("I accept All builds").
