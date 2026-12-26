# CX-H18 · Contact, given

Base: claude/cxh17-final @ ef1c2bd65. Branch codex/cxh-18.
Lead review: claude/hp002-audit:audit/native/cx/CXH17_LEAD_REVIEW.md

CX-H17 RESULT
Good work. The reach maps, jump shot, jump pass and throws to the spot hold up, and I reproduced your walking numbers exactly.
 - Walking pickup, cause found. Your new palm rule turns the palm against the hand's own speed. Each look moved the aim a few centimetres and the hand spent its full 5 m/s on it, so the palm flipped at every look. A hand going to a ball on the turf now arrives when the ball does. No new constant. Walk 932 to 1,097 of 1,152, half speed 1,112 to 1,124, gap -2.3 (-5.6 to 1.0).
 - The lab's player stared straight ahead while picking up. He now watches where he believes the ball is. Fast rolls 3,103 to 3,364 of 4,032 with both changes, most of it from this one.
 - I tried the same on every catch. It hurt bent catches in the air, so it covers turf balls only.
 - Standing, PL1, TL1, TL2S, T2 and solo are level. PL2 237 against 244 of 288 (-2.4 ± 3.0). Watch it.
 - Lead tables are in h17/lead. CI has not run on my branch, so run it first on both platforms.

RULE FOR THIS PHASE, from the owner
The decision is given: who, what, where and when. We build what follows it. Do not tune decisions, prices or beliefs. Every map runs with no error and with normal error. Every failure has a reason. Better ratings are never worse.

WHERE CONTACT STANDS, one defender on one carrier, 672 starts
 - 231 of 380 failures never reached him. 82 lost the grip. 45 were evaded.
 - Of 237 lost grips, 178 were one hand, with a limit of 287 N. 59 were two hands, and 56 of those let go with no overload recorded. Find out what released them.

PART 0 · LEFT OVER, short
 - Half volley 6 of 90, ball over the shoulder 29 of 138, catch and release in one jump 22 of 108. Take the largest cause of each. If a real player could not do it either, show that and close it.
 - Keeper lab: score saved, parried and held apart. A palm on the ball that keeps it out is a save.

PART 1 · THE CONTACT LAB
 - Same design as the ability lab. Two bodies. Each is told his action. "Tackle him." "Run there." "Cut left at this moment." Nobody chooses.
 - First prove the drill: with no error, which starts can this defender reach at all, given his speed, turning and the carrier's given path? Mark the rest out of reach. A miss from a start he can reach is our fault.

PART 2 · TACKLE AND WRAP
 - Map by approach angle, closing speed, side offset and both masses. Carrier running straight first, then a given cut at different moments.
 - Report each stage: arrived, touched, one hand or two, held, carrier down. Then time to down, metres gained after contact, and where the ball is spotted.
 - Arriving means the right place, speed and body height, with the last steps under control. Not just the shortest path.
 - Grip: find published force for one and two hands on a body or shirt and compare with 287 and 717 N. Propose a change if they disagree. Do not just change it.

PART 3 · THE CARRIER'S ANSWERS
 - Given one at a time against the same given tackle: cut, spin, stiff arm, hurdle, run through him.
 - For each, map the moment it is started. Too early, too late and the window between. Report what it costs: speed, balance, ball security.
 - No move may win everywhere. If one does, find the physics that is missing.

PART 4 · THE BLOCK
 - Given "keep him off that spot" and "keep him out of that lane". Map by angle, mass, Strength and Blocking. Report how long it lasts and how far he is moved.
 - The defender's given answers: go round, push off, shed.
 - The rulebook decides what is legal. The lab flags illegal contact and does not soften it. Head contact work stays parked.

RATINGS
Sweep one at a time from 5 to 10 tenths, everything else fixed: Tackling, Takedown, Strength, Balance, Agility, Speed, Deceleration, StiffArm, Truck, Spin, Juke, Hurdle, Evasion, Blocking. Say which ones do nothing. A rating that does nothing is a finding.

GATES
 - No error: every miss from a reachable start explained. Same result on 5 seeds, both platforms
 - No grip lets go without a logged reason
 - Every rating that should matter does, and none makes him worse
 - Solo tackle, two on one and T2 no worse. Their rates may rise, because this block fixes tackling. Report the change, do not aim for a number
 - Standing, PL1, PL2, jogging cards within 3 points. Pickups at a walk no worse than now. Solo 400. CPU at most 1.25x

NEXT
CX-H19: join the given actions. Catch into a cut, pickup into a throw, broken tackle into a pass, two defenders on one man.

No outcome targets. No change to ball, grip, voice or existing physical standards without a proposal. Report misses as they are. If a drill is at fault, say so first. Python behaviour and references stay unchanged.
