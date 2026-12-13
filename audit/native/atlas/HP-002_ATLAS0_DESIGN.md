# HP-002 — ATLAS-0: play calling with adaptive selection (lead design)

Status: DESIGN COMPLETE (lead). Not implemented.
Owner direction (DreLen, 12 Dec 2026): "create a play system. Adaptive play selection."
Place in the architecture: PRISM III ATLAS (strategic/coaching cognition). This is its first slice.

## 1. Finding that motivates it
In league games `port.tactics` stays `{'A': None, 'B': None}` (only oracle scenes set it), so no
scripted scrimmage play runs: lane plays, quick game and JET are scene-only, every league snap is FREE,
and "planned" handoffs are structurally zero.

## 2. What the coach decides, and when
At every scrimmage and snap-40 formation (the dead ball before `rb_form_restart` places players), each
team's coach makes one call:
- Offence (team awarded the restart): one of FREE, VERT, BLOCK, LANE_IS, LANE_OS, LANE_IW, LANE_OW,
  QUICK, and JET where JET is legal (scrim exactly 10 m from goal, as designed). Strong side (mirror
  N/M) is drawn 50/50 — disguise, not learned, because the snap is always at y = 50.
- Defence: FREE, MAN, BASE_ZONE, ZONE_DROP (existing conversions near the Keeper Zone apply).
Calls are simultaneous: neither coach sees the other's call. No audibles in v0.
Athletes learn their own team's call (playbook slot), as the existing play directives already assume.

## 3. What the coach knows (information boundary)
Public match state only: score, period and clock, play clock, restart kind and spot, tackle count,
possession, and the public result of every play (where the next restart was, points scored, how the
possession ended). No ratings, no beliefs of athletes, no hidden state. Both coaches see the same public
record, so each can learn the opponent's tendencies only through outcomes, as a real staff would.

## 4. Situations
Bucket = (restart kind, distance to the attacked goal band, tackle count).
Bands: > 60 m, 40–60, 20–40, 10–20, ≤ 10 m. Tackle count 0/1/2. Snap-40 is its own bucket.
Late-game score/clock state is NOT in v0 (the objective is points, not win probability; see §8).

## 5. How a call is scored (reward)
Expected points (EPV), the gridiron standard. A league EPV table gives the expected net points of the
team snapping from a bucket (its own next points minus the opponent's until possession returns is too
long a horizon; v0 uses the possessing team's points to the end of the possession, minus the opponent's
EPV of the possession it hands over). Reward of a call =
  points scored on the play + EPV(state of the offence's next snap, if it keeps the ball)
  − EPV(opponent's next snap, if possession changes) − EPV(state at this snap).
The defence's reward is the negative. Per-play credit, not per-drive, so a good call in a failed drive
still learns.

## 6. How the coach chooses (adaptive selection)
Thompson sampling per team, per game:
- For each (bucket, call) a Normal posterior over the call's mean reward.
- Prior mean = the league table for that (bucket, call) ("conventional wisdom"); prior weight equal to
  N0 observations; known observation variance from the same table.
- At each call: sample one value per legal call from its posterior, take the highest.
- After the play: update that (bucket, call) with the observed reward.
Why this rule: it plays mostly what works, keeps probing what might, and stays mixed, so a defence
that learns to stop a call lowers that call's value and the offence moves off it (adaptation in both
directions). Deterministic under the match seed (own RNG stream per coach).
Coach quality is not modelled in v0: every coach uses the same rule. A coach rating (if wanted) would
scale how fast and how accurately he learns (e.g. noise on observed rewards, prior weight) — owner
decision, deferred.
Memory: per game, starting from the league prior. Season memory / scouting is a later slice.

## 7. Build order
- RB-3.49a (this block): calls in league play with a uniformly random policy; per-call telemetry in the
  game record; the EPV/prior table builder. Purpose: prove every play runs safely in league games, and
  produce the league table from a 210-game random-call soak (lead runs it).
- RB-3.49b: the adaptive coach (Thompson sampling) reading the committed table.
- RB-3.50: READ, a planned read-option play (JET-style staging, read handoff at the mesh) — the
  "planned" handoff.

## 8. Not in v0
Win-probability play calling (late-game clock and score), audibles, formations other than the bunch,
personnel packages and substitutions by call, season memory, coach ratings, MENTOR offline learning.
