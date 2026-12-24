# CX-H11 · A play is a shared expectation

This replaces the earlier CX-H11 ("The receiver knows the ball is coming"). If you started that one, stop and keep the work on its own branch.

Base: codex/cxh-10 @ d3e2a2595, unchanged. Branch codex/cxh-11.
Lead review: claude/hp002-audit:audit/native/cx/CXH10_LEAD_REVIEW.md

OWNER DIRECTION, 24 Dec
Plays come with built-in expectations. Every receiver runs his route expecting the ball, even when the concept is not aimed at him, because at the least he must threaten the defence. The passer expects each man to run his route. He goes through a progression of reads, checking whether what he believes matches the ideal picture of the play.

WHERE WE ARE
CX-H10 reproduces on unused starts: open 3v2 believed 48.3%, caught 46.9%. Receivers are the limit. On your build, 576 open starts at 22000000 to 22230000:
 - Call heard at any point: 178 of 284 caught. Not heard: 44 of 179.
 - Every call made audible, rules only: 322 of 470 against 222 of 463, paired +17.4 points per start (13.1 to 21.6). That is a ceiling for perfect knowledge, not a target.
 - Uncalled men with a known route: the passer planned on a median 4.2 m/s, and they were doing 6.5 m/s 300 ms after release. The two do not share a timetable.
 - 153 of the 463 throws went to men with no route the passer knew.
Today an Assignment holds only timed points and a responsibility. A Plan holds jobs and the snap receiver. Neither says when a man should expect the ball, or in what order the passer reads.

PART 1 · WHAT A PLAY SAYS
Extend the plan with, for each receiver, one or more windows: place, opening time, closing time, on his route. For the passer: an ordered list of reads, each naming a receiver, his window and the picture that makes it good (his man there on time, which space should be empty). An exit when no read is good. Snap-shared, serialised and hashed like the rest of the plan. Route times must be ones the assigned man can physically run.

PART 2 · THE RECEIVER
 - He runs at a pace that makes his window on time, and looks for the ball as it opens. This holds for every receiver on every play, whatever his place in the reads.
 - He does not know which read the passer is on. He expects the ball, he does not know it is coming. Sight or voice then confirms or cancels it.
 - After his window closes he stays a threat, then works to open space by the existing rules.
 - He may break the timetable for a reason he can perceive, such as a defender in his path.

PART 3 · THE PASSER
 - He expects each man on his route and on time, and corrects that with what he sees.
 - He looks where the current read tells him. At each read he compares his beliefs with the picture and prices the throw. He throws, waits for the window, or moves on, whichever is worth most. Looking at one man costs sight of the others.
 - The order guides his eyes and his timing. It never forces a throw and gives no bonus to the first read.
 - Ratings set how fast and how accurately he works through it, through existing hooks.
 - His forecast of whether the man is ready comes from the window and what he sees, not only from the voice. Refit those rates on training starts, no completion labels.

PART 4 · THE DEFENCE
Defenders do not know the play, the windows or the order. They respond to what they see. Add a test that changing the hidden read order alone leaves defenders identical until something visible changes.

PART 5 · DRILLS
 - New PL3: 3v2 with at least four simple called plays that differ in first read, depth and timing. Include one where the concept is not aimed at the deepest man. Mirror left and right.
 - Keep open 3v2 with no play as the broken-play case. Report it separately.
 - Controls on identical starts: (a) routes only, as now; (b) windows for receivers; (c) windows and reads. Show what each adds.

LATER, NOT HERE
Reading the passer's arm. Do not change voice range, loudness or timing. Do not repeat my trial of the passer alone expecting full stride: it cost 8.0 points per start on known routes.

GATES · unused seeds, paired against this base
 - PL3, at least 960 starts, (c) against (a): intended catches per start, 95% interval above zero; team catches no loss
 - Every receiver in PL3: at his window within 0.3 s when nobody impedes him, and with the passer in view as it opens in at least 90% of cases. Same result for the first read and the last, within 5 points
 - Decoys: with a receiver never thrown to, report how far defenders move for him against the same start without his route
 - Reads: report share of throws by read, time per read, and how often a better later read was missed
 - Forecast within 10 points, overall and in each band with 40 or more throws, including 20 to 30%
 - Team catches fell 432 to 414 on your starts and 105 to 97 on mine: find whether the leaving rule is the cause
 - Open 3v2, PL1, 960 standing, PL2, T2: no loss beyond 3 points; solo 400
 - TL1 and TL2S: within 5 points either way, or the cause shown
 - CPU, base and front: at most 1.25x

No change to physics, throw error, ball, grip or physical standards. No target completion rate. Report misses as they are. If a drill is at fault, say so first. Python behaviour and references stay unchanged.
