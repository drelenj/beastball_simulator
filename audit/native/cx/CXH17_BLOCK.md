# CX-H17 · In the air, and to the spot

Base: claude/cxh16b-final @ 9d8bd7f1b. Branch codex/cxh-17.
Lead review: claude/hp002-audit:audit/native/cx/CXH16B_LEAD_REVIEW.md
Source for ideas: claude/locomotion-lab:audit/native/cx/locomotion (finishing, LEAD_NOTES.md)

CX-H16B RESULT
Your lab works. It found two faults free play had hidden.
 - A ball on the turf was never tracked. FlightRead returned early on the floor, so every look started again, and the lab used one raw look. It now follows a ball by the rolling law, and the lab uses the players' own tracker through FlightRead::take. Slow pickups with normal error: 2,229 to 3,015 of 3,552. Rolls at 4 and 6 m/s: 1,270 to 2,761 of 4,032.
 - Nobody could catch at the waist, even with no error, because the bend was all or nothing. Bend::needed gives the least bend that brings both palms to the ball clear of the chest. Any catch on his feet uses it. Upright catches off a bounce: 0 to 252 of 324.
 - PL2 is back to 116 of 144 (yours 100, H16 lead 118). Jogging cards 70 of 72 (63, 69). Standing 938 of 960.
 - The Keeper dips too: 14,993 saves of 33,040, pinned in h16b/lead. CI has not run on my branch, so run it first on both platforms.

RULE FOR THIS PHASE, from the owner
The decision is given: who, what, where and when. We build what follows it. Do not tune decisions, prices or beliefs. Every map runs with no error and with normal error. Every failure has a reason. Better ratings are never worse.

PART 0 · LEFT OVER
 - Picking up at a walk works 68% of the time, against 95% at half speed. Mostly the hand edge. Slower should not be harder.
 - A dropping ball at turf height, the half volley, fails everywhere.
 - Running away with the ball coming over the shoulder in line with the body: it hits his back. A man takes it over one shoulder. The hands, or half a step to the side, must do that.
 - Given stoops off a bounce fell from 284 to 270 and dives from 225 to 201 of 372 after my change. Find which cells and why.
 - Two reversals on Deceleration, no error, balls rolling across at full run.

PART 1 · CATCHING WITH THE FEET AND THE JUMP
 - Up to now the feet were on a rail. Given "catch that", he may use a side step, a lunge or a jump. Map the whole area he can cover from standing and running: side to side, above his reach, and by time available.
 - Report the edge as distance against time, by rating. It should look like a person's reach: small when late, wide when early.

PART 2 · FROM THE AIR
 - Three given actions: jump shot, jump pass, and catch and release in one jump. The run-up, takeoff, turn, release and landing are his real body.
 - Release at different points of the jump. The speed he can give the ball from the air comes from a published source on jump throws, or is reported across a range.
 - Flight time is solved, never fixed. In the finishing pack fixed times made every shot impossible at rating .7.
 - Report what he gains and pays: release height, speed, error, landing, time until he can act again.

PART 3 · THROW TO THE SPOT
 - 49 of 192 exact throws returned no solution. Show for each that it is beyond his arm, or fix the solver.
 - Same maps while running towards, across and away, at walk, half and full speed, and throwing back across the body.
 - With normal error, give the miss in metres at the target by distance and rating, split into aim, speed and movement. Compare with the handball data you found.

PART 4 · THE KEEPER, told where the ball is going
 - Given saves: standing, dip, side step, dive low, dive high. Map goal area against time available, by rating. No shooter tricks and no choice of side.

GATES
 - No error: no hole inside any map, or each shown and explained. Same result on 5 seeds, both platforms
 - Pickups at a walk at least as good as at half speed, normal error, 95% interval
 - Every rating that should matter does, and none makes him worse
 - Standing, PL1, PL2, jogging cards within 3 points. TL1, TL2S, T2 within 5. Solo 400. CPU at most 1.25x

NEXT
CX-H18, contact, the same way: tackle, wrap, block, stiff arm and cut, each as a given action.

No outcome targets. No change to ball, grip, voice or existing physical standards without a proposal. Report misses as they are. If a drill is at fault, say so first. Python behaviour and references stay unchanged.
