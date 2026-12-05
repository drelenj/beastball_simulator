# RB-3.43ab checkpoint

## OWNER BRIEFING

1. The engine implements the Keeper Zone and snap rulings, the defensive directive change, and the JET play at R-opp10.
2. Native can run a drive with neutral-zone officiating, motion timed through the snap, and a receiver's shovel pass followed by blocking. It records violations, directive offers and decisions, and JET outcomes.
3. The hosted 5,700-drive lab provides the full comparison. The local pilot exercises both mirrors and both JET defences. Tactic selection remains with the owner.
4. See the gates and run record below.
5. Review the pilot and wait for the hosted paired tables before drawing conclusions about the tactics.

## Build

- Parent `857a18a7c4b702d4243531a117b46e3eabcf4435`. The parent contains both plays `975a5c3` and the Keeper sweep `6d9567b`.
- Implementation `b85ce7a33109ae725c2e924506c456e8f965611d`. Branch `codex/rb-3-43ab`.
- CPython 3.13.5, local NumPy 2.2.4 and OpenPyXL 3.1.5. The workflow pins NumPy 2.5.3 and OpenPyXL 3.1.5. A JET pilot replay on NumPy 2.5.3 matched the local record with CPU time excluded. The lab uses the inherited 10 ft generic Keeper at 3.048 m and 260.6 kg, with 1.65075 m arm reach and 3.918 m standing reach. Its workbook SHA-256 is `6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5`.
- The schedule has 57 cells with 100 drives each. Each cell has 50 seeds and two mirror orders. The collector pairs by seed and mirror against FREE/FREE and averages the mirrors within seed for pooled standard errors.

## Status

| Work | Status | Implementation |
| --- | --- | --- |
| Keeper Zone and snap regulations | DESIGN COMPLETE / IMPLEMENTED / TESTED | New formations allow both teams to line up in the zone. The residence clock starts at the snap's first touch or 5 m of travel. The referee uses the existing offside sanction for entry to the neutral zone and for an extra offensive athlete in the snap lane at initiation. |
| Defensive directives | DESIGN COMPLETE / IMPLEMENTED / TESTED | MAN and ZONE withhold the directive when the defender should play the ball. MAN retains his assignment. Aiming for a man inside the zone remains legal and the independent residence rule still applies. |
| VERT and JET | DESIGN COMPLETE / IMPLEMENTED / TESTED | The schedule substitutes JET for VERT at R-opp10. At R-opp20 the vertical job ends at 1 m. JET's runner, following defender and passer use PRISM menu options. |
| Lab collection | DESIGN COMPLETE / IMPLEMENTED / TESTED locally | All Actions jobs install the same pinned NumPy and OpenPyXL packages. Raw records carry directive, JET and violation witnesses. |

## Implementation decisions

- Defenders estimate the intended receiver of an opponent's pass from the delivered ball course and their observed player tracks. The opponent's actual target stays private. A missing course therefore cannot trigger the five-metre pass exception through this estimate.
- The jet runner moves to the three-metre depth before turning across the formation. He aims for a waypoint half a metre outside the lane. The pending snap checks the waypoint to within 0.06 m laterally on 10 ms steps close to the waypoint. The runner may brake on approach through normal locomotion. The next menu can send him across the lane when the snap is away. The play clock runs throughout the pre-snap phase. The receiver can offer the shovel when its believed target is at most 8 m away. The aim leads the observed runner and uses the existing Touch motor path for the soft release. Coached movement and shovel options have the same 3.5 hand value as the existing directives.
- During the hold, PRISM keeps planned movement targets on the public legal side of the neutral zone. The rulebook independently judges actual crossings. At a formed restart the port discards stale live movement commands and delayed live movement left in the reaction queue. Dead-ball movement submitted for the current restart remains available.
- The current profile defaults to the neutral-zone hold. The historical workbook reference runners select `neutral_snap_hold=False` to replay the archived blanket hold. The RB-3.21 and RB-3.16 test replays also select their archived law explicitly and keep their original expected hashes. The frozen B0 kernel sources and the three legacy profile definitions are unchanged.

## Gates and evidence

| Gate | Result |
| --- | --- |
| a) Full suite | `python3.13 -m pytest -q b1 native` completed with 951 passed and 23 subtests passed in 716.99 s. |
| b) Legacy rows | All six 3,000-step trace, state and config rows matched the committed reference byte for byte. |
| c) No-tactics references | The new FINAL2_K10 seed-1 record is pinned below and matched in two fresh processes with one and four logical lanes. The historical workbook replay also matched the RB-3.45 record byte for byte at 57–117. |
| d) Determinism 1 vs 4 lanes | All 60 pilot records matched after excluding CPU timing. The comparison manifest includes each trace, state and normalized record hash. |
| e) Ruling and directive scenarios | 19 tests passed, plus the inherited formation alignment cases in the full suite. The old RB-3.21 and RB-3.16 hash assertions passed on the archived snap law. |
| f) Local pilot | 60 of 60 finished, no R2/R3 violations, and the table regenerated byte for byte. |
| Hosted preflight dependency check | NumPy 2.5.3 JET replay matched. The full FINAL2 match printed `PREFLIGHT PASS` with the workflow dependency pins. |

### FINAL2_K10 no-tactics reference

Garvian Guardians vs Ala Apex, seed 1, on the 10 ft workbook. FINAL2 resolves to the same reference when run on the current workbook.

| Build | Score | Trace | State | Config digest |
| --- | --- | --- | --- | --- |
| RB-3.45, blanket hold | 52–102 | `9887528b500bb6dbee6d6b785e28ab1e107e8f42e909975a7f3af4358b9cab4b` | `e3042cc1f0f7c100bcf8afa21a6d84bc0dcb2137f03186144bb98b6d36db44a2` | `5961cf051a1dc948decf969a778e863303b23d1ca689f3f6f0b3a4735c5439a0` |
| RB-3.43ab, neutral-zone hold | 46–92 | `7c1ad1f3004fe1785bd7cd5c32fdd5c72cea2a909808c0dbad8a529c8efbbdbe` | `cd5d77e1466a82e616c75a609ecbdf41c13bee619b74f1526ce8fab5113ef777` | `48cd69a607828f02a303e4f98ca5a136d955d9ac15fc601f1419131535dc6c0b` |

### Local pilot

60 drives across R-50 and R-opp10, all scheduled arms, seeds 1–2 in both mirrors. The R2 and R3 counts were both zero. One drive took 1.769 ± 0.152 CPU seconds. At that rate the full lab uses approximately 2.80 CPU-hours, before cluster setup and collection. The projection uses these two spots only.

| JET defence | Drives with JET snap | First motion m, mean ± SE | Formation to snap ms, mean ± SE | Shovels attempted / completed / intercepted / dropped | Carrier metres, mean ± SE |
| --- | ---: | ---: | ---: | --- | ---: |
| FREE | 4 | 11.3804 ± 0.0000 | 2320 ± 0 | 2 / 2 / 0 / 0 | −1.9165 ± 0.3275 |
| MAN | 4 | 11.3804 ± 0.0000 | 2320 ± 0 | 2 / 2 / 0 / 0 | −0.6570 ± 2.5770 |

The receiver freelanced on the other four JET turns. The four completed shovels produced two tackle-count endings and two control changes in the jet carrier segment. The MAN menu withheld its directive 1,947 times and offered it 7,033 times, with 228 of those offers declined. ZONE withheld 184 and offered 2,448, with 48 offers declined. See [paired pilot tables](rb343ab/PILOT.md) and [raw drive records](rb343ab/pilot/).


[Full suite](rb343ab/gates/pytest.txt), [legacy hashes](rb343ab/gates/legacy-hashes.txt), [pinned preflight](rb343ab/gates/preflight.txt), and [lane comparison](rb343ab/gates/pilot-determinism.txt). The hosted lab runs on [`codex/lab-run-43-2`](https://github.com/drelenj/beastball_simulator/actions/workflows/lab.yml?query=branch%3Acodex%2Flab-run-43-2).

## Reproduction

From the repository root with CPython 3.13 and the pinned workflow dependencies:

```bash
export PYTHONPATH="$PWD"
pytest -q b1 native
python -m native.rulebook.scoring_audit --legacy > legacy-hashes.txt
diff -u native/evidence/rb3-reach/legacy-hashes.txt legacy-hashes.txt
python -m audit.native.rb345.reference reference-one.json --lanes 1
python -m audit.native.rb345.reference reference-four.json --lanes 4
cmp reference-one.json reference-four.json
python -m audit.native.lab43.run pilot-one --pilot
for lane in 0 1 2 3; do
  python -m audit.native.lab43.run pilot-four --pilot --shards 4 --shard "$lane"
done
python -m audit.native.lab43.collect pilot-one PILOT.md --pilot
```

For the shard comparison, decode each matching gzip record and compare all fields except `cpu_s`. The collector's CPU line is reproducible from the saved pilot records.
