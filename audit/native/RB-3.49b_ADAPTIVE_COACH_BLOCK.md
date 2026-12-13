RB-3.49b — ATLAS: the adaptive coach at rating 100, with in-game scouting

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

ATLAS FRAME (unchanged from RB-3.49a)
Coaches read public state only; everything recorded and deterministic; canon holds with FREE fallback; coach quality comes from Offence/Defence ratings, built at 100 first; you may add playbook entries tagged codex_proposed with inspiration, exploited rule and scene test. Owner decisions: in-game memory and scouting only; pre-snap adjustments (coach or snap receiver) are RB-3.49d; Archer plans RB-3.49e.

LEAD FINDINGS ON RB-3.49a (codex/rb-3-49a @ 2d510a7)
Verified: FINAL4_K10 seed 1 68–141 and FINAL4_K10_PC seed 1 68–108 (trace 53debe57…) replay identically; random policy reads only PublicState.
Lead soak FINAL4_K10_PC 49143517283 (210 games) vs FINAL4 (FINAL3_K10_RH soak 49062315384), per team-game: possessions 117.4 → 113.6 (z −5.8); points 88.4 → 86.8 (z −0.8); scoring attempts 46.0 → 51.4; carry attempts 49.0 → 60.7; passes 245.7 → 227.6; interceptions thrown 31.3 → 24.2; handoffs 7.1 → 13.4; physical blocks 752 → 1,053; zone turnovers 3.8 → 5.3; shot-clock turnovers 6.0 → 7.1; parity slope 3.74 → 3.26; games within 5 points 9.0% → 12.9%.
League table from that soak (40,846 called snaps): defence calls differ far more than offence calls. Mean play reward for the offence by defence call: ZONE_DROP +0.44, BASE_ZONE +0.13, MAN −0.05, FREE −0.16. By offence call: FREE +0.09 … VERT 0.00, JET −0.18. Within buckets, best-vs-worst offence call gaps are z 1.7–5.0 (largest near goal, where JET is worst).

BASE
codex/rb-3-49b from codex/rb-3-49a @ 2d510a77c856fc2a0730a1724decbe7359c3f63a. Commit the league table built from the lead's FINAL4_K10_PC soak (49143517283, results branch soak-results/FINAL4_K10_PC-49143517283) as the versioned prior: run your league_table.py on all 210 game records there and commit the output with its source run id. FINAL4_K10 and FINAL4_K10_PC stay byte-identical.

TASKS (under `play_calls`, policy `adaptive`)
1. Matchup table. Extend league_table.py with joint cells (bucket, offence call, defence call): n, mean, variance of the play reward, plus partial pooling for thin cells (shrink a joint cell toward the product of its marginal effects within the bucket, and a bucket toward its distance band across tackle counts; state the pooling rule). Offence call for learning = (formation, play); strong side stays a 50/50 disguise draw.
2. AdaptiveCoach (rating 100). For each (bucket, offence call, defence call) a Normal posterior over mean reward: prior mean and observation variance from the committed table, prior weight N0 = 5 plays. After each play, update the played joint cell with the observed reward.
3. In-game scouting. Each coach keeps, from public results only, the opponent's call frequencies per bucket (Dirichlet, prior = uniform over the opponent's legal calls with weight 2, also pooled across tackle counts within a distance band).
4. Choice (Thompson sampling). Offence: draw one sample of every joint mean from its posterior, draw one opponent defence mix from the scouting Dirichlet, value each legal offence call as the expected sampled reward over that mix, take the best. Defence: same with the sign reversed over the scouted offence mix. Own RNG stream as in 49a.
5. Ratings hook. Ratings are read (100 = exactly the rule above). Leave a single documented seam where lower ratings will degrade the choice in RB-3.49f; no behaviour for < 100 yet.
6. Configs. FINAL4_K10_ATLAS = FINAL4_K10 + play_calls with both coaches adaptive. FINAL4_K10_ATLAS_AR = one adaptive coach against one random coach: adaptive is team A on odd seeds and team B on even seeds (the soak schedule plays every pairing at seeds 1 and 2, so each pairing gets one game each way). Pin both for the soak.
7. Telemetry per call: the coach's sampled value of every legal call, the scouted opponent mix, posterior mean and n of the chosen joint cell, and whether the choice differed from the prior-only best.

GATES
a) Full suite; b) legacy rows and FINAL3_K10 / FINAL4_K10 / FINAL4_K10_PC seed-1 references unchanged; c) unit tests: posterior update arithmetic; on a synthetic two-call bandit the coach converges to the better call; scouting frequencies match a scripted opponent; the coach cannot read non-public state; determinism per seed/team; d) 4-game sample (Garvian–Ala seeds 1–4) on FINAL4_K10_ATLAS: calls by bucket and call per team-game, first-half vs second-half call shares, mean reward by call, how often choice differed from prior-only best, scores, handoffs by kind, shot-clock turnovers, Archer arrows/freezes; e) determinism 1 vs 4 lanes; f) no hang.

DELIVERY
Push codex/rb-3-49b with checkpoint; report the gate table, d) numbers, the committed table's source run id and the FINAL4_K10_ATLAS and FINAL4_K10_ATLAS_AR seed-1 references. Facts first; proposals in their own section.
