# CX-H16 · After the catch

Base: claude/cxh15-final @ 75ef11d47. Branch codex/cxh-16.
Lead review: claude/hp002-audit:audit/native/cx/CXH15_LEAD_REVIEW.md
Source: claude/locomotion-lab:audit/native/cx/locomotion (openfield, LEAD_NOTES.md)

CX-H15 RESULT
 - Your cover gain reproduces: short gap 5.45 to 5.30 m on unused starts, goal side up. Your sack correction is right.
 - More goals was chance. On 288 other starts value was .97 and .96, goals 76 and 79.
 - The real fault was mine to find earlier. One second after a catch nobody was going to the carrier on 58 of 122 plays, and 46 of 65 goals had no grip contact on him. Covering a man without the ball still earned a bonus after the catch, doubled by the call, and each defender assumed the others would make the stop.
 - Fixed in Search::defence. After a catch the call is over, off-ball cover counts only by how far a pass there beats the run, and a team-mate counts as a stopper only by the belief that he is pursuing. On 288 unused starts: nobody going 58 of 122 to 13 of 125. Goals on the 102 starts caught in both, 55 to 41, -.137 plus or minus .134.
 - CI has not run on my branch. Run it first on both platforms.

OWNER DIRECTION, 25 Dec
His open field pack goes in here. A ball on the ground is live in this sport, so missed passes must play on.

PART 1 · ARRIVE, THEN TACKLE
 - 36 of 56 goals after a catch are still untouched. Men go, arrive at speed and run past. Log for every first arrival: closing speed, angle, side of the runner, gap at closest, and whether he could still have touched him. Find the cause with paired controls before changing anything.
 - Start from identical player states at the catch, as you proposed, so catches do not differ between arms.
 - Two or more men should arrive from different sides because the race says so, not by a script. A called claim should raise the belief that a team-mate is going, as it already does in uncovered.
 - Apply the same pricing to a snap receiver who has started to run, if a control shows the same fault there.

PART 2 · SOMEONE TO THROW TO
 - After a catch the ball is almost never passed again: at most 6 second throws in 211 plays. Team-mates without the ball take support positions ahead and behind, priced by what the carrier could do with them.
 - The carrier weighs keep, cut, pass ahead and pass behind on one scale. Pass speed and flight are solved. The pack fixes flight times, so at rating 0.7 its pass behind is always refused. Do not port its times or thresholds.

PART 3 · THE LIVE BALL
 - With CX_PLAY_ON, a pass that lands in bounds plays on to a real end. Today the drill stops there and prices a 50/50 ball.
 - Report who recovers, how long it takes and what follows, and compare with the 50/50 price. Possession is passive: it changes only after 500 ms of uncontested control by the other team.
 - Players use the actions they have for a loose ball. No new skill and no fumble rate.

GATES · unused seeds, paired against the base
 - Part 1 alone first, from identical catches: goals after a catch down, 95% interval below zero, or the cause shown
 - Part 2 alone: the carrier's value after a catch not down. Report how often each option is chosen and what it returns
 - Part 3: every landed pass ends in recovery, out of bounds, a score or the clock. No ball left lying
 - Nobody uses a hidden plan, call or body. Extend the twins
 - Standing, PL1, PL2, jogging cards within 3 points. TL1, TL2S, T2 within 5 points or better. Solo 400
 - CPU, base and front, at most 1.25x
 - Forecast per card and band reported, not gated here

NEXT
CX-H17, finishing: jump shots, jump passes, catch and shoot, and the real Keeper.

No change to physics, throw error, ball, grip, voice or physical standards. No tackle rate or goal target. Report misses as they are. If a drill is at fault, say so first. Python behaviour and references stay unchanged.
