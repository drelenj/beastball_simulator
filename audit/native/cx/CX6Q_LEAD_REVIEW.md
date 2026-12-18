# CX-6Q lead review (carrier decision speed)

Lead: Claude · 18 Dec 2026 · delivery `codex/cx-6q` @ 790caab0 · no spec change.

## Verdict
**Recommend ACCEPT** as an exact speed-up (choices, values and menus bit-identical to CX-6P). The carrier hard limit (1 ms median) is still missed and is **carried as an open gate into the whole-engine performance block after CX-7**, not chased further on fixtures now.

## Independent verification (lead workspace, 2 cores)
| Check | Result |
|---|---|
| Release build, CTest | 8/8 passed |
| `report.py --gate` | exit 0 |
| Decision signature | byte-identical to the delivery and to the lead's own CX-6P build |
| Contact signature | identical |
| Fast vs reference | 17,726 / 17,726 identical, zero regret |
| Cost (lead machine) | carrier 2.60 ms (p90 3.49), with active search 3.15 ms (p90 3.66); near 19.3 µs, far 13.3, Keeper 50.2, Archer 16.9 |

## Why stop optimising the carrier here
- Returns per round are falling (21.6× in CX-6P, 1.6× in CX-6Q); the remainder (about 2 ms) is trajectory construction and valuation spread over the whole search.
- The fixtures have stub defenders and short plays. CX-6B changes what carriers face, and CX-7 gives whole matches whose real distribution of carrier situations is what the budget must be met on. Optimising against fixtures risks optimising the wrong cases.
- Projection now: decisions about 39 s per match plus perception and contact about 36 s, roughly 75 s per match, about 3.3× faster than Python. The 25 s gate is still the requirement; the performance block after CX-7 (dead-ball handling, adaptive stepping, carrier search batching as Codex proposes) is where it gets met, measured on whole matches.

## Owner decision
**ACCEPTED** by DreLen, 18 Dec 2026 ("I accept all the cx-6 series").
