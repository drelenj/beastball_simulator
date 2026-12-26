# CX-H18 lead review · 26 Dec 2026

Codex build 05b76d9db. Lead final claude/cxh18-final @ 02cc2ff23.
Status: IMPLEMENTED and TESTED. Recommended for acceptance as the contact lab. Tackling and blocking themselves are not finished. Not yet ACCEPTED.

## Verified
- Clean build, CTest 19/19 locally (Codex ran 20 with the Python binding).
- Contact lab reproduced: 219 tackles from 230 touches of 269, 23 legal denials and 132 blocker fouls of 162.
- Keeper table level except the known one-touch compiler split. All other pins pass.
- With my change switched off, the lab output was byte-identical to Codex's build.

## Cause 1. A hand could stop a whole man in one millisecond
The collision used the hand's own speed with the full mass of the man behind it. Median largest hit in the lab traces: 352 kN. Published peaks: linemen on a sled 3.0 kN (Gatt 1997), shoulder tackles about 1.7 to 2.0 kN (Usman 2011) and 5.6 kN (Seminati and colleagues, frontal, dominant shoulder).
All 162 exact blocks ended with a fall. Median engagement 4 ms.

Fix: a forearm, hand or leg passes on no more than that limb's existing strength (k_push, drive_nkg). The upper arm within a trunk's radius of the shoulder still counts as body. If trunks are closing, they decide the collision. No new constant.

## Cause 2. Closing speed was tearing the grip
A runner coming into the tackler counted as load on the hands. Now only movement away or across does. Small effect on its own.

## Results
| Contact lab | CX-H18 | Lead |
|---|---:|---:|
| Exact tackles / touches | 219 / 230 | 214 / 230 |
| Exact two-hand holds | 164 | 226 |
| Median block engagement | 4 ms | 159 ms |
| Exact blocks with a fall, of 162 | 162 | 144 |
| Normal-error tackles / touches | 859 / 906 | 774 / 906 |
| Normal-error run-through tackles of 112 | 112 | 103 |

| Live, starts 103000000 and 103100000 | CX-H18 | Lead |
|---|---:|---:|
| TL1 tackles / 672 | 303 | 223 (-11.9 ± 2.6) |
| TL2S / 672 | 435 | 339 (-14.3 ± 3.4) |
| T2 / 720 | 649 | 575 (-10.3 ± 2.5) |
| Standing / 960 | 935 | 935 |
| PL1 / 72 | 65 | 65 |
| PL2 / 288 | 230 | 232 |
| Solo / 400 | 400 | 400 |

**This fails the "tackling no worse" gate, on purpose.** The old rate included tackles made by the impossible hit. Nothing was tuned to win it back.

## Tried and refused
- Whole arm soft, shoulder included: TL1 fell to 26%. A tackler a few centimetres off line lost his shoulder hit.
- Extra resistance from a planted palm: no change to any result, removed.

## Found, not fixed
- **Nobody ever plants his feet.** `braced` is read in the engine and set only in tests. In a lab experiment on an earlier form of the fix, planting before contact cut falls from 143 to 36 of 162 and fouls from 128 to 36. With rigid arms it left 142 falls. The planted man was then run around (107 breaches), so the skill is to slide across, then plant.
- **Trunk hits** still happen in 1 ms. The momentum is right, the force and the timing are not.
- **Falling is one step or nothing.** A 0.7 man falls in the same millisecond that a hit changes his speed by more than 2.57 m/s.
- **Controlled arrival** is the wrong test. It asks him to cancel all closing speed within one step. 214 of 230 touches became tackles while 7 trials passed it.
- **Ratings barely show in contact.** On the normal-error sweeps StiffArm, Takedown, Balance, Truck, Evasion, and Strength in a tackle, change no count between .5 and 1.0. The banks are only 8 to 16 trials a level and mostly far from the margin.
- chest_error and cut_mix were fitted on TL1 under the old collisions.

## Owner question
Rulebook 8.2 makes any off-ball contact outside the shoulder-to-hip band a minor foul. A blocker who is falling and brushes legs is therefore penalised. Recommended reading: no call unless he goes at the legs on purpose.

TL1 now loses 134 tackles to a lost grip (71 before). 182 of the lost grips are two-handed and 136 one-handed.

Not rerun: hosted CI on this branch, CPU cost, real play cards.
