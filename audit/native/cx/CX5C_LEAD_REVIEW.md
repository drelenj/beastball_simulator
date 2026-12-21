# CX-5C lead review (per-tick cost)

Lead: Claude · 18 Dec 2026 · delivery `codex/cx-5c` @ c4493a3e · no spec change (bit-identical block).

## Verdict
**Recommend ACCEPT.** Both targets met and reproduced; every output identical to CX-5B.

## Independent verification (lead workspace, 2 cores)
| Check | Result |
|---|---|
| Release build, CTest | 7/7 passed |
| Contact signature | identical to the delivery and to the lead's own CX-5B build |
| Perception outputs (`sight.csv`, `signals.csv`) | identical to CX-5B |
| Moving fixtures, witness mode | contact stream and head-event digests identical between the CX-5B library and the CX-5C library in the same paired run; identical to the committed evidence |
| ASan + UBSan with leak detection, moving fixtures under witness | exit 0, evidence identical (local LeakSanitizer works here) |
| Changed test tooling | standards-scan exemption follows a renamed constant (`sine_terms`), no widening; CI adds a sanitizer job and witness diffs |
| Python | no files under b1, native, workbooks or references changed |

## Paired timing (lead, one pair, µs per tick, CX-5B → CX-5C)
| Stage | Spread | Crowd |
|---|---|---|
| Occlusion | 7.55 → 2.56 | 19.28 → 3.34 |
| Capture | 4.26 → 3.69 | 6.11 → 5.60 |
| Geometry | 4.03 → 3.00 | 3.98 → 2.95 |
| History | 2.86 → 0.51 | 2.76 → 0.67 |
| Resolution | 0.92 → 0.17 | 7.54 → 4.11 |
| Memory | 1.70 → 1.19 | 2.01 → 1.62 |
| **Total** | **25.2 → 13.4** (target ≤ 17) | **45.4 → 20.8** (target ≤ 31) |

## Where the match budget stands
Perception and contact: 13 (spread) to 21 (crowd) µs per tick. Projection with live play about 60% of a 3,984 s match, dead time made cheap, and decisions at their part-3c budget: about 45–50 s per match, about 5× Python. The 25 s gate (10×) needs one more factor of about 2, the job of the dead-ball and adaptive-stepping work after CX-6. Capture (3.7–5.6 µs) is now the largest single stage.

## Acceptance
**ACCEPTED** by DreLen, 21 Dec 2026 ("I accept All builds").
