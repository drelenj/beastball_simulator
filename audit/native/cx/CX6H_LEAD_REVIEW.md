# CX-6H lead review (catchable passing, rare head contact)

Lead: Claude · 19 Dec 2026 · delivery `codex/cx-6h` @ 92c08a01 · addenda 1–2 applied; addenda 3–4 (body grid, floating hands) were not in the block as sent. Spec 3b §9.1 corrected after this review.

## Verdict
**Recommend ACCEPT** as progress, with all three owner gates still open. Fixation is solved and fixed (k_fix 0.400; Clarity 0.7 fused σ 17.5 → 7.0 cm, on the human anchor); P1 completions 89 → 504 of 4,704; perfect-belief replay reaches the window on 1,669 of 1,677 reachable passes; opponent flagrant incidents 112 → 7 and teammate head incidents 309 → 35 in D10; dives 8.5 → 2.5 per play.

## Independent verification (lead workspace, 2 cores)
8/8 tests; `report.py --gate` exit 0; decision and contact signatures byte-identical; no Python files changed.

## Findings
1. **The gates were measured on samples too small to decide them.** The passing gate rests on 7 catchable throws; the head gates on 42 plays, where ≤ 0.01 per play means zero incidents. Next block: ≥ 500 catchable throws in the gate cell and ≥ 400 D10 plays.
2. **The severity measure is wrong (lead spec).** Impulses up to 1,177 N·s are whole-body collision impulses; dividing by 8% of body mass gave head velocity changes up to 71 m/s, impossible. Median incident 1.4 m/s is plausible; the tail is not. Spec 3b §9.1 v1.3: impulse through the head contact point only, and the head segment's measured velocity change.
3. **Fixture bug:** six D10 plays start with teammates in the same position, generating teammate incidents at kick-off.
4. **Catching:** all three catchable misses at 0.7/0.7 had set hands and forearm-first contact; the floating-hands and body-grid layers (owner design, addenda 3–4) will separate hand skill from body geometry.
5. **Live passes:** the intended receiver was reachable on 0 of 7 live paths; the one completion went to another teammate. The passer's choice of receiver is still the live failure.
6. **Save rate 56.8%** in D10 (9 hand, 12 body saves), above the owner's 20–40% band. Reported, not tuned; part 4 has the owner's levers (goal and Keeper size).

## Acceptance
**ACCEPTED** by DreLen, 21 Dec 2026 ("I accept All builds").
