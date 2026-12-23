# CX-H6 final (lead)

Base: `codex/cxh-6` e437953fc. The engine is CX-H5 final unchanged; Codex's drills, paired trials, traces and reports are kept. IMPLEMENTED and TESTED on Linux. CI not run on this commit. Not ACCEPTED.

## Two lead errors
1. **The dodging drill was unfair.** The scripted runner added one flee push per defender, so a second defender also made him a harder dodger. One runner now has one amount of caution, shared by nearness. `CX_SUMMED=1` restores the old drill.
2. **"The second man does not run at the runner" was wrong for two against one.** Codex built it as specified. In live play it lowers tackles.

## Division of labour, H6 minus H5, same seeds, 1,008 starts per drill
| Drill | H5 | H6 | Difference |
|---|---:|---:|---:|
| TL2S staggered | 691 | 653 | -3.8 pp +- 3.1 |
| TL2 level | 607 | 563 | -4.4 pp +- 2.7 |
| Fair dodge, two defenders, of 200, w 0.5 / 1 / 2 | 178 / 145 / 81 | 175 / 144 / 84 | none |

The engine change is therefore withdrawn, with its probes.

## Gates, CX-H5 engine
Dodge on seeds 120001-120200, not used before. Live starts are seeds 80001, 100001 and 110001 onward, 336 each.
| Drill | One | Two | Paired difference, 95% | Mean gain one / two, m |
|---|---:|---:|---:|---:|
| Dodge 0.5, of 200 | 131 | 177 | +23.0 +- 7.9 | 38.3 / 24.3 |
| Dodge 1 | 98 | 146 | +24.0 +- 8.2 | 48.9 / 34.0 |
| Dodge 2 | 56 | 87 | +15.5 +- 9.1 | 62.6 / 52.1 |
| Live TL1 / TL2S, of 1,008 | 512 | 691 | +17.8 +- 4.0 | 45.8 / 35.5 |

No stall or expiry. CTest 13/13. Solo 400/400. 94 certified actions unchanged.
