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

## Owner decisions on coaching magnitude (DreLen, 13 Dec 2026)
- Coaching = 15% of real (non-luck) team-strength variance. In this league (team OVR sd 3.2 × ~3.6 margin points per OVR ≈ 11.5 points of talent sd): coach sd ≈ 4.8 points of margin; best vs worst coach in a 26-team league ≈ 18 points per game ≈ 5 OVR points. Ceiling measured: rating-100 coach vs random caller = +21.0 (FINAL4_K10_ATLAS_AR 49161583003).
- Matchups: coaching edge is additive (coach A's main effect minus coach B's); interaction effects (e.g. a strong adjuster punishing a predictable caller) are allowed to emerge, not designed.
- Mechanism: coach rating sets decision-error width like athletes (0.75 × (1 − r)) at the RB-3.49b seam; the league's coach-rating range is calibrated to hit the 15% share.
- Defensive coaching weighs more than offensive (as in real sports; already true in the engine): keep, no forcing.
- Coaching effect by roster strength (college-vs-pro effect): let it emerge.
- Preparation vs in-game: preparation dominates; the in-game lever is scouting the opponent's call mix (team-specific call effects are tiny, tau ≈ 0.03–0.06).
- Consistency/variance effect of coaching: let it emerge.
- Scoring target 75–90 per team applies to a league of typical coaches, not to rating-100 coaches on both sides.
- Playbook source: owner-supplied 13v13 Field Manual (audit/native/atlas/Beastball-13v13-Field-Manual.pdf). Scrimmage additions S9, S10, D4–D7, D2 slide go into a playbook round after RB-3.49d; freelance sets F1–F6 / L1–L6 need a live continuation layer, scheduled after pre-snap adjustments and Archer plans.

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

## Owner naming convention for offensive plays (DreLen, 14 Dec 2026)
- Name = alignment number XY + spacing name + concept, e.g. "54 Trips Flood".
- X = attackers left of the snap lane, Y = attackers right of it (S and R are in the lane, so X + Y = 9); left/right from the offence's view facing the goal it attacks. The higher number is the strong side; 45 and 54 are mirrors of the same formation.
- Labels: S = snapper, R = receiver, K = Keeper; the nine others A–J (no I) from the strong side to the weak side, inside to outside on each side (the Field Manual's lettering; in a 5/4 set A–E strong, F–J weak).
- Current formations in this notation: 45/54 Bunch, 45/54 Spread, 45/54 Trips (all five strong / four weak; they differ only in spacing); OPEN has no fixed count.
