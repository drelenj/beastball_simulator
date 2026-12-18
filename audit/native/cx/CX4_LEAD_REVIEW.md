# CX-4 lead review

Lead: Claude, 17–18 Dec 2026. Reviewed: `codex/cx-4` @ `d40f48cf082275971c21dc4c800076941e93af92`, against `IDEAL_SPEC_part3a.md`.

## Independent checks
| Check | Result |
|---|---|
| CI run 50201036791 | Success at `d40f48cf` |
| Local Release build, CTest | 6/6 pass |
| `cx_prism` labs + `prism_report` re-run | All 13 signatures identical |
| P10 cost, local | 68 µs per tick (2.04 s per 30 s possession); Codex 96 µs |
| Python untouched | Changes only under `engine/`, `audit/`, `.github/` |

## Rulings
1. **P5 blind cut: not a defect.** A forecast cannot know about a cut it has not seen. The question is whether the athlete's stated uncertainty covers the miss: at Anticipation 0.7 the forecast σ is 2.6 m at 0.5 s and 10.5 m at 1.0 s, against overruns of 1.3 m and 5.3 m. The belief is honest. Realised dispersion can only be calibrated once real movement exists (decisions, part 3c), so that calibration moves to part 4 (Codex's proposal accepted). Part 3c will make forecasts use what the athlete believes about intent (the plan, the ball, the goal, the boundaries), not constant velocity alone.
2. **P3 landing correction: accepted.** It corrects the curvature bias using only the observer's own uncertainty; no hidden information enters.
3. **P10 cost: not acceptable as a budget.** At 68–96 µs per 1 ms tick, perception alone would take about 160–230 s for the 2,400 s of game time in a match, plus dead-ball time (which perception also covers): as slow as the whole Python match (245 s). The gprof profile of the cost run shows avoidable overhead: rule values looked up by string 1.7 million times (`build_effect(Rules const&, std::string…)`), `Scene` rebuilt on all 30,001 ticks although only 13,340 athlete frames are captured, `std::map` with string keys and string arguments in `Core::step` and `Scene::clear`, and 25 million calls to the deterministic sine. Codex's proposed 125 µs budget is declined.

## CX-4B (performance, before decisions are built on it)
Interim gate: perception and beliefs at most 10 µs per tick on one core for 28 athletes over the P10 possession, with every CX-4 lab signature unchanged (results must stay bit-identical; any unavoidable change explained row by row). The whole-engine match budget is set in part 4; the working aim is a full match well under 30 s on one core, far below Python's 245 s.

## Recommendation
CX-4 is functionally IMPLEMENTED and TESTED; recommend the owner ACCEPT it, with CX-4B to bring its cost within budget before part 3c decisions are built on top.

## Owner decision
**ACCEPTED** by DreLen, 18 Dec 2026 ("I accept up to cx-5").
