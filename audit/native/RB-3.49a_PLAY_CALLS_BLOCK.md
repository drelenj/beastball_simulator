RB-3.49a — Promote the read handoff to default (FINAL4), then ATLAS-0 part 1: play calls in league games (random policy, telemetry, league table)

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

OWNER DECISIONS
ACCEPTED by DreLen (13 Dec 2026): the read handoff (FINAL3_K10_RH at codex/rb-3-48f @ de1386f) is the new default.
DreLen (12 Dec 2026): build a play system with adaptive play selection (PRISM III ATLAS, first slice). This block puts play calls into league games with a random policy and records everything needed to score calls; the adaptive coach is RB-3.49b.

LEAD FINDING
In league games port.tactics stays {'A': None, 'B': None} (native/rulebook/port.py:56; only native/oracle/scenes.py sets it), so formation.py never builds a Play: every league snap is FREE and the lane, quick and JET plays never run outside scenes.

BASE
codex/rb-3-49a from codex/rb-3-48f @ de1386f3b6b2441f8ae251cfc6ec2ae05d1ed91c.

TASK 0 — PROMOTE THE DEFAULT (no behaviour change)
Add FINAL4 = (*FINAL3, 'read_handoff') and its K10 alias FINAL4_K10, exactly as FINAL3 / FINAL3_K10 are defined. Make FINAL4_K10 the default everywhere FINAL3_K10 is the default today (audit/native/soak/run.py DEFAULT_CONFIG and docstring, native/run.py --config default and help, the K10 identity/preflight name lists, and any other default you find; list them). Pin FINAL4_K10 in audit/native/soak/identities-k10.json. Keep FINAL3_K10 and FINAL3_K10_RH as legacy rows with their pinned references. FINAL4_K10 seed 1 must reproduce the RB-3.48f FINAL3_K10_RH reference exactly: 68–141, trace db557342cbf17a9497cd8fd0d4cd8d707c1d7bb876aeff1286c4c2c657a339ef, state b4231828c03da0123e2efbab61cc4c19ecf293421f1c36acce8ddc57b58b328f (if the config digest includes the name and so differs, report both and why).
New switch `play_calls`, OFF in every existing config. New config FINAL4_K10_PC = FINAL4_K10 + play_calls with the random policy. Pin its identity for the soak (identities-k10.json, run.py CONFIGS and the preflight_reference tuple) so the lead can dispatch a 210-game soak.

TASKS (under `play_calls`)
1. Coach call point. Before rb_form_restart places players for every 'scrim' and 'snap40' restart, each team's coach makes one call and writes port.tactics[team] = (offence, defence) for this restart, plus a per-team strong side. Offence call set: FREE, VERT, BLOCK, LANE_IS, LANE_OS, LANE_IW, LANE_OW, QUICK, and JET only when JET is legal (scrim, exactly 10 m from the attacked goal). Defence call set: FREE, MAN, BASE_ZONE, ZONE_DROP (the existing near-Keeper-Zone conversions apply). Strong side N/M drawn 50/50. Make port.play_mirror per team (the offence's draw) without changing scene behaviour.
2. Policy interface. A coach is an object with choose(public_state, legal_calls, rng) -> call and observe(public_state, call, result). This block ships RandomCoach (uniform over legal calls). Each coach has its own deterministic RNG stream derived from the match seed and team, so 1 vs 4 lanes stay identical. The coach reads ONLY public state: score, period, clock, play clock, restart kind, spot (distance to attacked goal), tackle count, possession, and public play results. Add an information-boundary test that a coach cannot reach players, ratings or beliefs.
3. Play result. For each call record: restart id, team, bucket (restart kind; distance band > 60, 40–60, 20–40, 10–20, ≤ 10 m; tackle count 0/1/2; snap40 is its own bucket), offence call, defence call, strong side, and the result: points scored by each team before the next restart, how the play ended (tackle, score, turnover by type, clock, foul, period end), and the next restart's kind, team, spot and tackle count. Store the list as `play_calls` in the game record.
4. League table builder. Script audit/native/atlas/league_table.py: reads soak game records and writes a versioned JSON table with (a) EPV per bucket = mean net points to the end of the possession for the snapping team, minus the EPV of the possession handed over when it changes; (b) per (bucket, offence call) and (bucket, defence call): n, mean and variance of the play reward defined in the lead design: points on the play + EPV(next snap if the offence keeps the ball) − EPV(opponent's next snap if possession changes) − EPV(this snap). Include the design file audit/native/atlas/HP-002_ATLAS0_DESIGN.md from the lead branch claude/hp002-audit in your checkpoint references (do not copy it).
5. Robustness. Any play that cannot run legally in a league situation must fall back to FREE for that restart and log why (no exception, no hang). Report every fallback by call and reason.

GATES
a) Full suite `pytest b1 native`; b) legacy rows unchanged; FINAL3_K10 70–105 trace 9c58d15d… unchanged; FINAL3_K10_RH and FINAL4_K10 seed 1 both 68–141 trace db557342…; c) unit tests: legal call sets (JET only at 10 m scrim); RandomCoach determinism per seed/team; coach information boundary; per-team mirror; fallback path; d) 4-game sample (Garvian–Ala seeds 1–4) on FINAL4_K10_PC: calls per team-game by call, fallbacks by reason, invariants, scores, handoffs by kind, shot-clock turnovers, plus the league table built from these 4 games (to prove the builder); e) determinism 1 vs 4 lanes; f) no hang: every game finishes within the existing watchdog.

DELIVERY
Push codex/rb-3-49a with checkpoint; report the gate table, the d) numbers, the FINAL4_K10 and FINAL4_K10_PC seed-1 references (score, trace, state, config) and confirm the soak identity is pinned. Do not interpret and do not tune.
