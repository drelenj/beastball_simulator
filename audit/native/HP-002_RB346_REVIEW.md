# HP-002 · RB-3.46 review: Neon contact layer, lab and league soak

Lead: Claude · 6 Dec 2026 · Codex checkpoint `codex/rb-3-46-contact` @ fd5155e · lab run 47607449929 (17,500 drives) · soak run 47608501858 (210 games)

## OWNER BRIEFING

1. **Accomplished.** Neon's contact layer is in Codex's line, switched off, with the engine byte-for-byte as Neon delivered it. I re-ran both reference games myself: switches off 46–92 (unchanged), switches on 64–97 (matches Codex). The full lab and a full league soak with all five switches on are done and analysed.
2. **What it does now.** Real blocking contests, sheds, hit-sticks, brace / dodge / run-through, off-ball hand-fighting, lane plays and a quick game all run in full games with no illegal-contact fouls. League scoring and parity are unchanged.
3. **Unproven / wrong.** It does not make better football yet. In the lab, offence gets worse (play-call equilibrium 0.80 → 0.68 points per drive). In the league, passing falls 15%, fumbles rise 25%, tackles fall 16%, and the boundary and play-clock gates regress beyond 2 SE. Three defects explain most of it (below).
4. **Blocking.** Not ACCEPT-able as the default. Nothing blocks keeping it behind switches.
5. **Recommended action.** Keep all five switches off by default. Send Neon the three defects for a round 4 (bundle `neonfb4`). Re-run the same lab and soak on the fix.

## Verification

| Check | Result |
| --- | --- |
| Neon b0066c9 is an ancestor of fd5155e; native/ diff since b0066c9 | only `native/rulebook/test_rb346_lab.py` added |
| FINAL2_K10 preflight, lead replay | PASS 46–92, trace 7c1ad1f3… |
| FINAL2_K10_CL preflight, lead replay | PASS 64–97, trace dc411b7a…, digest e9f94544… |
| Soak | 210 finished, 0 failed, 0 missing |
| Lab | 17,500 drives collected; lead tables recomputed from raw (`rb346lead/lab_tables.txt`) |

## League soak: FINAL2_K10_CL vs FINAL2_K10 (per team-game, z = Δ/SE)

| Measure | K10 | K10_CL | Δ (z) |
| --- | ---: | ---: | ---: |
| Points | 85.7 | 84.5 | −1.2 (−0.6) |
| Possessions | 114.7 | 114.8 | +0.1 (+0.2) |
| Parity slope (OVR 0.422) | 4.86 | 4.64 | −0.22 (−0.4) |
| Games within 5 | 9.0% | 11.0% | +1.9 pp (+0.7) |
| Attempt share | 37.5% | 42.6% | +5.2 pp (+8.7) |
| Save rate | 25.9% | 28.4% | +2.5 pp (+3.8) |
| Passes | 257 | 220 | −37 (−22) |
| Carry attempts | 49.6 | 58.4 | +8.8 (+8.4) |
| Tackles made | 75.6 | 63.3 | −12.3 (−13.5) |
| Fumbles | 20.8 | 25.9 | +5.1 (+11.9) |
| Interception turnovers | 26.9 | 24.9 | −2.0 (−3.1) **gate improves** |
| Boundary turnovers | 26.2 | 27.5 | +1.3 (+2.6) **gate regresses** |
| Play-clock turnovers | 4.85 | 6.16 | +1.3 (+5.4) **gate regresses** |
| Arrows / freezes | 22.8 / 9.8 | 19.7 / 10.0 | hit rate 43% → 51% |

KEEP rule: two gates regress by more than 2 SE, so not a KEEP. Attempt share moves 5 pp; whether more shots is wanted is a canon/feel question for the owner.

## Lab: points per drive, pooled over S40, R-own40, R-50, R-opp40, R-opp30 (OLD | NEW)

| Offence \ Defence | FREE | MAN | BASE_ZONE |
| --- | --- | --- | --- |
| FREE | 0.56 \| 0.61 | 1.12 \| 0.65 | 1.24 \| 0.70 |
| VERT | 0.52 \| 0.41 | 1.01 \| 0.73 | 1.14 \| 0.73 |
| BLOCK | 0.80 \| 0.79 | 1.20 \| 0.92 | 1.29 \| 0.64 |
| LANE_IS | — \| 0.35 | — \| 0.48 | — \| 0.50 |
| LANE_OS | — \| 0.37 | — \| 0.72 | — \| 0.62 |
| QUICK | — \| 0.12 | — \| 0.24 | — \| 0.15 |

SE ≈ 0.05–0.09. Play-call game (zero-sum, exact LP):

| Engine | Value | Offence | Defence |
| --- | ---: | --- | --- |
| OLD | 0.796 | BLOCK 100% | FREE swarm 100% |
| NEW | 0.676 | FREE 62%, BLOCK 38% | BASE_ZONE 74%, FREE 26% |

The equilibrium does change: the swarm stops being the dominant defence and base zone takes over. Neither LANE play nor QUICK enters the offence's mix. Caveat: the lab Archer spends with a one-drive budget (about 3.7x the game rate), so the lab exaggerates the Archer effect below; the soak shows the same direction (higher hit rate) at smaller size.

## Defects found

**D1 · The lone breakaway gets frozen.** Against base zone, NEW's snap receiver keeps the ball and runs 30–40 m alone toward a corner; the defending Archer freezes him at about 3.6 s and the freeze fumble ends the drive. Lab, BLOCK vs BASE_ZONE: freeze fumbles 0.30 → 0.83 per drive; Archer hit rate in replays 27% → 60%. In OLD the same drives kept the ball alive with repeated handoffs (one replay: 10 handoffs in 3 s), which incidentally broke the Archer's aim. In NEW, handoffs nearly vanish (replays 14 → 3) because the receiver's man defender is sealed by the snapper's sustained block, so the receiver is never held, and teammates stay in sustained blocks or off-ball hip-jockeying instead of escorting him. Two behaviours are missing: (a) the carrier responding to a visible Archer draw (cut, hand off, pass) as a belief-driven option scaled by decision quality; (b) blockers releasing from a sustained block once the carrier is past the block point, to escort and to cover fumbles. Switch ablation (`rb346lead/ablation.txt`, 72 drives each): every switch alone raises points (0.54 → ~1.0), all five together fall back to 0.50 with freezes 0.40 → 0.67 — the defect is an interaction, not one switch.

**D2 · QUICK throws out of bounds.** 79% of QUICK drives end out of bounds. Replays: the receiver throws at about 0.45 s after the catch, roughly 53 m/s almost square to the sideline, to the quick target; nobody touches it and it crosses the sideline about 1.2 s later. The quick route's aim point or the target's break is wrong (the throw is not landing on a receiver), or the target never turns for the ball.

**D3 · Passing is suppressed.** Passes per drive fall in every shared cell (lab BLOCK/MAN 0.27 → 0.06; FREE/MAN 0.30 → 0.08) and 15% in the league. Carrier contact options (run through ≈ 2.8, dodge ≈ 3.3) and the lane-gap carry (≈ 2.5) are scored on a scale that outbids the pass. This is the same pattern as round 1, where off-ball contact crowded out blocking: options added to the Menu need calibrated values against the existing ones.

## Evidence

`audit/native/rb346lead/`: lab_tables.txt, equilibrium.txt, soak_compare.txt, ablation.txt, timelines_R50_BLOCK_BASEZONE.txt, scripts lab46.py, lab46b.py, diag46.py, cmp_soak.py.
