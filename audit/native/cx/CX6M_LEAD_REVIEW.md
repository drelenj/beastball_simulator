# CX-6M lead review (passing and tackling ladders)

Lead: Claude · 20 Dec 2026 · delivery `codex/cx-6m` @ 9f92d51b.

## Verdict
**Recommend ACCEPT** as the first rung-D ladders: they work as diagnostics and point down the ladder. Every behavioural gate missed; the causes sit on rung N.

## Independent verification (lead workspace, 2 cores)
8/8 tests; `report.py --gate` exit 0; decision signature byte-identical; no Python files changed. 60 replays (PL1, PL2, TL1, TL2, D10) loaded into the lead viewer.

## Reading (traced down the ladder)
1. **PL1 1v0 passing 50%** cannot pass while the vacuum catch fails: in the p50 body cell the ball's first contact is the body on 49% of reachable throws (forearm 6%, back of hand 4%; window entry only 46%) → 62.8% secured. That is a rung N failure of hand placement in front of the body; fix it there first.
2. **TL1 1v1 tackling 41%** at even 0.7: 20 of 33 misses never reached contact. Replay TL1·1 shows why: the tackler loops, then chases directly behind the carrier (pure pursuit, no intercept) for 70 m until the carrier runs out of bounds. Rung N tackle approach (intercept to a scripted carrier path) is not certified; non-monotone results across Tackling − Evasion follow from the approach noise.
3. **D10: 2 passes in 420 plays** after the loose-ball refit; shots 323. Passing has left the live game; the ladder must restore it from below.
4. Loose-ball values need complete subsequent possessions (CX-7 rules engine) to be fitted honestly; continuation values are estimates until then.

## Next
CX-6N (rung N certification of every action), with body catching and tackle approach first.

## Acceptance
**ACCEPTED** by DreLen, 21 Dec 2026 ("I accept All builds").
