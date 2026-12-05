# OWNER BRIEFING

1. Authored scrimmages now use the match rulebook to initialise Archer budgets. JET calls an engine handoff or a short chest-height toss.
2. Native can run the 57-cell lab with the existing period freeze budget, and distinguish carrier freezes, off-ball freezes and carrier-freeze turnovers. The JET records separate the snap, exchange, and ensuing carry.
3. The full lab is a separate hosted run. Its launch and results are recorded below as they become available.
4. All local launch gates passed.
5. Review the completed paired tables and raw drive records before choosing tactics.

# RB-3.43d

Parent `873e394ce074eaf368649944dd54606a4893f4c4`. Implementation `fa771fcb81d91addfbd94cbbce4a4f7c95c2f3ac`. Build branch `codex/rb-3-43d`. Runtime CPython 3.13.5. Pilot and full lab use the RB-3.45 median teams with the 3.048 m Keeper, FINAL2_K10 rules, and BASE ZONE in the designated cells.

## DESIGN COMPLETE / IMPLEMENTED

- **Authored budgets.** Restart scenes call the normal period transition and possession synchronisation. Rulebook quotas track expenditure, so an all-zero ledger represents a full budget. A scene can supply remaining quotas by team, validated against the active rulebook limits. The prior lab also priced five freeze points as if the Archer had the rest of the period available. In the single-drive lab the existing shadow-price function now receives the shorter of the match clock, play clock and scene horizon. Full matches still use their original horizon.
- **JET snap.** The coach calls a lateral run one metre in front of the designated receiver. The snapper releases based on the snap's material trajectory to the receiver's hands and the runner's current pace. A 120 ms clearance pad keeps the runner's hands on the approach side while the ball passes. This may put him wider than the R3 minimum at release. The designated receiver prepares on the ordinary intended-pass signal and gains the exchange option in the same PRISM menu after securing the snap. Neutral-zone and corridor adjudication are unchanged.
- **JET exchange.** PRISM offers the existing hand-to-hand transfer when projected reach allows it. Otherwise it can offer a short toss to the runner's chest, selecting the aim from the runner's observed stride. Execution retains Touch and Throw Accuracy. The motor validates the admitted flight, including execution error, against the runner's actual current stride and a 350 ms flight ceiling, then either releases it or lets the receiver freelance. The 240 ms aim horizon leaves room for execution variation within that ceiling. A handoff has zero flight. A toss can still be touched, dropped or intercepted. Runners and blockers still act through PRISM.
- **Freeze telemetry.** A carrier freeze counts as a fumble when the freeze directly drops the ball. Its first ensuing control or adjudicated award determines whether that fumble is credited as a turnover. Freeze points left come from the authority at the stop. These fields and the JET measurements are emitted in raw drive files and aggregated offline.

## TESTED

| Gate | Evidence |
| --- | --- |
| a · Full suite | 976 passed, 23 subtests passed in 829.65 s. [Pytest log](rb343d/gates/pytest.txt) |
| b · Legacy rows | Six trace/state/config rows match exactly for seeds 1 and 3 at 3,000 steps. [Raw hashes](rb343d/gates/legacy-hashes.txt) |
| c · FINAL2_K10 no-tactics identity | 46–92. Score, trace, state and config digest match RB-3.43ab byte for byte. [One-lane replay](rb343d/gates/final2-k10.json) · [Four-lane replay](rb343d/gates/final2-k10-four.json) |
| d · Determinism 1 vs 4 lanes | 60 trace and state hashes match. Raw record contents match after removing measured CPU time. [Witness](rb343d/gates/lane-comparison.txt) |
| e · Zero R2/R3 violations | No R2 or R3 violations in 60 pilot drives or the [three earlier R2 witness drives](rb343d/gates/r2-witnesses.json). |
| f · R-50 and R-opp10 pilot | 60/60 drives. Four JET/defence/mirror arms each completed two first exchanges. [Paired tables](rb343d/PILOT.md) · [Raw drives](rb343d/pilot) · [Counts](rb343d/pilot-counts.json) |

## Local pilot

| Scenario | Drives | Defender arrows | Carrier freezes | Off-ball freezes | Freeze fumbles | Freeze turnovers | Defender freeze points left per drive |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R-50 | 36 | 28 | 4 | 4 | 4 | 2 | 4.67 |
| R-opp10 | 24 | 13 | 2 | 3 | 2 | 1 | 4.71 |

The eight first JET snaps produced eight attempted handoffs and eight completions, each with zero flight time and distance. There were zero tosses, drops, interceptions, or fallbacks from those exchanges. The isolated menu test covers handoff, toss and fallback. A controlled motor probe with a runner outside handoff reach completed a toss in 177 ms over 2.25 m. The same probe rejected a slower launch and fell back. [Probe](rb343d/stride_probe.py) · [Raw exchange records](rb343d/gates/stride-probe.json) Mean motion was 10.68 m and minimum clearance was 2.67 m at snap initiation. The receiver secured the snap after 409 ms on average. At secure the runner averaged 1.02 m in front and 0.92 m to the approaching side. He averaged 7.81 m/s at completed transfer. Mean CPU time was 1.74 s per drive. The paired tables include standard errors by defence and mirror.

## Reproduce

```sh
export PYTHONPATH="$PWD"
python3.13 -m pytest -q b1 native
python3.13 -m native.rulebook.scoring_audit --legacy
python3.13 -m audit.native.rb345.reference /tmp/final2-k10.json --lanes 1
python3.13 -m audit.native.rb343d.stride_probe
python3.13 -m audit.native.lab43.run /tmp/rb343d-one --pilot
for lane in 0 1 2 3; do
  python3.13 -m audit.native.lab43.run /tmp/rb343d-four --pilot --shards 4 --shard "$lane"
done
python3.13 -m audit.native.lab43.collect /tmp/rb343d-one /tmp/rb343d-pilot.md --pilot
```

## Hosted rerun

The 5,700-drive schedule was launched from `codex/lab-run-43-4` at `d05a0576dc8b926ff8f5249ca085cbfb1010be02`. GitHub reported the run in progress at the checkpoint. Full-schedule violation counts and paired estimates are pending collection. [Run 47556148165](https://github.com/drelenj/beastball_simulator/actions/runs/47556148165)
