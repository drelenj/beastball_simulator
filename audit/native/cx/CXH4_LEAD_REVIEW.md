# CX-H4 lead review

Lead: Claude · 22 Dec 2026 · delivery `codex/cxh4` @ b42330692.

## Verdict
**Recommend ACCEPT** as IMPLEMENTED and TESTED with open failures. Open-field tackling still fails (8 of 84). The main cause is the lead's spec 3b v1.6, not the build.

## Verification
CTest 13/13. TL1 `drill.csv` and `pursuit.csv`, PL1 plays and throws byte-identical. Certification identical to CX-H3. CI green on this commit. Solo (400/400 in the delivered table), calibration, dodging lab and timings read, not rerun.

Correction to the report: CX-H3 completed 24 of 72 in PL1, not 46 (46 were loose balls). PL1 went from 24 to 26.

## The lead's error
v1.6 told the defender to match the carrier's velocity and also face him. Head-on, that means running backwards at the carrier's speed. Nobody can; the engine rightly caps backpedalling. He arrives at a median 9.4 m/s relative speed and 0.83 m to the side. Meanwhile the certified head-on tackle works at full speed, 48 of 48, when the bodies meet in line. What must be cancelled is the **sideways** miss, not the closing speed.

Measured front-on tackles in professional rugby league (214 tackles, Parmley et al. 2023, doi 10.1080/02640414.2023.2273657): carrier 4.73 m/s, tackler 2.82 m/s and slowing.

## Prototype (`claude/cxh4-lead-prototype`, TL1, 84 even starts)
| Variant | Tackles | Holds | Two-handed |
|---|---:|---:|---:|
| as delivered | 8 | 2 | 2 |
| square up: 2 m/s from 1.0 s before contact (SQ=2 SL=1.0) | 29 | 0 | 0 |
| + always wrap, no delay (FW=2) | 41 | 49 | 12 |
| + drag after the hold (FW=3) | 43 | 49 | 14 |
| approach 5 m/s instead of 2 | 33 | 57 | 7 |
| grip 11.6 to 20 N/kg | 45 | 48 | 16 |
| Tackling 0.4 / 0.7 / 1.0 | 43 / 43 / 43 | 50 / 49 / 49 | 13 / 14 / 11 |

Settings were chosen on the same 84 starts, so expect a little less on new ones.

- **Two arms decide it.** With FW=3: two-handed holds 12 tackles of 14, one-handed 21 of 35.
- **Grip strength is not the limit.** Leave it.
- **The Tackling rating does nothing** once he always wraps.
- **Left to himself he does not wrap.** Pricing a hit on body contact instead of hand reach (HB) changed 29 to 30, so that is not the cause.
- **What remains:** 21 approaches miss, 16 grips are lost, 4 are evaded.

## Dodging runner, 200 starts per cell, tackles
| Defenders | w | Delivered | Prototype |
|---:|---:|---:|---:|
| 1 | 0.5 | 35 | 111 |
| 1 | 1 | 21 | 68 |
| 1 | 2 | 9 | 18 |
| 2 | 0.5 | 64 | 125 |
| 2 | 1 | 39 | 72 |
| 2 | 2 | 9 | 17 |

A second defender adds almost nothing at w = 1 and 2. Likely both run at the man the same way; not traced. Team pursuit is a later step.

## Passing
W6 spoiled an arc that was right: direct was believed 68.0% and completed 67.7%; now 48.1% against 70.9%. Bounce (78.9% against 58.4%) and loft (51.3% against 28.4%) stay too optimistic. He therefore chooses bounces, 46 of 72 throws in PL1, and completes 17 of them.

## Acceptance
ACCEPTED by DreLen, 23 Dec 2026 (CX-H through CX-H8).
