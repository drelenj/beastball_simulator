# Beastball 13v13  /  Playbook designer answers

**Field Manual V2.2 · 22 attack cards · RB-3-50c · proposed test settings**

These are my coaching decisions for the next experimental build. Keep PC7 available as the comparison. The numbers below specify how much movement I intend a player to recognize. They have not been fitted to the PC6 percentiles or tested in a new simulation.

**Main decision.** Keep PC7’s release-time pressure check, mirrored coordinates and named-player reads. Change how the handler distinguishes a defender who is moving, one who owns space and one the handler cannot see. A cue earns an option. The athlete still has to be able to execute it.

## Shared decisions

| Question | Ruling |
|---|---|
| Whose view? | Use only the current handler’s delivered observations. Use the runner’s own clock and movement for their route. Never read the opponent’s call, a true position, an unobserved teammate’s timer or a future event. |
| Which coordinates? | Use x from the ball line toward goal and signed y from midfield toward strength. A carry at +19 aims 4 m beyond the line, at field y 69 or 31. Width means absolute y. All speeds below are m/s and distances are metres. |
| What counts as trailing? | Defender x minus runner x **≤ −0.5 m**. At **≥ +0.5 m**, the defender is goal-side. In between, call it level. A level runner has no automatic win. A defender can be goal-side yet too far away to sit on the route. |
| What counts as inside? | The defender is at least **0.5 m** closer to the centreline than the runner. Outside reverses that comparison. Across the centreline, also require the defender to occupy the relevant route or passing lane before treating them as a blocker. |
| What counts as movement? | Widening requires outward speed **≥ 1.0**. Narrowing requires outward speed **≤ −1.0**. Retreat requires vx **≥ 1.0**, stepping down vx **≤ −1.0**. Slower drift is neutral. A static player can still cover space. |
| What counts as closing or jumping? | Closing on a named player requires **≥ 1.5** projected toward that player. A jump or commitment requires **≥ 2.0** toward them and a chance to affect the play, defined below. Use the defender’s velocity projected along the line to the target, as in QUESTIONS.md. Do not substitute negative vx. |
| Can the defender affect the play? | For a jump, the defender must be within **4 m** of the intended receiver or able to reach the projected catch point by ball arrival. For a commitment to R, require distance **≤ 4 m** or estimated time to contact **≤ 0.75 s**. Ordinary closing does not require commitment. |
| Who is following whom? | For two runners, subtract distance to the preferred runner from distance to the other. Require an advantage **≥ 1.0 m**. A tie or smaller difference is unresolved. Apply separately to each defender. This is a sorting rule for pairs. Single-runner vertical coverage has its own test below. |
| What is a step? | One personal redecision interval. Use the athlete’s interval at the start of the requested delay. Around 300 ms is illustrative. The delay begins when the snap hold clears, and the runner releases on the first eligible update at or after that interval. No backward movement is required to show a pause. |
| How long can R wait? | For a missing or unresolved cue, allow **one** additional handler decision per possession of the ball within this card. Spend it only if no immediate safe read has priority, the next read is within 1,500 ms of snap, and TTC is **greater than** the interval plus the handler’s release time. Otherwise take the card exit now. Do not roll this allowance forward at the next tick. |
| What is pressure? | Keep **TTC < personal release time**. Equality is not forced pressure. Insufficient time for another look only denies the wait. It does not suppress an executable throw now. A timed mesh never waits for a second look. |
| What counts as reaching a landmark? | For coaching, count a settle point within **1.0 m**. For a cut, count crossing the specified depth or width plane in the intended direction, including between updates. Do not round an 11 m dig down to 10 m. Keep the audit’s physical body-disk hit as a separate measure. A clear-out aimed downfield need not reach its endpoint to draw coverage. |
| What is an open lead? | For a carry behind a lead, the lead must be available, **0.5–5 m ahead** along the intended path and **≤ 2 m** off it. Require the normal legal carry test and at least **2 m** of estimated free run, shortened to the remaining distance to a legal finish if closer. Check each lane separately. A missing lead is unconfirmed, not a recorded defeat. |
| What is a safe pass or lead throw? | Keep the existing **3–30 m** handler-to-receiver range, target eligibility, projected arrival, nonnegative arrival clearance, legal field and zone checks. Lead only along observed motion. Check all perceived threats. Use the current open path if a drawn endpoint is unreachable. Do not throw to an empty drawing. |

**Open runner on a give.** Require the named runner to be seen, eligible and in stride. Test the first 2 m of their exit from the projected meet. An observed defender reaching the exit path first or tying closes it. Keep the existing exchange solver authoritative. Do not delay the exchange while waiting for a better cue.

The 0.5 m leverage margin separates a real positional edge from a tie. The speed tiers distinguish a slide, a close and a committed attack on a window. At a 0.30 s decision interval they imply about 0.30, 0.45 and 0.60 m respectively. Test these choices independently of changes to the play geometry.

### Ordering and clocks

1. **Check control and script life.** End at 4,000 ms from snap or the earlier termination event. Only the named continuations survive the first pass, Flood and Sail through S, Screen through F, Relay through B. Require a secure catch by that player. No new four-second clock.
2. **Protect the decision.** Keep the current freeze, pressure, legal exchange, safety and finish logic. If a required observation is missing, the comparison is unknown. Never treat “unseen” as “stayed outside,” “did not jump” or “both followed.” A safe outlet may still be available.
3. **Read in the listed order.** Choose the first feasible option unless a stated veto applies. If a read fails range or safety, try the next eligible answer now. No forced throw. Preserve ordinary protection, scoring and contact choices.
4. **Use the snap clock for quick choices.** Mesh, Stick, Mirror and Glance accept the quick read through **1,500 ms inclusive**. On Scissors only the diagonal to F has that cutoff. It applies to selecting the action. Do not add flight time. Delays on routes use the hold-clear clock. Mirror’s switch uses R’s own decision clock.
5. **Separate a scan from a keep.** A scan preserves the progression. A deliberate keep ends the exchange opportunity. A rejected or expired exchange cannot be retried. If an exit needs an unseen or ineligible receiver, protect or use the ordinary live menu.

## 45 / 54 attacks

### 01 · Bunch Mesh · p. 10

**Read 3 against A.** At −0.5 m or farther behind, prefer A. Call 3 sitting when at least 0.5 m goal-side and within 2 m laterally of A’s projected catch and no more than 4 m ahead of A. Then look for F behind. A defender far above the cross need not deny A. If 3 is more than 4 m ahead and cannot contest the catch, A is available underneath as a separate soft-coverage read.

**Override.** If 3 prefers F and 8 prefers A by the pair margin, treat it as a trade first. Turn underneath or reset through S. A level or unseen 3 does not automatically trigger F.

### 02 · Bunch Orbit · p. 11

**Read 8 at the legal exchange.** Give E when 8 closes R at 1.5 or faster. If 8 is also widening, require the stronger commitment test and a clear E path. Otherwise keep strong at +5. A slight diagonal toward R does not beat a widening edge.

**After the keep.** If 3 closes R at 1.5 or faster, look to A once protection ends. Otherwise continue the safe keep or reset through S.

### 03 · Spread Stick · p. 13

**Read 4, then 5.** If 4 widens at 1.0 or faster, B is the first look at 5 m. For C, require 5 to move inward and laterally toward B at 1.0 or faster. If both fire, take B only if 5 cannot contest B’s catch. Otherwise release to C.

**Exit.** Carry behind A, then use S. Do not reopen the flat after committing to that carry.

### 04 · Spread Dagger · p. 14

**Read 5 with C.** Both must be moving upfield at 1.0 or faster, within 4 m laterally and 6 m of each other overall. A retreating defender covering another rail does not count.

**Read 6 at D’s break.** D must have reached the 11 m depth plane and started inward. Require 6 at least **1 m behind D** for this deeper throw. If 6 sits inside the dig, take B or the cleared seam. If the dig never develops, use B or protect. Do not lower the break just to create samples.

### 05 · Trips Flood · p. 16

**Read 6 between E at 2 m and D at 7 m.** Low means 6 is at or below **4.5 m depth** and holding the flat within 3 m laterally of E, or stepping down toward E fast enough to reach that band within one handler interval. Take D over it. If 6 is retreating out of the flat at 1.0 or faster, take E. On overlap, use E if 6 has vacated its catch window, otherwise D.

**Deep answer.** C must be on the top level, at least 2 m deeper than D’s 7 m level, with 5 trailing C by at least 1 m and no perceived helper able to arrive by the catch. Otherwise go through S toward J. Recheck S’s actual range to J.

### 06 · Trips Return · p. 17

**First decision.** Give B only if 4 trails B by at least 0.5 m, 8 closes R at 1.5 or faster and the meet is legal. Otherwise keep. This is the only handoff.

**Second decision.** After the keep, J must be visibly returning with vx ≤ −1.0. If 11 jumps J using the shared 2.0 test, prefer H. If 11 is seen and cannot deny the return, take J. Otherwise H or S. Never pass to J on the strength of a missing 11.

### 07 · Stack Switch · p. 19

**Sort the pair after D’s own one-step delay.** Both 5 and 6 must be at least 1 m closer to C than D to free D. If 5 prefers D and 6 prefers C, take the under-carry or S. Otherwise, with 6 at least 0.5 m inside D, look outside to C.

**Tie.** A tie does not prove a trade. Use one permitted scan or exit. D’s delay does not use R’s step.

### 08 · Stack Leak · p. 20

**Read 10 carrying H.** H and 10 must both be moving upfield at 1.0 or faster, with 10 within 3 m laterally and 6 m in depth of H. A goal-side defender running parallel can carry H even when the velocity toward H is negative.

**Read 11.** After J waits one personal interval from hold-clear and releases, take J if 10 carries H and 11 retreats. A jump by 11 toward J takes priority and sends the read to H if clear. If both are covered, run strong behind B.

### 09 · Split Divide · p. 22

**Inside means position.** If 3 is at least 0.5 m inside A, press behind A at +8 with an open lead. Bend at +12 when 4 widens at 1.0 or faster, B has secured the inside edge and the bend has 2 m of safe runway. B is sealing, so B need not be running ahead.

**Conflict.** Prefer the direct path behind A when both are sound. If neither works, use G weak. Cancel F’s fold on R’s retreat.

### 10 · Split Wheel · p. 23

**Read 8.** Following G means 8 prefers G over F by 1 m as G cuts inward. Lead F once F has turned upfield, with vx ≥ 1.0 and forward speed at least as large as the absolute lateral component. Do not require a second width check at R.

**High means position.** When 8 is at least 5 m deep, goal-side of F and within 3 m laterally of F’s projected rail, look to G. This cap takes priority over a weak proximity advantage for G. If both are denied, step strong behind A.

## 36 / 63 attacks

### 11 · Bunch Wedge · p. 25

**Read two paths.** If 3 widens at 1.0 or faster, follow A at +5. If 1 closes R at 1.5 or faster after the snap, follow B at +7. When both cues fire, choose the longer free run, with A winning a tie.

**Lost leads.** Both lose only when each observed path independently fails the open-lead test. One missing observation is uncertainty. Take S when neither path is usable. G may open on secure R control to preserve the weak outlet.

### 12 · Bunch Sweep · p. 26

**Read 8 and 9 at the meet.** Late across means 8 remains at least 1 m on the strong side of centre and cannot reach F’s projected weak exit before F. Taking R requires 9 to meet the 2.0 commitment test. Give F only with both cues and a legal pair.

**Veto.** If 9 holds outside F on the weak edge and can reach the exit first or tie, keep strong even if 9’s velocity has a component toward R. If the keep closes, take E after the clear. If race timing is unavailable, do not assume the runner wins.

### 13 · Spread Seam · p. 28

**Count 5 on C, 7 on E, 10 on H and 11 on J.** Require at least **two of four**, including at least one of **5 or 7** on D’s starting side, retreating at 1.0 or faster. Use the observed retreat as the turn proxy. Missing marks do not count. The two weak clears alone cannot certify the near seam.

**Read 6.** If 6 jumps D, check E first. Otherwise hit D with the two qualifying clears and 6 trailing D by at least 0.5 m. If the cross stays capped, carry behind A and recycle via G.

### 14 · Spread Mirror · p. 29

**Squeeze means leverage.** Take H when 10 is at least 0.5 m inside H. Motion alone is insufficient. If 10 is at least 0.5 m outside H, switch to B at R’s next personal decision after recognizing that leverage. The switch costs one interval, even if R has already held the ball longer.

**No second wait.** If level, allow one look under the shared rule. If both edges hold or the deadline prevents the switch, carry behind A. Do not interpret an unseen H as a covered H.

### 15 · Trips Sail · p. 31

**Deep means location.** The midpoint of the 4 m and 12 m levels is **8 m**. If 6 stays at or above it, take C. A clear step down at vx ≤ −1.0 that will bring 6 below 8 m within one interval overrides the static read.

**D’s window.** Use D against the step down only when D has reached 9 m depth, the proposed catch is at least 2 m beyond 6’s projected depth at arrival and the full pass is safe. Large current separation alone is insufficient. Use E for the middle answer, then S toward J. F holds the flat.

### 16 · Trips Glance · p. 32

**At the mesh.** Give B only when 9 commits to R at 2.0 or faster with the shared proximity or contact test, B has a free exit and the exchange is legal. Otherwise keep.

**After the keep.** Look for J on the first available decision and at most one additional interval, through 1,500 ms from snap. J must be cutting inward at 1.0 or faster with 11 seen and at least 0.5 m outside J. If 11 owns the inside, the pass is too far, or time runs out, take the original strong gap behind A. Do not restart the clock on the keep.

### 17 · Stack Scissors · p. 34

**Two independent starts.** C and E release first. D waits one D interval and F waits one F interval from the same hold-clear event. They wait concurrently. R recognizes actual release from observed movement. Do not add D’s delay to F’s or substitute R’s interval.

**Order.** Read 5 and 6 first. If both prefer C by at least 1 m, find D climbing inside. Otherwise scan F inside E once F releases. A pass to F may be selected at 1,500 ms and is late at 1,501 ms. D remains eligible until script end. Carry under D if the exchanges hold. No extra requirement that 8 follow E.

### 18 · Stack Screen · p. 35

**Wait for half a step.** Require observed E to have advanced at least **0.5 m** from E’s starting depth and still be moving forward at 1.0 or faster while 8 retreats. From −1 m this means x ≥ −0.5 m. Measure this from E’s starting position, not from the ball line. If 8 closes F at 1.5 or faster and can contest the catch, keep behind B instead.

**After F controls.** Test the first 2 m of F’s inward turn. If 7 occupies that path within defensive reach or can reach it by F’s arrival, return through S when legal. A jump toward F is an early warning. Mere inside position far from the path does not close it. Otherwise let F turn. D and E release into support on perceived control.

### 19 · Split Power · p. 37

**Direction matters.** When 4 narrows at 1.0 or faster, follow A outside at +18. When 6 widens at 1.0 or faster with D on the outside lead, bend behind C at +20. Prefer A if both paths are open. Require the bend to have a clear runway.

**G clears the moving R.** Require signed y of G minus signed y of R **≥ 1 m** and G at least 1 m behind R in attack depth. Use this for normal and pressured returns. Passing range still applies. Crossing field centre or merely drawing level with R is insufficient. Protect if G never clears.

### 20 · Split Boot · p. 38

**Read the conflict.** R must have selected a strong rollout path or already be moving strong and 2 must be moving strong at vy ≥ 1.0. Convergence requires both 3 and 9 independently moving toward A at 1.5 or faster and able to reach A’s next 2 m of travel by A’s arrival. That pair vetoes the give. A single defender who already closes A’s path also fails the separate room test.

**Decision.** Give only on the strong follow with a legal meet and a clear A path. Otherwise keep on the rollout. If 4 jumps B, check C then S. If 4 is seen holding off, take B when safe. Missing 4 never proves B is free. Do not cross A’s path.

### 21 · Twin Channel · p. 40

**Read the edges.** Require C breaking inward and 5 moving inward at 1.0 or faster with C, within 3 m laterally. Require 6 widening at 1.0 or faster. Static inside leverage alone cannot create a draw read.

**Win the race.** Keep the gap at depth +4 and width +19. R must beat the earliest perceived defender’s reach-adjusted arrival by **at least 0.20 s** and have a legal open carry. If 6 closes toward the gap at 1.5 or faster or already occupies it, check E outside first. If the race fails, ties or cannot be won within the remaining script time, take B underneath immediately. No waiting for a lost race.

### 22 · Twin Relay · p. 41

**R’s read.** Require 4 at least 0.5 m behind B. If 4 denies B, R keeps or finds A. The intended pass alone never activates B’s read.

**B’s read.** After secure control, use B’s own observations. If 6 jumps D at 2.0 or faster and can affect the window, look to E. Otherwise if 6 retreats at vx ≥ 1.0, feed D. A credible jump wins an overlap. If 6 is unseen, neutral or both passes are unsafe, reset inside. The four-second clock continues. PC6 supplied zero B decisions, so test this with constructed catches first.

## Builder notes and verification

**Keep the experiment separable.** First replay these cue definitions against recorded beliefs wherever the needed inputs exist. Mark unavailable inputs explicitly. Then run paired simulations against PC7. A replay cannot predict how athletes would have moved after taking a different action.

- **State needed.** Record one spent scan, time of the weak-side read, observed route turns and movement since release. Reuse existing sight and reaction delays. The current handler tuple supplies zero self-velocity, so use R’s perceived rollout intent or own motion for Boot. Never use that zero as evidence of standing still.
- **Timing needed.** The route code and handler code use different clocks. Do not let the handler infer a teammate’s delay from R’s step. Track actual release cues. A scan must not set the mesh-keep flag. For a delayed runner, holding depth and running backward are different jobs.
- **Race needed.** The present Channel helper returns a Boolean. Retain the underlying defender ETA minus carrier ETA for the 0.20 s test. Also expose the perceived races for Sweep, Screen and Boot. For a 2 m path test, compare the start, midpoint and endpoint with the same reach model. If the relevant threat is unseen, record unknown. An empty threat list cannot prove a race win.
- **Test the boundaries.** Mirror every case. Test −0.51, −0.50, 0 and +0.50 m leverage, 0.99 and 1.00 m/s widening, 1.49 and 1.50 closing, 1.99 and 2.00 jumping, 1,500 and 1,501 ms, TTC exactly at release, and race leads of 0.19 and 0.20 s. Remove each named observation in turn. Assert both intended read and actual fallback.
- **Test conflicts.** Orbit closes and widens. Switch exchanges instead of doubling. Seam has only two weak retreats. Scissors has unequal 270 and 340 ms delays. Screen has a stationary 7 in the turn. Power has G across midfield but still behind R laterally. Relay has a deflection instead of B control.
- **Report separately.** Count calls, handler decisions, observed cues, true cues, feasible options, selected actions, actual releases, catches and points per possession. Separate scans from first actions. Record every failed gate as well as the first failure. Keep requested and executed calls distinct. Test both mirrors, SET-FREE and SET-MAN, and legal ordinary and snap-40 starts.

### Priority checks before changing any routes

| PC6 evidence | Design implication |
|---|---|
| Of 228 true first-pass predicates, 27 target labels were selected. The ordered filter classified 64 late, 23 pressured, 27 unseen, 68 long and 19 other. | Measure availability alongside recognition. Multiple predicates can occur on one decision. These are not pass completion percentages. |
| Glance J had 61 true cues, with 46 late, 8 unseen and 7 long. Flood and Sail together had 37 S-to-J cues classified over 30 m. | Plot range and visibility at the decision. From a stationary R at depth −5, Flood’s D at (+7, +35) is 37 m away. An earlier catch or a change of angle matters. From centre to J at field y 13 or 87 is already 37 m laterally. Test a moving support angle or an intermediate link separately if needed. Keep the 30 m limit. |
| Dagger had six tracked D depths with P90 only 0.43 m. Seam’s D cue was true on 0 of 47 decisions. | Inspect time to break, blocking, perception and script termination before changing the written route. Six samples cannot establish typical route performance. |
| Channel had three race observations, all losses. Relay had no B decisions. | Build a winning race and a controlled B catch as positive tests, then add ties, losses, denial and missing observations. |
| PC7 ended 28 of 111 calls on the first branch. PC6 ended 31 of 106 there. | These four games per version do not establish superiority. Preserve both baselines and evaluate the proposed settings separately. |

### Source record

Field Manual V2.2, pp. 2, 10–41 and 43. Audit and implementation at [RB-3-50c, commit 1e9df9f](https://github.com/drelenj/beastball_simulator/commit/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce).

- [QUESTIONS.md](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/audit/native/atlas50c/QUESTIONS.md)
- [CARDS.md](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/audit/native/atlas50c/CARDS.md)
- [AUDIT.md](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/audit/native/atlas50c/AUDIT.md)
- [FUNNEL.md](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/audit/native/atlas50c/FUNNEL.md)
- [HP-002_RB350C_CHECKPOINT.md](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/audit/native/HP-002_RB350C_CHECKPOINT.md)
- [attack_reads.py](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/attack_reads.py)
- [attack_options.py](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/attack_options.py)
- [attacks.py](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/attacks.py)
