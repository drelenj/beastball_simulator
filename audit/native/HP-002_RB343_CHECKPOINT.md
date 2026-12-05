# OWNER BRIEFING

1. **IMPLEMENTED** coach play slots, legal scrimmage alignment and belief-only options for VERT, BLOCK, MAN and ZONE.
2. Native can rebind the selected play at each scrimmage, preserve it across a snapshot, and measure identical median teams with a shared seed schedule.
3. **TESTED** the 60-drive local pilot. Production means and standard errors are pending the hosted 5,700-drive run.
4. All local launch gates passed. The alignment at the 20 m and 10 m spots requires the Keeper Zone exception described below.
5. Review the paired tables after the collection job publishes the raw drives.

## Reference

Base `66434d43bd75c2ab932dd6affdf7dfd9eb641a84`. Engine `24e0cd5233885bb3abfbcc65f6da6e3ffb4363d6`. CPython 3.13.5. The same evidence commit is intended for `codex/rb-3-43-plays0` and the `codex/lab-run-43-1` trigger.

## Gates

| Gate | Result |
| --- | --- |
| a. Full suite | 926 passed, 23 subtests passed in 655.07s (0:10:55) |
| b. Legacy | Six historical rows matched byte for byte |
| c. No tactics | FINAL2 57–117, C6A 97–112, C6B 41–117, D2H 59–125 and D2P 83–148 matched score and trace |
| d. Determinism | All 60 drives matched between one and four logical lanes, including trace and state hashes. CPU seconds were measured separately |
| e. Placement | Both mirrors at all seven spots passed snapper, receiver, lane, neutral zone, Keeper Zone and one-to-one alignment checks |
| f. Directives | VERT rail and trigger, BLOCK target, MAN assignment, ZONE anchors, goal-line mirror and snapshot round-trip passed |
| g. Pilot | 36 R-50 drives and 24 R-opp20 drives. Average 1.056 CPU s/drive |

## Pilot timing and decisions

The pilot used 63.35 CPU seconds. This projects to 1.67 core-hours or 0.42 total four-core runner-hours for the 5,700 simulated drives. Runner setup, preflight, queueing, transfer and collection are additional.

| Job | Active decision turns | Option offered | Chosen | Offered and declined |
| --- | ---: | ---: | ---: | ---: |
| VERT | 1233 | 1233 | 1223 | 10 |
| BLOCK | 2340 | 528 | 528 | 0 |
| MAN | 5633 | 5348 | 5186 | 162 |
| ZONE | 2409 | 2409 | 2361 | 48 |

The directive value is **3.5** in the existing Menu units. Unavailable BLOCK threats and MAN decisions delegated to press use the ordinary PRISM options. The raw records distinguish those turns from a menu declining an offered directive.

## Roster

| Role | League sample | Height m | Mass kg | Arm span m | Standing reach m | Speed rating |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| field | 589 | 2.368 | 226.2 | 2.461 | 3.012 | 0.8 |
| keeper | 58 | 2.2794999999999996 | 192.2 | 2.4365 | 2.9215 | 0.8 |
| archer | 65 | 2.376 | 247.7 | 2.593 | 3.086 | 0.81 |

All medians and explicit adapter fallbacks are in `audit/native/lab43/medians.json`. Each active roster has eleven field players, one Keeper and one Archer. The roster loader also requires inactive reserve records, filled with the same role medians.

## Placement and measurement choices

- At the attacking 20 m and 10 m spots the requested neutral-zone edge crosses the defended Keeper Zone. A same-y placement there can violate the out-of-zone requirement. Affected spots keep their legal neutral-edge x and shift laterally to the outside of the Keeper Zone. The binding follows the original attacker y. Centre displacement mirrors. Unconflicted spots keep the requested x and y.
- For VERT the ordinary motor receives a same-y target 0.5 m past the 21 m trigger. That target keeps the route outside the Keeper Zone and prevents the ordinary zone guard from introducing a lateral turn. The directive ends at the stated 21 m threshold.
- ZONE uses 3 equal lanes with exact fractional centres. Pressure and marking use delivered tracks only. MAN uses its setup spot when its assigned player is absent from the belief tracks. Defensive job aims near the arc are projected outside the own zone.
- The snap is a restart. Pass counts track subsequent pass releases. Time uses the live clock and the cap is 40 live seconds. Paired pooled SEs average the two mirrors within a seed before computing the standard error.
- Early verification caught an ordinary zone guard deflecting a VERT aim sideways and a follow-up scrimmage with a non-mirrored displacement for central defenders. The final pilot reran the complete schedule on the corrected code.

## Reproduce

```bash
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
python3.13 -m pytest -q b1 native
python3.13 -m native.rulebook.scoring_audit --legacy
python3.13 -m audit.native.lab43.run /tmp/lab43-check --pilot
python3.13 -m audit.native.lab43.collect /tmp/lab43-check /tmp/PILOT-43.md --pilot
```

Full schedule and sharding are in `audit/native/lab43/run.py`. The hosted job publishes completed records and `RESULTS-43.md` to `lab-results/<run_id>`.
