# DRILL v2 reproduction

Use CPython 3.13. The source reference for the simulator is RB-3.41 at `38dc22f260683bd56cce25c1f86f224376e0183e`. The mining build uses the same explicit workbook loader, FINAL2 switch tuple and match driver as the league soak. Selection and capture run in separate passes. Their final score, trace and state hashes must match. Team sides follow the first 40 unique pairings in soak schedule order.

## Local gates

```bash
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
sha256sum audit/native/soak/ratings-0.4.xlsx
python3.13 -m native.oracle.drill2.mine 2001 /tmp/drill2-local
python3.13 -m audit.native.drill2.pilot /tmp/drill2-local
python3.13 -m pytest -q b1 native
python3.13 -m native.rulebook.scoring_audit --legacy > /tmp/drill2-legacy.txt
diff -u native/evidence/rb3-reach/legacy-hashes.txt /tmp/drill2-legacy.txt
for arm in FINAL2 FINAL2_C6A FINAL2_C6B; do python3.13 -m audit.native.soak.run preflight "$arm" || exit 1; done
```

## Data and scoring

- Each decision ID includes its original observation. Within each of the six groups, the lowest SHA-256 ranks survive. A shortfall remains visible in the per-game records. The Archer sample requires an opponent possession in progress and a feasible believed strike before draw. The later motor admission and release can still fail.
- The cap applies to parent options, with a full downstream motor intent resolved and frozen for each. Repeated labels retain their original menu indices. Explicit hold and the original policy choice always survive. Archer samples include each eligible child target even when that child originally abstained. Forced carrier actions resume normal cognition on the next turn. A forced Archer strike retains its target through motor release or a rule interruption. The next turn after that end uses the normal policy.
- All options at replicate index `i` use the complete 256-bit SHA-256 digest, interpreted big endian, over UTF-8 `oracle/2/{moment}/{i}`. A grade stores the seed, realised net points, signed continuation, terminal reason and trace for every replicate. Machine timings reside in sibling files so they cannot perturb the grade hash.
- A possession start follows the official possession ledger. The x band increases toward the new owner's attack goal. Restart x comes from the award spot. Live x comes from the transition tick. Breaks close a possession. At the 120-second censor or terminal period/match the continuation is zero. For a previously unseen team/band/start combination the fallback is the TRAIN mean for that start type. The Archer is scored from his team's perspective, including when the opponent has the ball.
- Fidelity compares a compact replay against the original match at the end of the same window. Three hashes cover the ordered engine events, trace updates and canonical match state. Both sides use the compact trace domain seeded by the original prefix digest. Prepared snapshots retain the remaining decision order and targeted interrupt context.
- The regression fits the slope and cell intercepts jointly by weighted least squares with a ridge penalty on the intercepts alone. Its closed-form solution uses the requested weighted residual formula. For an empirically zero paired SE, the reciprocal variance is undefined. Those rows receive the median positive TRAIN SE from that stage and fold (unit weights if every SE is zero). The fit reports their count. An unidentified slope defaults to one, an unseen cell has zero correction, and no fitted coefficient is clipped. Four folds use game numbers modulo four. Both the unit and fitted slopes use the same shrinkage grid. The fitted slope needs a strictly lower cross-validated error and informative relative returns. The one-game smoke retains the unit slope. In a shrinkage tie the stronger shrinkage wins. Holdout and gauge SEs pair differences by moment.
- Carrier valuation applies inside 40 m. A close release in the 7-point carry circle shares the carry cell, and its choice share is reported separately. An off-ball strike with a missing believed ball course uses an explicit unknown-distance cell. The pilot contained no such strikes. Archer child values use the gross hand value and pay the budget price after correction. A D2 or D2V draw retains the corrected, priced value and its subagent from the admitting turn. Subsequent decisions compare the value against abort using the normal Menu error model. The calibrated price reference applies only to D2V. The gauge uses the production Menu error stream and the nested Archer nomination/abstention menus. It reports net-point regret, exclusive of the shadow price, for actions selected with that price.
- The local one-game fit/gauge is an **in-sample smoke**. Its artifact lives under `gates/pilot`. The soak loader uses the production artifact and its separate SHA pin from the Actions fit job. Results include absolute CPU seconds, and the collect job sums per-job elapsed minutes through publication (queue time excluded).

## Actions

`.github/workflows/drill.yml` starts on the designated run branch or manual dispatch. Mining jobs play two independent games each. Grading divides globally sorted moment ranks into 80 disjoint lanes. A resumed grade must match the complete input signature before it can be reused. Fit requires all mined ranks and all 40 games. The collection branch carries compressed grades, per-match mining manifests, fitted cells, references and the engine tree. Snapshots live in seven-day Actions artifacts.

## RB-3.42a pilot

The historical carrier grade files under `gates/pilot` pin the three wire-format references. The current grading signature is recorded in the timing sidecar. The fresh pilot reruns every carrier branch and compares the entire gzip payload against the archived bytes. For the Archer, the pilot repeats all retained strikes and hold with the same 24 seeds and reports release, hit, freeze and paired point-return differences. The gate requires a 90% release rate and a nonzero paired return difference in each Archer moment.

```bash
python3.13 -m native.oracle.drill2.mine 2001 /tmp/drill42-replay
python3.13 -m audit.native.drill2.pilot /tmp/drill42-replay --output /tmp/drill42-evidence --carrier-reference audit/native/drill2/gates/pilot
```
