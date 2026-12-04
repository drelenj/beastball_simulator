# OWNER BRIEFING

1. Implemented DRILL v2 mining, forced-action grading, the two opt-in PRISM configurations and the five-job GitHub Actions workflow.
2. Native can apply SHA-pinned corrections to carrier decisions inside 40 m and to an Archer’s pre-draw strike values. D2V also reads the fitted budget reference.
3. The local pilot graded 912 outcomes. Its six moments come from one training game. Production estimates and eight-game held-out comparisons come from Actions.
4. All local launch gates passed.
5. Review the paired holdout MSE, Gauge differences and option shares when the collection job publishes RESULTS.md.

## Delivery

Base `38dc22f260683bd56cce25c1f86f224376e0183e`. Implementation `a87f2eb42fe5ca5eddf90119852c8bcc59c3e38c`. CPython 3.13.5, two local simulation lanes.
Build branch `codex/rb-3-42-drill2`. The same evidence revision is the launch ref `codex/drill-run-v2-1`. The run ID is supplied in the delivery message. The production result ref is `drill-results/<run_id>`.

| Part | Status | Evidence |
|---|---|---|
| A. Mining, final-action forcing, CRN, continuation and fidelity | IMPLEMENTED / TESTED | Full seed 2001, six quota groups, per-replicate grades and 20 original-window comparisons |
| B. Fit and runtime | IMPLEMENTED / TESTED | One-game in-sample pilot, pinned-loader tests, two-stage Archer pricing, fold selection implemented. Production four-fold and eight-game evidence runs on Actions |
| C. Hosted pipeline | IMPLEMENTED | Local CLI stages exercised. Hosted runner minutes and D2/D2V match references are measured by the workflow |
| D. Prediction and Gauge | IMPLEMENTED / TESTED on pilot | Per-moment paired MSE and regret, choice shares, cell fits and CV output in gates/pilot/RESULTS.md |

## Launch gates

| Gate | Status | Result |
|---|---|---|
| a. Full suite | TESTED | 897 passed, 23 subtests passed in 676.31s (0:11:16) |
| b. Legacy | TESTED | Six rows matched the frozen file byte for byte, including config digests |
| c. Determinism | TESTED | The mining replay matched the original match. Grade SHA-256 on one and four logical lanes was `d706ac967e894550464261f28c9606c09e78e7baa7296a18ea8b3e8c84180669` |
| d. Baselines | TESTED | FINAL2, FINAL2_C6A and FINAL2_C6B reproduced their published score and trace |
| e. Fidelity | TESTED | 20/20 matched end reason, original ordered events, trace and canonical state hash |
| f. Firewall | TESTED | Import firewall, own-belief input, pre-match artifact digest and in-memory scoring tests passed |
| g. Local pilot | TESTED | Seed 2001, three carrier and three Archer moments, 24 common seeds per option, fit and Gauge completed |

## Pilot and compute projection

Seed 2001 paired Nuk’yl Chiefs with Ndumba Specters. Final score 78–83 in 34,687 steps. The official log yielded 248 possessions.
Trace `4f55b027029d92feafec19fabac581e8cdb428a7a0207964ebf0f1a337098912`. State `4233c47692c3852cb50bc818dcddb15bd3c37c289df35c9f0d01942f1483e3a0`. Config `0dcee1de750ca49612d24fdd9f6aa549d730f83073927eb886cef0e550e7039e`.

| Stage | Options across all mined moments | Pilot rollouts | CPU seconds | CPU s/rollout | Projected 40-game grading core-hours |
|---|---:|---:|---:|---:|---:|
| carrier | 182 | 336 | 174.11 | 0.5182 | 25.15 |
| archery | 189 | 576 | 496.67 | 0.8623 | 43.46 |

Mining took 290.6 CPU s for the selection pass and 305.7 CPU s for the capture pass. The compute projection is **20.7 GitHub runner-hours** across all runners, using two mining lanes, four grading lanes, and an allowance of 310 seconds per reference/preflight match. It excludes queueing, dependency installation and artifact transfers. Grading alone projects to 68.6 core-hours. These estimates use one game’s menu sizes; hosted timings are measured separately.

Across the three pilot Archer moments, all 21 strike options tied hold on paired return. Forced hold and strike generated distinct traces. These three moments supply no estimate of a strike advantage. The full fit reports its zero-SE count and held-out estimates separately.

An early suite run caught an Archer lab regression. Empty synthetic motor intents had been treated as child abstentions. The fix preserves the explicit no-nomination label and the original lab passes unchanged. Grades, fidelity and the full suite were rerun after this correction.

The fitted pilot artifact also ran for 900 steps on Garvian–Ala seed 1 in each opt-in configuration. D2 executed 7,532 athlete decisions and D2V executed 7,235. Both passed the engine invariants. The window hashes and pilot artifact SHA are in `audit/native/drill2/gates/pilot-runtime.json`. Production references use the 32-game training fit.

## Reference replays

```text
PREFLIGHT PASS {'A': 57, 'B': 117} 06cf5d64f966b8f96843b039a9a6bc4b38ba6a0616d3e4620107488122816c13 68f98812ba90f84c758c8584c0ced66145421d80260ee35e3a2e8fe44aab88a8
PREFLIGHT PASS {'A': 97, 'B': 112} 01a2467d15f3e9d33079913adb4f1d314f17825675c48349b9117d120c117297 631b44f53cfc3a3c22e38c8d4cee0e80fe5771a194e0a464234a93f55879212a
PREFLIGHT PASS {'A': 41, 'B': 117} 2abb81db2390a74e5cc3a99721c2f566a6250296be9e430bca7fdf5656adb0ea f9f61a3eedb1986fd5b71fb91dfdee7f3ba82c8502abc48fb278f2a36ddd7637
```

## Handoff and evidence

- `audit/native/drill2/README.md` gives the local reproduction commands and interval, cell, fallback and horizon definitions.
- `audit/native/drill2/gates/` contains the full suite log, legacy rows, preflight lines, fidelity comparisons, deterministic grade proof and projection.
- `audit/native/drill2/gates/pilot/` contains the original mining manifest with cut lists, all six compressed grade files and machine timings, the fit, the continuation table and the Gauge report. The pilot artifact is isolated from the soak loader.
- `.github/workflows/drill.yml` runs 40 mining games, 24 paired replicates per retained option and fit with games 2033–2040 held out. The collection commit stores the engine tree, compressed grades, fitted artifact and SHA pin, D2 and D2V identities, and RESULTS.md. Snapshots are seven-day artifacts.
- An empirical zero SE gets the median positive training SE within that stage/fold. If a continuation cell is absent, the lookup uses the TRAIN mean for the same start type. The local smoke has a single game, so its fold and Gauge numbers are in-sample. Production reports actual fold scores and held-out paired SEs.

## RB-3.42a owner briefing

1. **IMPLEMENTED** forced Archer commitment through the existing draw cycle, stable mid-draw valuation and guarded scale selection.
2. Native can force one chosen strike to release when the law and the possession horizon permit it. The rollout records the projectile outcome and the reason the commitment ended.
3. Production holdout and Gauge measurements are pending.
4. The original three-moment Archer pilot release and return gate failed.
5. The lead can review the committed per-option evidence and the pre-release turnovers before authorizing a change to the pilot sample or its gate.

Fix revision `e3e61948041909ab4ed5c63ddb9b483252627a62` from `1103c488ac4c88fa7b7f1a64cdee68fb218a7a7a`. CPython 3.13.5.

| Gate | Status | Evidence |
| --- | --- | --- |
| a. Full suite | TESTED | 900 passed, 23 subtests passed in 673.21s (0:11:13) |
| b. Legacy | TESTED | Six legacy rows matched byte for byte |
| c. Determinism | TESTED | Fresh one- and four-lane grades matched SHA-256 `8da1c860142a4df6c57c0c67b163984e1aaea5b7d0147a743976cbce3c8d07e4` |
| d. Identities | TESTED | FINAL2 57–117, C6A 97–112 and C6B 41–117, with all published trace and configuration digests |
| e. Fidelity | TESTED | 20 original possession windows matched |
| f. Firewall | TESTED | Existing artifact and belief tests plus the pending-value and engine-legality tests |
| Carrier pilot | TESTED | All three regenerated compressed grade files matched the original bytes |
| Archer pilot | TESTED | Failed the per-moment gate |

| Archer moment | Released | Replicates with return different from hold |
| --- | ---: | ---: |
| `2001/native/1831337/B:NBL24-14-12/obs/136836/decision/archery` | 192/192 (100.0%) | 129 |
| `2001/native/3343247/B:NBL24-14-12/obs/204410/decision/archery` | 108/144 (75.0%) | 33 |
| `2001/native/814419/B:NBL24-14-12/obs/63007/decision/archery` | 28/168 (16.7%) | 0 |

| Archer moment | Commitments ending before release |
| --- | --- |
| `2001/native/1831337/B:NBL24-14-12/obs/136836/decision/archery` | None |
| `2001/native/3343247/B:NBL24-14-12/obs/204410/decision/archery` | freeze_points 7, in_zone 11, score 18 |
| `2001/native/814419/B:NBL24-14-12/obs/63007/decision/archery` | turnover 140 |

The two off-ball pilot moments exercised actual releases. In a reproduced draw from the carrier-strike moment, possession ended 720 ms after commitment and the earliest motor release was 1,751 ms after commitment. The simulation preserves both the bow cycle and the possession cutoff.

The first full suite found that the Rulebook JSON decoder rejected the new view field. The fix explicitly reads it and restores its tuple. The full suite and six pilot moments were repeated on that revision.

The online Archer reuses the corrected, priced value and subagent recorded when the motor admits the draw. The engine still applies current legality and budget. The fit compares unit and fitted slopes with the same game folds and shrinkage grid, defaults to unity for an uninformative target, and uses unity for the one-game smoke.

The per-option release, hit, freeze and paired return SE, the scale comparison and raw grades are in `audit/native/drill2/gates-342a/`. The carrier pilot reproduces the original payload fingerprint for byte comparison. Resume validation uses the current source signature in its timing sidecar.

Reproduce against the saved seed-2001 snapshots with:

```bash
python3.13 -m native.oracle.drill2.mine 2001 /tmp/drill42-replay
python3.13 -m audit.native.drill2.pilot /tmp/drill42-replay --output audit/native/drill2/gates-342a --carrier-reference audit/native/drill2/gates/pilot
```

**Launch status** The per-moment release gate failed. The fix and evidence are delivered on the implementation branch. The Actions trigger remains pending a revised pilot criterion.
