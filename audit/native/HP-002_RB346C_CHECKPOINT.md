# OWNER BRIEFING

1. Neon round 5 is integrated verbatim. FINAL3_K10 is the default for the league, game, JSON replay, and median-team lab entry points.
2. Native can report possession-ending boundary turnovers split by the last recorded action. The KEEP gate uses the after-pass count.
3. No new league soak or lab was launched for this build.
4. All requested gates passed.
5. Use FINAL3_K10 with this engine revision for the next league soak.

# RB-3.46c

Parent `7e235fe4c24be53f8e9f86e351e0045c5356e0dd`. The five requested Native files and the round 5 design note match `30b359b389ef42cac5adf66cd0309682864d565b` byte for byte. CPython 3.13.5.

## DESIGN COMPLETE / IMPLEMENTED

- FINAL3 adds `sustained_block`, `lane_plays`, `lane_reading`, `quick_game`, and `contact_layer` to FINAL2. The league entry points default to FINAL3_K10 using workbook SHA-256 `6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5`.
- The three FINAL2 names retain their switch tuples and historical pins. On this round 5 engine, passing FINAL2_K10_CL directly to the simulator selects the same physics and switches as FINAL3_K10. Use the RB-3.46b engine revision when verifying the historical FINAL2_K10_CL pin. The earlier control-profile library APIs, explicitly named historical trial arms, and the paired lab's OLD and NEW arms keep their existing selections.
- The tracked replay check and the game runners' JSON export select FINAL3_K10 by default. The repository revision has no separate visualizer-export command. The median-team lab CLI selects FINAL3_K10; archived lab drives can be resumed with `--config FINAL2_K10`.
- The soak collector uses `box_score.possessions[].terminal` for `boundary_after_pass`, `boundary_after_attempt`, and `boundary_after_control`. Boundaries lacking a recognized preceding action remain visible as `boundary_unclassified`. KEEP checks only the after-pass boundary measure. This changes reporting and subsequent trial gates, with no change to possession adjudication. [Boundary summary fixture](rb346c/gates/boundary-summary-smoke.json)

## TESTED

| Gate | Result |
| --- | --- |
| a · Full suite | 1,010 passed and 23 subtests passed in 1,152.21 s. [Pytest log](rb346c/gates/pytest.txt) |
| b · Legacy rows | Six historical rows match, and the completed FINAL3_K10 reference matches its new seventh row. [Hashes](rb346c/gates/legacy.txt) |
| c · FINAL2_K10 46–92 identity | Exact score, trace, state and config digest. [Replay](rb346c/gates/FINAL2_K10-ga-s01.json) |
| d · FINAL3_K10 equals FINAL2_K10_CL on round 5 | Two full seed-one runs matched on score, trace, state and config digest. [FINAL3_K10](rb346c/gates/FINAL3_K10-ga-s01.json) · [FINAL2_K10_CL](rb346c/gates/FINAL2_K10_CL-ga-s01.json) |
| e · Previously stalled games reach final | All three finished under FINAL3_K10 with invariants passed. Raw records below. |
| f · Default arguments | Both game CLIs, their JSON output, and the soak path select FINAL3_K10. The median-team CLI was checked with a stubbed drive. [Default tests](rb346c/gates/defaults.txt) · [100-step replay](rb346c/gates/default-replay.json) |

All 24 Neon tests and the three contact-clock regressions passed in the [focused run](rb346c/gates/focused.txt).

## FINAL3_K10 · Garvian Guardians vs Ala Apex · seed 1

| Field | Pinned result |
| --- | --- |
| Score | 70–105 |
| Trace | `9c58d15de4642bb45413dbd120f3541b25f071d38eb1ed9554724e0e804cd268` |
| State | `8fef91420802c731655d2f4c59dcedac3accde07cefdec046f5252390a2004e5` |
| Config digest | `e9f9454419b1bee3ffa8e919acad42df13382713c1871ffb92e39de0f12b6262` |

## Formerly stalled games

| Game | Final score A–B | Trace |
| --- | ---: | --- |
| [r017-s2](rb346c/gates/FINAL3_K10-r017-s2.json) | 83–111 | `fb840d2fbc86fdc12529bca8f5827b6e5990122fddb9322217d830045b2e11b1` |
| [r026-s1](rb346c/gates/FINAL3_K10-r026-s1.json) | 56–85 | `fb6aede1a2b01eff26402dba186bbf90f70a8514ffe4b7354ba48369d7df6c0a` |
| [ga-s07](rb346c/gates/FINAL3_K10-ga-s07.json) | 78–116 | `4a67c4a6620815023c8ef4b9c1936c302d8131d1c24422b8f1c2541ccbdac853` |

## Reproduce

```sh
export PYTHONPATH="$PWD"
python3.13 -m pytest -q b1 native
python3.13 -m native.rulebook.scoring_audit --legacy
python3.13 -m audit.native.soak.run preflight
python3.13 -m native.run --max-steps 2 --out /tmp/final3-k10.json
python3.13 -m native.rulebook.check_replay
for game in ga-s01 r017-s2 r026-s1 ga-s07; do
  python3.13 -m audit.native.rb346b.replay FINAL3_K10 "$game" "/tmp/$game.json"
done
python3.13 -m audit.native.rb346b.replay FINAL2_K10_CL ga-s01 /tmp/round5-cl.json
python3.13 -m audit.native.rb346b.replay FINAL2_K10 ga-s01 /tmp/final2-k10.json
python3.13 -m audit.native.soak.run summary /path/to/soak
```
