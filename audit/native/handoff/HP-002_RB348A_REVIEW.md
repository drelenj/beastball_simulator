# HP-002 lead review — RB-3.48a (codex/rb-3-48a @ ac31c83)

Status: IMPLEMENTED / TESTED by Codex; lead-verified. Not a KEEP yet (behaviour target not met).

## Verification
- Diff scope: read_handoff.py, run_by.py (telemetry), prism_core commitment hook, handoff_block wait, port/run plumbing, tests, soak pin.
- Full suite (lead rerun): 1,026 passed, 23 subtests.
- FINAL3_K10_RH seed-1 replay: 63–79, trace 325ac925…, state 55d92692…, config 09a6fee7… — identical.

## League soak (210 games; FINAL3_K10 47750277981 vs FINAL3_K10_RH 48883025588)
See soak_final3_vs_RH48a.txt. Handoffs 155.1 → 7.8; passes 249.9 → 244.2; points 90.9 → 85.8 (z −2.5); possessions 117.7 → 116.4; shot-clock turnovers 3.7 → 6.1 (z +9.6); carry attempts 56.7 → 49.1; tackles attempted 237 → 200; fumbles +1.8, strips +2.2; parity slope 4.5 → 4.0 (z −0.9).

## Run-by probe (rbprobe.py, seed 1 full game; Codex run records seeds 1–2)
- 801 runs, carrier saw runner eligible on 25 (3%).
- Seed 1 end reasons: carrier_changed 199, deadline 92, ball_released 68, exchange_point_passed 21, command_ended 6. Median run 0.3 s vs planned 1.1 s.
- Full-length runs (deadline + passed, 113): closest approach median 4.3 m; 37 within 2.7 m; 5 seen eligible.

## Against the NBA benchmark
1 handoff per 31 passes (NBA ~1 per 8); 43% of starts in stride (NBA 68%).

## Conclusion
Pressure handoffs are gone without passing taking their place — the hot-potato defect is fixed. The read handoff itself barely happens because the exchange is one-sided: the carrier ignores the runner until the last 0.14 s. Next block: RB-3.48b (mesh).

# RB-3.48b (codex/rb-3-48b @ dda97ab)
Verified: suite 1,030 passed; seed-1 replay 76–98, trace 3de461c0… identical.
Soak 48921791581 (soak_final3_vs_RH48a_RH48b.txt): handoffs 6.5 per team-game (48a 7.8); points 85.1; shot-clock turnovers 6.2. No gain.
Mesh runs (18 in sample): 11 within 2.7 m, so geometry works; 10 of 18 had no read. Carrier decisions ~300 ms apart vs ~140 ms exchange window; carrier re-chooses off the mesh; runner deadline expires at the meet (14 of 18 ended 'deadline', 11 with closest approach within 10 ms of the end).
Next block: RB-3.48c (scheduled read, carrier mesh commitment, runner deadline follows the meet).

# RB-3.48c (codex/rb-3-48c @ 4e18a56)
Verified: seed-1 replay 82–86, trace 3f835e00… identical. Soak 48978068572: handoffs 7.1, points 85.8, shot-clock turnovers 6.2 — no change from 48b.
Scheduled reads fire on time. 61 of 75 meshes paired the carrier with a teammate not on a committed run (20 reached a read); 14 with committed runners (11 reached a read).
Aftermath (3 games): after-handoff gain median 5.2 m (48b 7.1 m); in-stride 6.4 m (48b 13.6 m), n=21, wide spread — not distinguishable at this sample size.
Next block: RB-3.48d (run call; mesh only with called runners). Adds a communication primitive next to comms.pass_call — owner decision.

# RB-3.48d (codex/rb-3-48d @ cd68609)
Verified: seed-1 replay 78–116, trace c77b0901… identical. Soak 48994460889: handoffs 6.8, points 85.2, shot-clock turnovers 6.2, parity slope 4.48 — no league change from 48c.
Aftermath (3 games, aftermath_rh48d.txt): after-handoff gain 6.5 m, poss pts 2.40 (pass catch 5.5 m, 1.98); coordinated 3, opportunity 35, untagged 8.
Called runs: 75% of carrier checks fail passing_speed — runner still accelerating; call latency 200 ms vs 300 ms median run.
League play has no play calls: port.tactics stays {'A': None, 'B': None}, so no scripted scrimmage play (lane, quick, JET) runs in league games; 'planned' handoffs are structurally zero.
Next block: RB-3.48e (called mesh judged on the call's forecast). Play calling: owner question.

# RB-3.48e (codex/rb-3-48e @ e70975a)
Verified: seed-1 replay 62–119, trace 643b3746… identical. Soak 49022700192: handoffs 7.2, points 84.8, shot-clock turnovers 6.2, parity slope 4.16 — no league change.
Aftermath (seeds 2–3, aftermath_rh48e.txt): after-handoff gain 9.5 m, poss pts 2.82 (pass catch 6.0 m, 2.36); coordinated 4 (8.6 m), opportunity 37 (9.7 m).
Called meshes 56 chosen, 10 read. Losses: meet_passed 10 (scheduled read after the meet in all 10 — reflex floor), run ended ball_released at mesh choice 9, read_unavailable 14 (forecast optimistic; correct refusal).
The lead's 8 'untagged' were a lead-side artefact (Codex join by command ID matches all).
Next block: RB-3.48f (feasible meshes only; stale ball-status investigation; forecast accuracy).

# RB-3.48f (codex/rb-3-48f @ de1386f)
Verified: seed-1 replay 68–141, trace db557342… identical. Soak 49062315384: handoffs 7.1, points 88.4 (48e 84.8; FINAL3 90.9), shot-clock turnovers 6.0, fumbles 24.6, parity slope 3.74.
Aftermath, 6 games (seeds 2–7), 108 handoffs (aftermath_rh48f.txt): all handoffs gain 5.7 m, poss pts 2.48 (pass catch 6.3 m, 2.60); receiver at ≥25% top speed 38 (3.2/team-game) gain 12.3 m, 84% ≥5 m; slower receivers 3.1 m; coordinated 7 gain 26.1 m; opportunity 88 gain 5.7 m. Give 7.2 m vs keep 4.5 m from the read.
Lead recommendation: open-play read handoff function complete; FINAL3_K10_RH offered to DreLen for acceptance as the handoff build.

# ACCEPTED
DreLen, 13 Dec 2026: FINAL3_K10_RH (codex/rb-3-48f @ de1386f) accepted as the new default. Promotion to FINAL4 / FINAL4_K10 is task 0 of RB-3.49a.
