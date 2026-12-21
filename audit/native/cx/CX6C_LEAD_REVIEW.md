# CX-6C lead review (ball meets bodies, unintended contact, diagnosis)

Lead: Claude · 18 Dec 2026 · delivery `codex/cx-6c` @ 87374957 · part 2 v2.5 §4.2, part 3c v1.2 §7.1, rulebook @ 736481c26.

## Verdict
**Recommend ACCEPT** as IMPLEMENTED and TESTED for what it was asked: solid bodies (B1), avoidance (A1), body-block calibration (D3), the diagnostics, longer possessions, the opponent-only head-contact ruling, and one real numerical fix (diving tilt clamp). **The live play is still not Beastball**, and the diagnostics now point at specific behaviours, not at missing physics. D11's revised check is accepted (a claim cannot reduce pursuit at 1 m where nobody pursues; it must not increase it).

## Independent verification (lead workspace, 2 cores)
8/8 tests; `report.py --gate` exit 0; decision signature, `shots.csv` and contact signature byte-identical to the delivery; no Python files changed.

## What the diagnostics show
1. **The Keeper never touches a shot: 0 hand contacts in 37 shots.** The shots are not fast: 25–51 m/s with flights of 1.4–2.1 s (lobs; Keeper sees the release after about 0.1 s and responds about 0.1–0.4 s later). A 10 ft Keeper with a 3.0 m leap has well over a second to reach a ball dropping into a 3 m tall goal. He stands about 0.5 m in front of the line, guards (family 24), then stays or "meets" (23/21) without contact. Something between his decision, his motor execution and the contest fails. Needed: a reachability oracle per shot (could any legal Keeper motion with his perception delay have touched it?) and, where yes, which stage failed.
2. **Shots are lobs because lobs pay.** Against a Keeper who never touches the ball, a high slow shot over his head is the best option; the decision is consistent with the physics it sees. Fix the Keeper and the menu should rebalance by itself; report the hard-vs-lob values.
3. **Snap-40 passes land 4–7 m from the receiver** with negative hands-ready margins: the receiver is not where the passer believed or does not move to meet the ball. Needed: the passer's believed meeting point, the receiver's choice (Meet or not) and his path.
4. **Head contacts still frequent:** 73 opponent incidents (50 flagrant) in 42 plays. Of 166 opponent flagrant verdicts, 106 come from feet and legs: players running into heads at foot level, i.e. heads of grounded, diving or falling players. Needed: the struck player's state (standing, airborne, diving, prone) and the striker's intent per incident; avoidance must treat grounded bodies as bodies.
5. **Forces:** the 1–2.6 MN peaks are momentum exchanges resolved inside one 1 ms step (1,128 N·s over 1 ms); within the momentum-and-support bound. Report impulse, not force, in head-contact records.
6. **Longer possessions work:** 40 scrimmages, 32 tackles, 8 third-tackle turnovers, 8 strips, 2 live arrows in 16 controlled possessions.
7. Costs within limits except the deferred carrier search (6.7 ms).

## Acceptance
**ACCEPTED** by DreLen, 21 Dec 2026 ("I accept All builds").
