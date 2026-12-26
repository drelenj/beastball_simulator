# CX-H19 · The plant and the wrap

Base: claude/cxh18-final @ 02cc2ff23. Branch codex/cxh-19.
Lead review: claude/hp002-audit:audit/native/cx/CXH18_LEAD_REVIEW.md
This comes before joining the actions. That moves to CX-H20.

CX-H18 RESULT
Good work, and an honest report. The lab did its job: it exposed a fault that has been under every tackle and block so far. I reproduced your numbers.
 - A HAND COULD STOP A WHOLE MAN. The collision used the hand's own speed with the full mass behind it, in 1 ms. Median largest hit in the traces was 352 kN. Linemen on a sled peak near 3 kN, rugby tackles near 2 to 6 kN. That is why all 162 blocks ended in a fall and engagements lasted 4 ms. The fouls came after the falls.
 - Now a forearm, hand or leg passes on no more than that limb's strength, using k_push and drive_nkg. The arm close to the shoulder still counts as body. Trunk contact decides when there is any.
 - The runner coming in was counted as pull on the grip. Now only moving away or across is.
 - Median engagement 4 to 159 ms. Two-hand holds 164 to 226. Standing, PL1, PL2 and solo level.
 - TACKLES FELL. TL1 303 to 223 of 672, TL2S 435 to 339 of 672, T2 649 to 575 of 720. The old rate was partly false. Do not tune anything to get it back.
 - "Controlled arrival" is dropped as a gate. It asks a man to cancel all closing speed in one step. 214 of 230 touches became tackles and 7 trials passed it.
 - CI has not run on my branch. Run it first, both platforms. CPU and real cards too.

RULE FOR THIS PHASE, from the owner
The decision is given: who, what, where and when. We build what follows it. No tuning of decisions, prices or beliefs. Every map runs with no error and with normal error. Every failure has a reason. Better ratings are never worse.

PART 1 · THE PLANT
 - The engine reads "braced" for grip on the turf and for taking a hit. Nothing in play ever sets it. Only tests do. So nobody has ever planted his feet.
 - Build it as a real action: slide into line, sink, set the feet, take the hit, come out of it. It takes time and he cannot move sideways while set.
 - My quick lab test: planting before contact cut falls 143 to 36 and fouls 128 to 36 of 162, but the rusher then ran round him, 107 breaches. Planting while still stepping forward did nothing. So the skill is slide, then plant, at the right moment. Map that moment.
 - For blocker, tackler and a runner about to be hit.

PART 2 · THE WRAP
 - Lost grips in TL1 went from 71 to 134. 182 of them were two-handed, 136 one-handed.
 - Stages: shoulder on him, first arm, second arm, squeeze, legs drive through, down. Report where each failure stops.
 - Two arms closed round a man are not two hands gripping cloth. Find a published force for a body lock or tackle hold, and propose a separate value if it differs. Do not just change it.
 - A tackler a few centimetres off line must still get his shoulder on. Check side offsets 0 to 0.5 m in 5 cm steps, both sides.

PART 3 · TAKING A HIT
 - Trunks still collide in 1 ms. Spread that over a real contact time with a sourced peak force. Momentum must come out the same.
 - A 0.7 man falls in the same millisecond a hit changes his speed by more than 2.57 m/s. Real men stumble and take several steps. Compare a several-step recovery with published balance data, then propose.

PART 4 · FALLING
 - A man who is falling stops pushing, shedding and moving his feet. A tackler already holding keeps his hold.
 - Do not change the foul rule. Report contact by a falling man separately. The owner is deciding whether it is a foul.

PART 5 · RATINGS THAT SHOW
 - With error, StiffArm, Takedown, Balance, Truck, Evasion, and Strength in a tackle, change no count from .5 to 1.0.
 - Your banks have 8 to 16 trials a level, mostly far from the margin. Pick starts where success is near half, at least 100 a level.
 - Then for each rating: it shows, or the hook is missing, or it belongs to a decision and cannot show here. Say which.
 - List every number fitted on TL1 under the old collisions, such as chest_error and cut_mix. Say what human measurement each should come from.

LEFT OVER from H18, only if time allows
 - Your half volley with palms facing the falling ball, 6 to 18 of 90, and 30 with a step. Run it against the full catch maps. Adopt it if nothing falls.

GATES
 - No limb passes on more than its strength. No trunk hit above its sourced peak
 - Exact blocks: most end with both men up, and every fall explained
 - Every lost grip and every reachable miss has a reason. Same result on 5 seeds, both platforms
 - Every rating that should matter does, and none makes him worse
 - Standing, PL1, PL2, jogging cards within 3 points. Walking pickups no worse. Solo 400. CPU at most 1.25x
 - Tackle rates reported, not targeted

NEXT
CX-H20: join the given actions. Catch into a cut, pickup into a throw, broken tackle into a pass, two defenders on one man.

No outcome targets. No change to ball, grip, voice or existing physical standards without a proposal. Report misses as they are. If a drill is at fault, say so first. Python behaviour and references stay unchanged.
