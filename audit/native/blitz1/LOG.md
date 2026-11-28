# BLITZ-1 decision log

## Before observing trial results

Parent `939606cc4ad44326e3be5a5cf0e5c6d48ed5143c`. CPython 3.13.5. The workspace exposes three affinity cores with a two-CPU quota and 8 GiB of RAM. Two single-game processes are the simulation ceiling. Each game runs in a fresh process to release the diagnostic observers' memory.

The fixed draw is in `schedule.json`. Seed 20261128 samples six pairs per band without replacement from lexicographically sorted unordered pairs. The first four are DEV and the last two HOLDOUT. Gaps use unrounded starter means and closed intervals [0,2], [3,5], [6,10]. The two exactly tied matchups have no favourite. Orientation is the same in every arm. Starter strength is for selection. Margin slopes use minutes-weighted OVR during the game.

The control is E1. Keeper, clock and stretch evidence will distinguish recorded observations from fields absent in historical files. The workbook SHA-256 is `47b48af7a19035428d517582370fa1782b542980c783edf3dfb20619cf437fba`.

| Candidate | Rationale and primary DEV endpoint | Initial decision |
|---|---|---|
| C1 | Diameter-based turn reversal can fire across midfield. Restrict to one turning radius and 12 m. Measure boundary turnovers. | PENDING |
| C2 | The desired target and the inertial stopping point describe alternatives from the same origin. Test both segments from the observer. Measure boundary turnovers. | PENDING |
| C3 | A pre-release ball course is obsolete after the holder releases it. Remove pursuit of that stale point. Measure interceptions conceded and record stale chases. | PENDING |
| C4 | Requires a demonstrated execution defect in the stretch history. Measure conversion per start. | PENDING DIAGNOSIS |
| C5 | Requires a demonstrated stall. Measure play-clock turnovers. | PENDING DIAGNOSIS |
| C6 | Requires the four-wide-pair talent decomposition. Measure stronger-team margin on medium and wide pairs. | PENDING DIAGNOSIS |

Keep only after the full 12 paired games, primary improvement >2 paired SE and no gated regression >2 paired SE. Lower interceptions, boundary turnovers and clock turnovers are improvements; higher attempt share is an improvement. Possessions are assessed against 80–110. Parity uses signed stronger-team margin on medium and wide pairs. One game is the independent unit. Score, close games, SD and slope are descriptive. Final verification is separate. No coefficient fitting to a result.
