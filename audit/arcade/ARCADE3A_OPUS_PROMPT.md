# ARCADE-3a — Fix early passing ("hot potato") in the arcade AI

You are Claude Opus, builder for the Beastball arcade game (github.com/drelenj/Super-Beast-Bowl, folder `arcade_claude/`, live from `main` @ 81de533 = arcade-3). DreLen owns Beastball and is the only one who ACCEPTS work. Work on a branch `claude/arcade-3a`; do not push or merge to `main` (that redeploys the live site) until DreLen approves.

## The problem (measured by the lead on 8 AI-vs-AI games, seeds 1000–1007)
- About 1,120 pass attempts per team per game: 6.9 per possession, about one every second of possession. The simulator's FINAL3_K10 baseline is 2.1 passes per possession.
- Median hold before passing is 0.55 s, and 91% of passes go within 1 s of the catch.
- 60% of passes gain under 2 m (sideways or back); 22% are thrown with no defender within 8 m.
- 56 interceptions and 136 drops per team-game.

## Causes (src/engine/ai.ts, carrierThink and passOptions)
1. Carrying is valued at the spot where the carrier stands (`spotValue(e, a, list, a.x, a.y)`), not where open space lets him get to, so any teammate slightly ahead looks better.
2. Every teammate is a separate option in one noisy menu against a single carry option. The best of ten noisy pass values beats one noisy carry value by chance alone, so the AI leans toward passing more the more teammates there are. That is a tendency, which breaks the rule that ratings change decision quality only.
3. The receiver's spot is judged with defenders frozen where they are, ignoring that they close in while the ball flies and he gathers it.

## Lead prototype (apply, then improve)
The lead's patch, below, cut pass attempts to 637 per team-game (3.9 per possession), interceptions 56 → 26, drops 136 → 60, points 118 → 99. It still passes about twice as often as the simulator, and 44% of passes still go within 0.6 s, so treat it as a first step.

```diff
--- a/arcade_claude/src/engine/ai.ts
+++ b/arcade_claude/src/engine/ai.ts
@@ -1,3 +1,4 @@
+import { plannedPassSpeed } from './physics';
@@ -236,12 +237,21 @@
-    const open = Math.min(9, oppNear(list, a.team, t.x, t.y));
+    // defenders keep moving while the ball travels and the receiver gathers it: judge the receiver's spot
+    // with each perceived opponent closed toward it by the time the pass takes (flight + gather)
+    const speed = Math.max(4, plannedPassSpeed(0.7, a.a.maxThrow, d));
+    const T = d / speed + 0.35;
+    const moved = list.map((s) => {
+      if (s.team === a.team || s.role === 'archer' || s.role === 'keeper' || s.frozen) return s;
+      const dx = t.x - s.x, dy = t.y - s.y, dd = Math.hypot(dx, dy) || 1, step = Math.min(dd - 1, 0.7 * e.ath[s.idx].a.top * T);
+      return step > 0 ? { ...s, x: s.x + dx / dd * step, y: s.y + dy / dd * step } : s;
+    });
+    const open = Math.min(9, oppNear(moved, a.team, t.x, t.y));
@@
-    const v = spotValue(e, a, list, t.x, t.y) * pComplete - pInt * 2.5 - (1 - pComplete) * 0.8 - kzPenalty + quick;
+    const v = spotValue(e, a, moved, t.x, t.y) * pComplete - pInt * 2.5 - (1 - pComplete) * 0.8 - kzPenalty + quick;
@@ -262,7 +272,15 @@
-  const here = spotValue(e, a, list, a.x, a.y);
+  const dirC = e.teams[a.team].dir;
+  let room = 12;
+  for (const s of list) {
+    if (s.team === a.team || s.role === 'archer' || s.frozen) continue;
+    const fwd = (s.x - a.x) * dirC;
+    if (fwd > -2 && Math.abs(s.y - a.y) < fwd * 0.8 + 3) room = Math.min(room, Math.max(0, Math.hypot(s.x - a.x, s.y - a.y) - 3));
+  }
+  const reach = Math.min(room, Math.max(0, dGoal - 2)) * 0.7;
+  const here = spotValue(e, a, list, a.x + dirC * reach, a.y);
@@ -277,7 +295,13 @@
-  if (e.time - e.holderSince > 0.25) for (const p of passOptions(e, a, list)) opts.push({ value: p.value + (drawOnMe ? 0.4 : 0), owner: r01(sk.passing), item: { kind: 'pass', idx: p.idx }, label: 'pass' });
+  if (e.time - e.holderSince > 0.25) {
+    const po = passOptions(e, a, list);
+    if (po.length) {
+      const pick = choose(e.rng, po.map((p) => ({ value: p.value, owner: r01(sk.passing), item: p, label: 'target' })), nz).item;
+      opts.push({ value: pick.value + (drawOnMe ? 0.4 : 0), owner: r01(sk.passing), item: { kind: 'pass', idx: pick.idx }, label: 'pass' });
+    }
+  }
```

## Required corrections to the prototype
- Information boundary: the prototype reads each defender's true top speed (`e.ath[s.idx].a.top`). Athletes cannot see opponents' ratings. Use only what the passer perceives: the defender's observed velocity from `Seen` (vx, vy) and/or one league-typical top speed applied to every athlete alike. Never a position-only constant.
- Move the `plannedPassSpeed` import in with the other imports.

## Then improve it
- Find why 44% of passes still go within 0.6 s of the catch. Look at the receiver's first decision after a catch (gather time, facing, whether `holderSince` gating is right) and at handoffs (94 per team-game live, 45 with the prototype).
- Target, as a guide not a hard gate: passes per possession nearer the simulator's 2.1, without raising interceptions, play-clock turnovers or tackles-ended drives, and without shots or carries running away. Every value comes from perceived state and the rating-scaled menu error; difficulty changes only AI reaction time and decision noise.
- Measure with the lead's scripts on `claude/hp002-audit` in the simulator repo: `audit/arcade/measure_passes.ts` (hold time, open-space passes, gain) and `audit/arcade/measure_game.mts` (per team-game summary; edit the import path to your checkout). Same 8 seeds (1000–1007) and pairings before and after.

## Gates and report
`npm run typecheck`, `npm run lint`, `npm test`, `npm run build`, the smoke, browser, touch and catch checks, determinism (same seed, same match), and `npm run stats`. Report starting with an OWNER BRIEFING in plain English (1 accomplished, 2 what the game can do now, 3 not done or unproven, 4 blocking, 5 recommended action), then the before/after table for the measures above. Use DESIGN COMPLETE / IMPLEMENTED / TESTED; only DreLen ACCEPTS.
