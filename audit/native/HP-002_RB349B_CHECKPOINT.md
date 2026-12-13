# OWNER BRIEFING

1. **Accomplished.** Added adaptive play calling at coach ratings 100/100 and built the matchup prior from all 210 games of run 49143517283.
2. **What Native can do now.** Each coach independently samples matchup values and an opponent call mix, updates from this game's public outcomes and records which call was chosen. The mixed arm alternates the adaptive side by seed.
3. **Unproven or deferred.** Four games cover one pairing. No evaluation soak was run. Ratings below 100 have no effect yet. Pre-snap adjustments, new Archer plans, READ and cross-game memory are outside this build.
4. **Blocking.** None in the requested checks.
5. **Recommended action.** Claude can review the raw calls and use the two pinned configurations for league measurement.

## RB-3.49b

DESIGN COMPLETE / IMPLEMENTED / TESTED for the rating-100 policy and the cases below. Base `2d510a77c856fc2a0730a1724decbe7359c3f63a`. Implementation `7157a87e45cc82b4e9a208326b27b75b88ae5721`. CPython 3.13.5, NumPy 2.2.4.

### Gates

| Gate | Evidence | Result |
|---|---|---|
| a | [Full suite](atlas49b/suite.txt) | 1,060 passed, 23 subtests passed in 2,698.50 s |
| b | [Legacy hashes](atlas49b/legacy.txt) and [preflights](atlas49b/preflight.txt) | Six rows byte-identical. FINAL3_K10 70–105, FINAL4_K10 68–141, FINAL4_K10_PC 68–108. All pinned hashes matched. |
| c | [Focused tests](atlas49b/focused.txt) | 20 passed including posterior arithmetic, synthetic bandit, scripted scouting, public inputs and history, stream reproducibility, side assignment and snapshot replay |
| d | [Raw records](atlas49b/one/games), [per-game evidence](atlas49b/sample.json), [calls](atlas49b/calls.csv) | 4/4 final with invariants passed, 848 pairs of calls |
| e | [Four lanes](atlas49b/four/games) vs one | 4 of 4 compressed records byte-identical including coaching telemetry |
| f | Existing clock, restart and event watchdogs | All eight adaptive executions and the mixed-coach reference finished without a watchdog failure |

### League prior

[Source run 49143517283](https://github.com/drelenj/beastball_simulator/actions/runs/49143517283), branch `soak-results/FINAL4_K10_PC-49143517283`, commit `b7e9349731c8d00d9741baff357dc4b25fab1696`. The 210 IDs, seed/team pairs, config name and workbook SHA matched the schedule. All 210 were final with invariants passed. No exclusions. The [builder](atlas/league_table.py) produced [atlas-league/2](atlas49b/prior.json) with 40,846 snaps and 416 joint cells, n = 3–462. Two local builds were byte-identical. The loader checks schema and SHA-256 before play.

`f7878139ba1fdb2733cff2b684154d906c6d7acb276627e02583407d149fec1f`

Each cell stores its observed n, mean, sample variance, independent-effects estimate, pooled prior mean and observation variance. Offence learning uses formation and play. N/M is drawn uniformly after choice. Legacy marginal rows remain available. The table retains RB-3.49a's possession values and reward convention. Reward is net points on the play from the snapping side's perspective plus signed EPV of the next snap in that period minus current EPV. Tosses have no coach call. After a toss, settlement waits for the next snap or period end and precedes the next choice. Period-end continuation is zero.

**Partial pooling assumptions.** I used five equivalent plays for each shrinkage step. Pool the offence, defence and overall bucket means separately toward their corresponding distance-band means over tackle counts, using (sum + 5 × band mean)/(n + 5). Snap40 stays separate. Since rewards are signed points, express marginal effects as multipliers exp(O − B) and exp(D − B) around exp(B). Their product with that baseline, converted back to points, is O + D − B. Shrink each joint mean toward that estimate with the same formula. Observation variance pools the cell sample variance with the distance-band sample variance using n − 1 and 5 degrees of freedom.

### Coach and telemetry conventions

- [AdaptiveCoach](../../native/rulebook/adaptive.py) uses a separate seeded stream and game-local posterior for each team. For prior mean m, observation variance v and n previous observations the Normal mean is (5m + sum of observed rewards)/(5 + n), variance v/(5 + n). Only the played joint cell updates. The stored n excludes the five prior observations.
- For K legal opponent calls the Dirichlet mass per call is 2/K plus its exact bucket count plus 2 × its count in other tackle counts of the same band divided by (2 + all observations in those other counts). No local observation contributes twice. Offence and defence scouting counts are separate.
- Both coaches receive public snapshots before either chooses. Each adaptive coach samples every joint mean once and draws one opponent mix. Defence negates the offence reward. The rating seam reads the relevant rating and chooses the maximum. Prior-only best uses the pooled prior means against a uniform legal mix, without sampling. The comparison ignores mirror. Private samples are excluded from public history. Random coaches have a policy tag only.
- FINAL4_K10 remains default. FINAL4_K10_ATLAS adds play_calls and atlas_adaptive. FINAL4_K10_ATLAS_AR adds atlas_split, making A adaptive on odd seeds and B on even seeds. Both are registered in the soak CLI and workflow on this branch.
- The [sample checker](atlas49b/sample.py) verifies the pre-choice posterior mean and n from past rewards, the reward against subsequent actual snaps, the available choice labels, the sampled maximum, the mix sum, prior-best difference flag, pinned identities and lane bytes.

### Garvian Guardians vs Ala Apex, both coaches adaptive

| Seed | Score | Calls | Offence differed | Defence differed | Planned / coordinated / opportunity | Play clock | Arrows / freezes |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 51–54 | 194 | 162 | 80 | 4 / 2 / 22 | 18 | 28 / 20 |
| 2 | 64–71 | 223 | 182 | 98 | 0 / 0 / 15 | 17 | 41 / 21 |
| 3 | 37–75 | 203 | 168 | 98 | 2 / 0 / 13 | 17 | 35 / 18 |
| 4 | 59–120 | 228 | 180 | 118 | 3 / 2 / 23 | 17 | 35 / 20 |

Each row counts both teams together. Each call pair contains one offence choice and one defence choice. Handoffs are box completions and clock turnovers are possession expiries. There were no fallbacks.

- Offence differed from prior-only best on 692/848 decisions (81.6%).
- Defence differed from prior-only best on 394/848 decisions (46.5%).

| Per team-game | Mean ± SE |
|---|---:|
| calls | 106.000 ± 4.036 |
| handoffs | 10.750 ± 1.876 |
| handoffs_planned | 1.125 ± 0.427 |
| handoffs_coordinated | 0.500 ± 0.289 |
| handoffs_opportunity | 9.125 ± 1.248 |
| play_clock | 8.625 ± 0.125 |
| arrows_fired | 17.375 ± 1.329 |
| freezes | 9.875 ± 0.315 |

The [complete table](atlas49b/calls.csv) includes 180 legal bucket-and-call combinations plus 13 pooled rows. Count SE uses four independent seed-level two-team means. Half shares pool snaps in periods 1–2 and 3–4 respectively. Rewards use offence points on both sides. Reward SE is the descriptive sample standard deviation divided by the square root of the number of plays, without correction for within-game dependence. Empty cells have no estimated reward and singletons have no estimated SE.

| Side | Call | n | Per team-game ± SE | First half | Second half | Mean reward ± SE |
|---|---|---:|---:|---:|---:|---:|
| offence | BLOCK | 99 | 12.375 ± 1.875 | 11.3% | 12.0% | +0.182 ± 0.162 |
| offence | FREE | 123 | 15.375 ± 1.546 | 13.5% | 15.5% | -0.201 ± 0.116 |
| offence | JET | 13 | 1.625 ± 0.473 | 1.2% | 1.8% | +0.451 ± 0.699 |
| offence | LANE_IS | 71 | 8.875 ± 1.533 | 8.4% | 8.3% | -0.427 ± 0.085 |
| offence | LANE_IW | 99 | 12.375 ± 0.239 | 12.5% | 10.9% | -0.139 ± 0.109 |
| offence | LANE_OS | 128 | 16.000 ± 0.979 | 14.2% | 15.9% | -0.051 ± 0.105 |
| offence | LANE_OW | 135 | 16.875 ± 1.477 | 16.1% | 15.7% | -0.103 ± 0.102 |
| offence | QUICK | 96 | 12.000 ± 1.339 | 13.0% | 9.7% | -0.193 ± 0.118 |
| offence | VERT | 84 | 10.500 ± 2.010 | 9.6% | 10.2% | -0.071 ± 0.112 |
| defence | BASE_ZONE | 80 | 10.000 ± 1.568 | 8.9% | 9.9% | +0.299 ± 0.213 |
| defence | FREE | 455 | 56.875 ± 2.154 | 56.4% | 51.0% | -0.233 ± 0.048 |
| defence | MAN | 285 | 35.625 ± 1.993 | 31.8% | 35.3% | -0.109 ± 0.070 |
| defence | ZONE_DROP | 28 | 3.500 ± 0.354 | 2.9% | 3.7% | +0.840 ± 0.319 |

### Proposals

No additional playbook entries.

### Reproduction

Use the repository root with dependencies installed. For fresh lane replays, use empty output directories. The runner skips existing game files.

```bash
export PYTHONPATH="$PWD"
D=audit/native/atlas49b
source_dir=$(mktemp -d)
git fetch origin soak-results/FINAL4_K10_PC-49143517283
git archive b7e9349731c8d00d9741baff357dc4b25fab1696:audit/native/soak/results/FINAL4_K10_PC-49143517283/games | tar xf - -C "$source_dir"
python3.13 -m audit.native.atlas.league_table "$source_dir" /tmp/prior.json --source-run 49143517283
cmp "$D/prior.json" /tmp/prior.json
python3.13 -m pytest -q b1 native
python3.13 -m native.rulebook.scoring_audit --legacy --six-only > /tmp/legacy.txt
cmp /tmp/legacy.txt native/evidence/rb3-reach/legacy-hashes.txt
for name in FINAL3_K10 FINAL4_K10 FINAL4_K10_PC; do
  python3.13 -m audit.native.soak.run preflight "$name"
done
games=(--game ga-s01 --game ga-s02 --game ga-s03 --game ga-s04)
python3.13 -m audit.native.soak.run play FINAL4_K10_ATLAS "$D/one" 0 1 "${games[@]}"
for i in 0 1 2 3; do
  python3.13 -m audit.native.soak.run play FINAL4_K10_ATLAS "$D/four" "$i" 4 "${games[@]}" &
done
wait
python3.13 -m audit.native.soak.run play FINAL4_K10_ATLAS_AR "$D/ar" 0 1 --game ga-s01
python3.13 -m audit.native.atlas49b.sample
```

### Seed-1 soak references

[Pins](soak/identities-k10.json) and [mixed game](atlas49b/ar/games/ga-s01.json.gz).

**FINAL4_K10_ATLAS** 51–54

- trace_hash `f496ffef4dbb4b09f63022e40b35ee99b6582ac5c7052951ac6fe05dc407318e`
- state_hash `c3bc79eb9adeae608d3a845af00adb8bbf63ab5c3d42f4767166d26987a66564`
- config_digest `82515339b78121a848700db656502d28683f2ac8208a9c8f215b9037198e5f28`

**FINAL4_K10_ATLAS_AR** 69–87

- trace_hash `beef7e3406474559f640c75e661321f5a60fb3c94f974ce5e0683b193a4180ef`
- state_hash `b3ef8191c0b8e935261b7a847e3351bb323023e64dfbf5ec29eb89df7e5a2526`
- config_digest `e84c6cbd8501eb8536dfa940d5f0cbcf2f023030cc18f07f4fad18905f5707a5`
