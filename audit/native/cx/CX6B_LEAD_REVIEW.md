# CX-6B lead review (decisions II)

Lead: Claude · 18 Dec 2026 · delivery `codex/cx-6b` @ d5701f4c · spec part 3c v1.1.

## Verdict
**Recommend accepting the functions of CX-6B** (defence, communication, contested and loose balls, Keeper, Archer all exist, use only the view, are deterministic and match the reference search). **Not yet a game:** the live plays expose a lead spec gap (balls pass through bodies) and a missing behaviour (no avoidance of unintended collisions). Both are specified now (part 2 v2.5 §4.2, part 3c v1.2 §7.1) and go to CX-6C with diagnostics, before the rules engine.

## Independent verification (lead workspace, 2 cores)
| Check | Result |
|---|---|
| Release build, CTest | 8/8 passed |
| `report.py --gate` | exit 0 |
| Decision signature, `plays.csv` | byte-identical to the delivery |
| Contact signature | identical |
| Python | no files changed |

## What the live plays show (D10, 42 plays)
1. **Every regular scrimmage is an immediate long shot.** In all 36 non-snap-40 plays the snap receiver shoots at once (no pass, no carry), from 10–60 m; 31 score (86%; believed 82%, so the forecast is honest). The outcome table is identical to CX-6 with stub defence: the play is over before defence matters. Keeper save rate about 14% against the owner's 20–40% band.
2. **Likely cause, confirmed in code: the ball has no collision with bodies.** Only hand contacts inside a catch or swat attempt exist (`contest.cpp`; the torso appears only for a trap). A Keeper standing in the mouth is transparent unless his hands reach the ball in time. This is a gap in part 2 v2.4 (lead's), now closed by §4.2. Its effect on save rate is to be measured.
3. **Snap-40 plays:** one pass each, all six dropped, then out of bounds. Needs a per-pass diagnosis (hands ready, speed against v50).
4. **Bodies run into each other.** 893 head-contact segment verdicts in 42 plays of at most 4 s; 528 between teammates (315 flagged flagrant). Forces reach 1.1 MN in the records, which no collision of 200 kg bodies at these speeds can produce: a numerical spike to diagnose. No movement option prices collisions and the motor layer does not steer around bodies; part 3c v1.2 §7.1 adds both.
5. **Never seen live:** tackles, strips, possession changes, a released arrow. Controlled tests cover them; longer fixtures needed (Codex's proposal).
6. **Costs:** far groups 24–29 µs against 20; carried to the post-CX-7 performance block with the carrier.

## Owner question raised
Does illegal head contact apply between teammates? (Rulebook 8.3a says "another player".)

## Owner decision
**ACCEPTED** by DreLen, 18 Dec 2026 ("I accept all the cx-6 series").
