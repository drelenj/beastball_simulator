# HP-002 · Neon round 4 review (RB-3.46 contact layer)

Lead: Claude · 6 Dec 2026 · Neon round 4 on claude/neon-blocking @ cb01aba · lead merge claude/rb-3-46-r4 @ fae156f (soak engine a9a9f42) · lab run 47645812924 (11,600 NEW-arm drives; OLD arm reused from 47607449929, deterministic) · soak run 47646194114 (204 of 210 games; 3 hung, 3 queued behind them)

## OWNER BRIEFING

1. **Accomplished.** Round 4 applied and verified. Switches off: nothing changes (FINAL2_K10 46–92, same trace; full suite 999 passed). Switches on: new reference 82–111. Full lab and league soak run and analysed.
2. **What it fixes.** The three defects targeted are mostly fixed. Freeze fumbles are back to today's level (0.15 per drive vs 0.18). QUICK no longer throws away the ball (out of bounds 76% → 16%) and almost triples its scoring. BLOCK against base zone now beats today's engine (1.54 vs 1.29 points per drive). Play-clock and attempt-share gates are back to baseline.
3. **What is still wrong.**
   - **A hang.** 3 of 210 league games never finish: a Keeper's body block on a low ball repeats forever at one instant. Core-engine edge case (zero-cooldown body block); round 4 makes it reachable.
   - **The swarm defence got much stronger.** The new Archer-dodge cut is overvalued, so carriers jink sideways at every Archer draw (about 6 times per drive against the swarm, with about 1 arrow fired) and get tackled. Tackle-ended drives 10% → 26%; equilibrium 0.80 → 0.56 points per drive.
   - **League:** scoring −6.6 points per team (z −3.2); out-of-bounds turnovers +3.3 (z +6.2, a gate); fumbles +3.8; passes −7%.
4. **Blocking.** The hang blocks any soak with the switches on. Not a KEEP.
5. **Recommended action.** Paste RB-3.46b to Codex (adopt round 4, fix the hang). Send Neon `neonfb5.zip` (cut valuation, passing, boundary). Switches stay off by default.

## Lab: points per drive, five common spots (OLD | R3 | R4)

| Offence \ Defence | FREE | MAN | BASE_ZONE |
| --- | --- | --- | --- |
| FREE | 0.56 \| 0.61 \| 0.36 | 1.12 \| 0.65 \| 0.70 | 1.24 \| 0.70 \| 1.24 |
| VERT | 0.52 \| 0.41 \| 0.20 | 1.01 \| 0.73 \| 0.62 | 1.14 \| 0.73 \| 0.93 |
| BLOCK | 0.80 \| 0.79 \| 0.56 | 1.20 \| 0.92 \| 0.96 | 1.29 \| 0.64 \| 1.54 |
| LANE_IS | — \| 0.35 \| 0.13 | — \| 0.48 \| 0.41 | — \| 0.50 \| 1.08 |
| LANE_OS | — \| 0.37 \| 0.20 | — \| 0.72 \| 0.57 | — \| 0.62 \| 0.98 |
| QUICK | — \| 0.12 \| 0.28 | — \| 0.24 \| 0.50 | — \| 0.15 \| 0.61 |

R4 SE 0.03–0.09. Play-call equilibrium: OLD 0.796 (BLOCK v swarm), R3 0.676, R4 0.560 (BLOCK v swarm). Per drive (FREE/VERT/BLOCK/JET, all spots): passes OLD 0.44, R3 0.19, R4 0.24; freeze fumbles 0.18, 0.33, 0.15; tackle-ended 10.1%, 14.8%, 25.5%. QUICK R4: interceptions 22% of drives.

## Swarm mechanism (R-50 BLOCK v FREE, 16 drives each, `swarm_replay_r3_r4.txt`)

R3 → R4: tackles 13 → 26; first tackles as early as 2.6 s; carrier chose `archer_cut` 97 times against 18 arrows released; run-through/dodge 54 → 14. `archer_cut` is valued `best carry + 0.35 + 0.25 × agility` regardless of nearby tacklers, of draw progress, or of distance to the Archer. It beats running forward at every draw cue, including feints and re-aims. Agility raising the value also makes the rating a tendency, against the standing principle.

## League soak (204 games; per team-game; z = Δ/SE)

| Measure | K10 | R4 | Δ (z) | R3 |
| --- | ---: | ---: | ---: | ---: |
| Points | 85.7 | 79.1 | −6.6 (−3.2) | 84.5 |
| Possessions | 114.7 | 116.1 | +1.4 (+2.2) | 114.8 |
| Parity slope | 4.86 | 3.99 | −0.87 (−1.6) | 4.64 |
| Passes | 257 | 239 | −18 (−10.9) | 220 |
| Fumbles | 20.8 | 24.6 | +3.8 (+9.5) | 25.9 |
| Boundary turnovers | 26.2 | 29.4 | +3.3 (+6.2) **gate** | 27.5 |
| Play-clock turnovers | 4.85 | 4.86 | 0.0 | 6.16 |
| Interception turnovers | 26.9 | 27.3 | +0.4 (+0.7) | 24.9 |
| Attempt share | 37.5% | 37.2% | −0.2 pp | 42.6% |

## Hang (ENGINEERING; RB-3.46b)

r026-s1 and ga-s07 reproduced locally (`hang_*.txt`): a Keeper body block on a ball at z 0.11 m sends it into the turf; the same-millisecond ground bounce returns exactly the incoming velocity; the Keeper's body (moving 11–15 m/s, possibly an interpolation artefact over a 2 ms sub-step) is again in contact; body blocks have zero cooldown. 2 log events per cycle at a fixed clock. Round 3's soak finished all 210 games.

## Addendum · RB-3.46b (Codex @ 7e235fe), lead check 6 Dec

- Neon round 4 files byte-identical to cb01aba. Fix: an athlete may contact the same ball once per millisecond (contact_layer on, all athletes alike); event-storm watchdog (>200 events at one timestamp) everywhere on native-rb/3.
- Lead replays: FINAL2_K10 46–92, trace 7c1ad1f3… unchanged; FINAL2_K10_CL 61–81, trace 24c1e3ba…, state and digest match Codex.
- League soak 47673599509: 210 finished, 0 failed, 0 missing, 37 min. Versus the round-4 soak no measure moves beyond noise (points +0.3, z +0.2). Versus K10 the round-4 picture stands: points −6.2 (z −3.1), boundary turnovers +3.4 (z +6.5, gate), fumble turnovers +2.2 (z +11.8), passes −18 (z −11.1), possessions +1.6 (z +2.4).
- Keeper body speeds at the three original loops were real (10.9–15.1 m/s, Codex: stored and capsule estimates agree). Flag for a later physics check: above an elite human sprinter's peak (~12.4 m/s), for a 3 m, 260 kg athlete.
