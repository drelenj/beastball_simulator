# HP-002 — ATLAS roadmap (PRISM III: strategic / coaching cognition)

Status: DESIGN COMPLETE (lead) for the frame and slice order. Supersedes the build-order section of
HP-002_ATLAS0_DESIGN.md; that file's reward and selection design (§3, §5, §6) stands.

## Owner decisions (DreLen, 13 Dec 2026)
- Pre-snap adjustments at the line are made by the coach or by the receiver of the snap (quarterback-like).
- Coach ratings: experimental, two per coach — Offence and Defence. Everything is built and calibrated at
  rating 100 (the best decision maker); lower ratings are derived from that afterwards.
- Memory and scouting: in-game only for now. Season memory and cross-game scouting are later.
- Formations: Codex may experiment, drawing on real football codes (gridiron, rugby, Aussie rules,
  basketball sets) and iterating toward schemes that make best use of Beastball's rules.
- The Archer is a chess piece for and against: play calling and scheming must account for your own
  Archer as a weapon and the opponent's Archer as a threat.
- The read handoff (FINAL3_K10_RH) is the new default (FINAL4).

## Fixed rules of the frame (not negotiable inside ATLAS blocks)
1. Coaches read public state only. Athletes, including a receiver making an audible, read beliefs only.
2. Every call, adjustment and outcome is recorded; every game replays deterministically (own RNG
   streams per coach; 1 vs 4 lanes identical).
3. Canon holds: snap formation rules, neutral zone, snap lane, 30 s play clock, 3 tackles, Archer limits
   and targeting rules. A play that cannot run legally falls back to FREE and logs why.
4. Decision quality is a rating: coach Offence/Defence ratings scale the quality of coach decisions;
   athlete audibles use the athlete's own rating (Playmaking). Rating 100 is built first.
5. Lead judges evidence; DreLen accepts. Codex proposes and shows evidence.

## Room for Codex
Inside the frame Codex may add formations and plays to the data playbook, add Archer plans, and improve
the learner. For every addition: the real-world inspiration, the Beastball rule or asset it exploits
(Archer, Keeper Zone, handoff, 100 m width, snap lane, tackle count...), a scene test that it runs
legally, and its tag `codex_proposed` so its results can be separated.

## Architecture
- Playbook (data): formations (alignment rules relative to the ball and the snap lane), offensive plays
  (jobs per role slot, timing, read rules), defensive schemes (man / zone / pressure assignments), Archer
  plans (targeting priorities and budget policy). Existing plays (VERT, BLOCK, LANE_*, QUICK, JET) and
  schemes (MAN, BASE_ZONE, ZONE_DROP) become entries.
- Call = (formation, play, strong side) for offence; (scheme, Archer plan) for defence; offence also
  carries an Archer plan for its own Archer's next defensive phase only if that proves meaningful.
- Public state: score, period, clock, play clock, restart kind and spot, tackle count, possession,
  both Archers' remaining arrows and freeze points, frozen / immune players, players on the field
  (identities, not ratings), and the public results of this game's plays.
- Coach = choose(public_state, legal calls) and observe(result), with ratings (Offence, Defence).
- In-game scouting: the opponent's call frequencies and results by situation, from public results only.

## Slices
| Block | Content |
|---|---|
| RB-3.49a | FINAL4 promotion; playbook as data with existing plays converted; call schema incl. Archer plan slot (default = current Archer behaviour); public state incl. Archer budgets; coach interface with ratings (100); RandomCoach; telemetry; league table; robustness; Codex may add formations/plays (tagged). |
| RB-3.49b | Adaptive coach at rating 100 (Thompson sampling on EPV reward, league-table prior) + in-game scouting (opponent tendencies by situation feeding the choice). |
| RB-3.49c | READ — planned read-option play (staged runner, read handoff at the mesh): the planned handoff. |
| RB-3.49d | Pre-snap adjustments: the snap receiver (beliefs, Playmaking quality) or the coach (public alignment) checks to another play; defensive response options. |
| RB-3.49e | Archer plans as real call components for and against (targeting priority, freeze budget policy by situation; offence calls that account for the opponent Archer's state). |
| RB-3.49f | Coach rating degradation calibrated from 100; win-probability play calling late in games; timeouts and clock management per the rulebook's timeout policy. |
| Later | Season memory and scouting; MENTOR offline play discovery. |

Each slice: lead soak against the previous default, per-call evidence, owner acceptance.
