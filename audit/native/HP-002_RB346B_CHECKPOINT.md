# OWNER BRIEFING

1. Neon round 4 is integrated from the pinned source. The Native event loop now detects a repeat ball contact within a single millisecond and has an event-storm watchdog.
2. A Keeper can block the ball and have the ground rebound resolved. The clock permits another contact from that athlete once the next millisecond begins.
3. Replay and test results appear in the gate table.
4. All requested gates passed.
5. Use the new pinned `FINAL2_K10_CL` reference for the next league soak.

# RB-3.46b

Base `fd5155e7eb6fd8e0dc8843e56a7d18c7aecfbe13`. The seven requested files were copied verbatim from `cb01abaf7b65ac42aa6bc9ebacb861c29a87e74a` in `5047e3fedf4401c2595e6499023c6f3df1010a81` and match the lead merge `fae156f`. CPython 3.13.5.

## DESIGN COMPLETE / IMPLEMENTED

- With `contact_layer` enabled, the Native RB/3 contact kernel records the athlete and integer millisecond on the physical ball. The guard survives a trajectory-version increment from a deflection or bounce. Body and hand candidate selection consult it before choosing the first eligible contact. The engine checks again when committing. The guard applies to field players and Keepers with the same rule and leaves regular action clocks alone. Switches-off replays retain their historical contact admission. The watchdog applies across Native RB/3.
- The watchdog counts queued events within a kernel step at each timestamp, including events added by resumed flight. At event 201 it raises `RuntimeError('event storm')`. The traceback note contains the timestamp, last 20 queued events, ball state and five nearest active players with positions and velocities. The soak runner's existing exception path records the traceback.
- The 2 ms reproduction starts with an actual incoming ball and moving Keeper capsule under the existing material model. It blocks once and advances in the fixed case. Disabling the contact guard recreates the loop and exercises the watchdog.

## TESTED

| Gate | Result |
| --- | --- |
| a · Full suite | 1,002 passed and 23 subtests passed in 797.63 s. [Full output](rb346b/gates/pytest.txt) |
| b · Legacy rows | Six trace, state and config rows match. [Hashes](rb346b/gates/legacy.txt) |
| c · FINAL2_K10 | 46–92. Trace, state and config hashes match the prior reference. [Replay](rb346b/gates/off.json) |
| d · Three previously stalled games | Each game reached final with invariants passed. See the full hashes below. |
| e · Low-ball loop and watchdog regression | Three tests passed. [Focused log](rb346b/gates/focused-final.txt) |
| f · Neon round 4 tests | All 20 passed in the same focused run. |

## Keeper speed at the original looping contacts

These are watchdog-only replays of the lead merge. Each event log contains the repeating timestamp and the last 20 dispatches. The capsule estimate is the speed derived from positions over the remaining substep. The stored speed uses the athlete’s velocity state.

| Game | Step | Match time ms | Stored planar speed m/s | Capsule planar speed m/s |
| --- | ---: | ---: | ---: | ---: |
| [r017-s2](rb346b/gates/r017-s2-storm.json) | 26,808 | 3,676,034 | 12.164316 | 12.164319 |
| [r026-s1](rb346b/gates/r026-s1-storm.json) | 4,515 | 471,445 | 15.118455 | 15.118456 |
| [ga-s07](rb346b/gates/ga-s07-storm.json) | 21,938 | 3,057,310 | 10.930454 | 10.930501 |

The measured differences were below 0.00005 m/s. These were real body speeds in the simulation, so the speed calculation is unchanged.

## Fixed FINAL2_K10_CL replays

| Game | Score A–B | Trace |
| --- | ---: | --- |
| [r017-s2](rb346b/gates/r017-s2.json) | 42–108 | `69a6caa92cdd11f94c6dd38828da5b8970d0fe9e1cefa3cdbe0606ef39a34a50` |
| [r026-s1](rb346b/gates/r026-s1.json) | 74–72 | `44480e79008ec341a7201278bcfedcbc3cb856b195c6bccb0cc71a2684f71b72` |
| [ga-s07](rb346b/gates/ga-s07.json) | 62–136 | `a3cdd8454fc18e3c8fda3f16b4575bffa0fb6db0988d34abc03ae826efb77685` |

## FINAL2_K10_CL reference

Garvian Guardians vs Ala Apex, seed 1. The contact limit suppressed three same-millisecond body proposals following a parry in this replay. The prior round 4 reference was 82–111. The workbook and config digest are unchanged. [Raw replay](rb346b/gates/on.json) · [Pinned roster-bound identity](soak/identities-k10.json)

| Field | Value |
| --- | --- |
| Score | 61–81 |
| Trace | `24c1e3ba8868d526045ffc7c82f6d2e77b98a54043aae43a811f51323a49cad0` |
| State | `b0c86e1b647f5425624feb1d45202f0868d1616194ce5b86f6e72f6ccd1bcfef` |
| Config digest | `e9f9454419b1bee3ffa8e919acad42df13382713c1871ffb92e39de0f12b6262` |

The initial unscoped implementation changed the switches-off score to 42–110 after suppressing same-millisecond contacts. The admission rule now follows the existing contact switch. The contact and event-loop methods compile identically under FINAL2_K10_CL before and after that compatibility change. [Unscoped diagnostic](rb346b/gates/off-unscoped.json)

## Reproduce

```sh
export PYTHONPATH="$PWD"
python3.13 -m pytest -q b1 native
python3.13 -m native.rulebook.scoring_audit --legacy
python3.13 -m pytest -q native/rulebook/test_rb346b_contact_clock.py native/rulebook/test_rb344_blocking.py
python3.13 -m audit.native.rb346b.replay FINAL2_K10 ga-s01 /tmp/off.json
for game in ga-s01 r017-s2 r026-s1 ga-s07; do
  python3.13 -m audit.native.rb346b.replay FINAL2_K10_CL "$game" "/tmp/$game.json"
done
for game in r017-s2 r026-s1 ga-s07; do
  python3.13 -m audit.native.rb346b.prior_storm "$game" "/tmp/$game-storm.json"
done
```
