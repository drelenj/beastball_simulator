# CX-H8 · Review the passing repair, then the long throw to a runner

Base: `claude/cxh7-final` @ 5d365ae33. Branch `codex/cxh-8`. Lead review: `claude/hp002-audit:audit/native/cx/CXH7_LEAD_REVIEW.md`.

Your running-start diagnosis was right and is in the base, with your call memory (a7550b48f) and release slot (99dbad5ea). The flight candidates, lead limit and two-leg pricing are not. They were not retested on this base; propose any of them again only with a paired gain here.

## Part 1 · Review the base before building
1. Get CI green. The keeper reference is now in `audit/native/cx/h7/review`.
2. Reproduce PL1 on 720001, 730001, 740001, 750001 (204 of 288), the 960 set at 380000 (899), PL2 at 320000 and 330000 (106 and 98 of 144), TL1 and T2 at 410000 (170, 333), solo 400.
3. Attack these six changes and repair what is wrong, one commit each:
   - `FlightRead::expect`: call fused with the first sighting. Check it uses only delivered information, applies once, and is refused when the throw differs from the call.
   - `Motor::stride`: gaits compared over the run ahead. Check defenders and support runners.
   - `Option::intercept`: call names the drop when that is the better chance.
   - Early arrival (`early_share`, `early_s`), hips and the 0.5 s commitment in `Motor::accept`.
   - `Search::onward`: running after the catch. **Check that passing, carrying and catching are priced on the same basis.** A carrier must not pass only because his own run is not credited. Report pass share in PL2 and in live 3v2 before and after.
   - `receive_path`: an off-centre catch before a bounce ends the search.
4. The PL1 harness now runs route receivers hips downfield. Search every drill for any other scripted pose, gaze or drive that a real athlete would not hold, and list them.

## Part 2 · The long throw to a runner
Free and called starts at 15 and 20 m: 43 of 96. Trace first (320012, 320060, 320072, 330009).
- The receiver changes between the drop and the hop at each decision. Make him keep a chance he can still make unless a new sighting takes it away.
- Some chosen meetings are 0.2 m off the turf though the same flight passes shoulder height earlier. Find why.
- Find passes released with no call delivered. Either call them or price them as uncalled.
- Direct passes at 10 to 15 m that hit the chest of a runner.
- Fit `bounce_share` from caught over reached on each leg, on seeds you do not report.

## Principle
A passer throws to a place, with an arc and a speed, and the receiver is meant to meet the ball on its path. No bonus for any arc or distance. No change to physics, throw error, grip or physical standards.

## Gates, unused seeds, paired against this base
| Gate | Need |
|---|---|
| Free and called from 15 and 20 m | paired gain, 95% interval above zero |
| All other PL1 cells pooled | no loss beyond 3 points |
| Believed against caught, each route | within 10 points |
| 960 standing passes | no loss beyond 3 points |
| TL1, T2, TL2S, solo | no loss beyond 3 points, solo 400 |
| CPU, base and front | at most 1.25× |

Report misses as they are. If a fault is in the drill, say so first, as you did this time. Python behaviour and references stay unchanged.
