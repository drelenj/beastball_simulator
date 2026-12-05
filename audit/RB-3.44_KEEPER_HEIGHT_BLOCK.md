RB-3.44 — Keeper height sweep (find the minimum and optimum Keeper height)

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Report numbers with standard errors; do not pick the heights (the lead applies the owner's definitions).
Standing principles: internal realism; body size works through physics only (no Keeper-only constants); decision ratings measure quality.

BASE
codex/rb-3-44-keeper from the tip of codex/rb-3-43a-zone (after RB-3.43a lands). Config FINAL2, no tactics installed (port.tactics None), full matches.

WHY (owner, 4 Dec 2026)
The locked morphology generator made Keepers the shortest players (median 2.28 m, 192 kg); earlier canon had about 3.2 m (9-12 ft range). The owner wants the minimum and optimum Keeper height found by test, judged against two save-rate targets, 20% and 40%. Height will later carry a soft player-generation penalty, so the curve itself matters.

DESIGN
1. Teams: the RB-3.43 median teams (MED-A, MED-B: 11 median field players, median Keeper, median Archer), with ONE change: both Keepers get the sweep height h. Body scaling for the Keeper only, all proportional to h / 2.2795 (the median Keeper height): mass, arm span, standing reach, reach. (Mass proportional to height reproduces both data points: 2.28 m / 192 kg now, 3.2 m / about 270 kg in the old canon.) All Keeper ratings stay at the median. Engine height limit is 3.6576 m.
2. Heights h (m): 2.28, 2.45, 2.60, 2.75, 2.90, 3.05, 3.20, 3.35, 3.50, 3.6576 (10 levels).
3. Matches: seeds 1-40 per height, side-swapped pairs (seed s: MED-A home; the same seed with sides swapped counts as its pair), so 40 matches per height, 400 matches. Same seeds at every height (common random numbers).
4. Run on GitHub Actions: reuse the soak workflow pattern (preflight FINAL2 57-117 trace 06cf5d64... or the new reference if RB-3.43a changed it; matrix 20 jobs x 4 lanes; collect commits raw records + RESULTS-44.md to a results branch). Workflow file .github/workflows/keeper.yml with push trigger codex/keeper-run-** and workflow_dispatch; numpy==2.5.3 and openpyxl==3.1.5 installed in EVERY job including collect.

MEASURES (per match, per Keeper; raw records kept)
- Keeper save rate = saves / on-target shots faced (the same definition as the soak tables' Keeper box save rate; state the definition).
- Shots faced (on target, total), saves, goals conceded by band (2 / 3 / 4 points, carry), points per team, shot attempts by band, attempt share, possessions.
Tables per height: mean, per-match standard deviation and standard error of save rate; same for points per team and the shot-band mix; paired differences between successive heights with paired SE (paired by seed).

GATES
a) Full suite; b) legacy rows; c) no-tactics identities as recorded after RB-3.43a; d) determinism 1 vs 4 lanes; e) a test that the Keeper body scaling changes only the Keeper's body fields; f) local pilot: heights 2.28 and 3.20, seeds 1-2; report CPU s per match and projected runner hours.

DELIVERY
Push codex/rb-3-44-keeper (code, tests, pilot, checkpoint audit/native/HP-002_RB344_CHECKPOINT.md), then push the same commit to codex/keeper-run-44-1 to start the run; report the run id. Do not interpret.
