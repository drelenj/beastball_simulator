# CX-H11 lead review

Lead: Claude · 24 Dec 2026 · Codex `codex/cxh-11` @ ec4bb6b18 (CI green, Linux and Windows) · drill added on `claude/cxh11-final` @ ab45dc0ad, no engine source changed (CI not run; local CTest 12/12). Status: IMPLEMENTED, TESTED on jogging routes. **Not recommended for acceptance yet.**

## Reproduced
PL3 at 30000000 to 30090000, 240 starts each: a 191, b 229, c 228. Paired b +15.8 ± 5.2, c +15.4 ± 5.5. Believed 94.8, caught 95.0 (c). The regression drills were not rerun; the new code acts only on plays with windows or reads.

## The gain does not carry to real routes
Codex's cards are straight lines at 3 to 4.5 m/s by moving runners. `CX_CARDS=real`: standing start, playing speed, breaks, 3v3 with a rusher.

| 240 starts, 32000000 to 32090000 | Throws | Intended | Caught per throw | Believed | Paired per start |
|---|---:|---:|---:|---:|---:|
| a routes only | 120 | 96 | 80.0% | 55.7% | |
| b windows | 120 | 91 | 75.8% | 55.7% | −2.1 ± 4.8 |
| c windows and reads | 104 | 77 | 74.0% | 88.7% | −7.9 ± 8.3 |

| 120 starts, 0.5 s slack, 33000000 to 33040000 | Throws | Intended | Caught per throw | Believed | Paired per start |
|---|---:|---:|---:|---:|---:|
| a | 36 | 29 | 80.6% | 55.2% | |
| b | 32 | 28 | 87.5% | 58.4% | −0.8 ± 4.3 |
| c | 34 | 29 | 85.3% | 89.6% | 0.0 ± 9.8 |

## Causes
1. `Search` lists only men in `memory.tracks`. Looking at read one (300 to 1500 ms), read two had a pass option in 0 of 565 decisions. Intended catches by card, a to c: slant-go 33 to 35, out-dig 15 to 33, curl-post 28 to 6, cross-over 20 to 3.
2. The pace servo does not brake before a cut: go within 0.3 m of its spot, dig and out about 3 m off.
3. `route_seconds` pins the runner's gaze on the passer for the whole route.
4. `windows-v1.txt` is fitted on 384 throws from the jogging cards alone.

## Limits of my drill
The passer stands level with the receivers, who start at the edge of his sight. Nobody is behind the rusher, so 21 to 36% of plays are runs to the goal. First version had no rusher and was discarded: every start was a run.
