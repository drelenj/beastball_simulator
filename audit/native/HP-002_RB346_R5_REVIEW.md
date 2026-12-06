# HP-002 · Neon round 5 review (RB-3.46 contact layer)

Lead: Claude · 6 Dec 2026 · round 5 applied on codex/rb-3-46b @ 7e235fe → claude/rb-3-46b-r5 @ 30b359b (re-pin 56111fc) · lab 47681796482 (11,600 NEW-arm drives; OLD reused) · soak 47681789497 (210/210, 0 failed)

## OWNER BRIEFING

1. **Accomplished.** Round 5 verified: switches off unchanged (FINAL2_K10 46–92, trace 7c1ad1f3…); Neon's 24 tests + Codex's contact-clock tests pass (27); switches-on reference 70–105, trace 9c58d15d…. Full lab and league soak done.
2. **What it does now.** In the lab the contact layer is roughly back to today's football: points per drive 0.96 vs 1.00, passes 0.43 vs 0.44, freeze fumbles 0.21 vs 0.18. QUICK and the lane plays now score (QUICK 0.94, LANE_OS 0.93 per drive). In the league scoring rises (+5.3 per team), parity holds, no hangs.
3. **Unproven / wrong.** Not a strict KEEP: boundary turnovers still +1.9 per team (z +3.8, gate). Fumble turnovers +2.6 (+50%). The game moves toward carrying and shooting: possessions +3.0 (z +4.6), attempt share 37.5% → 40.5%, passes −3%, handoffs −12%. Play-calling equilibrium still BLOCK v swarm, 0.67 vs today 0.80 (gap ~1.5 SE).
4. **Blocking.** Nothing technical. Whether the more physical, faster, higher-scoring style is wanted is a feel call for the owner.
5. **Recommended action.** Adopt round 5 into Codex's line, switches still off (RB-3.46c). One more Neon pass on boundary and fumbles if the style is wanted.

## Lab (5 common spots; OLD | R4 | R5)

| Offence \ Defence | FREE | MAN | BASE_ZONE |
| --- | --- | --- | --- |
| FREE | 0.56 \| 0.36 \| 0.55 | 1.12 \| 0.70 \| 1.11 | 1.24 \| 1.24 \| 1.20 |
| VERT | 0.52 \| 0.20 \| 0.37 | 1.01 \| 0.62 \| 0.89 | 1.14 \| 0.93 \| 1.22 |
| BLOCK | 0.80 \| 0.56 \| 0.67 | 1.20 \| 0.96 \| 1.06 | 1.29 \| 1.54 \| 1.25 |
| LANE_IS | — \| 0.13 \| 0.28 | — \| 0.41 \| 0.75 | — \| 1.08 \| 1.21 |
| LANE_OS | — \| 0.20 \| 0.29 | — \| 0.57 \| 0.88 | — \| 0.98 \| 1.33 |
| QUICK | — \| 0.28 \| 0.53 | — \| 0.50 \| 1.06 | — \| 0.61 \| 1.06 |

R5 SE 0.05–0.09. Equilibrium: OLD 0.796, R3 0.676, R4 0.560, R5 0.672 (all BLOCK v swarm except R3). Per drive (FREE/VERT/BLOCK/JET, all spots): points OLD 1.003, R4 0.797, R5 0.963; tackle-ended 10.1%, 25.5%, 14.5%; out of bounds 15.3%, 8.1%, 11.5%. QUICK R5: interceptions 4.8% of drives (R4 22%). Swarm replay (16 drives): archer_cut 97 → 14, tackles 26 → 17.

## League soak (per team-game, z = Δ/SE vs K10)

| Measure | K10 | R5 | Δ (z) |
| --- | ---: | ---: | ---: |
| Points | 85.7 | 90.9 | +5.3 (+2.5) |
| Possessions | 114.7 | 117.7 | +3.0 (+4.6) |
| Parity slope | 4.86 | 4.51 | −0.35 (−0.6) |
| Games within 5 | 9.0% | 12.9% | +3.8 pp (+1.3) |
| Attempt share | 37.5% | 40.5% | +3.1 pp (+5.0) |
| Passes | 257 | 250 | −7 (−4.5) |
| Carry attempts | 49.6 | 56.7 | +7.1 (+6.6) |
| Boundary turnovers | 26.2 | 28.1 | +1.9 (+3.8) **gate** |
| Interception turnovers | 26.9 | 27.4 | +0.5 (+0.8) |
| Play-clock turnovers | 4.85 | 3.71 | −1.1 (−5.2) |
| Fumble turnovers | 5.1 | 7.7 | +2.6 (+14.0) |
| Freezes | 9.8 | 9.8 | 0 |

## Owner ruling, 6 Dec 2026

Contact layer ON by default. Sideline-turnover and fumble rates accepted as the nature of the sport. Lead evidence given for the ruling: boundary turnovers split by preceding event (per team-game, K10 → R5): after pass 16.3 → 14.6, after attempt 5.3 → 7.3, carrier out 4.0 → 5.3; possessions lost in contact (fumble + nth tackle + strip, control) 12.2 → 11.3, the mix shifting from tackle count to fumbles. Boundary KEEP gate becomes boundary-after-pass. Implementation: RB-3.46c (FINAL3).
