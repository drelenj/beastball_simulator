# RB-3.47a checkpoint

## OWNER BRIEFING

1. The optional VALUE carrier menu now scores every offer in expected possession points. The possession-value table is unchanged.
2. Native can debit waiting time, distinguish contact from a counted tackle and price a loose ball using measured recovery rates. It records each carrier menu for review.
3. League-wide effects of the corrected configurations remain unmeasured. The original training archive omitted the event sequence needed to fit outcomes across all 210 games.
4. All six delivery gates passed.
5. Use the corrected pinned configurations for the lead’s lab and soak review.

| Task | Status | Evidence |
| --- | --- | --- |
| One scale | DESIGN COMPLETE / IMPLEMENTED / TESTED | All offers in 10,954 full-game carrier menus carried the points tag. The specialty-option scenario also passed. |
| Hold time | DESIGN COMPLETE / IMPLEMENTED / TESTED | Personal re-decision interval and clock-band scenario passed with the fitted table. |
| Contact outcomes | DESIGN COMPLETE / IMPLEMENTED / TESTED | Belief-only contact forecast and three-branch valuation. Contact blend scenario passed with the fitted table. |
| Loose-ball recovery | DESIGN COMPLETE / IMPLEMENTED / TESTED | Exact training replays supply the fit. The loose-outcome fixture and artifact reproduction passed. |
| Menu observer | DESIGN COMPLETE / IMPLEMENTED / TESTED | Two full games and one-versus-four-lane trace/state equality. |

Base commit `2b1d829ed5ac70fe059571fe9712b373afd3cafb`. Runtime CPython 3.13.5. Value-table SHA-256 `88725071f1345dd74a6eb7c6e2ed9d1a744e47eec39291e247bcb26caa8b89c4`. The outcome-rate artifact has a separate digest in the effective config. Rating error remains `0.75 × (1 − rating)`.

## Valuation

- **Common decision horizon.** `H = decision_ms × (1 + 0.4 × (0.70 − personal Reaction))`, or 300 ms at Reaction 0.70 in FINAL3. Retain uses the current spot, clock minus H, and defender pressure projected to H. The existing time bands mean some debits stay in the same lookup cell.
- **Carry.** Project the route from the carrier’s current along-aim velocity, braking, acceleration and top speed until he reaches his aim or H elapses. Compare carrier and defender arrival times at five evenly spaced samples, including the start and end. At a sample, contact likelihood is `clamp(0.5 + (carrier time − defender time)/H, 0, 1)`. Use the first reachable defender and spot, with that defender’s maximum likelihood on the remaining segment. If none can arrive in time, use the strongest near miss. An existing hold establishes contact. Debit the time at each branch’s projected spot. Stationary brace aims use H even when intent rounding shifts the coordinates by less than a millimetre.
- **Contact outcomes.** Blend the clear-path possession value, continued-control value at the pressured contact spot and counted-tackle value at that spot with one more tackle. Plain carries use league tackle odds. Run-through adjusts survival odds using the contact layer’s mass, momentum, Strength, Balance and load equations. Dodge uses its time and space to step, Agility and imminent-defender count. Brace uses relative power, Balance, load and Ball Handling. The adjustments multiply the league survival odds by the exponential of the action’s matchup adjustment, as detailed in `native/contact_layer.py`. Existing boundary-risk witnesses price the clear branch as opponent possession.
- **Scoring and exchanges.** Shots use the existing scoring plan. A feasible stretch receives the carry award in the clear branch and the same contact continuations when contested. Ordinary and specialist passes use the existing trajectory and catch-security calculations, including declared speed and height for QUICK and JET. Loose outcomes use `P(recover) × V(spot) − (1 − P(recover)) × V_opponent(spot)`. Specialist carrier moves, the Archer responses and lane calls all enter the same points menu. JET competes on its exchange value and keeps its existing motor action if selected.


## Training-derived outcome rates

The archived 210-game table input has moment rows and box scores. Those records omit carrier-contact episodes and whether a ball was already loose before pickup. This correction uses exact, hash-matched replays of selected archived games. The 210-game possession-value table was retained byte for byte.

- **Tackles after carrier contact:** 584 / 1,985 **(29.42%)**, from ga-s01, ga-s02, r000-s1 and r025-s1. A contact episode starts with an opposing body collision, hit-stick or wrap. It ends with the carrier’s action or a stoppage, or after a 300 ms contact gap once no wrap remains. A counted tackle during that episode is a success.
- **Loose passes:** 81 of 183 recovered by the passing team, from r000-s1 and r025-s1. A first unsecured touch or witnessed loose phase qualifies. For a grounded pickup without an earlier logged loose position, the acquisition spot supplies the band.
- **Failed handoffs:** 3 of 9 recovered by the handing-off team. Across the archived training games, a completed exchange pairs with a same-team control at the same live time. The nine unmatched handoffs in eight games were independently replayed and confirmed as fumbles. The sample includes every confirmed failed exchange found by that scan.
- **Pooled recovery:** 84 / 192 **(43.75%)**. Fourteen witnessed loose outcomes ended without live recovery and remain in the denominator. An incomplete throw going directly out before becoming loose adds no loose-ball sample. This is a pooled estimate from two pass replays plus the targeted handoff cases. Runtime uses a band-specific estimate at 30 or more samples and the pooled estimate elsewhere.

| Distance to attacked goal | Recoveries / loose outcomes | Fitted recovery | Runtime |
| --- | ---: | ---: | ---: |
| 0–<10 m | 2/8 | 25.00% | 43.75% |
| 10–<20 m | 2/9 | 22.22% | 43.75% |
| 20–<30 m | 13/28 | 46.43% | 43.75% |
| 30–<40 m | 15/30 | 50.00% | 50.00% |
| 40–<50 m | 9/23 | 39.13% | 43.75% |
| 50–<60 m | 12/35 | 34.29% | 34.29% |
| 60–<70 m | 14/23 | 60.87% | 43.75% |
| 70–<80 m | 8/13 | 61.54% | 43.75% |
| 80–<90 m | 6/14 | 42.86% | 43.75% |
| 90–<100 m | 2/6 | 33.33% | 43.75% |
| 100–<110 m | 1/3 | 33.33% | 43.75% |


Outcome artifact SHA-256 `ae86c5a5f8c99e329a299d155f16100c75e82f34b1b770fd1498b9f8d175cded`. Refitting the committed witnesses reproduced the artifact byte for byte.

[Original training evidence](https://github.com/drelenj/beastball_simulator/tree/b2120fb9ba64d355ce6e773a2c017a39b48ec574/audit/native/value/soak) · [Handoff replay run](https://github.com/drelenj/beastball_simulator/actions/runs/48487549432) · [Final replay gates](https://github.com/drelenj/beastball_simulator/actions/runs/48488874351)

## Gates

| Gate | Evidence |
| --- | --- |
| a. Full suite | 1,021 passed, 23 subtests passed in 719.24 s. See `value/rb347a/pytest.txt`. |
| b. Legacy and FINAL3_K10 identity | Six legacy rows match. Full seed-1 preflight passed 70–105, trace `9c58d15de4642bb45413dbd120f3541b25f071d38eb1ed9554724e0e804cd268`. The preflight also checks pinned state and config digest. |
| c. Every observed carrier offer is in points | Passed. All offers in 10,954 carrier menus in the two-game sample carried the points tag. |
| d. Carrier scenarios | Passed with the fitted artifacts. Open carry 1.035031, sideways pass and retain 0.739659. Pressured retain 0.624837, handoff 0.190747. A 0.300 s debit at 10.10 s remaining moved retain from 0.739659 to 0.605263. The one-defender carry was 0.561635 between the certain-tackle 0.410014 and clear 0.676505 predictions. |
| e. Two-game menu counts and medians | Garvian–Ala seeds 1 and 2 on `FINAL3_K10_V1SL`. Full chosen counts and median offered value per label in `value/rb347a/menu-results.md`. |
| f. Two games one lane vs four | Identical score, trace, state and config digests for both seeds. |

Run `python3.13 -m audit.native.value.menus FINAL3_K10_V1SL ga-s01 menus.json.gz --require-points 2000` for the full carrier-menu log. Each decision includes the team, period, athlete, labels, values, scale and chosen label.


## Pinned Garvian–Ala seed-1 references

| Config | Score | Trace hash | State hash | Config digest |
| --- | ---: | --- | --- | --- |
| `FINAL3_K10_V1` | 39–74 | `2ba8255a6b3b26a2fbbfddfe33cd1e42bc9b6bea1461169648487c4d711fba19` | `81e961a562e25301b2beb2c185a4c043fb93ca4b9ced640588ee32d716db8175` | `7b485162d8dc6a137828973478311f0582c5f39c9eea501dd72499f8d91d48b7` |
| `FINAL3_K10_V1SL` | 64–59 | `78b6940ee2c1dcf3bf814b0f7392d1bcc416e9de9da7c90c234a674175c6dbbb` | `84a51fa15b1a0c7aab30f62495bbe1ee55fcff6b5242020cedc3c2ad421cb4ef` | `0b4e9fd63d4e0e3bfcc5b56f54f0e54c879c4a64cdd60d43e955627ac4cbb87e` |

- `ga-s01` recorded 5,559 carrier menus.
- `ga-s02` recorded 5,395 carrier menus.

[Raw menus, lane replays and named box scores](https://github.com/drelenj/beastball_simulator/tree/2da865922f9d36d6fda6f3bcdae8114169bbd2d2/audit/native/value/rb347a/replays)
