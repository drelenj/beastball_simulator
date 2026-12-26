# CX-H16B · Pick it up

Base: claude/cxh16-final @ 4ec255552. Branch codex/cxh-16b.
Lead review: claude/hp002-audit:audit/native/cx/CXH16_LEAD_REVIEW.md

CX-H16 RESULT
 - You were right to point at the step from marking to finishing. Those defenders did not know he had the ball. His body hid it, the catch event lasts one millisecond, and memory kept flying the old pass: 9 m wrong at the median. Anyone who sees a man's upper body can now see whether he is carrying, and a hidden ball travels with him.
 - Your recovery pricing needed low to be true, so it was off through every bounce. A player now remembers seeing the ball come up off the turf.
 - 240 unused starts against your build: decisions going for the carrier 39% to 56%, value to the offence 1.23 to .73 (-.500 plus or minus .484), goals after a catch 48 of 120 to 32 of 115.
 - CI has not run on my branch. Run it first on both platforms. Memory now holds held and landed, and Reading holds carrying: extend the hidden-information twins to them.

THE FAULT
Nobody can bend down. reach_plan offers run, lunge, jump and dive, and the hands hang from a fixed shoulder. So a ball on the turf can only be taken by diving. Of 16 slower pickups, 12 were dives, and 11 of those plays ended with him already on the ground. 42 of 113 loose balls were never recovered.

PART 1 · THE STOOP
 - A new reach form in the body model: hips and knees flex, the trunk leans, the hands reach the turf, and he comes back up. On the run and standing.
 - Joint ranges, trunk speed and the time down and up come from published human data on lifting or on picking a ball up while running. Name the source for each number. If there is none, say so and report across a range.
 - It costs what it costs a person: less speed while low, a longer reach forward, less balance, head and shoulders low, eyes on the ball and not on the field. Pose, geometry, contact and occlusion all use the real lowered body.
 - Every catch and pickup solver uses it, for all players and both teams. A low pass may be caught this way too. Catch odds stay as they are.
 - He chooses between stoop, lunge and dive by price. Diving stays right when it wins the race.

PART 2 · DRILL
 - LB1: one man, a ball at rest and rolling at 2, 4 and 6 m/s, towards, across and away, at three ratings. Report time to possession, on his feet or not, speed lost.
 - LB2: one against one from equal and unequal distances. Then the same bank in PL3.
 - Report a clean miss, a fumbled touch and a body in the way separately.

PART 3 · WHO GOES
 - With the stoop in, rerun PL3 and count men going for a loose ball by team. If one side still leaves it, find out why with the same trace: what he believes, then what he prices.

GATES · unused seeds, paired against the base
 - LB1: a ball at rest or rolling at 2 m/s is taken on his feet unless he chose otherwise. Failures shown one by one
 - Ground contact, joint ranges and energy checks pass. No hand reaches the turf from an upright trunk
 - PL3: loose balls nobody recovers go down, 95% interval below zero. Report recoveries by team, with no target
 - Standing, PL1, PL2, jogging cards within 3 points. TL1, TL2S, T2 within 5 points. Solo 400. Keeper table explained if it moves
 - CPU, base and front, at most 1.25x

NEXT
CX-H17, finishing: jump shots, jump passes, catch and shoot, and the real Keeper.

No change to physics, throw error, ball, grip, voice or existing physical standards. The stoop adds its own sourced numbers. No recovery rate target. Report misses as they are. If a drill is at fault, say so first. Python behaviour and references stay unchanged.
