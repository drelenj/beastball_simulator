# OWNER BRIEFING

1. **IMPLEMENTED** RB-3.42b from the archived DRILL results. The fit gives each decision moment equal total weight and the Gauge separates oracle selection from scoring.
2. Native can load the same refit artifact in `FINAL2_D2H` or `FINAL2_D2P` and report results against a recorded reference game.
3. **TESTED** the fit, the Gauge and both reference games. League outcomes await separate soaks.
4. No delivery blocker.
5. Review the paired Gauge differences and seed-1 identities before the lead runs the two league soaks.

## Inputs and reproducibility

Base `6d0b64acbd7a9195c12e67877c6000618b968500`, `drill-results/47319751602`. CPython 3.13.5. The archive contains 1,920 compressed grade files and 1,920 timing sidecars. All 40 mining manifests and 24 common seeds per option were validated.
Artifact `native/oracle/artifacts/drill-v2b.json`, schema `oracle-drill-v2/2`, SHA-256 `49fe6ccbed19a84ab676c369b64b32c428295150e3e994895031f8071b1e87c9`. See `audit/native/drill2/RESULTS-42b.md` and its machine-readable companion `results-42b.json`.

```bash
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
python3.13 -m native.oracle.drill2.refit audit/native/drill2 audit/native/drill2/grades /tmp/drill-v2b
cmp /tmp/drill-v2b/drill-v2b.json native/oracle/artifacts/drill-v2b.json
python3.13 -m pytest -q b1 native
python3.13 -m native.rulebook.scoring_audit --legacy > /tmp/drill-v2b-legacy.txt
diff -u native/evidence/rb3-reach/legacy-hashes.txt /tmp/drill-v2b-legacy.txt
for arm in FINAL2 FINAL2_C6A FINAL2_C6B FINAL2_D2H FINAL2_D2P; do
    python3.13 -m audit.native.soak.run preflight "$arm" || exit 1
done
```

## Standing gates

| Gate | Result |
| --- | --- |
| a. Full suite | 903 passed, 23 subtests passed in 710.51s (0:11:50) |
| b. Legacy | Six historical rows matched byte for byte |
| c. Historical identities | FINAL2 57–117, C6A 97–112 and C6B 41–117 matched recorded trace and config digests |
| d. Refit determinism | Artifact, JSON and Markdown matched byte for byte across fresh processes |
| e. Firewall | Schema, digest validation, belief-only evaluation and scoring after file removal passed |

## Reference games

| Config | Score | Trace | State | Config digest | CPU s |
| --- | --- | --- | --- | --- | ---: |
| FINAL2_D2H | 59–125 | `48ac9105141ea963ba266d5bf7182045a28c81766940495ce427f333c071a2c2` | `52d1f0ec8d77905f2736249c3fb56f10c936968a37111e579690b2f2d5eb469b` | `4aa7b8135414db765552906b27f0cd366e256e2bfee66bf8303c825e44469937` | 319.9 |
| FINAL2_D2P | 83–148 | `b806d82b74a64ddb3db040f4ce06b0d4e4e3d65220d9518f99f4b8badd576d0b` | `59f4d4618b1ceb985832dd60497c920ea3daed6c5aee9c887daf28fa9e0541a3` | `9cac6bdd69c0b7e8b393b7fd25835c088521f81f08dd3307f294db9125307a3b` | 311.1 |

## Measurement choices

The split oracle is an out-of-sample benchmark for selection on half the replicates. Sampling variation can put a frozen policy above that estimate. Each arm uses a shared stream of 20 Menu error draws per moment. The hand and trained values need no holdout returns to choose, so the selections stay identical across the two scoring halves.
V_ref selects the strongest strike on each selection half and scores its signed return per freeze point on the opposite half. In the archived fit its signed estimate was positive and was used directly. The historical D2 and D2V pins, artifact bytes and reference fields were retained.
