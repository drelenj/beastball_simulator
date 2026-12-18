# CX-6P lead review (decision speed, conditional calibration)

Lead: Claude · 18 Dec 2026 · delivery `codex/cx-6p` @ f04fa0b5 · spec part 3c v1.1 (355d2964b).

## Verdict
**Recommend ACCEPT of CX-6 and CX-6P** as IMPLEMENTED and TESTED, with one gate carried forward: carrier decision cost (3–4.5 ms median against the 1 ms hard limit). Everything else passes, including calibration, and the fast search makes exactly the same choices as the exact one.

## Independent verification (lead workspace, 2 cores)
| Check | Result |
|---|---|
| Release build, CTest | 8/8 passed |
| `report.py --gate` | exit 0; the six marginal comparisons are reported as MISS under the v1.1 ruling, all conditional types pass |
| Decision signature | byte-identical to the delivery |
| CX-5C contact signature, moving witness evidence | identical |
| EPV seed rebuild | exact |
| Fast vs reference (paired, lead run) | 17,726 of 17,726 identical choices; regret 0 at median, p99 and maximum |
| Decision cost (lead machine) | carrier 3.25 ms (p90 5.1), carrier with active search 4.45 ms, near 19.1 µs, far 13.8, Keeper 50.3, Archer 18.6 |

## Findings
1. **Calibration closed where it can be.** Conditional catch, interception, drop, boundary, first touch, tackle, strip, fall and escape all within 2 SE (catch 22.11% vs 22.13% over 22,016 trials). The tackle surrogate now rests on 2,592 trials (holdout Brier 0.010). Marginal comparisons wait for live defence (CX-6B), as ruled.
2. **Exactness of the shortcut.** Flight-table position error ≤ 3.5e-5 m; races to 6e-14 m; identical choices everywhere. The executed throw still uses the full law.
3. **Speed.** Carrier 21.6× faster but still 3–4.5× over the hard limit; 64.5 s of decisions per match projected (Codex). Delivery pricing is 82% of the carrier's throw search: every pass candidate is priced against every defender. Exact pruning (skip defenders who cannot reach a lane in time even at their believed maximum, a provable bound) and batching across adjacent launches should take it under the limit without changing a choice.
4. **Watch item for calibration (part 4), not a defect:** in the controlled lanes receivers drop about three passes in four (catch 22%); at 3 m nearly every ball arrives before the hands are set (0.19 s). This is a stress fixture with a midpoint defender, but how catchable passes are in real play is the first thing to look at when full matches run.

## Whole-match picture
Perception and contact 13–21 µs per tick; decisions about 27 µs per live ms (carrier dominant). Projected match roughly 100 s, about 2.5× faster than Python; the 25 s gate needs the carrier fix, cheap dead time and adaptive stepping.

## Owner decision
**ACCEPTED** by DreLen, 18 Dec 2026 ("I accept all the cx-6 series").
