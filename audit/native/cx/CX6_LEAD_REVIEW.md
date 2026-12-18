# CX-6 lead review (decisions I)

Lead: Claude · 18 Dec 2026 · delivery `codex/cx-6` @ 8b8f2c4e · spec part 3c @ ab97de829 (v1.1 after this review).

## Verdict
**Recommend accepting the functions of CX-6, not its speed or its calibration claims** (as with CX-4 and CX-4B). Every decision mechanism in the spec exists, runs through the real physics, respects the information boundary and is deterministic. Two gates stay open and go to CX-6P before the defence block, because CX-6B would build on the same machinery: decision cost is about 600× over budget, and the calibration test was partly mis-designed by the lead.

## Independent verification (lead workspace, 2 cores)
| Check | Result |
|---|---|
| Release build, CTest | 8/8 passed (74 s) |
| Decision signature (`report.py`) | byte-identical to the delivery |
| CX-5C contact signature and moving witness evidence | identical: earlier layers untouched |
| EPV seed rebuild (`seed.py --check`), standards scan | exact; clean |
| Scope | no Python files changed; spec copy on the branch predates the 18 Dec §14 ruling (archived copy) |
| Decision cost (lead machine) | carrier median 95.7 ms, near-ball 130 µs: reproduces Codex's 98 ms / 166 µs |

## Findings
1. **Speed is the blocking problem.** Carrier decisions cost 96 ms against 150 µs. Off-ball 100–230 µs against 10–30. Projected over live play (about 2,400 s) that is roughly 21 minutes per match for decisions alone, about 5× slower than Python. Cause (Codex's profile): every candidate pass and shot is integrated tick by tick through the full flight law, again for every target, flight time, arc and refinement; races and threats are rebuilt from scratch at each decision. The physics of flight does not change between candidates: with Magnus off, a flight in its vertical plane depends only on launch speed and elevation, so it can be tabulated once per build and looked up, with the chosen option re-solved exactly. Arrival races have a closed form under the part-1 motion law.
2. **Calibration: the misses are mostly the test, and the lead wrote the test.** The lane fixtures fix the interceptor's and receiver's hand targets while the forecast treats them as uncertain and mobile; the wrap fixtures impose a rip or a drive while the forecast prices both. Comparing a marginal forecast to a conditional world will miss by design (strip 45% vs 29%, tackle 33% vs 67%). Spec v1.1 splits forecasts into action priors and conditional physics, gates the conditional part in fixtures that hand the forecaster the imposed conditions, and gates the marginal part in live play once defence decides (CX-6B).
3. **A real residual remains in the lane physics:** even per arc, catches run about 5 points above forecast and bounce interceptions are forecast at 6.6% against 0%. Codex's proposal 1 (separate first touch, body arrival and hand readiness) is the right diagnosis path.
4. **Tackle surrogate on 18 rows** (fall, escape and strip on 1,225–2,401). Needs its own grid.
5. **D10 is a plumbing proof only.** 42/42 plays end; 36 shots, 6 passes, 31 goals, 0 tackles. With stub defenders that never commit a takedown and Keepers not deciding, carriers shoot. No tactical reading.
6. **D1 is honest:** 54/54 dispositions, finite search coverage; "no exclusion without a rule or physics citation" holds for the register.

## Next
CX-6P: flight tables and closed-form races; reuse across consecutive decisions; conditional calibration per spec v1.1; first-touch, arrival and hand-readiness decomposition; tackle grid. Then CX-6B (defence).

## Owner decision
**ACCEPTED** by DreLen, 18 Dec 2026 ("I accept all the cx-6 series").
