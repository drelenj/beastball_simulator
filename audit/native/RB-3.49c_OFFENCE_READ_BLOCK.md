RB-3.49c — ATLAS: READ (planned read option), an offensive playbook round, and the coach's prior weight

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

ATLAS FRAME (unchanged)
Coaches read public state only; everything recorded and deterministic; canon holds with FREE fallback; coach quality from Offence/Defence ratings, built at 100; you may add playbook entries tagged codex_proposed with inspiration, exploited rule and scene test. Owner decisions: in-game memory and scouting only; pre-snap adjustments (coach or snap receiver) next block; Archer plans after that. Owner design intent for handoffs: three kinds must have room — planned (scripted from scrimmage), coordinated (signalled), opportunity.

LEAD FINDINGS ON RB-3.49b (codex/rb-3-49b @ 3695f41)
Verified: FINAL4_K10_ATLAS seed 1 51–54, trace f496ffef… replays identically; coaches read PublicState only.
Head-to-head soak FINAL4_K10_ATLAS_AR 49161583003 (210 games, adaptive side alternating): the adaptive coach wins 163 of 210 (77.6%); paired margin +21.0 points per game (SE 1.65); points 90.1 vs 69.7; mean play reward with the ball +0.064 vs −0.130.
Both-adaptive soak FINAL4_K10_ATLAS 49161572280 vs random calls 49143517283, per team-game: points 86.8 → 71.6; possessions 113.6 → 111.4; scoring attempts 51.4 → 44.5; carry attempts 60.7 → 52.6; tackle turnovers 4.8 → 7.7; tackles attempted 181 → 213; parity slope 3.26 → 3.88.
Why scoring fell: the defence prior is decisive. By defence call, mean play reward for the offence: zones concede everywhere (ZONE_DROP +0.32 to +0.63 by bucket, BASE_ZONE +0.05 to +0.30) while FREE and MAN hold (−0.43 to +0.21). Adaptive defences stop calling zones; the offensive calls are close together (FREE +0.09 … VERT 0.00, JET −0.18 overall) and none beats FREE/MAN defence by much.
Prior weight: N0 = 5 (my spec) is far too small. From the random-call soak: per-play reward variance 2.48; spread of team-specific call effects tau = 0.059 (offence team × call) and 0.075 (defence team × call), and these include team strength. Empirical-Bayes weight = variance / tau² ≈ 700 (offence) and 440 (defence). With N0 = 5 the posterior sd (≈ 0.7) swamps call differences (≈ 0.1–0.3): 81.6% of offence choices differed from the prior best.

BASE
codex/rb-3-49c from codex/rb-3-49b @ 3695f41f9ff66d51715d59e80676b720c3dfc9ae. FINAL4_K10, FINAL4_K10_PC, FINAL4_K10_ATLAS and _AR references stay byte-identical (new behaviour only under new switches/configs).

TASKS
1. Prior weight (switch `atlas_eb`). league_table.py estimates, per side, the per-play reward variance and tau² (between-team spread of call effects: group plays by (team, call), deviation from the (bucket, call) mean, groups with n ≥ 30, tau² = variance of group means − mean sampling variance), and writes N0 = variance / tau² per side into the table. AdaptiveCoach under `atlas_eb` uses those N0. Scouting (opponent call mix) is unchanged — that is the in-game information that matters.
2. READ — planned read option (playbook entry, required). Staging like JET (pre-snap motion of a designated runner, timed so he passes the snap receiver in stride as the receiver secures the snap, moving toward the attacked goal); legal anywhere a scrim is (not only 10 m). The play gives both players the exchange in advance (implicit run call and mesh), so the RB-3.48 machinery applies: mesh scheduled at the meet, read of the conflict defender at the scheduled read (give / keep / other), handoff kind `planned`. Other attackers: blocking assignments (BLOCK-style) by default; variants are your room. Scene tests: the runner arrives in stride at the mesh; the read gives when the conflict defender takes the receiver and keeps when he takes the runner (rating 100).
3. Offensive playbook round (your room, 2–6 entries). Aim: plays that beat FREE and MAN defence, which hold up best in the table. Draw on real football codes (gridiron run/pass concepts, rugby backline moves, Aussie-rules leads, basketball sets: pick-and-roll, give-and-go, dribble handoff, stack/screen sets) and Beastball's rules and assets (100 m width, carry goal 7, banded throws, Keeper Zone, read handoff, Archer threat, 3 tackles, 30 s clock). For each: inspiration, the rule it exploits, the defence it targets, a scene test. Formations are open within snap canon.
4. Configs. FINAL4_K10_PC2 = random calls over the enlarged playbook (for the lead's table soak). FINAL4_K10_ATLAS_EB = both adaptive with `atlas_eb` on the current (49b) table; FINAL4_K10_ATLAS_EB_AR = adaptive-EB vs adaptive-49b, alternating sides by seed parity as before. Pin all three.
5. Telemetry as RB-3.49b, plus READ mesh/read records (scheduled read, read outcome, receiver speed at catch).

GATES
a) Full suite; b) existing references unchanged (FINAL3_K10, FINAL4_K10, FINAL4_K10_PC, FINAL4_K10_ATLAS, FINAL4_K10_ATLAS_AR); c) unit tests: tau²/N0 estimator on synthetic data with known tau; READ scenes; a scene test per codex_proposed entry; d) 4-game sample (Garvian–Ala seeds 1–4) on FINAL4_K10_PC2: calls per team-game by call, READ meshes / reads / give / keep / handoff completions by kind, fallbacks, scores, shot-clock turnovers; plus 2 games on FINAL4_K10_ATLAS_EB: share of choices differing from the prior best; e) determinism 1 vs 4 lanes; f) no hang.

DELIVERY
Push codex/rb-3-49c with checkpoint; gate table, d) numbers, the N0 values estimated, playbook entries with inspiration, and the seed-1 references of the three new configs. Facts first; proposals in their own section.
