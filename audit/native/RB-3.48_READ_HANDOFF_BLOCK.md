RB-3.48 — Handoffs as read and exchange plays (read option, dribble handoff), not pressure escapes (switch read_handoff)

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

OWNER INTENT (10 Dec 2026)
The handoff is meant to work like a read option in gridiron or a dribble handoff in basketball: a teammate comes past the carrier at speed, the carrier reads the defender who has to choose between them, and gives or keeps; in the dribble-handoff form the carrier's body screens the runner's defender at the exchange. It is not a way to escape pressure by giving the ball to a standing teammate.

LEAD EVIDENCE (FINAL3_K10, codex/rb-3-46c @ 78e5742)
- 4 instrumented games: about 194 handoffs per team-game; 91% sideways or back; median nearest defender 0.05 s away; 6% put the ball in a better spot.
- Garvian–Ala seed 1, two periods, 147 handoffs measured at handoff_start (lead probe handoffs.py): receiver speed median 3.5 m/s = 10% of his own top speed (p75 15%); receiver moving forward faster than 25% of top speed 1%; receiver passing the carrier faster than 25% of top speed 10%; both together 0%. Giver's nearest defender median 1.7 m; giver–receiver gap median 1.8 m.
- Cause: native/cognition_rb3.py offers a handoff to any teammate within reach whenever the carrier is pressured (or the receiver is clearly faster), valued as a short pass with the pressured bonus.

BASE
codex/rb-3-48 from codex/rb-3-46c @ 78e57427ed80037f6058e281e3b16f08a5ac3833 (FINAL3_K10). The VALUE-1 switches (value_carrier, support_lane) are not part of this block. FINAL3_K10 stays byte-identical.

TASKS (all under switch `read_handoff`, default OFF)
1. Handoff eligibility = an exchange in stride. A teammate is a handoff option only if, from the carrier's beliefs, (a) his projected path passes within the carrier's hand reach within the exchange window (the existing RB-3.17 exchange time), and (b) at the exchange he is moving at no less than half of his own believed top speed, with his velocity carrying him past the carrier (relative speed at least a quarter of his believed top speed). The same rule for every athlete. The pressure-only eligibility and PRESSURED_BONUS do not apply to handoffs under the switch. A pressured carrier with no runner keeps, braces, evades or passes. The RB-3.20b no-immediate-hand-back rule stays.
2. The read. For each eligible runner, identify the conflict defender from the carrier's beliefs: the opponent who can reach either the carrier or the runner's path first after the exchange (smallest time to either). Value KEEP and GIVE with the existing carry valuation: GIVE uses the runner's spot and speed after the exchange, with the conflict defender assigned to whichever of the two he is believed to be committing to (his believed velocity toward the carrier vs toward the runner's path); KEEP uses the carrier's own run with the same assignment. If the defender commits to the carrier, GIVE wins; if to the runner, KEEP wins. Decision quality comes only from the menu's rating-scaled error (Playmaking owns the read); there is no read accuracy constant.
3. The screen (dribble-handoff form). After a give, the former carrier is offered the existing block / sustained-block option on the runner's nearest pursuer first, valued like any other block option.
4. Runners. An off-ball attacker near the carrier (within the distance he can cover at top speed in the exchange window plus 1 s, by his own believed speed) may choose a `run_by` support option: a path that passes the carrier on the side away from the nearest defender and continues downfield, valued by the GIVE value above (the value the team would have if the exchange happened). It joins the existing support menu; no forced assignment. Scripted JET keeps its own exchange (owner ruling 5 Dec: handoff or a toss that hits the runner in stride) and is unchanged.
5. Telemetry: at every handoff_start, record receiver speed as a share of his top speed, his forward speed, his relative speed past the carrier, the conflict defender id and the assignment the carrier believed, and whether the give or keep followed a read. At every carrier decision where a run_by runner was eligible, record give/keep values and the choice.
6. Config FINAL3_K10_RH = FINAL3_K10 + read_handoff. Pin its Garvian–Ala seed-1 identity.

GATES
a) Full suite `pytest b1 native`; b) legacy rows unchanged, FINAL3_K10 70–105, trace 9c58d15d… unchanged; c) unit tests at rating 1.0: a standing teammate beside a pressured carrier is not a handoff option; a runner passing at speed is; with the conflict defender closing on the carrier the give is valued above the keep, and with him widening to the runner the keep is valued above the give; d) on a 2-game sample with the switch on: share of handoffs whose receiver is at ≥ 50% of top speed and moving past the carrier (target: all, by construction), handoffs per team-game, run_by choices per team-game, give/keep split; e) determinism 1 vs 4 lanes on a 2-game soak with the switch on; f) zero illegal-contact fouls from the screen.

DELIVERY
Push codex/rb-3-48 with checkpoint; report the gate table, the sample numbers in d), and the FINAL3_K10_RH reference so the lead can soak and lab it. Do not interpret.
