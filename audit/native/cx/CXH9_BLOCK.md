# CX-H9 · Honest forecasts, then passing in open play

Base: codex/cxh-8 @ f7a1f0918. Branch codex/cxh-9.
Lead review: claude/hp002-audit:audit/native/cx/CXH8_LEAD_REVIEW.md

CX-H8 is verified. 246/288 reproduces and unused starts 920000 to 950000 give 249 against 208 for H7. Your open 3v2 concern was sampling: on 240 pairs (520000 to 610000, CX_LIVE) target catches are 76 to 81, loose balls 128 to 96.

PART 0 · THE NEW BALL, BEFORE ANY REFIT
Owner ruling, 23 Dec 2026: the Beastball match ball replaces the handball. CX-H to CX-H8 are accepted.
1. engine/rules/section13.txt: diameter .200 (.197 to .203), mass .45 (.425 to .475). Drag curve, bounce, friction, roll and spin ratio stay as they are; no credit for the textured cover. Search for any copied 0.188, 0.094 or 0.162.
2. Regenerate flight, air, Keeper and certification references, one commit, and list what changed. This is the only change to physical references allowed.
3. Lead trial, one line changed, 920000 to 950000: PL1 235/288 against 249 (-4.9 +/-4.7 points). TL1 179/336 against 177, solo 400, PL2 208/288 against 211. 14 of the PL1 starts end on the drive clock with no throw, 13 of them called routes. A 0.70 arm now carries 29.9 m standing, down from 31.0. Reproduce, then find why the passer waits out the clock instead of throwing shorter or running, and fix that choice. Do not add a forced throw.
4. The ball build is the base for every gate below. Compare parts 1 to 3 against it, not against the handball.

PART 1 · FORECAST
1. expectations-v1.txt multiplies each reception by respond, 0.744 unassigned and 0.833 assigned. It was last written on 22 Dec, before the catching repairs. Refit it from current plays on a separate bank, counting receivers who moved to the pass, not completions. Check which other columns are stale and say so. A lead trial of 0.93 gave believed/caught 83/90 standing, 82/77 free, 86/75 called.
2. Report calibration by route AND start distance. The called-route pass in H8 hides 5 m (81 believed, 52 caught) against 20 m (74 believed, 94 caught).
3. High lobs are priced far too low (21% believed, 76% caught at full power). Check height_fit: a vertical launch error on a lob mostly moves where and when it falls, which feet can recover. Fix the geometry, not a multiplier.

PART 2 · THE SHORT PASS TO A CALLED RUNNER
At 5 m, calls made at 0 ms are caught 3 of 15, later calls 22 of 33. Hands finish 0.2 to 0.4 m short and the runner is often past the aim. Trace 920003, 920027, 920039, 850003. Find whether the warned place, the route or the hands is at fault. Fix the cause.

PART 3 · OPEN 3v2
Believed 61%, caught 43% of 189 throws. 60 of 96 loose balls were touched by nobody.
- Classify every untouched ball: receiver never knew, knew and chose otherwise, could not reach, or a defender changed his path.
- Fix the largest class first, one commit per cause.
- A retained meeting now overrides the scored choice. Release it when a defender becomes likely to reach the ball first, and test that.
- contact_price credits the open run only when a teammate is active. Give one carry one price in every situation, or show why not.

PRINCIPLE
A passer throws to a place, and the receiver is meant to meet the ball on its path. In open play both must know which place. After Part 0, no change to physics, throw error, ball, grip or physical standards. No target completion rate.

GATES · unused seeds, paired against this base
 - Open 3v2, at least 480 starts: fewer untouched balls, paired 95% interval beyond zero
 - Open 3v2 believed against caught: within 10 points
 - PL1 believed against caught: each route within 10 points; each start distance reported, any beyond 15 explained
 - PL1 5 m called: paired gain, 95% interval above zero
 - All other PL1 cells pooled, 960 standing passes, TL1, T2, TL2S: no loss beyond 3 points; solo 400
 - CPU, base and front: at most 1.25x

Report misses as they are. If a drill is at fault, say so first. Python behaviour and references stay unchanged.
