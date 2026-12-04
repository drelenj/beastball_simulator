# OWNER BRIEFING

1. The FINAL2 parity and catch-curve trials have independently selectable switches and a frozen schedule.
2. The engine and passer use the same catch curve and cutoff, with the 0.70 capacity anchored before miss adjustment.
3. Completed games and outstanding cells appear below. The table records observations for the lead reviewer.
4. Full suite: 886 passed, 23 subtests passed in 701.90s (0:11:41). All six legacy rows matched. The replays and phase counts identify pending validation.
5. Use the paired tables and raw named box scores for the keep decision.

# RB-3.41 checkpoint

Parent `5271537`, CPython 3.13.5, three available cores, two trial lanes.
The 40-game parity grid reuses four seed-1 wide controls from the 12-game DEV set, so the parity manifest contains 36 additional games.
The capacity floor participates in the original miss adjustment. The exact anchor and formula distinction are described in the reproduction guide.
Actions exposes both trial configs and uses the measured Garvian–Ala preflight references.
The catch DEV workers and both Garvian–Ala witness workers briefly overlapped during a phase transition. The DEV workers were paused until the witnesses finished. Match fingerprints are independent of worker timing.

| Phase | Finished | Scheduled new entries |
|---|---:|---:|
| 01-dev | 12 | 12 |
| 02-narrow | 36 | 36 |
| 03-catch-dev | 24 | 24 |
| 04-holdout | 18 | 18 |
| 05-gates | 2 | 6 |

## 01-dev

| Arm | Completed IDs | Remaining IDs |
|---|---|---|
| FINAL2 | dev-tight-1, dev-tight-2, dev-tight-3, dev-tight-4, dev-medium-1, dev-medium-2, dev-medium-3, dev-medium-4, dev-wide-1, dev-wide-2, dev-wide-3, dev-wide-4 | — |

## 02-narrow

| Arm | Completed IDs | Remaining IDs |
|---|---|---|
| FINAL2 | dev-wide-1-seed2, dev-wide-2-seed2, dev-wide-3-seed2, dev-wide-4-seed2 | — |
| G2a | dev-wide-1, dev-wide-1-seed2, dev-wide-2, dev-wide-2-seed2, dev-wide-3, dev-wide-3-seed2, dev-wide-4, dev-wide-4-seed2 | — |
| G2b | dev-wide-1, dev-wide-1-seed2, dev-wide-2, dev-wide-2-seed2, dev-wide-3, dev-wide-3-seed2, dev-wide-4, dev-wide-4-seed2 | — |
| G3a | dev-wide-1, dev-wide-1-seed2, dev-wide-2, dev-wide-2-seed2, dev-wide-3, dev-wide-3-seed2, dev-wide-4, dev-wide-4-seed2 | — |
| G3b | dev-wide-1, dev-wide-1-seed2, dev-wide-2, dev-wide-2-seed2, dev-wide-3, dev-wide-3-seed2, dev-wide-4, dev-wide-4-seed2 | — |

## 03-catch-dev

| Arm | Completed IDs | Remaining IDs |
|---|---|---|
| FINAL2_C6A | dev-tight-1, dev-tight-2, dev-tight-3, dev-tight-4, dev-medium-1, dev-medium-2, dev-medium-3, dev-medium-4, dev-wide-1, dev-wide-2, dev-wide-3, dev-wide-4 | — |
| FINAL2_C6B | dev-tight-1, dev-tight-2, dev-tight-3, dev-tight-4, dev-medium-1, dev-medium-2, dev-medium-3, dev-medium-4, dev-wide-1, dev-wide-2, dev-wide-3, dev-wide-4 | — |

## 04-holdout

| Arm | Completed IDs | Remaining IDs |
|---|---|---|
| FINAL2 | holdout-tight-1, holdout-tight-2, holdout-medium-1, holdout-medium-2, holdout-wide-1, holdout-wide-2 | — |
| FINAL2_C6A | holdout-tight-1, holdout-tight-2, holdout-medium-1, holdout-medium-2, holdout-wide-1, holdout-wide-2 | — |
| FINAL2_C6B | holdout-tight-1, holdout-tight-2, holdout-medium-1, holdout-medium-2, holdout-wide-1, holdout-wide-2 | — |

## 05-gates

| Arm | Completed IDs | Remaining IDs |
|---|---|---|
| E1_REPEAT | — | ga-s01 |
| FINAL | — | ga-s01 |
| FINAL2 | — | ga-s01 |
| FINAL2_C6A | ga-s01 | — |
| FINAL2_C6B | ga-s01 | — |
| FINAL2_REPEAT | — | dev-tight-1 |

## Replay evidence

| Gate | Result | Trace | State | Config digest |
|---|---|---|---|---|
| E1_REPEAT-ga-s01 | NOT RUN | — | — | — |
| FINAL-ga-s01 | NOT RUN | — | — | — |
| FINAL2-ga-s01 | NOT RUN | — | — | — |
| FINAL2_REPEAT-dev-tight-1 | NOT RUN | — | — | — |
| FINAL2-dev-wide-1 | PASS, 116–56 | 01f085cecf2aa862834f654ee5a686c3e8b060d860b1d2880cf9419fad01304b | b1917339ece4493ddd79b3028c0027ab589d841316be73818524828755a25eca | ab91371f8124e4ef9be87b773a79822b95d0ef1a14a11b9250fb079a2198e91a |
| FINAL2-dev-wide-1-seed2 | PASS, 141–54 | 570254780473fc1a0715034551c27d7cb92f0d53385518faab4a4faac0a1a764 | 85b6dc4796d85057263afd61c0d82950ef3df4e670ac828d29037e9cda4d9cd8 | ab91371f8124e4ef9be87b773a79822b95d0ef1a14a11b9250fb079a2198e91a |
| FINAL2-holdout-medium-2 | PASS, 108–63 | 30b9271a2a6403154b2aa44fe7a5671541db13958de755f89675dcc146f5f91b | 3b497cc5ff0b070080c61bb83626c882b6158736420647d1268369a82ee26a54 | f7ebc54980a34d9194507bb0c3b05e79efae239b879de48e3f40f82aa21f76ee |
| FINAL2-holdout-wide-2 | PASS, 123–71 | 529974f74b69a3c5fb0cd27778568e24711b9660abe2cfdb44c3507082f81fdb | 092589da47843d42ae4f62447fa44acef8da5cd95008703a88d43f476e343a2c | fbb77d542097995aa49d0717cf852ea74fd4886efa109d348bc5d296a30edbc5 |
| FINAL2_C6A | recorded, 97–112 | 01a2467d15f3e9d33079913adb4f1d314f17825675c48349b9117d120c117297 | 4fa387923b50e284885db63c2b8d6c792d406c1c8ffbeeb6040d7f9ff6ac0915 | 631b44f53cfc3a3c22e38c8d4cee0e80fe5771a194e0a464234a93f55879212a |
| FINAL2_C6B | recorded, 41–117 | 2abb81db2390a74e5cc3a99721c2f566a6250296be9e430bca7fdf5656adb0ea | c06a023b3dbf2d885afab1b53559ca3fb4c669503653e9c2cde3f6d7a0f5a08d | f9f61a3eedb1986fd5b71fb91dfdee7f3ba82c8502abc48fb278f2a36ddd7637 |
| compatibility | NOT RUN | — | — | — |
| core | PASS, 61–80 | c1a578db3f2754d3f69b47ba81a1f9d5b9336e1d87f496de2fa8dc3daee7a256 | c517e00f864f1438705cdd1d9768d61523ee1aaac69746f57a2e9f1f4adf2745 | e3eb027d0506db1297def02bb74924cb9c3878fa17226ffb6a47e56722976835 |
| R1 | NOT RUN | — | — | — |
| PLANNED | NOT RUN | — | — | — |
| RB332 | NOT RUN | — | — | — |

[Measurements and security table](rb341/TABLES.md) · [Reproduction](rb341/README.md) · [Raw games](blitz1/raw/)
