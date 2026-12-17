# CX-3B lead review

Lead: Claude, 17 Dec 2026. Reviewed: `codex/cx-3b` @ `68941d890a80abbd815df0998e20aa81ad5f3d40` (checkpoint read in full; CI 50114323705 success at that head).

## Findings
1. **T9 hit-rate order: my protocol, not the engine.** The motor error is ordered exactly as specified at every speed (angular σ at top speed, running 2.07° toward, 2.27° away, 2.97° across; planted 1.78°, 1.92°, 1.98°). The hit rates fail the order because a throw away from the target at speed cannot reach 25 m (Codex shows the vacuum limit is 14.9 m), and slower balls need higher arcs. This is the same mistake as CX-3 T2 (a hit rate measures range and arc as well as precision); the lead repeated it. Ruled: gate motor error order, report hit rates.
2. **Spec defect found by the data: the planted throw.** Codex implemented v2.2 exactly: the arm had to supply whatever made the ball's ground speed G, so planting while moving away or across needed 78.2 and 68.0 m/s relative to the body, above the arm's 67.06 maximum. Corrected in v2.3: the plant boosts the arm only for approach toward the target (up to 1.20 × max at 13.41 m/s; faster approaches brake first), the body keeps half its velocity, and leftover sideways or backward motion works against the throw.
3. **T5:** passes with well-timed jumps. The 100% share for the higher jumper is a property of the fixture (he touches 24 ms earlier and the fixture ends on a failed first catch); in matches, jump timing comes from decisions with error (part 3).
4. **MSVC 19.52:** a standalone case with only standard headers reproduces the optimised access violation; GCC sanitizers are clean on our code. Treat as a compiler defect. The per-file workaround costs about 3.6–4.1× on contest resolution only; acceptable while Windows is not the simulation platform. Next steps in CX-3C: narrow the workaround to the one function (`#pragma optimize`), file the reproducer with Microsoft, retest on the next 19.52 service release and 19.53.

## Recommendation
CX-3B is IMPLEMENTED and TESTED; recommend ACCEPT once CX-3C applies the corrected planted throw. CX-3C also adds handball-style spin (owner ruling 17 Dec).
