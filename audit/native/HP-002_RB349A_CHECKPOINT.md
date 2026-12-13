# OWNER BRIEFING

1. **Accomplished.** FINAL4_K10 is the default. The opt-in ATLAS policy made 788 pairs of calls in four Garvian–Ala matches.
2. **What Native can do now.** Two coaches independently choose a play and a coverage from public information before every scrimmage and snap40. Native records both calls, the play result and the next restart. The offline builder prices each observed bucket and groups rewards by call.
3. **Unimplemented or unproven.** This block has uniform random calling, coach ratings of 100 and the existing Archer policy. Adaptive selection, scouting, audibles, READ, new Archer plans and rating degradation remain future work. The four games exercise the pipeline on one pairing. No league soak was run.
4. **Blocking.** None in the four-game check. Two offside results are listed below.
5. **Recommended action.** Claude can verify the pinned preflight and dispatch the 210-game soak with `FINAL4_K10_PC` on `codex/rb-3-49a`.

## RB-3.49a • PRISM III ATLAS

Base `de1386f3b6b2441f8ae251cfc6ec2ae05d1ed91c`. Implementation `521742e80123c694ec50dbf97cea37ae00365ccf`. CPython 3.13.5. The implementation scope is DESIGN COMPLETE / IMPLEMENTED / TESTED for the cases below.

### Gates

| Gate | Evidence | Result |
|---|---|---|
| a | [Full suite](atlas/suite.txt) | 1,051 passed, 23 subtests passed in 2,351.36 s |
| b | [Legacy](atlas/legacy.txt), [three preflights](atlas/preflight.txt), [scene hashes](atlas/scene-check.txt) | Six rows byte-identical. FINAL3_K10 70–105, trace `9c58d15d…`. FINAL3_K10_RH and FINAL4_K10 68–141, trace `db557342…`. All 18 scene records matched. |
| c | [Focused tests](atlas/focused.txt) | 15 passed including legal sets, public inputs, streams, mirrors, invalid call, replay, defaults and EPV |
| d | [Sample](atlas/sample.json), [league table](atlas/league_table.json) | 4 final, 4 invariants passed, 788 call pairs, 254 observed bucket × side × call rows |
| e | [One lane](atlas/one/games) and [four lanes](atlas/four/games) | 4 of 4 gzip files byte-identical, including calls, trace, state and named box scores |
| f | Normal clock, restart and event watchdogs | All eight executions finished without a watchdog failure |

Scene comparison ran 18 full drives from the parent and the current build, covering nine offensive entries × two mirrors and all four defences, seed 1, R-50 or R-opp10 for JET, with the historical contact switches. All fields including trace and state matched after removing only CPU time. [Scene records](atlas/scenes.jsonl.gz)

### Defaults and playbook

- `audit/native/soak/run.py` sets DEFAULT_CONFIG for match inputs, play and CLI. Both `native.run` and `native.rulebook.run` resolve absent config through it, including JSON export. Their help, the lab43 CLI, the lab workflow preflight and the soak workflow config and engine-ref defaults were updated. Explicit historical arms and the six guard rows remain available.
- FINAL4 and FINAL4_K10 share FINAL3 plus `read_handoff`. Only FINAL4_K10_PC adds `play_calls`. All use the K10 workbook SHA-256 `6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5`.
- [Playbook](../../native/rulebook/playbook.py) version `atlas/1`. BUNCH uses the existing 5/4 strong/weak lanes, mirrored N/M on each team's own call. FREE uses freelance play. VERT sends off-ball players downfield. BLOCK protects the carrier. LANE_IS, LANE_OS, LANE_IW and LANE_OW use inside/outside, strong/weak lanes with lead, double and seal jobs. QUICK gives the carrier a short-route read. JET uses the existing pre-snap crossing and exchange. JET replaces VERT only on a 10 m scrimmage.
- FREE defence, MAN, BASE_ZONE (two man assignments and nine anchors) and ZONE_DROP (eleven anchors) use the existing alignment. At 20 m or closer the choices are FREE and MAN. ARCHER_DEFAULT is the only plan. The existing PRISM menus own execution. No player rating or motor formula changed.
- [Coach interface](../../native/rulebook/atlas.py). Each team has a private random stream seeded by match seed and team. Both public views are prepared before either call. They contain clocks, period, scores, restart and distance, tackles, possession, public budgets, active identities, freeze/immunity flags and serialized prior results. Each coach observes its call and an independent copy of the result. A missing slot or obstructed corridor uses the standard freelance formation. An invalid selection falls back on the affected side. Requested calls and reasons are retained. There are no adjustments in the random policy.
- Each result counts score deltas and Archer releases/freezes until the next restart or period end. A live loss is recorded separately from the later restart award. Tosses do not generate new calls. Two offside outcomes occurred 9,900 ms after formation, seed 1 restart 3/121 (BLOCK N / ZONE_DROP) and seed 4 restart 3/126 (LANE_IW M / FREE). Neither was a rejected call. No legality check was disabled.

### Proposals

No new formations or plays were added. All entries are inherited and all `codex_proposed` flags are false.

### Garvian Guardians (A) vs Ala Apex (B)

| Seed | Score | Calls per side of ball, both teams combined | Steps | Invariants |
|---:|---:|---:|---:|---|
| 1 | 68–108 | 190 | 30,724 | passed |
| 2 | 103–105 | 213 | 31,223 | passed |
| 3 | 75–105 | 201 | 30,652 | passed |
| 4 | 54–87 | 184 | 30,540 | passed |

Per team-game, mean ± SE. Each seed contributes its two-team mean. SE is the sample SD of those four means divided by two. All offence calls use BUNCH. All defence calls include ARCHER_DEFAULT.

| Offence | N | M | Total |
|---|---:|---:|---:|
| FREE | 7.000 ± 1.173 | 6.250 ± 1.164 | 13.250 ± 1.299 |
| VERT | 4.750 ± 0.595 | 4.000 ± 0.736 | 8.750 ± 1.109 |
| BLOCK | 7.125 ± 1.313 | 6.500 ± 0.842 | 13.625 ± 1.712 |
| LANE_IS | 7.000 ± 0.791 | 5.500 ± 0.645 | 12.500 ± 0.842 |
| LANE_OS | 6.375 ± 0.427 | 5.750 ± 0.946 | 12.125 ± 0.826 |
| LANE_IW | 6.125 ± 0.688 | 5.375 ± 0.800 | 11.500 ± 0.707 |
| LANE_OW | 7.000 ± 0.890 | 6.125 ± 0.625 | 13.125 ± 0.554 |
| QUICK | 6.750 ± 1.534 | 4.625 ± 1.197 | 11.375 ± 2.672 |
| JET | 1.000 ± 0.204 | 1.250 ± 0.250 | 2.250 ± 0.433 |

| Measure | Mean ± SE |
|---|---:|
| Defence FREE | 33.250 ± 0.777 |
| Defence MAN | 32.000 ± 2.131 |
| Defence BASE_ZONE | 15.250 ± 0.323 |
| Defence ZONE_DROP | 18.000 ± 1.514 |
| snaps | 98.500 ± 3.195 |
| fallback_sides | 0.000 ± 0.000 |
| handoffs | 14.375 ± 1.573 |
| handoffs_planned | 1.750 ± 0.323 |
| handoffs_coordinated | 0.625 ± 0.239 |
| handoffs_opportunity | 12.000 ± 1.620 |
| play_clock | 7.375 ± 0.473 |
| arrows_fired | 19.750 ± 1.738 |
| freezes | 10.375 ± 0.427 |
| called/arrows | 16.250 ± 1.534 |
| called/freezes | 8.625 ± 0.657 |

Handoffs are box completions. Play clock counts possession expiries. Whole-game Archer totals include the uncalled intervals following tosses. The called rows count only the intervals covered by ATLAS.

### Table conventions

[Builder](atlas/league_table.py) writes `atlas-league/1`. Scrimmage distance buckets are (60,100], (40,60], (20,40], (10,20] and [0,10] m with tackle counts 0, 1 or 2. Snap40 is separate. The table contains all 16 snap buckets. Two auxiliary start categories, live and toss, represent possessions handed over without an initial coach call. The box ledger supplies possession boundaries, with a one-millisecond allowance for formation after an award. Period openers are identified separately.

For each bucket the builder solves V + P V = g simultaneously. Here g is the mean net score remaining in that possession, P the observed probabilities of handing over to each subsequent possession type. At a period break continuation is zero. Play reward is the snapping team's score differential through the next restart, plus the signed value of the next called snap in the same period, less the starting value. A toss ends the current play and has no calls. For reward after a toss the next called snap determines the sign and bucket. Defence rows retain the offence perspective. Each group has n, mean and sample variance. The 58 singleton groups have null variance.

### Reproduction

From the repository root with CPython 3.13 and dependencies installed, run the following commands. Use a fresh output directory for independent replay.

```bash
export PYTHONPATH="$PWD"
D=audit/native/atlas
python3.13 -m pytest -q b1 native
python3.13 -m native.rulebook.scoring_audit --legacy --six-only > /tmp/atlas-legacy
cmp /tmp/atlas-legacy native/evidence/rb3-reach/legacy-hashes.txt
for name in FINAL4_K10 FINAL3_K10_RH FINAL3_K10 FINAL4_K10_PC; do
  python3.13 -m audit.native.soak.run preflight "$name"
done
python3.13 -m audit.native.atlas.scenes --parent > /tmp/atlas-before
python3.13 -m audit.native.atlas.scenes > /tmp/atlas-after
cmp /tmp/atlas-before /tmp/atlas-after
games=(--game ga-s01 --game ga-s02 --game ga-s03 --game ga-s04)
python3.13 -m audit.native.soak.run play FINAL4_K10_PC "$D/one" 0 1 "${games[@]}"
for i in 0 1 2 3; do
  python3.13 -m audit.native.soak.run play FINAL4_K10_PC "$D/four" "$i" 4 "${games[@]}" &
done
wait
python3.13 -m audit.native.atlas.sample
python3.13 -m audit.native.atlas.league_table "$D/four/games" /tmp/atlas-table.json
cmp "$D/league_table.json" /tmp/atlas-table.json
```

### Seed-1 pins

[Soak identities](soak/identities-k10.json). Preflight compares score, trace, state and config. The config digest covers switches and roster, so FINAL4_K10 shares the FINAL3_K10_RH digest.

**FINAL4_K10** 68–141

- trace_hash `db557342cbf17a9497cd8fd0d4cd8d707c1d7bb876aeff1286c4c2c657a339ef`
- state_hash `b4231828c03da0123e2efbab61cc4c19ecf293421f1c36acce8ddc57b58b328f`
- config_digest `09a6fee7eec19ab8925179ead0a6701bc12b5f9f502e0188f45626b612ca4dcf`

**FINAL4_K10_PC** 68–108

- trace_hash `53debe5786b8fa0716234382ac9cedbe2627dfb76de81cd9ab0659d3fae5684c`
- state_hash `533b956fad9487bac7097012d2bc38a66c0c38164a7ee119b344be8ee7d79dc6`
- config_digest `c6852696b06e11632a4fa7bcc1b726c876b7e6f4b2b826ec854b3702f7a71076`
