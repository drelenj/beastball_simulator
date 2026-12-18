# CX-5 lead review (contact)

Lead: Claude · 18 Dec 2026 · delivery `codex/cx-5` @ 215a8a71 · spec part 3b v1.1 (4b965dd30) with addenda 1–2, rulebook 8.3a (177052a83).

## Verdict
**Recommend ACCEPT** of CX-5 as IMPLEMENTED and TESTED for contact physics with supplied decisions. Two spec defects found by the delivery are the lead's, corrected in part 3b v1.2; they go to CX-5B with the shared-geometry performance work.

## Independent verification (lead workspace, 2 cores)
| Check | Result |
|---|---|
| Release build, CTest | 7/7 passed |
| Contact labs C1–C9, C11, signature | all passed; `signature.txt` byte-identical to the delivery |
| GCC ASan + UBSan, `cx_contact`, **leak detection on** | clean, exit 0, signatures identical. Closes the LeakSanitizer gap Codex could not run |
| C10 cost, 3 runs | total 19.2 / 19.4 / 24.5 µs per tick (Codex local 28–33, CI 30–39); pose and bounds 8.2–11.0, history 2.1–2.5, resolution 6.5, head verdict 0.56 |
| Python | no edits under b1, native, workbooks or references (diff by path); Codex's suite run 1,830 passed |
| Shared docs | rulebook and CX-4B review identical to `claude/hp002-audit`; the branch's spec 3b copy predates the flagrant line (archived copy; this branch is authoritative) |

## Findings
1. **Capture point (lead spec defect).** v1.1 used absolute velocity, so an unopposed sprinter "falls" (CP about 4.5 m ahead at 22 m/s against about 1.2 m reach). Codex flagged it and kept lab speeds at 0–5 m/s. v1.2: the test is on the velocity error against the motor layer's reference velocity.
2. **Blocking is a knife edge (lead spec gap).** With no execution noise, equal forces from rest give zero hand travel: every even block holds to the observation limit (126/126), every slight disadvantage sheds in about 60 ms. That is not a contest a calibration knob can fix. v1.2 adds rating-scaled force and timing noise on hand actions; hold-time calibration moves to after CX-6, when decisions drive the hand fight.
3. **Head-contact cost.** The lead's "few nanoseconds" estimate counted only the victim ring. The test also needs the striker's actual swept path, so strike history is stored too: 2–5 µs per tick crowded. Correct per spec, more than estimated; it should share the motion history the other consumers keep.
4. **Duplicated geometry.** Contact's pose and bounds stage (8–12 µs per tick) repeats the segment transforms perception already computes (CX-4B forced refresh 16 µs). One transform per athlete per tick, shared by perception, contact and head history, is the largest cheap saving available.
5. **Budget.** The 25 s gate over a 3,984 s elapsed match allows about 6.3 µs per elapsed millisecond for the whole engine. Crowded contact alone is 19–31 µs per tick. The gate depends on (a) crowding being a small fraction of the match, (b) shared geometry, (c) not stepping dead time at 1 ms, (d) adaptive stepping. Codex's interim contact budget, 1.5 µs per elapsed ms on average (stretch 0.25), is adopted as an engineering decision; a hard gate waits for integrated matches that measure crowd exposure.

## Next
CX-5B: gait-relative capture point, hand-fight execution noise, shared per-tick geometry and motion history across perception and contact. Then spec part 3c (decisions) and CX-6.

## Owner decision
**ACCEPTED** by DreLen, 18 Dec 2026 ("I accept up to cx-5").
