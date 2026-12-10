# RB-3.47a checkpoint

## OWNER BRIEFING

1. The optional VALUE carrier menu now scores every offer in expected possession points. The possession-value table is unchanged.
2. Native can debit waiting time, distinguish contact from a counted tackle and price a loose ball using measured recovery rates. It records each carrier menu for review.
3. League-wide effects of the corrected configurations remain unmeasured. The original training archive omitted the event sequence needed to fit outcomes across all 210 games.
4. The full suite and replay gates are in progress.
5. Use the corrected pinned configurations for the lead’s review once their replay gates finish.

| Task | Status | Evidence |
| --- | --- | --- |
| One scale | DESIGN COMPLETE / IMPLEMENTED | Final carrier-menu valuation and scale provenance. Special-play scenario test passed. |
| Hold time | DESIGN COMPLETE / IMPLEMENTED / TESTED | Personal re-decision interval and clock-band scenario. |
| Contact outcomes | DESIGN COMPLETE / IMPLEMENTED | Belief-only contact forecast and three-branch valuation. Contact blend scenario passed. |
| Loose-ball recovery | DESIGN COMPLETE / IMPLEMENTED | Exact training replays supply the fit. |
| Menu observer | DESIGN COMPLETE / IMPLEMENTED | Full-game sample pending. |

Base commit `2b1d829ed5ac70fe059571fe9712b373afd3cafb`. Runtime CPython 3.13.5. Value-table SHA-256 `88725071f1345dd74a6eb7c6e2ed9d1a744e47eec39291e247bcb26caa8b89c4`. The outcome-rate artifact has a separate digest in the effective config. Rating error remains `0.75 × (1 − rating)`.

## Valuation

- **Common decision horizon.** `H = decision_ms × (1 + 0.4 × (0.70 − personal Reaction))`, or 300 ms at Reaction 0.70 in FINAL3. Retain uses the current spot, clock minus H, and defender pressure projected to H. The existing time bands mean some debits stay in the same lookup cell.
- **Carry.** Project the route from the carrier’s current along-aim velocity, braking, acceleration and top speed until he reaches his aim or H elapses. Compare carrier and defender arrival times at five evenly spaced samples, including the start and end. At a sample, contact likelihood is `clamp(0.5 + (carrier time − defender time)/H, 0, 1)`. Use the first reachable defender and spot, with that defender’s maximum likelihood on the remaining segment. If none can arrive in time, use the strongest near miss. An existing hold establishes contact. Debit the time at each branch’s projected spot.
- **Contact outcomes.** Blend the clear-path possession value, continued-control value at the pressured contact spot and counted-tackle value at that spot with one more tackle. Plain carries use league tackle odds. Run-through adjusts survival odds using the contact layer’s mass, momentum, Strength, Balance and load equations. Dodge uses its time and space to step, Agility and imminent-defender count. Brace uses relative power, Balance, load and Ball Handling. The adjustments multiply the league survival odds by the exponential of the action’s matchup adjustment, as detailed in `native/contact_layer.py`. Existing boundary-risk witnesses price the clear branch as opponent possession.
- **Scoring and exchanges.** Shots use the existing scoring plan. A feasible stretch receives the carry award in the clear branch and the same contact continuations when contested. Ordinary and specialist passes use the existing trajectory and catch-security calculations, including declared speed and height for QUICK and JET. Loose outcomes use `P(recover) × V(spot) − (1 − P(recover)) × V_opponent(spot)`. Specialist carrier moves, the Archer responses and lane calls all enter the same points menu. JET competes on its exchange value and keeps its existing motor action if selected.
