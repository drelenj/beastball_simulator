# HP-002 · VALUE-1 design: one currency for carrying, passing and support

Lead: Claude · 9 Dec 2026 · class BEHAVIORAL (lead default, tested against intended behaviour) · base engine FINAL3_K10 (codex/rb-3-46c @ 78e5742)

## Owner intent (9 Dec 2026)
Ball carriers take up available space, advance the ball and avoid defenders instead of automatically passing. Off-ball players find advantageous space: better scoring positions, better receiving positions. Passes have a purpose beyond escaping the immediate defender.

## What the engine does today (code, not inference)
- **Carry vs pass are scored in different units.** `cognition_rb3.carry_value` = base + weight × metres of free run (+ a near-goal bonus). `pass_value` = base + gain + lane clearance + receiver space − distance, plus `PRESSURED_BONUS` whenever the carrier is pressured. The two are hand-tuned linear scores with no common meaning; DRILL v2 found the hand-set values 15–30× inflated and weakly ranked (rank correlation 0.09 for carriers).
- **Handoffs are eligible on pressure alone.** A teammate within reach is a handoff option whenever the carrier is pressured (or the receiver is clearly faster); nothing compares the receiver's situation with the carrier's.
- **Off-ball support ignores the carrier.** `cognition.position_from_belief` passes no carrier position to `choose_position`, so its open-lane-from-the-carrier term (`pos_lane`, weight 0.8) is always zero. Support spots are scored by nearness to ball and goal, distance from the nearest defender and spread from teammates — not by whether the ball can reach them or what the receiver could do there. (Fixed behind switch `support_lane`, branch claude/sim-support-lane @ 84b0863. Soak 48394847931 of the fix alone: handoffs +19.9 per team-game, z +5.5, all else within noise: supporters now stand within reach and the pressure-only handoff rule fires. It ships with VALUE-1B, not alone.)

## Measurement (4 full FINAL3_K10 games, 2,353 passes and handoffs; `purpose.py`, `analysis4.txt`)
| | Passes | Handoffs |
| --- | ---: | ---: |
| Per team-game | 102 | 192 |
| Median hold before release | 1.16 s | 0.60 s |
| Carrier had ≥10 m of open run ahead | 60% | 7% |
| Nearest defender, median | 7.7 m | 1.8 m |
| Gain to receiver, median | 9.0 m | 0.2 m |
| Sideways or back (< 2 m) | 24% | 91% |
| Receiver spot worth more than release spot | 59% | 6% |
| Teammates reachable through an open lane ahead of the ball, median | 2 | 0 |

Reading: the circulation the owner sees is mostly handoffs inside contact (192 per team-game, nine in ten going nowhere). Passes are thrown with the carrier's lane open six times in ten; about four in ten don't improve the team's spot. Off-ball players leave the carrier with one or two reachable teammates ahead, none in one pass of five.

Value of possession by field position (expected points to the end of the possession, tackle count 0) is flat: about 2.1 within 30 m of goal, 1.5–1.9 in midfield, 1.2 at the far end. Field position is worth little in this engine, which is itself a reason decisions can't find purpose.

## Design
**One currency: expected points of the possession (EPV), from the athlete's beliefs.** Every option is valued as the expected points if it is taken:
- **Carry** to the spot the open run reaches in τ seconds: V(spot, tackle count, clock after τ, pressure at arrival) × P(no tackle/strip/freeze on the way) + (1 − P) × V(after a tackle).
- **Shoot:** the existing shot plan's expected points.
- **Pass / handoff:** P(complete) × V(receiver at the catch, with defenders projected forward by flight + gather time) + P(incomplete) × V(loose ball) − P(intercepted) × V_opp(turnover spot). A handoff uses the same formula; there is no pressure rule and no pressure bonus. A handoff to a teammate no better placed is worth less than keeping the ball, because it costs time and risk.
- **Support spot (off-ball attacker):** the rise in the team's value if the ball came to me there: P(the carrier can deliver to me) × [V(me at arrival) − V(carrier's best current option)], arrival-time feasible, discounted where a believed teammate already offers the same thing.
- **Ratings:** unchanged mechanism. The menu's rating-scaled error (0.75 × (1 − r)) applies to option values in points; Playmaking, Passing, Evasion and Finishing own their options. Better ratings choose better, never more often.

**Where V comes from.** V(distance band, lateral band, tackle count, play-clock band, pressure band) as a table, fitted from league soaks (moment records below), with the engine's own shot plan for the shot term. Athletes read the table as league knowledge of field position (the same for every athlete), and everything situational from their beliefs. This is a first, simple MENTOR product: measured scenario values feeding decisions.

## Phases (each behind a switch, each lab + soak against FINAL3_K10)
1. **VALUE-1A, measurement** (Codex, ENGINEERING): compact value-moment records in soak game files; a fitter producing the V table with sample counts and standard errors; lead analysis tooling.
2. **VALUE-1B, carrier on value**: carry, shoot, pass and handoff options in points; removes the pressure bonus and pressure-only handoff eligibility under the switch.
3. **VALUE-1C, support on value**: off-ball attacker spots by marginal team value (after 1B is measured).

## Measures (lead), reported every phase
Per-pass and per-handoff value change; share of passes thrown with ≥10 m open run; handoff circulation (gain < 2 m and value change ≤ 0); reachable teammates ahead of the ball; plus the league KEEP gates (possessions, interceptions, boundary after pass, play clock, attempt share) and parity.
