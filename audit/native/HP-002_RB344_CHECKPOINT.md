# OWNER BRIEFING

1. **IMPLEMENTED** the paired 400-match Keeper height sweep, its offline collector and GitHub Actions workflow.
2. Native can run both median clubs at any scheduled height, preserve the historical box save rate, and record on-target shots and conceded goals per Keeper.
3. **TESTED** eight full local pilot matches. The 400-match estimates and height comparisons are pending the hosted sweep.
4. All local launch gates passed.
5. Review the paired estimates using the owner’s target definitions after collection.

## Engine and measurement

Parent `975a5c38aa7567e7ab8cd906169734062306e54a`. Implementation `7066b3f9f6a3248d176984cd8b385d24bbd19b30`. Runner Python CPython 3.13.5 locally.
The schedule has heights 2.28, 2.45, 2.60, 2.75, 2.90, 3.05, 3.20, 3.35, 3.50 and 3.6576 m. Each height uses seeds 1–20 in both club orders. The synthetic club ID travels with its roster through a side swap. All matches use FINAL2 and empty tactic slots.
Keeper mass, engine arm reach and standing reach scale by height / 2.2795. Arm span is twice engine arm reach. Field and Archer profiles, Keeper ratings and other physical formulas come from the RB-3.43 profiles.
The primary rate uses exactly the historical box save and shots-faced-at-release counts. The secondary rate divides the same numerator by on-target shots faced. On-target uses the existing flight projection and realised goals. A separate event rate uses on-target Keeper touches preventing a goal. The per-match rates pool both teams’ counts. SD uses individual matches and SE averages the paired side orders within each seed.

## Launch gates

| Gate | Result |
| --- | --- |
| a. Full suite | 930 passed, 23 subtests passed in 650.73s (0:10:50) |
| b. Legacy | Six rows matched byte for byte |
| c. No-tactics replays | FINAL2 57–117, C6A 97–112, C6B 41–117, D2H 59–125, D2P 83–148 reproduced scores, traces and config digests |
| d. Lane determinism | `h2.28-s01-o0` matched every field except CPU time on one and four logical lanes. Trace `bee4dc8b10a627e4383cc76605bfce62f43591e5ca0d570ae635ddf17ee51c3c`, state `1c0b87455e4667e4e9f127119d3c2b0d3687812033870039a692296938fb2fab` |
| e. Body scaling | Tests verify only Keeper body attributes change and normal/reversed rosters retain the same named club profiles |
| f. Pilot | Heights 2.28 and 3.20 m, seeds 1 and 2, both side orders, all eight full matches complete |

## Pilot timing

Mean CPU time **283.00 seconds/match**. Estimated **31.44 core-hours** or **7.86 aggregate four-core runner-hours** for the 400 simulated matches. The projection excludes queue, setup, preflight, transfer and collection.

| Height m | Seed | Side order | Score A–B | CPU s |
| ---: | ---: | ---: | --- | ---: |
| 2.28 | 1 | 0 | 105–82 | 281.26 |
| 2.28 | 1 | 1 | 83–109 | 280.53 |
| 2.28 | 2 | 0 | 103–71 | 286.17 |
| 2.28 | 2 | 1 | 72–68 | 286.75 |
| 3.20 | 1 | 0 | 109–77 | 279.21 |
| 3.20 | 1 | 1 | 92–125 | 286.23 |
| 3.20 | 2 | 0 | 108–97 | 277.25 |
| 3.20 | 2 | 1 | 107–72 | 286.61 |

Per-height means, SDs, SEs and paired differences are in `audit/native/keeper44/PILOT-44.md`. Raw match outputs are in `audit/native/keeper44/pilot/`.

## Reproduce

```bash
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
python3.13 -m pytest -q b1 native
python3.13 -m native.rulebook.scoring_audit --legacy
python3.13 -m audit.native.keeper44.run /tmp/keeper-pilot --pilot
python3.13 -m audit.native.keeper44.run /tmp/keeper-proof --pilot --shards 4 --shard 0 --only h2.28-s01-o0
python3.13 -m audit.native.keeper44.collect /tmp/keeper-pilot /tmp/PILOT-44.md --pilot
```

The hosted collector stores completed match records and `RESULTS-44.md` on `keeper-results/<run_id>`.
