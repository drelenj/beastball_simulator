# CX-H15 · Defensive feet

Base: claude/cxh14-final @ a00dfcf25. Branch codex/cxh-15.
Lead review: claude/hp002-audit:audit/native/cx/CXH14_LEAD_REVIEW.md
Source: claude/locomotion-lab:audit/native/cx/locomotion (defense, LEAD_NOTES.md, pack_cover.patch)

CX-H14 RESULT
Your numbers reproduce, and your lead to the step was right. The loss was not the price of footwork. Two faults in footwork::steer:
 - A servo asks for a small change with full drive for one millisecond. The step read that as top speed, or zero, and held it for up to 230 ms. Command.pace now carries the speed asked for. Any new code that sets drive must set pace, or -1.
 - Running steps were applied to a man shifting 20 cm. With pace hold, heading hold and the inside-foot limit all off, every standing play matched CX-H13. Steps now start at the walk-to-run speed: Froude 1/2, 2.21 m/s from the existing hip and height standards.
Standing 930 of 960 (H13 932, yours 864). PL1 64 (65, 58) of 72. PL2 114 (112, 94) of 144. Real cards, 288 starts: intended catches .507 to .569. TL1, TL2S, T2 level with H13.
The Keeper table moved. It is pinned in audit/native/cx/h14/lead and cxh.yml points there. CI has not run on my branch, so run it first on both platforms.

OWNER DIRECTION, 25 Dec
His defense pack goes in after CX-H14. In it a defender is patient: he holds, pedals, shuffles, opens and runs.

PART 0 · TWO LEFTOVERS
 - Out-dig fell from 67 to 57 of 72 with steps on, -.139 plus or minus .112 per start. Fakes are not the cause: 58 without them. Find it with paired controls, as you did for the go ball.
 - Shoulders carry at most 8.5% weight, so no fake can work: on my build RL1 used one on 10 of 576 starts and it helped on 0. The estimate averages every frame, including men who have turned to look for the ball. Measure it again for running men, at the start of a step, against heading one step later, with looking for the ball kept apart. Use a held-out bank. Report the number, whatever it is. If shoulders really say little, say so and leave fakes as they are.

PART 1 · FEET ARE A CHOICE
 - Hold, pedal, shuffle, open, run. The modes and hip costs already exist in cx::move. The defender prices them; nothing new is granted.
 - The price is the one that matters to him: where his man can be, deep and underneath, by the time he can answer, given the step he is on and the turn he would need. Weigh both by what each is worth to the offence, from the existing value model.
 - cover_lane now protects only the deep run. Keep that protection and add the ground in front. Include the step still in progress in his answer time.
 - No fixed cushion and none of the pack's thresholds (2.35 m, 0.98 m, 2.45 m/s and so on). They were set by eye at one rating.

PART 2 · STOPS AND REVERSALS
 - The pack's comeback is its own useful failure: the defender runs 4.30 m past. Add it and the two-bend drill to CV1. Report overshoot and time to recover, by rating.

PART 3 · LIVE
 - The same choice in PL3 for the man covering and the deep man. The deep man still lets nobody behind him.

WHAT I MEASURED, same 2,592 CV1 starts, base 56000000
                              CX-H13        his pack, with steps
 go and post, goal side       556 of 864    0 of 864
 slant, out, dig, curl gap    4.98 m        3.21 m
 mean gap, rating .5 to .9    4.10 to 3.82  3.67 to 2.74
On the CX-H14 lead final, other starts: 587 of 864 goal side, short gap 5.48 m, .5 to .9 on short routes 5.50 to 5.34 m.
We want the first column deep and the second underneath.

GATES · unused seeds, paired against the base
 - CV1: mean gap on slant, out, dig and curl down, 95% interval below zero, with goal side on go and post not down by more than 3 points
 - CV1: the rating effect on short routes grows, interval above zero
 - PL3 with the call: value to the offence per start not up. Report catches, goals, throws and sacks by card
 - A defender's choice never uses the call, the route or a hidden body. Extend the twins
 - Standing, PL1, PL2, jogging cards: no loss over 3 points unless better cover is shown to be the cause
 - TL1, TL2S, T2 within 5 points. Solo 400. CPU, base and front, at most 1.25x
 - Forecast within 10 points per card and per band of 40 or more throws, after refitting. No completion labels

NEXT
CX-H16, after the catch: tackling, and support for the man with the ball.

No change to physics, throw error, ball, grip, voice or physical standards. No target separation or success rate. Report misses as they are. If a drill is at fault, say so first. Python behaviour and references stay unchanged.
