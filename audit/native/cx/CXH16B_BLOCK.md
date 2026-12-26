# CX-H16B · Abilities, dice off

Replaces the earlier CX-H16B block. The stoop is still in it.
Base: claude/cxh16-final @ 4ec255552. Branch codex/cxh-16b.
Lead review: claude/hp002-audit:audit/native/cx/CXH16_LEAD_REVIEW.md

OWNER DIRECTION, 25 Dec
We are building abilities and getting the locomotion right: catching, bending to pick the ball up while running, taking it off a bounce, throwing to the intended place, and calibrating the ratings behind them. Things should be deterministic right now. Strategy comes later.

CX-H16 RESULT
 - You were right to point at the step from marking to finishing. Those defenders did not know he had the ball. His body hid it, and memory kept flying the old pass. Anyone who sees a man's upper body can now see whether he is carrying, and a hidden ball travels with him. A player also remembers seeing the ball come up off the turf.
 - 240 unused starts against your build: value to the offence 1.23 to .73 (-.500 plus or minus .484), goals after a catch 48 of 120 to 32 of 115.
 - CI has not run on my branch. Run it first on both platforms. Extend the hidden-information twins to held, landed and carrying.

PART 0 · THE ABILITY LAB
 - One switch, for the lab only. The action is given, not chosen: catch this, pick that up, throw there. Every random draw is off:
   throw.aim, throw.touch, throw.spin.rate, throw.spin.axis: zero error
   air.catch: secured when the chance is at least one half, which is ball speed at or under what his hands can take
   air.grip: the stronger grip. air.deflection and air.swat: the centre of the cone
   motor.palms, motor.tackle, motor.block, contact_motor: zero error
   sense, drift, hearing, decision.quality: exact. Delays stay
   phases: fixed
 - Reaction time, body limits, ball physics and contact stay as they are.
 - Changing the seed must change nothing. With the switch off, output is byte-identical to the base.

PART 1 · THE STOOP
 - The hands hang from a fixed shoulder and reach_plan offers run, lunge, jump and dive, so a ball on the turf can only be taken by diving. Of 16 slower pickups, 12 were dives.
 - A new reach form in the body model: hips and knees flex, the trunk leans, the hands reach the turf, and he comes back up. Standing and on the run.
 - Joint ranges, trunk speed and time down and up come from published human data. Name the source for each. If there is none, say so and report across a range.
 - It costs what it costs a person: speed while low, balance, head and shoulders low, eyes on the ball. Pose, geometry, contact and occlusion use the real lowered body.
 - Every catch and pickup solver uses it. Outside the lab he chooses between stoop, lunge and dive by price.

PART 2 · THE ABILITIES, one map each. Success or failure, with the reason for every failure
 - Catch: ball height from turf to full reach, side to side across his reach, ball speed, standing, running across, running away
 - Pick up: ball at rest and rolling at 2, 4 and 6 m/s, towards, across, away, at a walk, a run and full speed
 - Off a bounce: first and second bounce, taken rising, at the top and falling
 - Throw to a place: 5 to 40 m, standing and running, to a fixed point and to a point he reaches in stride. Report the miss with zero error. That miss is the aiming solver's own fault, and it should be close to nothing
 - Every edge of a map is explained by reach, time, speed or body. A hole inside a map is a bug

PART 3 · RATINGS
 - Sweep each ability with only its own rating changed: .5, .6, .7, .8, .9, 1.0. List which ratings move it. A rating that should matter and does nothing is a finding, and so is one that moves an ability it should not.
 - Better must never be worse, at any step.
 - Set the ends against published human measurements: average trained adult to elite. Name the source. Not against completion rates or results in our drills.
 - Throw accuracy acts only through random error, so with dice off every rating is perfect. Report it as the size of that error in metres at 10, 20, 30 and 40 m, by rating, and compare with measured throwing error. Hand placement and vision likewise.
 - Propose changes as a table: today, source, proposed, effect on the map. Do not change an existing standard in this block.

GATES
 - Lab: same result on 5 seeds, both platforms. Switch off, unchanged apart from the stoop
 - No holes inside any map, or each one shown and explained
 - A ball at rest or rolling at 2 m/s is taken on his feet at every rating
 - Every rating sweep monotone, or the exception shown
 - With normal play on: standing, PL1, PL2, jogging cards within 3 points. TL1, TL2S, T2 within 5. Solo 400. Unrecovered loose balls in PL3 reported against 42 of 113
 - CPU, base and front, at most 1.25x

NEXT
CX-H17, finishing, built the same way: jump shots, jump passes, catch and shoot, and the real Keeper.

No outcome targets. No change to ball, grip, voice or existing physical standards. The stoop adds its own sourced numbers. Report misses as they are. If a drill is at fault, say so first. Python behaviour and references stay unchanged.
