# Reproduce BLITZ-1

Use CPython 3.13.5 and openpyxl. Start in the repository root. The fixed schedule and archival evidence depend on Git objects, so keep the historical soak refs available. The workbook stays outside the tracked experiment files.

```bash
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
book=/tmp/blitz1-ratings.xlsx
git show 'b284e822fa2f23c820987c795a2d780f16334fc3:audit/arcade/ratings/NBL_2026-27_Opening_Night_Rosters_ratings-0.4_overall-trials.xlsx' > "$book"
sha256sum "$book"
bash audit/native/blitz1/offline.sh "$book"
```

The expected workbook digest is `47b48af7a19035428d517582370fa1782b542980c783edf3dfb20619cf437fba`. The offline command rebuilds the draw, checks all 24 stronger-team roster transformations, recomputes the archival tables, reruns the menus, and checks the rendered match tables and gate summary byte for byte. It does not start a match.

## Match commands

Each match runs in its own process. Limit execution to two simulation lanes in this environment. A complete named result is atomically written under `raw/`. The `box` and `box_csv` keys contain the full named box scores. A short trial writes only under the system temporary directory.

```bash
python3.13 -m audit.native.blitz1.run B4 r000-s1 "$book"
python3.13 -m audit.native.blitz1.run R3 r000-s1 "$book"
python3.13 -m audit.native.blitz1.trial E1 dev-wide-1 "$book"
python3.13 -m audit.native.blitz1.trial G2 dev-wide-1 "$book"
python3.13 -m audit.native.blitz1.trial C4 dev-tight-1 "$book"
python3.13 -m audit.native.blitz1.stretch_lab "$book"
python3.13 -m audit.native.blitz1.stretch_lab "$book" blitz_stretch_crossing
python3.13 -m audit.native.blitz1.clock_lab "$book"
```

D1 uses r000 through r003, each with seeds 1 and 2. D4 uses the four wide DEV matchups in `schedule.json` and the arms E1, G1 through G5 and GA. `dev-queue.json` fixes the E1 and C4 DEV workload. For a subsequent candidate, join previously kept candidate names and the new name with `+`. The FINAL and REPEAT arms load the kept switch list from `kept.json`. REPEAT uses a fresh process. A result with missing invariants or an unfinished restart fails the trial runner.

```bash
python3.13 -m audit.native.blitz1.lane audit/native/blitz1/dev-queue.json 0 "$book"
python3.13 -m audit.native.blitz1.lane audit/native/blitz1/dev-queue.json 1 "$book"
```

Start those commands in separate terminals. The lane locks prevent another copy from claiming the same lane. Every invocation skips its existing complete result files.

## Evidence and denominators

* `schedule.json` uses the 11 starting fields plus the starting Keeper. Match parity uses minutes-weighted OVR of the fields and Keepers who played. Exact starter ties have no favourite.
* `archive.py` pins A6 and E1 by immutable commits. `league.py` uses all available archived games for the league reference and only identified intended-receiver rows to attribute historical pass speeds to a side.
* `keeper` in the ladder data records the counterfactual reach envelope on projected on-target flights. Box credits use the stats ledger. Event credits require an on-target shot, a Keeper touch, and a flight which did not score.
* `blitz.expiries` records the referee's count before the turnover. Zero carrier-speed samples means the ball was unheld throughout the observed samples. Archived possession intervals and ledger turnover credits have different denominators.
* `blitz.stretches` retains one entry per emitted start. A replaced extension closes the old entry. `stretch_lab.py` also saves the kernel's prospective substeps and the committed event log, so an auditor can distinguish an actual plane crossing from the ball's subsequent position. Substep traces can include a kernel retry.
* `blitz.budget` records release, charge and freeze events. A paid point is charged on impact. The old E1 unit is a freeze slot. Raw release counts include forfeitures through the box score; a dead-ball refund is recorded separately. The period-minute figures pool all regulation periods; overtime is outside those bins.
* `parity-inputs.json` verifies unchanged weak-team digests, strong-team player IDs and roles, unmodified measurements, and the changed strong-team digest for each intervention. G5 replaces all authored ratings of specialist rows; a G5 difference therefore belongs to that intervention as a whole.
* Paired standard errors use games as the independent units. Nonlinear estimates use delete-one-game jackknife differences. Two teams from the same game never count as two independent samples. No gate decision is made on an incomplete 12-game set.

## Tests and historical identities

```bash
python3.13 -m pytest -q b1 native
python3.13 -m native.rulebook.scoring_audit --legacy > /tmp/blitz-legacy.txt
cmp native/evidence/rb3-reach/legacy-hashes.txt /tmp/blitz-legacy.txt
python3.13 -m audit.native.rb333.gates "$book" /tmp/compatibility.json --modes compatibility
python3.13 -m audit.native.rb333.gates "$book" /tmp/core.json --modes core
python3.13 -m audit.native.rb333.gates "$book" /tmp/R1.json --modes R1
python3.13 -m audit.native.rb333.gates "$book" /tmp/PLANNED.json --modes PLANNED
```

`gates/summary.json` reports only fresh checked results. Prior recorded hashes are reference values. A missing fresh replay is marked NOT RUN.


## Ground-recovery fork

The clock replay records the four nearest eligible athletes at the late count-zero expiry, including their admitted and requested targets. The fork runs the unmodified E1 opening to 305.9 live seconds, keeps the world and random streams in place, and changes only target admission for the remaining window. The switch uses the athlete's fresh delivered ball course. The 0.4 m height and body radius + 0.65 m reach are the substrate's ground-scoop test. The retained 0.5 m body clearance and individual stopping distance are the E1 locomotion limits.

```bash
python3.13 -m audit.native.blitz1.clock_lab "$book" blitz_recovery_aim --fork
```

The maintained suite already plays the full compatibility game. To save that game's actual score, hashes and config digest during the suite, load the read-only test observer. It writes the executed result and passes the original result back unchanged to the established test.

```bash
PYTEST_ADDOPTS="-p audit.native.blitz1.suite_observer" python3.13 -m pytest -q b1 native
```
