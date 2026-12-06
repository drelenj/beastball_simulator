# OWNER BRIEFING

1. The Neon block, lane, quick-pass and contact decisions were brought in unchanged. The lab can compare engines with and without the five switches.
2. Native can run the contact configuration with the league roster and log the lab's block contests, contact menus, tackle engagements, strips and fouls.
3. Full-schedule outcomes are reported by the hosted lab once the raw records have been collected.
4. All local launch gates passed.
5. Review the paired lab results and use the pinned seed-one reference for the separate league soak.

# RB-3.46 contact

The base `72bd717cbf68c50fa6fd7a40fe57b6c5e9e9ecca` fast-forwarded cleanly to Neon and the lead's pinned revision `b0066c92cfc30e569e7a4eb64a0e462f739bef51`. No conflict resolutions or gameplay changes were needed. The lab and soak wiring is committed at `62013c4c97dcf7ea5e8bba381d5b9b0034e6df58`. The engine, rulebook, menu and substrate files remain exactly as supplied at the pinned revision. Verification ran on CPython 3.13.5.

## DESIGN COMPLETE / IMPLEMENTED

- The five opt-in switches are `sustained_block`, `lane_plays`, `lane_reading`, `quick_game` and `contact_layer`. `FINAL2_K10_CL` adds all five to `FINAL2_K10` with the default K10 workbook. OLD and NEW use the same median teams, 3.048 m generic Keeper, authored restart inputs and Archer rules. Only NEW enables the switches.
- The lab uses 175 cells, 59 OLD and 116 NEW, for 17,500 drives across the seven spots. Each cell has both mirrors and seeds 1–50. The explicit RB-3.46 play matrix includes VERT at R-opp10 in both arms. It uses the existing VERT stop behaviour there. JET remains exclusive to R-opp10, and R-opp20 and R-opp10 use FREE and MAN defence only.
- Raw records retain the native contact decision payload, block starts and closes, duration, outcome, off-ball hand contacts, hit-sticks and fouls. A baseline block close without a contest outcome is reported as unclassified. A spontaneous shed has a duration and outcome record even if it happened before a block-start event.
- Broken tackles count ended physical holds with no official tackle on that carrier during the engagement. Multiple holds can overlap, and a tackle on the carrier closes each active hold for this measure. A hold still live at the horizon contributes no broken tackle. Strips record the carrier's admitted brace intent at adjudication.
- The collector pairs identical play, defence, mirror and seed across OLD and NEW where available. It also shows each cell against FREE/FREE within its own engine. The pooled standard error treats the two mirrors of one seed as a pair.

## TESTED

| Gate | Result |
| --- | --- |
| a · Full suite | 996 passed, 23 subtests passed in 1,187.21 s. [Pytest log](rb346/gates/pytest.txt) |
| b · Legacy rows | All six trace, state and config rows match. [Hashes](rb346/gates/legacy-hashes.txt) |
| c · FINAL2_K10 switches off | 46–92. Score, trace, state and config digest match the pinned replay. [Reference](rb346/gates/final2-k10.json) |
| d · One vs four lanes | 196/196 identical trace and state hashes and raw rows after excluding CPU timing. All 60 overlapping OLD rows also match the archived RB-3.43d pilot identities. [Witness](rb346/gates/lane-comparison.txt) |
| e · Zero illegal-contact fouls | 0 in OLD and 0 in NEW. One NEW `archery_target` foul. Both arms had zero R2/R3 violations. [Witness](rb346/gates/illegal-contact-witnesses.json) |
| f · Complete R-50 and R-opp10 pilot | 196/196 drives, 68 OLD and 128 NEW. [Paired tables with SE](rb346/PILOT.md) · [Raw drives](rb346/pilot) · [Counts](rb346/gates/pilot-counts.json) |

Neon's 17 tests, including the four live-engine tests, and the three added lab checks passed together. [Focused test log](rb346/gates/focused.txt)

## Pilot event totals

These totals use each arm's complete pilot schedule, including NEW's additional offences. The paired tables restrict cross-engine differences to shared cells.

| Event or measure | OLD · 68 drives | NEW · 128 drives |
| --- | ---: | ---: |
| Block engagements | 115 | 1,067 |
| Block closes | 115 | 1,061 |
| Mean recorded close duration | 96.45 ms | 382.42 ms |
| Stalemate / drive back / overpowered / shed | — | 417 / 513 / 92 / 39 |
| Unclassified closes | 115 | 0 |
| Off-ball hand contacts | 0 | 1,671 |
| Hit-sticks | 0 | 47 |
| Contact decision events | 0 | 9,689 |
| Tackle engagements ended / broken | 293 / 220 | 345 / 216 |
| Strips with / without BRACE | 0 / 19 | 0 / 23 |
| Archer arrows | 42 | 115 |
| Mean CPU seconds per drive | 1.86 | 1.59 |

NEW chose BRACE in 238 contact-decision events. The raw records contain the selected label, contact option values and best non-contact option at each recorded turn.

## Reproduce

```sh
export PYTHONPATH="$PWD"
python3.13 -m pytest -q b1 native
python3.13 -m native.rulebook.scoring_audit --legacy
python3.13 -m audit.native.soak.run preflight FINAL2_K10
python3.13 -m audit.native.soak.run preflight FINAL2_K10_CL
python3.13 -m audit.native.lab46.run /tmp/rb346-one --pilot
for lane in 0 1 2 3; do
  python3.13 -m audit.native.lab46.run /tmp/rb346-four --pilot --shards 4 --shard "$lane"
done
python3.13 -m audit.native.rb346.verify_pilot /tmp/rb346-one /tmp/rb346-four /tmp/rb346-gates
python3.13 -m audit.native.lab46.collect /tmp/rb346-one /tmp/RB346-PILOT.md --pilot
```

## Garvian Guardians vs Ala Apex · seed 1 · FINAL2_K10_CL

| Field | Value |
| --- | --- |
| Score | 64–97 |
| Trace | `dc411b7a3ca5f5b1fefe4aeb8cdb7c10954c2627b9c439b430bacebe4bb10c7a` |
| State | `8774dd2194e3364e2c7affc42a4a5072f656a31bcb40d4efd00fd5296b58647d` |
| Config digest | `e9f9454419b1bee3ffa8e919acad42df13382713c1871ffb92e39de0f12b6262` |
| Workbook SHA-256 | `6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5` |

[Raw reference](rb346/gates/final2-k10-cl.json) · [Standalone preflight PASS](rb346/gates/preflight-final2-k10-cl.txt) · [Soak identities](soak/identities-k10.json).

## Hosted lab

The full 17,500-drive lab was launched from `codex/lab-run-46-1` at `adbbd4856a9a4adf0e9f476faaf1ece4f949059d`. GitHub reported it in progress. The collector publishes raw drives and `RESULTS-46.md` to `lab-results/47607449929` when the schedule completes. [Actions run 47607449929](https://github.com/drelenj/beastball_simulator/actions/runs/47607449929)
