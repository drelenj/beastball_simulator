RB-3.49a — FINAL4 default, then ATLAS frame: data playbook, calls in league games (random policy), public state, telemetry, league table

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. OWNER BRIEFING first (1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action). Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly. Do not judge keeps.
Standing principles: internal realism; any change to a physical or cognitive ability applies to all athletes scaled by ability; decision ratings measure QUALITY (error width 0.75 x (1 - r)); cognition reads beliefs only; plays and contact choices go through prism_core.Menu.

OWNER DECISIONS (DreLen)
- 13 Dec 2026: ACCEPTED the read handoff (FINAL3_K10_RH at codex/rb-3-48f @ de1386f) as the new default.
- 12–13 Dec 2026: build a play system with adaptive play selection = PRISM III ATLAS. Pre-snap adjustments at the line belong to the coach or the receiver of the snap (quarterback-like). Coaches get experimental Offence and Defence ratings; everything is built and calibrated at 100 (the best decision maker) first. Memory and scouting are in-game only for now. Formations are open: experiment, drawing on real football codes (gridiron, rugby, Aussie rules, basketball sets), iterating toward schemes that best use Beastball's rules. The Archer is a chess piece for and against in scheming and play calling.

ATLAS FRAME (fixed for every ATLAS block)
1. Coaches read PUBLIC state only; athletes (incl. a snap receiver making an audible) read beliefs only.
2. Every call, adjustment and outcome is recorded; games replay deterministically (own RNG stream per coach; 1 vs 4 lanes identical).
3. Canon holds (snap formation, neutral zone, snap lane, play clock, tackles, Archer limits and targeting). A play that cannot run legally falls back to FREE and logs why.
4. Coach decision quality comes from coach ratings (Offence, Defence); this block only carries them (all 100).
5. ROOM FOR YOU: inside this frame you may add formations, plays, defensive schemes and Archer plans to the playbook. For each: the real-world inspiration, the Beastball rule or asset it exploits (Archer, Keeper Zone, read handoff, 100 m width, snap lane, tackle count, play clock...), a scene test that it runs legally, and the tag `codex_proposed`. Lead judges evidence; DreLen accepts.
Roadmap after this block: 3.49b adaptive coach at rating 100 + in-game scouting; 3.49c READ (planned read-option play); 3.49d pre-snap adjustments (snap receiver or coach); 3.49e Archer plans for and against; 3.49f coach-rating degradation, win-probability calling, timeouts/clock.

LEAD FINDING
In league games port.tactics stays {'A': None, 'B': None} (native/rulebook/port.py:56; only native/oracle/scenes.py sets it), so formation.py never builds a Play: every league snap is FREE and the lane, quick and JET plays never run outside scenes.

BASE
codex/rb-3-49a from codex/rb-3-48f @ de1386f3b6b2441f8ae251cfc6ec2ae05d1ed91c.

TASK 0 — PROMOTE THE DEFAULT (no behaviour change)
Add FINAL4 = (*FINAL3, 'read_handoff') and its K10 alias FINAL4_K10, exactly as FINAL3 / FINAL3_K10 are defined. Make FINAL4_K10 the default everywhere FINAL3_K10 is the default today (audit/native/soak/run.py DEFAULT_CONFIG and docstring, native/run.py --config default and help, the K10 identity/preflight name lists, any other default; list them). Pin FINAL4_K10 in audit/native/soak/identities-k10.json. Keep FINAL3_K10 and FINAL3_K10_RH as legacy rows. FINAL4_K10 seed 1 must reproduce the RB-3.48f FINAL3_K10_RH reference: 68–141, trace db557342cbf17a9497cd8fd0d4cd8d707c1d7bb876aeff1286c4c2c657a339ef, state b4231828c03da0123e2efbab61cc4c19ecf293421f1c36acce8ddc57b58b328f (if the config digest includes the name and differs, report both and why).
New switch `play_calls`, OFF in every existing config. New config FINAL4_K10_PC = FINAL4_K10 + play_calls (random policy). Pin its identity for the soak (identities-k10.json, run.py CONFIGS, preflight_reference tuple) so the lead can dispatch a 210-game soak.

TASKS (under `play_calls`)
1. Playbook as data. A versioned playbook module/file with: formations (alignment rules relative to ball, snap lane and neutral zone; today's bunch = STRONG/WEAK lanes is the first entry), offensive plays (per role-slot jobs, timing, reads), defensive schemes, and Archer plans. Convert the existing VERT, BLOCK, LANE_IS/OS/IW/OW, QUICK, JET and MAN, BASE_ZONE, ZONE_DROP into entries with identical behaviour when called (prove with the existing oracle scenes: unchanged results). Archer plan: one entry `ARCHER_DEFAULT` = current Archer behaviour; the slot exists so later blocks can add plans.
2. Call and call point. Offence call = (formation, play, strong side); defence call = (scheme, Archer plan). Before rb_form_restart places players for every 'scrim' and 'snap40' restart each coach makes its call; formation.py builds the Play from the call. Strong side N/M is part of the call; make the mirror per team without changing scene behaviour. Calls are simultaneous (neither coach sees the other's).
3. Coach interface. Coach(offence_rating, defence_rating) with choose(public_state, legal_calls, rng) and observe(public_state, call, result); ratings carried, default 100, not used yet. Ship RandomCoach (uniform over legal calls). Own deterministic RNG stream per coach from match seed and team.
4. Public state (the only thing a coach may read): score, period, clock, play clock, restart kind and spot (distance to attacked goal), tackle count, possession, both teams' remaining arrows and freeze points (the existing PublicBudget), frozen/immune players, identities of the players on the field (no ratings), and the public results of this game's plays so far. Add an information-boundary test: a coach cannot reach players' ratings, beliefs, athlete state or engine internals.
5. Play result. For each call record: restart id, team, bucket (restart kind; distance band > 60, 40–60, 20–40, 10–20, ≤ 10 m; tackle count 0/1/2; snap40 its own bucket), both calls (with codex_proposed flags), and the result: points by each team before the next restart, how the play ended (tackle, score, turnover by type, clock, foul, period end), arrows and freezes used by each Archer during the play, and the next restart's kind, team, spot and tackle count. Store as `play_calls` in the game record.
6. League table builder. audit/native/atlas/league_table.py: reads soak game records, writes a versioned JSON table with (a) EPV per bucket = mean net points to the end of the possession for the snapping team, minus the EPV of the possession it hands over; (b) per (bucket, offence call) and (bucket, defence call): n, mean and variance of the play reward = points on the play + EPV(next snap if the offence keeps the ball) − EPV(opponent's next snap if possession changes) − EPV(this snap).
7. Robustness. Any call that cannot run legally in a league situation falls back to FREE for that restart and logs the call and reason (no exception, no hang). Report fallbacks by call and reason.
8. Optional, your room: add formations/plays/schemes (tagged codex_proposed, with inspiration, exploited rule, scene test). The random policy includes them so the league table covers them.

GATES
a) Full suite `pytest b1 native`; b) legacy rows unchanged; FINAL3_K10 70–105 trace 9c58d15d… unchanged; FINAL3_K10_RH and FINAL4_K10 seed 1 both 68–141 trace db557342…; existing oracle play scenes unchanged after the playbook conversion; c) unit tests: legal call sets (JET only at 10 m scrim); RandomCoach determinism per seed/team; coach information boundary; per-team mirror; fallback path; a scene test per codex_proposed entry; d) 4-game sample (Garvian–Ala seeds 1–4) on FINAL4_K10_PC: calls per team-game by call, fallbacks by reason, invariants, scores, handoffs by kind, shot-clock turnovers, Archer arrows/freezes per team-game, plus the league table built from these 4 games (to prove the builder); e) determinism 1 vs 4 lanes; f) no hang: every game finishes within the existing watchdog.

DELIVERY
Push codex/rb-3-49a with checkpoint; report the gate table, the d) numbers, the playbook entries (existing and codex_proposed with their inspiration), the FINAL4_K10 and FINAL4_K10_PC seed-1 references (score, trace, state, config), and confirm the soak identity is pinned. Report facts; proposals go in their own section.
