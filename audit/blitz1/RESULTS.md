# BLITZ-1 results (Claude), codex/blitz-1-data @ 7360932ab1f54f78f1cc78487b29ae71218aed6d, 114 raw games

Regenerate: python3 audit/blitz1/blitz_eval.py <raw dir>

## D4 stronger-team margin (wide DEV pairs)
| game | strength gap | E1 | G1 | G2 | G3 | G4 | G5 | GA |
|---|---|---|---|---|---|---|---|---|
| dev-wide-1 | 6.9 | +53 | +59 (+6) | +37 (-16) | -24 (-77) | +31 (-22) | +27 (-26) | -26 (-79) |
| dev-wide-2 | 6.8 | +74 | +34 (-40) | -12 (-86) | -16 (-90) | +34 (-40) | +17 (-57) | -61 (-135) |
| dev-wide-3 | 7.2 | +75 | +98 (+23) | +18 (-57) | +43 (-32) | +114 (+39) | +66 (-9) | +21 (-54) |
| dev-wide-4 | 9.2 | +85 | +41 (-44) | -6 (-91) | +46 (-39) | +64 (-21) | +41 (-44) | -68 (-153) |
| mean change | | | -13.8 ± 16.7 | -62.5 ± 17.2 | -59.5 ± 14.2 | -11.0 ± 17.2 | -34.0 ± 10.5 | -105.2 ± 23.2 |

## Candidates vs E1 on 12 DEV games (paired change per team per game, ± paired SE)
| cand | n | possessions | interceptions | boundary | clock | attempts | margin_mw | points |
|---|---|---|---|---|---|---|---|---|
| C1 | 12 | +0.17 ± 2.18 | -0.50 ± 1.37 | +0.71 ± 1.94 | +0.83 ± 0.41 * | -1.25 ± 1.43 | -6.75 ± 10.74 | -1.00 ± 7.13 |
| C2 | 12 | +0.96 ± 0.88 | -0.46 ± 0.68 | -0.92 ± 0.93 | -0.33 ± 0.26 | +0.52 ± 0.64 | -2.00 ± 2.75 | +1.38 ± 3.00 |
| C3 | 12 | +0.00 ± 0.00 | +0.00 ± 0.00 | +0.00 ± 0.00 | +0.00 ± 0.00 | +0.00 ± 0.00 | +0.00 ± 0.00 | +0.00 ± 0.00 |
| C4 | 12 | +0.00 ± 0.92 | +0.12 ± 0.98 | -0.88 ± 0.53 | +0.54 ± 0.41 | -1.14 ± 0.58 | -4.38 ± 4.48 | -1.88 ± 2.48 |
| C5 | 12 | +2.21 ± 2.71 | +0.88 ± 1.23 | +0.79 ± 1.48 | -0.42 ± 0.48 | -1.02 ± 1.00 | -20.75 ± 8.53 * | +0.88 ± 6.52 |

(* = beyond 2 paired SE)

C4 extra (vs E1, 12 DEV): stretch attempts -8.75 +/- 2.63, stretch goals +0.08 +/- 0.08, goals -1.00 +/- 0.68.
C5 extra: stretch attempts +6.04 +/- 3.99, carry attempts +2.67 +/- 1.96.

## Decisions (lead, KEEP rule: target improves > 2 SE, no gated regression > 2 SE)
- C1 turn side: REVERT (play-clock turnovers +0.83 +/- 0.41 per team per game).
- C2 boundary paths: NOT KEPT (no measure beyond 2 SE; target boundary -0.92 +/- 0.93).
- C3 stale course: NOT KEPT (identical to E1 in all 12 games: never triggers).
- C4 stretch crossing: KEEP (futile stretch attempts -8.75 +/- 2.63; no regression).
- C5 loose-ball clamp: KEEP as a correctness fix (replay-proven stranded ball; target clock -0.42 +/- 0.48 not
  resolvable at n=12; no gated regression; stronger-team margin on medium+wide -20.8 +/- 8.5, not claimed).
- D4 parity (4 wide pairs, stronger team neutralised by group): technique -62.5 +/- 17.2 and information chain
  -59.5 +/- 14.2 dominate; specialists -34.0 +/- 10.5; physical -13.8 +/- 16.7 and decisions -11.0 +/- 17.2 small.
